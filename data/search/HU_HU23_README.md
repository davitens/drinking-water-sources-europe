# HU_HU23 — Southern Transdanubia (NUTS HU23), drinking-water source search

Hungary is split by county/NUTS region because it has 3,155 LAU units. This file covers **Southern
Transdanubia**, the NUTS 2021 level-2 region `HU23` = three counties (level-3 codes `HU231`,
`HU232`, `HU233`):

| County | NUTS 3 | LAU units | Population 2021 | `found` units | `found` population |
|---|---|---|---|---|---|
| Baranya | HU231 | 301 | 356,819 | 132 | 282,062 (79.0%) |
| Somogy | HU232 | 246 | 300,945 | 136 | 226,346 (75.2%) |
| Tolna | HU233 | 109 | 213,341 | 81 | 194,826 (91.3%) |
| **total** | **HU23** | **656** | **871,105** | **349** | **703,234 (80.7%)** |

## Counts

| | |
|---|---|
| Municipalities (GISCO LAU 2021) | **656** |
| Population 2021 (LAU list) | 871,105 |
| `found` | **349** (703,234 people, **80.7%** of the file) |
| `needs check` | **0** |
| `no source found` | **307** (167,871 people, 19.3%; 304 `not searched (time box)`, 3 searched without result) |

By category (found rows): **Groundwater 341**, **Surface water 6**, **Bank filtration 2**,
`Mixed` 0.

Confidence: `medium` 326, `low` 23. No `high`: the register is a base register (abstraction side),
and the utility statements are for a service area, not for one town's meter.

Of the `low` rows, **21 are utility-level** (`notes` says "utility-level"): 18 Tettye Forrásház
(Pécs agglomeration) and 3 Balaton-shore rows (Zamárdi, Ságvár, Balatonendréd). The other 2 `low`
rows are register rows where one kind holds most but not all of the protected production (Mohács:
`Psz` 33,000 vs `K` 3,200 m³/day; Siófok: Balaton 23,000 vs a hospital well 82 m³/day).
**327 rows carry `region-wide: VGT3 … ivóvízbázisok`** in `notes` (the register read by script for
the whole region); the map hatches them.

### How the region list was built

Hungarian `LAU_ID`s are 5 digits and their leading digits do **not** encode the NUTS region, so the
list is a spatial join (`data/search/HU_HU23/build_municipalities.py`):

1. GISCO **NUTS 2021 level 2** boundaries,
   <https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip>
   (`NUTS_RG_01M_2021_4326_LEVL_2.shp`, `NUTS_ID = 'HU23'` = Dél-Dunántúl).
2. GISCO **LAU 2021** polygons with `CNTR_CODE = HU`
   (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`; only in the main checkout, not in a worktree).
3. A LAU unit belongs to HU23 when its representative point falls inside the HU23 polygon.
   Area-overlay cross-check: **no LAU unit is split** between HU23 and a neighbouring region
   (0 units in the 5–95% band), so the point join and the area join agree.

The per-county split above is the same join against `HU231`, `HU232`, `HU233`.

## Datasets used

| Dataset | URL | What it gave |
|---|---|---|
| **VGT3 (3rd river basin management plan), Annex 2-1/b "Felszín alatti ivóvízbázisok"**, OVF | <https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx> | The register of groundwater drinking-water bases: settlement, base name, status (`üzemelő`, `üzemen kívül`, `tartalék`, `távlati`), water-type code (`P`/`Psz` parti szűrés = bank filtration, `R` rétegvíz, `T` talajvíz, `K` karszt, `E` egyéb hasadékos), protected production. **457 rows at 395 HU23 settlements, of which 355 rows (`üzemelő` / `üzemelő, kisebb termeléssel`) at 324 settlements are operating.** **324 rows** are typed from it, 2 of them Bank filtration: Mohács (`Psz` 33,000 m³/day) and
Szekszárd, whose base is registered **under the village Fadd** as "Fadd partiszűrésű vízbázis
(Szekszárd vízmű)", operating, type `P`, 6,208 m³/day. |
| **VGT3 2-1-a "Felszíni ivóvízbázisok"** | same workbook | Four HU23 rows, all on **Balaton**: Siófok "Balaton, Balatonszéplak" (23,000 m³/day, treatment class A1, operating) and a Siófok reserve row, Fonyód (15,000), Balatonőszöd (8,600). **3 Surface water rows** (Siófok is `low` because the town also has an operating hospital well; Fonyód and Balatonőszöd are `medium`). |
| **Tettye Forrásház Zrt. (Pécs) — "Vízminőség"** | <https://www.tettyeforrashaz.hu/vizminoseg> | "A pécsiek és a környéken élők szomját legnagyobbrészt felszín alatti vízbázisokból származó ivóvíz oltja három saját vízbázisból: legnagyobb arányban a … pellérdi és tortyogói mélyfúrású kutakból termelt … rétegvíz, emellett a … Tettye-forrás karsztvize …" → **Groundwater, 18 rows, `low`, utility-level**. |
| **Tettye Forrásház Zrt. — "Üzemeltetés"** | <https://www.tettyeforrashaz.hu/uzemeltetes> | The operator's served-settlement list (19 settlements, Pécs included), used to know which towns the statement applies to. |
| **Szekszárd — the register row under Fadd** | same workbook | "Fadd partiszűrésű vízbázis (Szekszárd vízmű)", operating, type `P, T`, 6,208 m³/day — the town's own two bases are `üzemen kívül leállóban` / `tartalék` → **Bank filtration, 1 row, `medium`**, water body `Duna (Fadd)`. Corroborated by the 2015 MTI report (below) and by the operator's 2026 notice. |
| **Szekszárd — Magyar Építők / MTI (2015-11)** (corroboration) | <https://magyarepitok.hu/evtizedekre-megoldottak-szekszard-ivovizellatasat> | "A 2012-ben indult projekt keretében a faddi Duna-parton nyolc parti szűrésű kutat fúrtak, Bogyiszlón új tisztítóművet építettek … A Dunától közel húsz kilométernyi távvezetéken juttatják el az ivóvizet Szekszárdra" — quoted in the row's evidence, together with E.R.Ö.V.'s 2026 notice; the row's `source_url` is the register. |
| **E.R.Ö.V. Víziközmű Zrt. — 2026 drought notice** | <https://www.erovzrt.hu/felhivas-visszafogott-vizhasznalatra/> | "Szekszárd vízellátásában a Duna vízállása kulcs szerepet játszik … a víztermelő kutak kapacitását csökkentenünk kellett." Corroborates the bank-filtration reading of the Szekszárd row in 2026. |
| **Komló — Települési Vízkárelhárítási Terv és Környezetvédelmi program 2022-2027** | <https://www.komloonk.hu/userfiles/fajlok/Előterjesztések_2023/04.26/16.Települési%20Vízkárelhárítási%20Terv%20és%20Környezetvédelmi%20program%20elfogadása.pdf> | "A térségi vízellátó rendszert a Budafa vízbázis 22 db (ebből 3 db tartalék) és a Liget vízbázis 7 db (ebből 2 db üzemen kívül helyezve) alkotja … A vízmű kapacitása: 6000 m3/d". The two bases are registered in VGT3 2-1/b **under the neighbouring settlements** ("Komló-Mánfa-Kőlyuk" at Mánfa, `R`, 5,400 m³/day; "Komló-Liget vb." at Liget, `R`, 3,500 m³/day) → **Groundwater, 1 row, `medium`**. |
| **LikeBalaton (2024-09-29), quoting DRV Zrt.** | <https://likebalaton.hu/telepules/zamardi/hireink/budos-csapviz-a-balaton-parti-telepuleseken-mi-all-a-hatterben-381280/> | "a Balatonból származó ivóvíz kellemetlen szaga … Ez a keveredés kihatott a balatonszéplaki felszíni vízmű nyersvizére is", with the settlements where it was noticed (Zamárdi, Siófok, Ságvár, Balatonendréd) → **3 Surface water rows on Balaton, `low`, utility-level**. |
| **DRV Zrt. — press conference, Keszthely, 2025-09-09 (MTI via mernokvagyok.hu)** | <https://mernokvagyok.hu/az-ev-vegeig-elkeszulnek-a-tervek-a-balaton-es-tersege-ivovizellatasanak-korszerusitesere/> | "Jelenleg a bakonyi karsztvízforrásból és felszíni vizekből, főként a sérülékeny vízbázisnak számító Balatonból biztosítják a régió ivóvizét" — a majority statement for the **region**, naming no settlement; kept as background, not applied on its own. |
| **DRV Zrt. — Üzemvezetőségeink** (Wayback 2026-05-15) | <https://web.archive.org/web/20260515011356/https://www.drv.hu/uzemvezetosegeink> | The water works DRV runs, by town (Siófok, Zamárdi, Balatonvilágos, Balatonkenese, Fonyód, Balatonlelle, Balatonkeresztúr, Barcs, Marcali, Nagyatád, Kaposvár, Bóly, Siklós, Dombóvár, Pécs, Mohács, Tamási…). Shows **where** DRV operates, not the kind of water — used only to explain the remaining gaps. |

`data/search/HU/leads.md` lists every lead checked for Hungary (12 added here on 2026-12-14) and
`data/search/HU/reuse.csv` their terms.

## Rows that are not per-municipality measurements

* **327 `region-wide:` rows** come from the VGT3 base register. A settlement whose *operating*
  bases are all of one water type takes that type. Two settlements have bases of two kinds and take
  the kind with more than half of their protected production, `confidence=low`: **Mohács**
  (`Psz` 33,000 = bank filtration vs `K` 3,200) and **Siófok** (Balaton 23,000 surface vs an
  operating hospital well `R` 82). **Capacity is not delivered volume** — that is why those two are
  `low`.
* **21 utility-level rows** (`low`, "utility-level" in `notes`): 18 Tettye Forrásház and the 3
  Balaton-shore rows. Neither operator publishes a per-settlement share.
* **3 Surface water rows** (Siófok, Fonyód, Balatonőszöd) rest on the 2-1-a base register and **3
  more** (Zamárdi, Ságvár, Balatonendréd) on a news report quoting DRV — none on a metered split.

## What was not searched, and what is left

**307 municipalities (167,871 people, 19.3%)**, 304 of them `not searched (time box)`; the largest
unfound places are **Balatonlelle (5,491)**, **Balatonboglár (5,471)**, **Harkány (4,949)**,
**Bóly (3,828)**, **Hosszúhetény (3,453)**, **Balatonszabadi (3,000)**, **Lánycsók (2,350)**,
**Balatonföldvár (2,286)**, **Kéthely (2,227)**, **Villány (2,183)**, **Nagymányok (2,134)**,
**Ádánd (2,094)**, **Balatonszárszó (2,077)**, **Bogyiszló (2,014)**, **Balatonfenyves (1,949)**,
**Balatonszemes (1,826)**, **Lábod (1,780)**, **Dunaszekcső (1,771)**. **68 of them have a VGT3 base
of their own that is not operating** (`üzemen kívül`, `tartalék` or `távlati`) — they were moved onto
a regional system and their own well field is closed; that is why the register cannot type them.

What is known about the remainder, so the next pass does not start from zero:

1. **The Balaton south shore (Balatonlelle, Balatonboglár, Balatonszemes, Balatonföldvár,
   Balatonszárszó, Balatonkeresztúr, Balatonszentgyörgy, Balatonfenyves, Balatonszabadi,
   Kőröshegy, Balatonendréd, Balatonvilágos) is DRV's Balatonszéplak/Fonyód/Balatonlelle area.**
   DRV says the region's water is "főként … a Balatonból" (mainly from Balaton) now and that it
   plans to replace the lake abstraction with karst and Mura bank-filtered water by the end of the
   decade (2023 leaflet, 2025 press conference). Three towns are typed from a named-plant report;
   the rest need **DRV's settlement list per üzemvezetőség** ("Szolgáltatási terület
   üzemvezetőségenként, 2026.01.01-től", linked from <https://www.drv.hu/uzemvezetosegeink>) or
   **"A Dunántúli Regionális Vízmű Zrt. által ellátott települések listája (2025)"**, an xlsx linked
   from <https://www.drv.hu/tevekenysegre-mukodesre-vonatkozo-adatok>. The live host answers
   **HTTP 403** to automated requests and the Wayback Machine has no copy of either file; a human
   with a browser can download them in one click. They give *who is served*, not the kind, so they
   must still be combined with a per-area statement.
2. **Baranya (132 of 301 found).** Baranya-Víz Zrt. runs 195 settlements in four
   üzemigazgatóságok (Mohács 14, Komló 29, Harkány 57, Szigetvár 95) but publishes **no kind of
   water** anywhere (its 2023 annual report was read in full). **baranyaviz.hu answers HTTP 403** to
   every automated request and has no Wayback capture — **needs a human**. The villages clustered
   around Pécs are done through Tettye Forrásház; the rest of the county has no operator statement.
3. **Bóly, Villány, Lánycsók, Szederkény, Hosszúhetény, Nagykozár's neighbours**: Baranya-Víz's Bólyi
   and Siklósi ivóvíz-művezetőség area; Komló's eastern neighbours (Hosszúhetény, Magyarszék,
   Mecseknádasd) sit on the Komló-Mánfa/Liget `R` bases but no page says which village each base
   supplies.
4. **Harkány**: its own bases are not operating and Baranya-Víz takes water from Tettye Forrásház's
   "Harkányi regionális rendszer", but neither operator states that system's intake kind. The town's
   pages describe only the thermal medicinal water.
5. **Tolna's remaining villages (28 of 109)** are in E.R.Ö.V.'s area (60 settlements); the operator
   publishes capacities and the served list, not the kind. Its 2026 notice is the only
   settlement-level statement it makes (Szekszárd).

Not usable for this task, recorded so nobody repeats it: **NNGYK**'s annual report and quality map
give quality classes, not origin; **OVF data.vizugy.hu** and **VIZIR** are hydrological series and a
non-public utility register; the **MEKH** licensee list is script-rendered; **KSH** publishes
volumes; **mennyivizvan.hu** publishes national shares only. This session: **baranyaviz.hu**,
**fonyod.hu** and **drv.hu** refused automated requests (403), **mohacs-viz.hu does not resolve**
(the operator was renamed Baranya-Víz Zrt., and the old Komló-Víz Kft. was merged into Mohács-Víz
Kft. in 2013).

## Merge warnings

* **Water bodies:** the 3 VGT3 Surface water rows (Siófok, Fonyód, Balatonőszöd) and the 3 news-based
  rows (Zamárdi, Ságvár, Balatonendréd) name **Balaton**; Szekszárd names **Duna (Fadd)**; Mohács's
  bank-filtered base takes **Duna (Sió torkolat–országhatár között)**, the reach the register's 2-1-e
  link sheet joins to it ("részben benne").
  **No coordinates** are given anywhere: the 2-1-b sheet has EOVX/EOVY in the Hungarian EOV grid and
  OVF's own conditions (reported by mennyivizvan.hu) grant use of the annex *without coordinates*;
  none were converted or used.
* **Hatching:** 326 rows carry `region-wide: VGT3 2-1/b ivóvízbázisok`.
* **Utility-level:** 21 rows are `confidence=low` and say "utility-level" — select them by that
  string. They include **Kozármisleny (6,545)**, **Nagykozár**, **Pellérd**, **Keszü**, **Bogád** and
  the other Pécs-ring villages, whose only evidence is Tettye Forrásház's area statement.
* **Two rows rest on a 2015/2024 press text**, not on an operator page: Szekszárd (Magyar Építők/MTI)
  and the three Balaton towns (LikeBalaton quoting DRV). Szekszárd is corroborated by the operator's
  2026 notice; the three Balaton rows are `low` for that reason.
* **Komló's row is a join across three documents**: the town's plan names the bases (Budafa, Liget),
  VGT3 registers them under Mánfa and Liget with type `R`. Both are `R` (confined groundwater), so
  the category does not depend on the capacity figures.
* **Population** is `POP_2021` from the GISCO LAU list, the same source as the other country files.
* **IDs** are the 5-digit GISCO `LAU_ID` (leading zeros kept, e.g. `04862`, `06336`); 656 unique,
  none missing, none extra, and **no `lau_id` is shared with `HU_HU11`, `HU_HU12`, `HU_HU21`,
  `HU_HU31`, `HU_HU32` or `HU_HU33`**.
* Szekszárd, Paks and the Tolna Danube villages are in **HU23**, not in the Pest or Central
  Transdanubia files.

## Reuse terms

`data/search/HU/reuse.csv` (shared with the other HU regions).

| `reuse` | `found` rows |
|---|---|
| `not allowed` | 330 (VGT3 2-1/a and 2-1/b — 327 rows, OVF reserves the rights of use; the three Balaton rows' news site) |
| `not stated` | 19 (Tettye Forrásház 18, Komló 1) |

Sources marked `not allowed`: **VGT3, Annexes 2-1/a and 2-1/b** (Országos Vízügyi Főigazgatóság:
"A honlapon megjelenő tartalommal és információval kapcsolatos felhasználási, megjelenítési jogokat
az Országos Vízügyi Főigazgatóság fenntartja."), **magyarepitok.hu** ("A Kiadó fenntart minden … jogot")
and **likebalaton.hu** ("© Minden jog fenntartva"). They are recorded, not dropped.
`E.R.Ö.V.` and the **Magyar Építők** article are quoted in the Szekszárd row's evidence but are not
its `source_url`; both are `not allowed` and are recorded anyway.

## Files

| File | Contents |
|---|---|
| `data/search/HU_HU23.csv` | 656 rows, header as in `BRIEF.md` |
| `data/search/HU_HU23/municipalities.csv` | the 656 LAU 2021 units (spatial join output) |
| `data/search/HU_HU23/build_municipalities.py` | the spatial join (NUTS 2021 level 2/3 + LAU 2021) |
| `data/search/HU_HU23/build_csv.py` | reads the VGT3 annex and writes the CSV; the Tettye, Szekszárd, Komló and Balaton-shore rows and the documented negative searches are in the script |
| `data/search/HU_HU23/t.py` | helper: fetch a URL and print its text, or only the paragraphs containing a keyword |

Re-run: download the VGT3 annex, then
`python data/search/HU_HU23/build_municipalities.py <nuts2.shp> <lau.shp>` and
`python data/search/HU_HU23/build_csv.py <2_1_melleklet_ivovizbazisok.xlsx>`.
