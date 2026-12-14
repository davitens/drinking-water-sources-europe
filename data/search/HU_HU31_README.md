# HU_HU31 — Northern Hungary (NUTS HU31), drinking-water source search

Hungary is split by county/NUTS region because it has 3,155 LAU units. This file covers **Northern
Hungary**, the NUTS 2021 level-2 region `HU31` = three counties (level-3 codes `HU311`, `HU312`,
`HU313`):

| County | NUTS 3 | LAU units | Population 2021 |
|---|---|---|---|
| Borsod-Abaúj-Zemplén | HU311 | 358 | 632,722 |
| Heves | HU312 | 121 | 291,967 |
| Nógrád | HU313 | 131 | 187,574 |
| **total** | **HU31** | **610** | **1,112,263** |

The brief said "about 1.1 M people"; the GISCO LAU 2021 list gives **610 units and 1,112,263 people** —
fewer than the ~1.15 M usually quoted for the three counties, because the 2021 LAU list is the
authority here (the same happened in HU32: 389 units, not ~400).

## Counts

| | |
|---|---|
| Municipalities (GISCO LAU 2021) | **610** |
| Population 2021 (LAU list) | 1,112,263 |
| `found` | **335** (849,073 people, **76.3%** of the file) |
| `needs check` | **0** |
| `no source found` | **275** (263,190 people, 23.7%; 3 checked with nothing usable, 272 `not searched (time box)`) |

By category (found rows): **Groundwater 187**, **Surface water 93**, **Bank filtration 55**,
`Mixed` 0.

Confidence: `medium` 157, `low` 178, no `high`.

Per county, `found` rows as a share of the county's population: Borsod-Abaúj-Zemplén 70.2%
(145 rows), Heves 79.6% (73), Nógrád 92.0% (117).

### How the region list was built

Hungarian `LAU_ID`s are 5 digits and their leading digits do **not** encode the NUTS region, so the
list is a spatial join (`scripts/build_municipalities.py`):

1. GISCO **NUTS 2021 level 3** boundaries,
   <https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip>
   (`NUTS_RG_01M_2021_4326_LEVL_3.shp`, `NUTS_ID` in `HU311`, `HU312`, `HU313`).
2. GISCO **LAU 2021** polygons with `CNTR_CODE = HU`
   (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`; the worktree has no `data/raw`, so the main
   checkout's copy was used).
3. A LAU unit belongs to the region when its representative point falls inside one of the three
   county polygons. Cross-check by area overlay: **no** unit is split between HU31 and a
   neighbouring region (0 units in the 5–95% band), so the point join and the area join agree.

## The region's water in one paragraph

Northern Hungary is a **karst and surface-reservoir region**: Miskolc, Eger and the Bükk and Aggtelek
villages drink karst water; the Mátra and Börzsöny foothills drink from six small reservoirs
(Hasznos, Csórrét, Köszörűvölgy, Komravölgy, Lázbérc, Rakaca) built between 1966 and the mid-1980s;
Ózd and Kazincbarcika drink the Lázbérci reservoir; the Sajó–Hernád gravel terraces give the
Kelet-borsodi system its water; Nyugat-Nógrád is DMRV's area and takes its company-wide
bank-filtered majority.

## Datasets used

| Dataset | URL | What it gave |
|---|---|---|
| **VGT3 (3rd river basin management plan), Annex 2-1 "Ivóvízbázisok"**, OVF | <https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx> | The register of drinking-water bases: settlement, base name, status (`üzemelő`, `üzemen kívül`, `tartalék`, `távlati`), water-type code (`P`/`Psz` parti szűrés = bank filtration, `R` rétegvíz, `T` talajvíz, `K` karszt, `E` egyéb hasadékos, `H` egyéb, nem besorolható) and protected production. **170 rows** filled from the workbook: **162** from sheet 2-1/b and **8** from sheet 2-1/a. 155 settlements have at least one operating base, out of 610. |
| **VGT3 Annex 2-1/a "Felszíni ivóvízbázisok"** (same workbook) | as above | The region's registered **surface-water** bases: Bánhorváti (Lázbérci reservoir), Bátonyterenye (Zagyva-patak), Borsodszirák (Bódva), Gyöngyössolymos (Csórréti), Litke (Komravölgyi), Nógrádszakál (Ipoly), Parád (Köszörűvölgyi), Pásztó (Hasznosi), Szilvásvárad (Szalajka-patak) — 9 operating bases; Gyöngyös's Csatorna-patak base is `üzemen kívüli` and is not used. |
| **ÉRV Zrt. — the eleven "Szolgáltatási Üzem" pages** | <https://www.ervzrt.hu/mihalygergei-szolgaltatasi-uzem> , <https://www.ervzrt.hu/ozdi-szolgaltatasi-uzem> , <https://www.ervzrt.hu/csucsvizmu-szolgaltatasi-uzem> , <https://www.ervzrt.hu/matrai-szolgaltatasi-uzem> , <https://www.ervzrt.hu/hasznosi-szolgaltatasi-uzem> , <https://www.ervzrt.hu/salgotarjani-szolgaltatasi-uzem> , <https://www.ervzrt.hu/miskolci-szolgaltatasi-uzem> | Per-unit statements of the sources plus the unit's "Ellátott települések" table. **113 rows** rest on ÉRV: Mihálygergei 31, Csúcsvízmű (incl. the five Sajóecsegi works settlements) 26, Hasznosi 22, Mátrai 16, Lázbérci (Ózdi unit + Ózd + Kazincbarcika) 10, Miskolci 5, and one each for Salgótarján, Sárospatak and Mezőkövesd. |
| **ÉRV Zrt. — "Az ÉRV Zrt. által ellátott települések listája"** | <https://www.ervzrt.hu/uploads/2024/07/Az-ERV-Zrt.-altal-ellatott-telepulesek-listaja.pdf> | 385 lines: settlement (and city part) → drinking-water service unit. This is the **join** that lets a unit-level statement be applied to a named settlement. 340 of the 610 LAU units are in it; the other 270 are another operator's (MIVÍZ/ÉRV Miskolc, DMRV, the towns' own utilities) or a region outside ÉRV's licence. |
| **MEKH "Erőművek éjszakája" — ÉRV works descriptions** | <https://eromuvekejszakaja.hu/erv-zrt-csucsvizmu/> , <https://eromuvekejszakaja.hu/erv-lazberc/> , <https://eromuvekejszakaja.hu/erv-hasznos/> , <https://eromuvekejszakaja.hu/erv-zrt-satoraljaujhelyi-ivoviztelep/> | The clearest statements of the kind: Csúcsvízmű wells "a Hernád folyó kavicsteraszán"; Lázbérci "nagyobb városok Kazincbarcika, Ózd és a kapcsolódó települések kiszolgálásával, közel 150 000 fogyasztó felé"; Hasznos "a Hasznosi Víztározó vizéből ... Galyatetőtől Pásztó környékéig"; Sátoraljaújhely "a Ronyva kavicsteraszain 20-40 méteres kutakat fúrtak ... az északi vízbázisról látjuk el Sátoraljaújhely, Sárospatak városokat". |
| **ÉRV — Lázbérci reservoir protection page** | <https://www.ervzrt.hu/vizbazis-vedelem-a-lazberci-tarozonal> | "a Lázbérci tározó kiemelt jelentőségű, hiszen Ózd és Kazincbarcika városok, a régió települései ... ellátását biztosítja" → the settlement-level source for **Ózd** and **Kazincbarcika**. |
| **DMRV Zrt. üzletszabályzat v23, Annex 32** (Nógrád group) | <https://www.dmrvzrt.hu/static/internet/download/Uzletszab_v23_MEKH_jovahagyott.pdf> | The 54 settlements of DMRV's Nógrád-county drinking-water service area (Balassagyarmat, Rétság, Érsekvadkert, Diósjenő, Nagyoroszi…), the area DMRV took over from Nyugat-Nógrád Zrt. in 2011. **52 rows** (2 of the 54 have their own base in the register). |
| **DMRV Zrt. — Vízbázisvédelem** | <https://www.dmrvzrt.hu/hu/vizbazis-vedelem> | The company-wide majority statement: "Víztermelésünk jelentősebb hányada a Duna jobb- és bal partján található partiszűrésű vízbázisokról, kisebb része karsztvíz-, rétegvíz- és talajvízbázisokról történik." |
| **Mezőkövesd — "Az ország legjobb vize" (2024-03-21)** | <https://mezokovesd.hu/hir/az-orszag-legjobb-vize-a8492> | ÉRV's environment manager on the **Kács and Sály karst bases** supplying the area (~40,000 people). **1 row** (Mezőkövesd). |

`data/search/HU/leads.md` lists all leads checked (77 lines, including this region's ten new ones)
and `data/search/HU/reuse.csv` their terms.

## Rows that are not per-municipality measurements

* **157 `region-wide:` rows** come from the VGT3 base register — 150 rows from the groundwater
  sheet (2-1/b) and 7 from the surface-water sheet (2-1/a). **12 more rows** use the register through
  a base's own name, and one (**Pásztó**) compares the two sheets. The register lists the
  wells of the *public supply base at that settlement* and their water type; it is a base register
  (abstraction side), not a metered delivery split. A settlement whose operating bases are of one
  kind takes that kind; four settlements have two groundwater codes at once (Eger T+K, Emőd T+R,
  Heves R + one untyped row, Szirák T+R) and the category does not change.
* **178 `low`-confidence rows**, **161 of them utility-level** ("utility-level" in `notes`):
  * **109 ÉRV service-unit rows.** The unit statement is applied only to settlements the operator
    names in the unit's own drinking-water table (or in its served-settlement list, which is where
    the table's settlements are cross-checked). No per-settlement volume is published anywhere.
  * **52 DMRV Nógrád rows** — DMRV's company-wide majority statement (bank filtration) applied to
    the settlements Annex 32 names. See the warning below.
* **17 rows are `low` but not utility-level:**
  * **12 base-name links** (`Csincse`, `Domoszló`, `Erdőkövesd`, `Golop`, `Hejőkürt`,
    `Hidasnémeti`, `Jósvafő`, `Lőrinci`, `Nagyhuta`, `Patak`, `Poroszló`, `Taktaszada`): the
    settlement has no base of its own, but a base elsewhere carries its name in its own title
    (e.g. `Heréd, Lőrinci térségi vb.`, type `R`; `Dejtár-Patak kútsor`, type `P`). False positives
    were removed by hand (`Becske` in "Becskeháza", `Mályi` in "Mályinka", `Varbó` in "Varbóc",
    `Parád` in "Parádsasvár forráscsoport", `Bánk` in "Bánkút", `Garadna` in "Ómassa
    (Garadna-forrás)").
  * **5 rows** from settlement-level operator statements that do not quantify: Ózd and
    Kazincbarcika (Lázbérci reservoir), Sárospatak (northern Ronyva-terrace well field),
    Salgótarján (Hasznosi reservoir) and Pásztó (the surface/groundwater comparison). Mezőkövesd
    (Kács–Sály karst) is `low` too but its note says utility-level.

## Merge warnings

* **All 335 `found` rows rest on `not allowed` sources.** The VGT3 annex (OVF reserves the rights of
  use), ÉRV Zrt. ("Minden jog fenntartva 2014 ÉRV ZRt." on its earlier static site; the current
  JavaScript site has no terms page at all), DMRV ("© Minden jog fenntartva!") and Mezőkövesd
  ("Minden jog fenntartva"). No row was dropped because of its terms; `reuse.csv` records each.
* **Hatching.** 157 rows carry `region-wide: VGT3 …` in `notes`, so the map will hatch them.
* **Utility-level rows carry the region.** The largest towns of Borsod — **Ózd (31,234)**,
  **Kazincbarcika (24,905)**, **Sárospatak (11,291)**, **Mezőkövesd (16,098)**, plus **Salgótarján
  (32,304)** and the whole DMRV Nógrád group (**Balassagyarmat 14,262**, Rétság, Érsekvadkert,
  Diósjenő…) — rest on an operator's area statement, not on a measurement at the settlement. They
  are all `confidence=low` and selectable by the string "utility-level".
* **Where the DMRV statement is weakest (worth a second look).** DMRV's majority statement is
  company-wide and describes its *production*, while the Nógrád group is a 2011 take-over of a small
  local company (Nyugat-Nógrád Zrt.) whose bases were local wells; the register indeed lists
  `R`/`T` bases at several of those villages. HU12 made the same choice for its 34 DMRV towns and
  flagged it; this file repeats it for 52 rows. The maintainer may prefer `Groundwater` or
  `needs check` for that Nógrád group if a settlement-level source appears.
* **Pásztó and Bátonyterenye each have both an operating groundwater base and an operating
  surface-water base.** The register's protected production decides: Pásztó takes **Surface water**
  (Hasznosi reservoir 5,753 m³/day vs a 685 m³/day well, 8×), Bátonyterenye keeps **Groundwater**
  (1,400 vs 1,000 m³/day). Neither operator publishes a delivered-volume share, so both rows say so.
* **Borsodszirák — a classification tension.** The register's **surface-water** sheet lists the
  Borsodszirák plant's base as `Bódva (5+300 fkm)`, which is why Borsodszirák and the five
  Sajóecsegi settlements that drink its water are `Surface water`; but ÉRV's own description says
  "Borsodszirák I. telep a Sajó- és a Bódva-folyók kavicsteraszán helyezkedik el. A vízbeszerzés a
  telepen található 41 db csőkútból történik" (41 tube wells on the gravel terrace) — i.e. the
  plant is a river-bank well field. `Bank filtration` would be defensible; the register's own
  classification was preferred and the tension is recorded here and in `HU/leads.md`.
* **Water bodies are named for all 93 surface-water rows** (`Surface water` 93, `Bank filtration`
  55 → the 55 bank-filtration rows are DMRV's Nógrád group, where the source names no water body,
  so they are blank as the rules require for an unnamed body). **No coordinates**: the VGT3
  workbook carries EOVX/EOVY for many bases, but the data owner's permission reported by
  mennyivizvan.hu excludes coordinates (see the first `reuse.csv` row), and HU12/HU32 follow the
  same rule.
* **Population** is `POP_2021` from the GISCO LAU list.
* **IDs** are the 5-digit GISCO `LAU_ID` (leading zeros kept, e.g. `02848`, `05236`); 610 unique,
  none missing, none extra.

## What was not searched, and what is left

**275 municipalities (263,190 people, 23.7%)**: 3 checked with nothing usable (Szerencs, Edelény,
Putnok — front pages opened, no statement; Szerencs and Edelény have only a *reserve* base in the
register and a reserve base is not a source) and **272 `not searched (time box)`**. The largest
are **Edelény (9,209)**, **Szerencs (8,473)**, **Putnok (6,398)**, **Alsózsolca (5,553)**,
**Szendrő (4,146)**, **Mezőkeresztes (3,563)** and **Sajókaza (3,054)**.

Four groups, and what is known about each:

1. **The Észak-borsodi Szolgáltatási Üzem's villages (31 without a base, ~25,000 people).** Its page
   names only its bases, not which village drinks from which: 24 plants, mostly one per village, the
   Pasnyag karst spring at Komjáti for six villages, the Szalonna II/C karst spring, and the
   Borsodszirák plant. The pre-2023 site's Észak-borsodi division page (Wayback, 2015) splits it
   into four districts and says the Kazincbarcikai district (13 settlements) is supplied "a lázbérci
   és borsodsziráki vízbázisokról, valamint egyedi vízbázisról" — two surface bases **and**
   individual bases, so it cannot type the district.
2. **The Zempléni Szolgáltatási Üzem (54 settlements, ~58,000 people, 7 with a base).** ÉRV has no
   Zempléni unit page: not on the current site (`/api/getpagesurls` lists 259 pages, no Zempléni
   one), and the only archived URL is the JavaScript shell with no content. The Sátoraljaújhely
   works page names Sátoraljaújhely, Sárospatak "és a környező településeket", but the surrounding
   villages are not listed, so only the two towns could be typed. **A Zempléni unit page (or the
   Zempléni Vízmű Kft.'s documents, before its integration into ÉRV) is the single best lead left
   for this region.**
3. **The Kelet-borsodi/Csúcsvízmű villages** were typed from the Csúcsvízmű page (wells on the
   Hernád's gravel terrace, 21 settlements + 2 industrial sites). The operator does not call the
   field bank filtration, so it is `Groundwater` — but 150–1,000 m from the river is a river-bank
   well field and `Bank filtration` may be the better category; the register codes the
   Hernádnémeti base `T` (talajvíz), which is what was followed.
4. **Towns with their own utility or a non-ÉRV licence** (Alsózsolca, Emőd, Mezőkeresztes,
   Sajókaza, Cigánd, Múcsony, Abaújszántó, Tarcal, Tokaj's neighbours, Forró, Besenyőtelek,
   Gyöngyöshalász, Apc, Tiszanána, Petőfibánya, Maklár…). Their pages were not reached one by one
   inside the time box. Note that **Emőd** (T+R base) and **Prügy/Taktakenéz** type cases were fixed
   by the register, and that **Lőrinci** was closed by a base-name link (`Heréd, Lőrinci térségi
   vb.`, `R`) — the same trick may close other villages if a base name is read carefully.

Not usable for this task, recorded so nobody repeats it: **NNGYK**'s annual report and per-settlement
quality map (quality, not origin); **OVF data.vizugy.hu** (hydrology); **MEKH**'s licensee list
(script-rendered); **KSH** (WAF) and **data.gov.hu** (timeout) as recorded for Pest; the **KEOP 2011
vulnerable-base list** (<https://www.vizugy.hu/uploads/csatolmanyok/285/keop223ab_lista_2011_02_10.pdf>,
read but superseded by VGT3, and its host needed `curl -k` because the TLS certificate was not
trusted); the **county health-authority lists** of approved drinking-water systems (operator only,
never the kind).

## Reuse terms

`data/search/HU/reuse.csv` (shared with the other HU regions).

| `reuse` | `found` rows |
|---|---|
| `not allowed` | 335 (VGT3 170 — 162 from sheet 2-1/b and 8 from 2-1/a; ÉRV 113, which includes the Mezőkövesd row; DMRV 52) |
| `not stated` | 0 |
| `allowed` / `allowed with conditions` | 0 |

Sources marked `not allowed`: **VGT3, Annex 2-1/a and 2-1/b** (Országos Vízügyi Főigazgatóság: "A
honlapon megjelenő tartalommal és információval kapcsolatos felhasználási, megjelenítési jogokat az
Országos Vízügyi Főigazgatóság fenntartja."), **ÉRV Zrt.** ("Minden jog fenntartva 2014 ÉRV ZRt."),
**DMRV Zrt.** ("© Minden jog fenntartva!") and **Mezőkövesd Önkormányzata** ("Copyright © Mezőkövesd
Önkormányzata Minden jog fenntartva."). For the VGT3 annex the data owner's conditions are reported
by mennyivizvan.hu (use granted under OVF 32881-0291/2026: no coordinates, unmodified, source
cited); the maintainer decides. No row was dropped because of its terms.

## Files

| File | Contents |
|---|---|
| `data/search/HU_HU31.csv` | 610 rows, header as in `BRIEF.md` |
| `data/search/HU_HU31/municipalities.csv` | the 610 LAU 2021 units (spatial join output, with `NUTS_ID`) |
| `data/search/HU_HU31/build_municipalities.py` | the spatial join (NUTS 2021 level 3 + LAU 2021) |
| `data/search/HU_HU31/build_csv.py` | reads the VGT3 annex and writes the CSV; every rule (service-unit lists, base-name links, the Pásztó/Bátonyterenye production comparison, the checked-nothing list) is in the script with its quote |

Re-run: download the VGT3 annex, write `data/search/HU_HU31/municipalities.csv` with
`python data/search/HU_HU31/build_municipalities.py <nuts3.shp> <lau.shp>`, then
`python data/search/HU_HU31/build_csv.py <2_1_melleklet_ivovizbazisok.xlsx>`.

**Re-reading the ÉRV pages.** `ervzrt.hu` is a JavaScript application: the human URL renders the
page, and the same text is served as JSON at `https://www.ervzrt.hu/api/getpages/<id>` —
73 = Mihálygergei, 78 = Ózdi, 27 = Csúcsvízmű, 72 = Mátrai, 47 = Hasznosi, 82 = Salgótarjáni,
225 = Miskolci, 55 = Kazincbarcikai, 28 = Dél-borsodi, 34 = Észak-borsodi, 244 = Lázbérci.
`https://www.ervzrt.hu/api/getpagesurls` lists all 259 pages.

## Recheck of five `found` rows (2026-12-14)

| Row | Category | What was re-opened |
|---|---|---|
| Miskolc (`30456`) | Groundwater, medium | Re-read VGT3 2-1/b: five operating bases, all `K` — Tapolca `K Q7 Fv2 Vsz1` 40,250 m³/day, Felső-forrás `K Q3` 1,800, Szent György-forrás `K Q5` 8,130, Szinva-forrás `K Q5` 9,500, Ómassa (Garadna-forrás) `K Q5 Iv2` 5,900, Bánkút `K Q1` 7; the three `üzemen kívül` rows are excluded. Matches the row. |
| Ózd (`14492`) | Surface water, low | Re-fetched `ervzrt.hu/api/getpages/244`: "a Lázbérci tározó kiemelt jelentőségű, hiszen Ózd és Kazincbarcika városok, a régió települései, valamint igény szerint a Hevesi Regionális Vízmű rendszerek egészséges ivóvízzel való ellátását biztosítja" — verbatim, and it names Ózd. |
| Balassagyarmat (`13657`) | Bank filtration, low | Re-read DMRV Annex 32: "Alsópetény, Balassagyarmat, Bánk, Becske…" is the 116,600 Ft/m³ (Nógrád drinking-water) group; re-opened `dmrvzrt.hu/hu/vizbazis-vedelem`: "Víztermelésünk jelentősebb hányada a Duna jobb- és bal partján található partiszűrésű vízbázisokról, kisebb része karsztvíz-, rétegvíz- és talajvízbázisokról történik." — verbatim, footer "© Minden jog fenntartva!". |
| Pásztó (`27357`) | Surface water, low | Re-read both sheets: 2-1/a `Hasznosi tározó, Kövicses-patak felső (8+200 fkm)`, `üzemelő`, 5,753 m³/day, water body `Hasznosi-tározó`; 2-1/b `Pásztó Városi vm.`, `üzemelő`, `T Q3 Fm1`, 684.9 m³/day. The comparison in the row holds. |
| Szécsény (`06628`) | Surface water, low | Re-fetched `ervzrt.hu/api/getpages/73`: the table still marks Szécsény ("Szécsény X X") for drinking water, and "Ellátási területünkön 28 településen 58 800 lakosnak szolgáltatunk vizet" is verbatim; VGT3 2-1/b lists only a `tartalék` base at Szécsény, which is not a source. |
