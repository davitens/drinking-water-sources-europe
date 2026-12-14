# HU_HU22 — Western Transdanubia (NUTS HU22), drinking-water source search

Hungary is split by county/NUTS region because it has 3,155 LAU units. This file covers **Western
Transdanubia**, the NUTS 2021 level-2 region `HU22` = three counties (level-3 codes `HU221`,
`HU222`, `HU223`):

| County | NUTS 3 | LAU units | Population 2021 |
|---|---|---|---|
| Győr-Moson-Sopron | HU221 | 183 | 478,281 |
| Vas | HU222 | 216 | 253,494 |
| Zala | HU223 | 258 | 265,101 |
| **total** | **HU22** | **657** | **996,876** |

The brief said "about 0.98 M people"; the GISCO LAU 2021 list gives **657 units and 996,876
people**. The three LAU counts (183 + 216 + 258) match the official settlement counts of the three
counties exactly.

## Counts

| | |
|---|---|
| Municipalities (GISCO LAU 2021) | **657** |
| Population 2021 (LAU list) | 996,876 |
| `found` | **606** (972,662 people, **97.6%** of the file) |
| `needs check` | **0** |
| `no source found` | **51** (24,214 people, 2.4%; all `not searched (time box)`) |

By category (found rows): **Groundwater 570**, **Bank filtration 36**, `Surface water` 0,
`Mixed` 0.

Confidence: `medium` 218, `low` 388. No `high`: the register is a base register (abstraction side),
and the utility statements are for a service area, not for one town's meter.

Per county, `found` rows as a share of the county's population: Győr-Moson-Sopron **100.0%**
(183 rows), Vas **99.9%** (214), Zala **91.0%** (209).

### How the region list was built

Hungarian `LAU_ID`s are 5 digits and their leading digits do **not** encode the NUTS region, so the
list is a spatial join (`data/search/HU_HU22/build_municipalities.py`):

1. GISCO **NUTS 2021 level 3** boundaries,
   <https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip>
   (`NUTS_RG_01M_2021_4326_LEVL_3.shp`, `NUTS_ID` in `HU221`, `HU222`, `HU223`).
2. GISCO **LAU 2021** polygons with `CNTR_CODE = HU`
   (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`; the worktree has no `data/raw`, so the main
   checkout's copy was used).
3. A LAU unit belongs to the region when its representative point falls inside one of the three
   county polygons. Cross-check by area overlay: **no** unit is split between HU22 and a
   neighbouring region (0 units in the 5–95% band), so the point join and the area join agree.

**Boundary artefact worth knowing.** Two villages that belong administratively to these counties
fall outside the region because the 1:1 M NUTS boundary is generalised: **Bazsi** (`LAU_ID 07427`,
Zala county) and **Külsővat** (`LAU_ID 16142`, Vas county) have their representative points inside
`HU213` (Veszprém). They are therefore **not** in this file — they belong to the future HU21 file.
The operators' own lists name them (Zalavíz serves Bazsi, Vasivíz Külsővat). 729 Hungarian LAU
units have *some* sliver overlap with the HU22 counties; only those two switch region.

## The region's water in one paragraph

Western Transdanubia drinks **groundwater almost everywhere**. Győr and its agglomeration are the
one large exception: two bank-filtered well fields on the Mosoni-Duna and the Danube (Révfalu and
Szőgye) supply the city and part of its ring. The Zala hills and the Vas plain sit on confined
(Pannonian) aquifers — Zalavíz's "99 wells, all deep boreholes in a protected aquifer" and
Vasivíz's "typically confined groundwater" — while the Balaton shore and the Keszthely hills use
karst water from the Nyirád mines and from karst springs (Keszthely, Hévíz, Vonyarcvashegy,
Balatongyörök, Cserszegtomaj, Vállus). Southern Zala is different again: Nagykanizsa and 20
villages drink **bank-filtered water from the Mura** gravel terrace, the town's own iron-rich wells
having been closed in 1994. On the Mosoni-Duna/Szigetkőz side, AQUA Kft. and Soproni Vízmű pump
confined groundwater from 75–150 m deep boreholes. **No surface-water drinking-water base is
registered anywhere in the region**: VGT3 annex 2-1/a has no HU22 row (the Balaton intakes are in
Veszprém and Somogy).

## Datasets used

| Dataset | URL | What it gave |
|---|---|---|
| **VGT3 (3rd river basin management plan), Annex 2-1 "Ivóvízbázisok"**, OVF | <https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx> | The register of drinking-water bases: settlement, base name, status (`üzemelő`, `üzemen kívül`, `tartalék`, `távlati`), water-type code (`P`/`Psz` parti szűrés = bank filtration, `R` rétegvíz, `T` talajvíz, `K` karszt, `E` egyéb hasadékos), protected production. 246 rows at HU22 settlements, **191 operating at 177 settlements**. **177 rows** filled as `region-wide: VGT3 2-1/b ivóvízbázisok`. Sheet **2-1/e** ("Vízbázis védőterületek és felszíni víztestek kapcsolata") supplied the water body of every bank-filtration base. Annex **2-1/a** has **no HU22 row**. |
| **Zalavíz Zrt.** — Ivóvíz szolgáltatás + Ellátási terület | <https://www.zalaviz.hu/index.php/rolunk/ivoviz-szolgaltatas> , <https://www.zalaviz.hu/index.php/rolunk/ellatasi_terulet> | "Jelenleg 99 db kútból termeljük ki a szükséges vízmennyiséget. Kútjaink mélyfúrásúak, a termelt víz védett vízadó rétegből származik"; its served list is a 4-page PDF (162 settlements with an X for drinking water). **125 rows** (utility-level, groundwater). |
| **Vasivíz Zrt.** — Vízellátás + Településválasztó API | <https://www.vasiviz.hu/hu/szolgáltatások/vízellátás> , <https://oufi.vasiviz.hu/api/ufi/telepules/list> | "A megye vízellátását jó minőségű, jellemzően rétegvizek adják. Ezek kitermelése mellett forrásfoglalással, talajvíz-kitermeléssel nyerünk ivóvizet"; 215 served settlements in the JSON behind the settlement selector. **141 rows** (utility-level, groundwater). |
| **Délzalai Víz- és Csatornamű Zrt. (DZVIZ)** — Cégkrónika + vízmű book | <https://dzviz.hu/cegunkrol/cegunkrol_cegkronika> , <https://dzviz.hu/letoltesek/vizmu-konyv-no-copy.pdf> | "Nagykanizsa és környékének (22 település) teljes vízellátása jelenleg is a murai vízbázisról történik"; the works book describes the "10 db, a Mura folyó kavicsteraszán telepített csőkút" and names the villages on the MURA I/II mains. **20 rows**, `water_body = Mura`. |
| **Pannon-Víz Zrt.** — Vízbázisvédelem + Szőgyei vízmű | <https://pannon-viz.hu/miert-fontos-a-vizbazisok-vedelme> , <https://pannon-viz.hu/tarsasagunkrol/telephelyek/gyori-uzemmernokseg/szogyei-vizmu/> | "működési területének ivóvízellátása 100%-ban felszín alatti vizekből származik. Győr térségében főként parti szűrésű vízbázisokon keresztül termeljük ki a nyersvizet"; "Győr és térségének vízellátását 2 parti szűrésű vízbázis biztosítja" (Révfalu, Szőgye), intakes on the "Mosoni-Duna és Duna-menti területek". **89 rows**: 11 of the "Győr és térsége" system are `Bank filtration` (`water_body = Mosoni-Duna; Duna`), 78 `Groundwater`. |
| **AQUA Szolgáltató Kft.** — Ivóvíz-szolgáltatás | <https://aquakft.hu/szolgaltatasok/ivoviz-szolgaltatas/> | "felszín alatti mélyfúrású saját kutas rétegvíztermeléssel", then one paragraph per plant naming **every** settlement it feeds (Dunakiliti 5, Feketeerdő 9, Darnózseli 11) with the well depths. The most settlement-specific operator text in the region. **20 rows** (medium). |
| **Soproni Vízmű Zrt.** — Ivóvízellátás | <https://www.sopronivizmu.hu/szolgáltatas/ivóvízellátás> | "A szolgáltatott ivóvíz a működési területünkön jellemzően mélyfúrású kutakból kerül kitermelésre"; "23 föld alatti vízbázisból, továbbá egy talajvizes galériából"; all 14 of its systems' settlements listed by name (Sopron-Fertőd 16, Bük 5, Lövő 7, Nagycenk 4, Szakony 4, Iván 4, Vasszilvágy 3, Simaság 2, Röjtökmuzsaj 2 + 4 single villages). **30 rows** (utility-level, groundwater). |
| **Győr-Moson-Sopron Vármegyei Kormányhivatal — ivóvízellátó rendszerek listája** | <https://mail.kormanyhivatalok.hu/sites/default/files/dokumentumtar/gyor-moson-sopron/ivovizellato-rendszerek_vbt_gymsv.pdf> | **The join** that makes the three operator statements usable: one row per supply system with licensee/operator and every served settlement, by district health office. No water kind; no row cites it as `source_url`. |
| **Hévíz Város Önkormányzata** — 2022/2024 környezeti állapotjelentés | <https://onkormanyzat.heviz.hu/letolt/9508> , <http://www.onkormanyzat.heviz.hu/dokumentum-letoltes/04862a07-396d-4e14-abb6-7adb8fbcee5d> | "Hévíz vízellátását a Nyugat-balatoni Regionális Vízmű (NYBRV) nyirádi karsztvíz bázisa, és a regionális rendszer helyi kútjainak víztermelése biztosítja"; "A település közigazgatási területén helyi ivóvíz bázis nem üzemel." **1 row.** |
| **Keszthelyi Televízió** (DRV szóvivő, 2023-07-21) | <https://tvkeszthely.hu/news/772-keszthelyen-nem-kell-tartani-vizhianytol> | "Keszthely és térsége vízellátását a stabil vízhozamú és vízmennyiségű nyirádi karsztbázisból biztosítja a DRV." **1 row.** |
| **OVF — 4-2 Balaton közvetlen vízgyűjtő-gazdálkodási terv (2020)** | <https://vizeink.hu/wp-content/uploads/2020/04/4_2_Balaton_kozvetlen_JVK_2020_12_jovahagyott.pdf> | The six underground intakes of the Balaton regional system (Keszthely/Vadaskert 1,240; Vonyarcvashegy/Erzsébet-forrás 2,300; Nyirád 38,400; Aszófő 2,100; Balatonfüred/Siske-Kéki 2,550; Csopak/Nosztori 2,000 m³/day), all karst. **1 row** (Vonyarcvashegy). |
| **Vonyarcvashegy Nagyközség** — településfejlesztési koncepció, megalapozó vizsgálat (2016) | <https://webtara.kozadat.hu/webfarma/download/arch.ph11/szsza/kapcs_szerv_vez/szerv_vez/1468401333170-vonyarcvashegy-megalapozo-teljes.pdf> | "A vízellátás a Nyugat-Balatoni Regionális Vízmű szállító vezetékén Nyirádról érkező karsztvízből és helyi vízbázisból biztosított"; "János forrás: Gyenesdiás 1.400 m3/nap". **1 row** (Gyenesdiás). |

`data/search/HU/leads.md` lists every lead checked, including the ones that failed for this region
(the DRV per-settlement portlet is **HTTP 403** with no Wayback copy), and
`data/search/HU/reuse.csv` their terms.

## Rows that are not per-municipality measurements

* **177 `region-wide:` rows** come from the VGT3 base register. The register lists the wells of the
  *public supply base at that settlement* and their water type; it is a base register (abstraction
  side), not a metered delivery split.
* **388 `low`-confidence rows**, **387 of them utility-level** ("utility-level" in `notes`):
  Zalavíz 125, Vasivíz 141, Pannon-Víz 78 (groundwater systems) + 11 (Győr system),
  Soproni Vízmű 30, DZVIZ 20, Gyenesdiás 1. The statement is applied only to settlements the
  operator (or the county government's system list) names as served. No per-settlement share is
  published anywhere in this region.
* **One `low` row that is not utility-level: Győr.** The register lists two bases there —
  `Győr-Révfalu vízmű` (`Psz`, 35,000 m³/day) and `Győri laktanya` (`R`, 165 m³/day) — two kinds at
  one settlement; the protected production is 99.5% bank filtration, so that kind is taken and the
  note says the split rests on protected production, not on delivered volume. Pannon-Víz's own
  "2 parti szűrésű vízbázis" statement agrees.
* **20 `medium` rows that are operator statements but name the settlement**: the AQUA plants
  (Dunakiliti, Feketeerdő, Darnózseli) list every village they feed, and DZVIZ's works book names
  the villages on the MURA mains; both also state the kind for the whole supply.
* **The `Psz` code.** The register's code sheet decodes `P` as parti szűrés but does **not** list
  `Psz`; nationally the code is used for river-bank well fields only (Ercsi, Esztergom
  Prímás-sziget, Győr-Révfalu, Komárom-Koppánymonostor, Mohács, Tass, Foktő-Baráka, Baja), and all
  four HU22 `Psz` bases are named after rivers or river-bank sites (Győr-Révfalu, Szőgye on the
  Danube, Molnári-Mura, Kőszeg-Rőti-völgy, Szombathely-Perenye on the Gyöngyös-patak). They are
  read as bank filtration. The HU33 file made the same call.

## What was not searched, and what is left

**51 municipalities (24,214 people, 2.4%)**, all `not searched (time box)`. 49 are in Zala, 2 in Vas;
Győr-Moson-Sopron is complete. The largest are **Gyenesdiás** — since added — then **Karmacs
(819)**, **Zalavár (802)**, **Bázakerettye (757)**, **Felsőpáhok (697)**, **Belezna (686)**,
**Borsfa (651)**, **Fityeház (635)**, **Garabonc (634)**, **Muraszemenye (520)**,
**Pusztamagyaród (517)**, **Tornyiszentmiklós (499)**, **Zalaszabar (494)**.

What is known about them: they are all **DRV Zrt.** settlements (Keszthelyi and Nagykanizsai
üzemmérnökség) with no operating base of their own in the VGT3 register. DRV's only public
statement is a company-wide mix ("az ivóvíz 20-30%-a felszíni vízbázisból … parti szűrésű vízből és
rétegvizekből 30-40%-át"), which is true of the Balaton shore and of southern Zala at once and
therefore cannot type a settlement. The one page that could — **drv.hu/telepulesi-informaciok** —
answers **HTTP 403** to automated requests, has **no Wayback capture**, and its per-settlement URLs
carry an opaque portlet id. **This is the single lead a human should open.** The DZVIZ frontier is
the other boundary: settlements east of the Mura system (Karmacs, Zalavár, Garabonc, Zalaszabar,
Balatonmagyaród) may be on DRV's Keszthely system or on Kesztölc-type local wells; nothing
published says which.

Not usable for this task, recorded so nobody repeats it: **NNGYK**'s annual report and quality map
give quality classes, not origin; **OVF data.vizugy.hu** and **VIZIR** are hydrological series and a
non-public utility register; **MEKH**'s licensee list is script-rendered; **data.gov.hu** and **KSH**
were unreachable for HU12 and were not retried; **Pannon-Víz's** water-quality workbook
(`vizminadatok_2026_3.xls`) is **encrypted** (xlrd: "Workbook is encrypted") and its üzletszabályzat
has no settlement annex; **Zalavíz's** and **Vasivíz's** üzletszabályzata have no service-area
annex either. **ÉDUVIZIG's** pages describe the Győr-Szőgye base ("a legnagyobb kapacitású
partiszűrésű vízbázis … 35 000 m3/nap") but were only used as corroboration.

## Merge warnings

* **585 of 606 `found` rows rest on `not allowed` sources.** The VGT3 annex (OVF reserves the
  rights of use), Zalavíz, Vasivíz, Pannon-Víz, AQUA, Soproni Vízmű (all "Minden jog fenntartva"),
  the Hévíz and Keszthely reports. 20 rows are `not stated` (DZVIZ). No row was dropped because of
  its terms; `reuse.csv` records each.
* **Hatching.** 177 rows carry `region-wide: VGT3 2-1/b ivóvízbázisok` in `notes`, so the map
  hatches them.
* **Utility-level rows carry almost the whole region.** 387 rows are `confidence=low` and say
  "utility-level"; they include the largest towns of the file after Győr — Szombathely (Vasivíz),
  Zalaegerszeg (Zalavíz, though it has its own register bases), Nagykanizsa (DZVIZ, medium),
  Mosonmagyaróvár (register, medium), Sopron (register, medium), Keszthely and Hévíz (town
  reports), and the whole Győr ring (Pannon-Víz). Select them by the string "utility-level".
* **The weakest links, for a second pass:**
  * **Pannon-Víz's "főként parti szűrésű"** wording is applied only to the **"Győr és térsége"**
    system (11 villages beyond Győr: Abda, Börcs, Dunaszeg, Dunaszentpál, Győrladamér,
    Győrújfalu, Győrzámoly, Mecsér, Nagybajcs, Vámosszabadi, Vének; Győr, Kisbajcs and Ikrény
    are typed from the register instead). The neighbouring
    **Pannonhalma regional system** (Győrújbarát, Nyúl, Pannonhalma, Táp, Töltéstava…) is set to
    `Groundwater` from the "100% subsurface" half of the same sentence; its register bases are
    `R`/`T`, but a village 5 km from Győr may well be on bank-filtered water. Flagged in the notes.
  * **Vasivíz's "jellemzően rétegvizek"** ("typically") is a county-wide generalisation; Kőszeg and
    Szombathely-Perenye have `Psz` bases in the register and those two settlements are typed from
    the register instead, but villages fed from them are typed `Groundwater`.
  * **Zalavíz's** statement is about its own 99 wells and says nothing about villages that buy water
    from a neighbour; the register's `R` bases agree in every village where both exist.
* **Water bodies are named for all 36 bank-filtration rows** (Mura 21, "Mosoni-Duna; Duna" 11,
  "Mosoni-Duna középső" 1, "Duna Szigetköznél" 1, "Gyöngyös-patak (Rába vízgyűjtő)" 2 — the last
  two come from the register's sheet 2-1/e, the rest from the operators' own words).
  **No coordinates**: the VGT3 workbook carries EOVX/EOVY, but the data owner's permission reported
  by mennyivizvan.hu excludes coordinates (HU12/HU31 precedent), and the operators publish none.
  Convert EOV to WGS84 only if the maintainer decides to.
* **Population** is `POP_2021` from the GISCO LAU list, the same source as the other country files.
* **IDs** are the 5-digit GISCO `LAU_ID` (leading zeros kept, e.g. `03009`, `09973`); 657 unique,
  none missing, none extra.
* **Two villages are outside the file by the NUTS boundary**: Bazsi (07427) and Külsővat (16142)
  (see "How the region list was built"). If the HU21 agent uses the same join they will appear
  there; otherwise they never reach the map.

## Reuse terms

`data/search/HU/reuse.csv` (shared with the other HU regions; 14 rows added for this region).

| `reuse` | `found` rows |
|---|---|
| `not allowed` | 585 |
| `not stated` | 21 |

Sources marked `not allowed`: **VGT3 annex 2-1** (OVF: "a felhasználási, megjelenítési jogokat az
Országos Vízügyi Főigazgatóság fenntartja"), **Zalavíz** ("Copyright 2026 © Zalavíz Zrt."),
**Vasivíz** ("© 2026 VASIVÍZ ZRt. Minden jog fenntartva"), **Pannon-Víz** ("© 2026 PANNON-VÍZ Zrt.
• Minden jog fenntartva"), **AQUA Kft.** ("© 2026 AQUA Szolgáltató Kft."), **Soproni Vízmű**
("© Minden jog fenntartva 2026"), **Hévíz Önkormányzata**, **Keszthelyi Televízió** and the
**Balaton sub-unit plan** (same OVF site). `not stated`: **DZVIZ** (no copyright line anywhere on
dzviz.hu) and the **Vonyarcvashegy planning study** (240 pages, no © line). For the VGT3 annex the
data owner's conditions are reported by mennyivizvan.hu (use granted under OVF 32881-0291/2026: no
coordinates, unmodified, source cited); the maintainer decides.

## Files

| File | Contents |
|---|---|
| `data/search/HU_HU22.csv` | 657 rows, header as in `BRIEF.md` |
| `data/search/HU_HU22/municipalities.csv` | the 657 LAU 2021 units (spatial join output, with `NUTS3`) |
| `data/search/HU_HU22/build_municipalities.py` | the spatial join (NUTS 2021 + LAU 2021) |
| `data/search/HU_HU22/build_csv.py` | reads the VGT3 annex and the operators' lists and writes the CSV; every per-source rule (system tables, spelling aliases, the Győr two-kind rule) is in the script |

Re-run: download the VGT3 annex and the two operator lists, then
`python data/search/HU_HU22/build_municipalities.py <nuts3.shp> <lau.shp>` and
`python data/search/HU_HU22/build_csv.py <2_1_melleklet_ivovizbazisok.xlsx>` (the script also reads
`/tmp/opencode/hu22/zalaviz.txt` and `/tmp/opencode/hu22/vas_list.json`, both produced from the
pages listed above).
