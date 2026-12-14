# HU_HU11 — Budapest (NUTS HU11), drinking-water source search

Hungary is split by county/NUTS region because it has 3,155 LAU units. This file covers **Budapest**, the
NUTS 2021 level-2 and level-3 region `HU11` / `HU110`. Pest county (`HU12`) is a separate file.

## Counts

| | |
|---|---|
| Municipalities (GISCO LAU 2021) | **1** |
| Population 2021 (LAU list) | **1,723,836** |
| `found` | **1** (100% of the file's population) |
| `needs check` | 0 |
| `no source found` | 0 |

By category (found rows): **Bank filtration 1**, `Groundwater` 0, `Surface water` 0, `Mixed` 0.

Confidence: `low` 1. The single row is **utility-level**: it rests on the operator's own statement for the
capital, not on a metered split by source.

### How the region list was built

Hungarian `LAU_ID`s are 5 digits and their leading digits do **not** encode the NUTS region, so the list is a
spatial join (`data/search/HU_HU11/build_municipalities.py`):

1. GISCO **NUTS 2021 level 3** boundaries,
   <https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip>
   (`NUTS_RG_01M_2021_4326_LEVL_3.shp`, `NUTS_ID = HU110` = Budapest).
2. GISCO **LAU 2021** polygons with `CNTR_CODE = HU`
   (`LAU_RG_01M_2021_4326.shp`; in the main checkout at `data/raw/gisco_lau/`, not present in a worktree).
3. A LAU unit belongs to Budapest when its representative point falls inside the HU110 polygon.

**Budapest is one LAU 2021 unit** (`13578`, 1,723,836 people), so the file has one row. The 23 districts
(`kerület`) are **not** LAU units in the GISCO 2021 layer; they appear only inside the VGT3 register
(`Budapest III. ker.` etc.), which is why the row carries the district bases in its evidence.

Area-overlay cross-check: the Budapest polygon covers 99.6% of LAU `13578`; no unit falls in the 5–95%
band. The 1M-generalised boundary also clips a few per cent off the neighbouring Pest villages that touch
the city limit (Remeteszőlős 4.0%, Üröm 2.8%, Diósd 1.8%, Szigetmonostor 1.0%), because Remeteszőlős and
Üröm are enclaves inside the capital. The representative-point join, which is the rule here, puts all of
them in Pest (`HU12`), so they are not in this file.

## Dataset used

| Dataset | URL | What it gave |
|---|---|---|
| **Fővárosi Vízművek Zrt. — „A Fővárosi Vízművek Zrt. tevékenysége – 2025"** (annual business report) | <https://www.vizmuvek.hu/files/public/new/fovarosi-vizmuvek/jelentesek/uzleti-tajekoztato-2025.pdf> | The row's source: "Budapest ivóvízellátása teljes egészében a parti szűrésű horizontális, cső- és csápos kutakra épül." 756 production wells, 905,000 m³/day nominal capacity (Szentendre island, Csepel island, the left bank of the Danube, Ercsi, Dunabogdány); annual production 172,160 thousand m³. |
| **Fővárosi Vízművek Zrt. — Társaságunk** | <https://vizmuvek.hu/hu/tarsasagunk/tarsasagunk> | The same statement on the website ("Budapest ivóvízellátása teljes egészében azokra a parti szűrésű horizontális, cső- és csápos kutakra épül"), 760 wells. |
| **Fővárosi Vízművek Zrt. — SAFEWAT news item, 2023-08-07** | <https://vizmuvek.hu/hu/tarsasagunk/sajto/informaciok/hirek/hir/6557> | "Budapest vízellátása 100 százalékban parti szűrésre épül"; more than 750 bank-filtered wells in the Danube gravel terrace. |
| **Fővárosi Vízművek Zrt. — Környezetvédelem, vízbázisvédelem** | <https://www.vizmuvek.hu/hu/tarsasagunk/tarsasagunk/tarsadalmi-szerepvallalas/kornyezetvedelem> | "a fővárosi agglomeráció és a budapestiek ivóvízellátását biztosító parti szűrésű ivóvízbázis"; 2024 monitoring-well counts by system (Szentendrei-sziget 70, Balpart 15, Dunabogdány 14, Budaújlak 4, Csepel-sziget 45, Ercsi-Százhalombatta 8). |
| **VGT3, Annex 2-1 "Ivóvízbázisok"**, OVF — sheets 2-1/b, 2-1/a, 2-1/e | <https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx> | Register check: the four Budapest rows of 2-1/b are **all water-type `P` = parti szűrés** (Budaújlaki 22,000; Balpart I. 20,000; Margitszigeti 44,000; Radnóti úti galéria 3,000 m³/day, reserve); 2-1/a has **no Budapest** surface-water base; 2-1/e links the bases to surface water bodies "Duna–Budapest" (AOC752) and "Duna Szob–Budapest között" (AOC756). |

`data/search/HU/leads.md` lists every lead checked for HU11 (13 new rows on 2026-12-11, including the
secondary corroboration and the unreachable journal host); `data/search/HU/reuse.csv` their terms.

## Why the row is `Bank filtration`

* Three independent statements by the operator: "teljes egészében a parti szűrésű … kutakra épül" (2025
  report and website) and "100 százalékban parti szűrésre épül" (2023 news item). `parti szűrés` is the
  Hungarian term for river-bank filtration, and the wells draw Danube water through the gravel terrace.
* The VGT3 register's own base types agree: all four Budapest bases are `P`.
* The FV subsidiary that builds and maintains the wells says the same ("Budapest vízellátása 100%-osan
  parti szűrésre épül", about 150 radial-collector wells); the HUN-REN research summary adds that more than
  80% of the water in the studied wells comes directly from the Danube.
* No Budapest base of another kind exists in the register, and 2-1/a (surface-water bases) has no Budapest
  row, so no competing category appears.

## Rows that are not a per-municipality measurement

The one row is **utility-level** (`confidence=low`, "utility-level" in `notes`): the operator's own
statement for the capital, which is its home service area. No per-district or per-base metered split by
source is published. The register does not contradict it, and the only non-operating base (Radnóti úti
galéria) is also type `P`.

## Merge warnings

* **Water bodies are named, coordinates are not.** `water_body` = `Duna–Budapest; Duna Szob–Budapest
  között`, exactly as VGT3 sheet 2-1/e names the two watercourses. The `vízgyűjtő` (catchment) rows of the
  same sheet also list Szilas-patak and Rákos-patak; those are not the intake water body and are not used.
  OVF publishes no base coordinates and the data owner's conditions reported by mennyivizvan.hu exclude
  them (see `HU/reuse.csv`), and FV gives none, so `water_body_lat/lon` are blank.
* **One row, one district code.** `lau_id` is the 5-digit GISCO `LAU_ID` `13578`; the CSV deliberately has
  no district rows. A merge that expects the 23 districts will find one polygon (the capital).
* **Population** is `POP_2021` from the GISCO LAU list (1,723,836), the same source as the other country
  files; the row's 100% "sourced population" only means the single unit is filled.
* **Utility-level.** If the maintainer prefers the strict convention for an operator statement even for the
  operator's own city, this row is already `confidence=low` with "utility-level" in `notes`.
* **Reuse.** The row's `source_name` is `Fővárosi Vízművek Zrt.`, already in `HU/reuse.csv` as
  `not stated` (Impresszum opened 2026-12-10; the 2025 PDF carries no copyright or licence line either).
  The VGT3 annex used for the water body and the register check is `not allowed` in the same file (OVF
  reserves the rights of use; the data owner's conditions as reported by mennyivizvan.hu are no coordinates,
  unmodified, source cited). No row was dropped because of its terms.

## Recheck (2026-12-11)

The file has one row, so all its values were rechecked, plus the register sheets behind the notes:

| Value | What was re-opened | Result |
|---|---|---|
| `source_url` + quote | The 2025 business report PDF: "Budapest ivóvízellátása teljes egészében a parti szűrésű horizontális, cső- és csápos kutakra épül.", 756 wells, 905 ezer m³/nap | matches the row |
| Second quote | SAFEWAT news page: "Budapest vízellátása 100 százalékban parti szűrésre épül." | verbatim on the page |
| Category | VGT3 2-1/b: the four Budapest rows, type `P`; 2-1/a: no Budapest row | `Bank filtration` holds |
| `water_body` | VGT3 2-1/e `vízfolyás víztest` rows for the four bases: AOC752 "Duna–Budapest", AOC756 "Duna Szob–Budapest között" | matches |
| `population` / `lau_id` | GISCO LAU list and the spatial join | `13578`, 1,723,836 |

## Files

| File | Contents |
|---|---|
| `data/search/HU_HU11.csv` | 1 row, header as in `BRIEF.md` |
| `data/search/HU_HU11/municipalities.csv` | the single LAU 2021 unit (spatial-join output) |
| `data/search/HU_HU11/build_municipalities.py` | the spatial join (NUTS 2021 level 3 + LAU 2021) |
| `data/search/HU_HU11/build_csv.py` | reads the VGT3 workbook for the register check and writes the CSV |

Re-run: download the VGT3 annex, write `data/search/HU_HU11/municipalities.csv` with
`python data/search/HU_HU11/build_municipalities.py <nuts3.shp> <lau.shp>`, then
`python data/search/HU_HU11/build_csv.py <2_1_melleklet_ivovizbazisok.xlsx>`.
