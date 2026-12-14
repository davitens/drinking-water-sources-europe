# HU_HU32 — Észak-Alföld (NUTS HU32), drinking-water source search

Hungary is split by county/NUTS region because it has 3,155 LAU units. This file covers **Észak-Alföld**,
the NUTS 2021 level-2 region `HU32` = three counties (level-3 codes `HU321`, `HU322`, `HU323`):

| County | NUTS 3 | LAU units | Population 2021 |
|---|---|---|---|
| Hajdú-Bihar | HU321 | 82 | 526,164 |
| Jász-Nagykun-Szolnok | HU322 | 78 | 363,646 |
| Szabolcs-Szatmár-Bereg | HU323 | 229 | 545,321 |
| **total** | **HU32** | **389** | **1,435,131** |

## Counts

| | |
|---|---|
| Municipalities (GISCO LAU 2021) | **389** |
| Population 2021 (LAU list) | 1,435,131 |
| `found` | **329** (1,366,734 people, **95.2%** of the file) |
| `needs check` | **4** (Balmazújváros, Jászkisér, Nagykörű, Tiszasüly) |
| `no source found` | **56** (46,075 people, 3.2%; all 56 `not searched (time box)`) |

By category (found rows): **Groundwater 319**, **Surface water 8**, `Bank filtration` 0, `Mixed` 0.
No bank filtration is registered in the region at all: the VGT3 register has **no** `P` (parti szűrés) base
in HU32 — the only surface intakes are the Szolnok works and one Keleti-főcsatorna base at Balmazújváros.

Confidence: `high` 1 (Debrecen), `medium` 234, `low` 94 (86 of them utility-level).

Per county, `found` rows share of population: Hajdú-Bihar 94.9%, Jász-Nagykun-Szolnok 97.4%,
Szabolcs-Szatmár-Bereg 94.1%.

### Second pass (2026-12-11)

The first pass reached 89.0% with the VGT3 register and three operators. The second pass added
**46 rows / 85,149 people (5.9 points)**, all of them Groundwater, from five sources the first
pass had not found:

| Source | Rows | Level |
|---|---|---|
| **BÁCSVÍZ Zrt.**, Kunszentmárton üzemmérnökség — one section per settlement of the Tiszazug system, naming the `csépai vízbázis` | 7 | settlement-level (`medium`) |
| **Bocskaikert** drinking-water development plan: the Geszteréd Regional Works supplies Hajdúhadház, Téglás and Bocskaikert, "mélyfúrású kutakból" | 3 | settlement-level (`medium`) |
| **Vásárosnamény** development study: the town's regional works supplies Olcsva, Kisvarsány, Nagyvarsány, Gyüre and Aranyosapáti; the water is "felszín alatti vizekből" | 5 | settlement-level (`medium`) |
| the same study's footnote 22: the 34 settlements of TRV's Vásárosnaményi Üzemmérnökség | 15 | utility-level (`low`) |
| **TRV** Felső-Szabolcsi Üzemigazgatóság settlement list (14) + **Nagyhegyes** (1, operator named in a 2025 network-flushing report) | 15 | utility-level (`low`) |
| **Báránd** economic programme: the town's well was closed, the water comes from Kaba by main | 1 | settlement-level (`medium`) |

### Third pass (2026-12-11)

Turned up **2 more rows / 2,851 people (0.2 points)** — both Groundwater, both from village documents of
the same kind that closed Báránd in the second pass (a municipality's own economic or environmental
programme that says where the water comes from):

| Source | Rows | Level |
|---|---|---|
| **Kocsord** gazdasági program 2024-2029: "A vízellátást győrteleki kutak biztosítják" — the Győrtelek wells, whose regional works is VGT3 type `R` | 1 | settlement-level (`medium`) |
| **Mérk** környezetvédelmi program 2011: "Vízbeszerzés a Mérk-Vállaj közös vízműről történik", "A vízműkutak pliocén korú rétegeket szűrőznek" (three wells, bottom depth 318–324 m) | 1 | settlement-level (`medium`) |

What was tried for the other 56, and why it did not close them, is in `data/search/HU/leads.md`
(the nine new lead rows of 2026-12-11). In short: **no web search engine was usable at all**
(DuckDuckGo, Bing, Brave, Mojeek, Ecosia, Startpage, Google, Yandex and four searx instances all
served bot walls or empty pages), so village documents could only be reached by direct domain
probing and by the Wayback CDX index (which was itself offline for part of the session). The
TRV wall held: the üzletszabályzat lists no settlements and no kind, and the 15 "műszaki leírás"
contract annexes are one-page scans without a text layer. The operator **KRISTÁLYVÍZ Kft.
(Mátészalka)** — named by Mérk and Kocsord — has no reachable website, and a service-area list
plus a kind statement from it would probably close most of the Szatmár group.

### How the region list was built

Hungarian `LAU_ID`s are 5 digits and their leading digits do **not** encode the NUTS region, so the list is a
spatial join (`data/search/HU_HU32/build_municipalities.py`):

1. GISCO **NUTS 2021 level 3** boundaries,
   <https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip>
   (`NUTS_RG_01M_2021_4326_LEVL_3.shp`, `NUTS_ID` in `HU321`, `HU322`, `HU323`).
2. GISCO **LAU 2021** polygons with `CNTR_CODE = HU`
   (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`).
3. A LAU unit belongs to the region when its representative point falls inside one of the three county
   polygons. Cross-check by area overlay: one unit (`28945`) is split 94.4% / 5.6% between two counties;
   no other unit is split outside the 95–100% band. Budapest (`HU110`) and Pest (`HU12`) are separate files.

## Datasets used

| Dataset | URL | What it gave |
|---|---|---|
| **VGT3 (3rd river basin management plan), Annex 2-1 "Ivóvízbázisok"**, OVF | <https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx> | The register of drinking-water bases: settlement, base name, status (`üzemelő`, `üzemen kívül`, `tartalék`, `távlati`), water-type code (`P` parti szűrés = bank filtration, `R` rétegvíz, `T` talajvíz, `K` karszt, `E` egyéb hasadékos), protected production. **208 rows** filled from it (`region-wide: VGT3 2-1/b ivóvízbázisok`): 204 single-kind, 4 with two groundwater kinds. |
| **VGT3 Annex 2-1/a "Felszíni ivóvízbázisok"** (same workbook) | as above | The region's only registered surface-water drinking-water bases: **Szolnok** (Alcsi-Holt-Tisza, Tisza right bank) and **Balmazújváros** (Keleti-főcsatorna, 48+340 fkm). |
| **Nyírségvíz Zrt.** — Ellátott települések + Ivóvíz-szolgáltatás | <https://nyirsegviz.hu/ellatott-telepulesek> , <https://nyirsegviz.hu/ivoviz-szolgaltatas> | The operator's own service-area table (92 lines, 91 LAU units with "Ivóvíz: Igen") and the statement that the water is produced "helyben kitermelt vízből (rétegvíz)" — locally produced confined groundwater. **56 rows** that have no operating base of their own in the register. |
| **TRV Zrt. (Tiszamenti Regionális Vízművek)** — Szolnoki Felszíni Vízmű | <https://trvzrt.hu/szolnoki-felszini-vizmu/> | "A Szolnoki Felszíni Vízmű jelenleg Szolnokot és további 7 települést (Tószeg, Zagyvarékas, Újszász, Szászberek, Rákóczifalva, Rákócziújfalu, Szajol) lát el ivóvízzel" → **8 `Surface water` rows** naming the Tisza and Alcsi-Holt-Tisza intakes. |
| **Debreceni Vízmű Zrt.** — Ivóvízszolgáltatás | <https://www.debreceni-vizmu.hu/szolgaltatasok/ivovizszolgaltatas> | Settlement-level volumes for Debrecen: 26,000 m³/day lifted from the wells, 11,000 m³/day taken over from the Keleti-főcsatorna surface-water plant → about 70% confined groundwater. The only `high`-confidence row. |
| **BÁCSVÍZ Zrt.** — Kunszentmárton üzemmérnökség, Ivóvíz szolgáltatás | <https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/ivoviz-szolgaltatas/ivoviz-kunszentmarton/> | One section per settlement of the Tiszazug system: the base supplying it ("a csépai vízbázisról biztosított") and the wells ("5 db, a 181,6 m – 519,0 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút"). **7 rows.** |
| **Bocskaikert** — Gördülő fejlesztési terv, közműves ivóvízellátás 2016-2030 | <https://bocskaikert.hu/assets/uploads/Hatarozatok/2016/7_2016_gordulo_fejleszetsi_terv.pdf> | "A Geszteréd külterületén üzemelő vízmű biztosítja … Hajdúhadház, Téglás és Bocskaikert települések ivóvízellátását. A mélyfúrású kutakból búvárszivattyúk termelik ki a nyersvizet." **3 rows.** |
| **Vásárosnamény** — településfejlesztési koncepció, megalapozó vizsgálat (2013) | <https://vasarosnameny.hu/attachments/article/121/Megalapoz%C3%B3%20vizsg%C3%A1lat.pdf> | The town's regional works supply Olcsva, Kisvarsány, Nagyvarsány, Gyüre and Aranyosapáti; the water is abstracted from deep boreholes on subsurface water. Footnote 22 lists the 34 settlements of TRV's Vásárosnaményi Üzemmérnökség. **20 rows.** |
| **TRV Zrt.** — Felső-Szabolcsi Üzemigazgatóság (service area) + 2025 report for Tiszabezdéd | <https://www.vg.hu/kozelet/2011/12/tiszta-vizet-ontenek-a-poharunkba> , <https://tiszabezded.hu/2026/07/20/2026-06-30-i-kepviselo-testuleti-ules-tiszamenti-regionalis-vizmuvek-zrt-beszamolo/> | The 15 settlements TRV's Felső-Szabolcsi Üzemigazgatóság operates (Záhony, Mándok, Tuzsér, Tornyospálca…), and the directorate's regional works at Tiszabezdéd (VGT3 type `R`, 9,500 m³/day) "tiszabezdédi vízbázisra telepített mélyfúrású termelő kutak". **14 rows (utility-level).** |
| **Báránd** — Gazdasági program 2024-2029 | <https://www.barand.hu/onkormanyzat/gazdasagi_program2024_2029.pdf> | "amely a települési ivóvíz kutat megszüntette és távvezetéken szállítja a vizet Kabáról" — Kaba's works is type `R`. **1 row.** |

`data/search/HU/leads.md` lists all 27 leads checked (including the unreachable ones) and
`data/search/HU/reuse.csv` their terms.

## Rows that are not per-municipality measurements

* **208 `region-wide:` rows** come from the VGT3 base register. The register lists the wells of the *public
  supply base at that settlement* and their water type; it is a base register (abstraction side), not a
  metered delivery split. A settlement whose operating bases are all of one type takes that type; four
  settlements (Jászapáti, Jászfényszaru, Mezőtúr, Jászboldogháza) have an `E` and an `R` base, both
  groundwater kinds, so the category does not change.
* **8 `Surface water` rows** rest on the operator's settlement list for the Szolnoki Felszíni Vízmű. The
  register lists only small local groundwater bases at these places (public taps at Szolnok, Tószeg,
  Rákóczifalva, one small works at Szajol, two wells at Újszász); the surface-water plant's 45,000+
  consumption points outweigh them, and the operator names each settlement as supplied.
* **86 utility-level rows** (`confidence=low`, "utility-level" in `notes`): **56** are Nyírségvíz settlements
  with no base of their own (the category rests on the operator's own statement that it produces rétegvíz);
  **14** are TRV settlements of the Felső-Szabolcsi Üzemigazgatóság (directorate service area + the
  Tiszabezdéd works of type `R`); **15** are settlements of TRV's Vásárosnaményi Üzemmérnökség (its
  34-settlement list); **1** is Nagyhegyes, where only the operator (TRV) could be established.
* **8 low-confidence base-name links** (`Balkány, Esztár, Furta, Gávavencsellő, Magosliget, Nyíregyháza,
  Panyola, Szerep, Tiszagyulaháza` — nine names, Nyíregyháza counted separately): the settlement has no base
  of its own, but a base elsewhere carries its name in its own title (e.g. `Balkány-Szakoly Közös Vízmű`).
  **Nyíregyháza** is the important one: four operating bases carry the town's name (`Nyíregyháza Regionális
  Vízmű Ibrány-Jásztelep`, `Nyíregyháza I. Vízmű Kótaj`, `Nyíregyháza II. Vízmű Nyírtelek-Gávavencsellő`,
  `Nyíregyháza Regionális Vízmű Paszab`), all type `R`.
* **Debrecen** is the only `high`-confidence row: the operator gives the daily volumes of its three works.

## What was not searched, and what is left

**56 municipalities (46,075 people, 3.2%).** The largest are **Porcsalma (2,713)**,
**Biharnagybajom (2,508)**, **Nagyrábé (1,933)**,
**Ököritófülpös (1,774)**, **Fábiánháza (1,697)**, **Álmosd (1,672)**, **Pócspetri (1,582)**,
**Őr (1,477)**, **Tiszabecs (1,372)**, **Tetétlen (1,320)**, **Rohod (1,217)**, **Nyírgelse (1,075)**,
**Szorgalmatos (973)**. All 56 are `not searched (time box)`. (Kocsord and Mérk were closed in the
third pass.)

What is known about the two remaining groups:

Three groups, and what is known about each:

1. **Szatmár villages of TRV's Mátészalka/Nagyecsed/Fehérgyarmat works** (Kocsord, Porcsalma, Mérk,
   Ököritófülpös, Fábiánháza, Pócspetri, Őr, Tiszabecs, Rohod, Tiszakóród, Sonkád, Fülesd, Cégénydányád…).
   The register has no operating base at these settlements and no page found names the works that supplies
   them. The county health authority's 2026 list of approved systems confirms TRV operates the Fehérgyarmat,
   Győrtelek, Nagyecsed and Nyírmada systems there, but it does not name the settlements of each system.
2. **Sárrét villages** (Biharnagybajom, Nagyrábé, Tetétlen, Álmosd, Nyírgelse, Szorgalmatos…). The register
   lists no operating base, and the four utility-level operators of the region (TRV, Nyírségvíz, Debreceni
   Vízmű, ÉRV) name none of them in a settlement list that could be tied to a kind.
3. **Pages that would have closed the gap but refused automated requests**: `trvzrt.hu` (HTTP 403 to every
   request, incl. its "nagyrészt rétegvízből" statement) and `fehergyarmat.hu`'s notice naming Penyige, Mánd
   and Kömörő as supplied with Fehérgyarmat. Neither is archived; recorded as `unreachable` in
   `data/search/HU/leads.md`.

Not usable for this task, recorded so nobody repeats it:

* **TRV Zrt.'s live site** (`trvzrt.hu`) answers **HTTP 403** with a "Hitelesítés / Verification" wall to
  every automated request (r.jina.ai too). Only the **Wayback Machine** copies could be read
  (2025-11-14 / 2026-11-17). Its `ivoviz-szolgaltatas-szennyvizkezeles` page gives "Hat megye, 254
  település, 700 ezer lakos" but **no settlement list and no statement of the water's kind**; the
  üzletszabályzat and the per-county operating-area PDFs would give the list, not the kind.
* **Debreceni Vízmű** covers only Debrecen and the southern Hajdú-Bihar villages; its per-settlement pages
  (`/telepulesek/<name>`) name no source kind, so only Debrecen itself could be typed from it.
* **ALFÖLDVÍZ Zrt.** makes a clean statement ("A lakosság vízellátását kizárólag felszín alatti
  vízbázisokból … biztosítjuk"), but its supply area is Békés/Csongrád — **no HU32 settlement** is in its
  table.
* No web search engine was available in this session (DuckDuckGo served a bot challenge, Bing and Brave
  returned nothing or 429, the SearXNG instances returned empty pages, Mojeek and Qwant refused). Municipal
  websites were therefore only reached by direct domain probing; the 102 `not searched (time box)` rows were
  never looked at one by one.
* **MEKH** licensee list (script-rendered), **KSH** (WAF), **data.gov.hu** (timeout), **NNGYK** annual report
  and per-settlement map (quality only, no origin), **OVF data.vizugy.hu** (hydrology) — as already recorded
  in `HU/leads.md` for Pest.

## Merge warnings

* **No bank filtration in the region.** Unlike Pest (70 bank-filtration rows on the Danube), HU32 has **no
  `P` base at all**, so no row is `Bank filtration`. The 8 `Surface water` rows name their water bodies
  (`Tisza (Szolnok); Alcsi-Holt-Tisza`); Balmazújváros (`needs check`) names `Keleti-főcsatorna (48+340 fkm)`.
* **Coordinates are empty.** The VGT3 workbook carries EOVX/EOVY for many bases, but the data owner's
  permission reported by mennyivizvan.hu excludes coordinates (see the first `reuse.csv` row), and the HU12
  precedent does not publish them. No coordinates are used here.
* **Hatching.** 208 rows carry `region-wide: VGT3 2-1/b ivóvízbázisok` in `notes`, so the map will hatch them.
* **Utility-level.** 86 rows are `confidence=low` and say "utility-level". They include the region's second
  city — **Nyíregyháza (116,554)** — and **Újfehértó (12,162)**, **Nagyhalász (5,400)**, **Napkor (3,664)**,
  **Nyírpazony (3,539)**, **Ajak (3,394)**: for these the category rests on Nyírségvíz's company-wide
  statement, not on a measurement at the settlement. Towns that do have a base of their own in the register
  (Mátészalka, Kisvárda, Nagykálló…) are `medium` from the register instead.
* **Where the Nyírségvíz statement is weakest.** It is company-wide. A village whose own base in the
  register is of another kind would contradict it — but **no Nyírségvíz settlement has a non-`R` operating
  base**, so no contradiction arises in this region (the register's Nyírség bases are all `R`).
* **Újszász** is `Surface water` from the TRV settlement list, while the register lists two small local
  wells (`R` 50 m³/day and one untyped artesian well, 51 m³/day). The operator's statement was preferred;
  the caveat is in the row.
* **Balmazújváros** is `needs check`: a surface-water base on the Keleti-főcsatorna and a 5,000 m³/day
  confined-groundwater works are both registered as operating, and no share is published. This is the one
  place where a `Surface water` value may be hiding.
* **Population** is `POP_2021` from the GISCO LAU list, the same source as the other country files.
* **IDs** are the 5-digit GISCO `LAU_ID` (leading zeros kept, e.g. `03045`, `04491`); 389 unique, none
  missing, none extra. The LAU list has **389** units, not the ~400 sometimes quoted for the three counties:
  the GISCO 2021 list is the authority here.

## Reuse terms

`data/search/HU/reuse.csv` (shared with the other HU regions).

| `reuse` | `found` rows |
|---|---|
| `not allowed` | 286 (VGT3 register 208; Nyírségvíz 56; Debrecen 1; BÁCSVÍZ 7; Hajdúhadház–Téglás–Bocskaikert 3; Báránd 1; Kocsord 1; Mérk 1 — "Minden jog fenntartva" / "Copyright ©" / "All rights reserved") |
| `not stated` | 43 (TRV Zrt. 22; the Vásárosnamény development study 20; no terms page found) |

Sources marked `not allowed`: **VGT3, Annex 2-1/a and 2-1/b** (Országos Vízügyi Főigazgatóság: "A honlapon
megjelenő tartalommal és információval kapcsolatos felhasználási, megjelenítési jogokat az Országos Vízügyi
Főigazgatóság fenntartja."), **Nyírségvíz Zrt.** ("2026 © NYÍRSÉGVÍZ Zrt. Minden jog fenntartva.") and
**Debreceni Vízmű Zrt.** ("Copyright © 2017. Debreceni Vízmű Zrt."). For the VGT3 annex the data owner's
conditions are reported by mennyivizvan.hu (use granted under OVF 32881-0291/2026: no coordinates,
unmodified, source cited); the maintainer decides. No row was dropped because of its terms.

## Files

| File | Contents |
|---|---|
| `data/search/HU_HU32.csv` | 389 rows, header as in `BRIEF.md` |
| `data/search/HU_HU32/municipalities.csv` | the 389 LAU 2021 units (spatial join output, with `NUTS_ID`) |
| `data/search/HU_HU32/build_municipalities.py` | the spatial join (NUTS 2021 level 3 + LAU 2021) |
| `data/search/HU_HU32/build_csv.py` | reads the VGT3 annex and the utility lists and writes the CSV; the per-source rules (Nyírségvíz list, TRV Szolnok group, base-name links, the checked-nothing list) are in the script |

Re-run: download the VGT3 annex, write `data/search/HU_HU32/municipalities.csv` with
`python data/search/HU_HU32/build_municipalities.py <nuts3.shp> <lau.shp>`, then
`python data/search/HU_HU32/build_csv.py <2_1_melleklet_ivovizbazisok.xlsx>`.

## Recheck of five random `found` rows (2026-12-10)

| Row | Category | What was re-opened |
|---|---|---|
| Kokad (`17455`) | Groundwater, medium | VGT3 2-1-b: `Kokad vízmű`, `üzemelő`, type `R Q1 Iv7`, 56 m³/day — matches the row. |
| Fehérgyarmat (`18971`) | Groundwater, medium | VGT3 2-1-b: `Fehérgyarmat Térségi Vízmű`, `üzemelő`, `R Q3 Iv7`, 3,288 m³/day — matches. |
| Mesterszállás (`30234`) | Groundwater, medium | VGT3 2-1-b: `Mesterszállás Vízmű kútjai…`, `üzemelő`, `R Q1 Iv7`, 76 m³/day — matches. |
| Jászapáti (`22202`) | Groundwater, medium | VGT3 2-1-b: `E Q3 Iv` 1,370 m³/day and `R Q3 Iv7` 822 m³/day — both groundwater kinds, as the row says. |
| Sényő (`04491`) | Groundwater, low | `nyirsegviz.hu/ellatott-telepulesek` lists Sényő with "Ivóvíz: Igen"; the quote on `/ivoviz-szolgaltatas` is verbatim. |
| Szászberek (`05777`) | Surface water, medium | Wayback copy of `trvzrt.hu/szolnoki-felszini-vizmu/`: the settlement is named in the quoted sentence. |

## Recheck of five `found` rows after the second pass (2026-12-11)

| Row | Category | What was re-opened |
|---|---|---|
| Kunszentmárton (`32504`) | Groundwater, medium | Re-downloaded the BÁCSVÍZ Kunszentmárton page: "a csépai vízbázisról biztosított" is verbatim; the Csépa section still describes the 5 deep boreholes (181.6–519.0 m). |
| Cserkeszőlő (`05795`) | Groundwater, medium | Same page, Cserkeszőlő section: "nagyrészt a csépai vízbázisról" verbatim. |
| Hajdúhadház (`10393`) | Groundwater, medium | Bocskaikert development plan PDF (pdftotext): "valamint Hajdúhadház, Téglás és Bocskaikert települések ivóvízellátását" verbatim; VGT3 base Geszteréd = `R Q5 Iv7`, `üzemelő`. |
| Nagyvarsány (`33783`) | Groundwater, medium | Vásárosnamény study PDF: "Kisvarsány, Nagyvarsány" in the serviced-settlement sentence and "felszín alatti vizekből" verbatim. |
| Báránd (`26693`) | Groundwater, medium | Báránd economic programme PDF: "távvezetéken szállítja a vizet Kabáról" verbatim; Kaba's base = `R`, `üzemelő`. |
| Záhony (`16203`) | Groundwater, low | Világgazdaság page: the Felső-Szabolcsi Üzemigazgatóság settlement list is verbatim and names Záhony. |

## Recheck of five `found` rows after the third pass (2026-12-11)

| Row | Category | What was re-opened |
|---|---|---|
| Kocsord (`07445`) | Groundwater, medium | Re-downloaded `kocsord.hu/images/kocsord_gazdasagi_program_2024-2029.pdf`: "A vízellátást győrteleki kutak biztosítják, a szolgáltató a Kristályvíz Kht." is verbatim; VGT3 2-1/b still lists Győrtelek Térségi Vízmű as `üzemelő`, `R Q3 Iv7`, 822 m³/day. |
| Mérk (`07463`) | Groundwater, medium | Re-downloaded `merk.hu/wp-content/uploads/2025/02/Merk-TKP-program-2011.pdf`: "Vízbeszerzés a Mérk-Vállaj közös vízműről történik." and "A vízműkutak pliocén korú rétegeket szűrőznek." verbatim; the three wells' bottom depths (320.0 / 324.0 / 318.0 m) unchanged. |
| Báránd (`26693`) | Groundwater, medium | Re-downloaded `barand.hu/…/gazdasagi_program2024_2029.pdf`: "amely a települési ivóvíz kutat megszüntette és távvezetéken szállítja a vizet Kabáról" is verbatim. |
| Sényő (`04491`) | Groundwater, low | Re-opened `nyirsegviz.hu/ellatott-telepulesek`: the service table still lists "Sényő Igen Igen" (drinking water: yes); the Nyírségvíz `rétegvíz` statement on `/ivoviz-szolgaltatas` is unchanged. |
| Kunszentmárton (`32504`) | Groundwater, medium | Re-opened the BÁCSVÍZ Kunszentmárton page: "A Tiszazugi Regionális Vízellátó Rendszer részét képező település vízellátása … a csépai vízbázisról biztosított." remains verbatim. |
