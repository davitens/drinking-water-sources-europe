# Serbia (RS) — main drinking-water source per municipality

Output: `data/search/RS.csv` (169 rows, one per GISCO LAU 2021 unit).
Municipality list: `data/search/RS/municipalities.csv` (`LAU_ID`, `LAU_NAME`, `POP_2021`, plus the `district` used for the
grouping below). Builder: `data/search/RS/build_rs.py`. Validated with
`python data/search/validate_countries.py RS` → `ALL OK`.

## Counts

| Status | Rows |
|---|---|
| found | 162 |
| needs check | 7 |
| no source found | 0 |
| **total** | **169** |

| found_category | Rows |
|---|---|
| Groundwater | 109 |
| Surface water | 39 |
| Bank filtration | 13 |
| Mixed | 1 |
| blank (needs check) | 7 |

| Confidence | Rows |
|---|---|
| high | 10 |
| medium | 50 |
| low | 102 |
| blank | 7 |

## What the values rest on

1. **Batut, *Izveštaj o zdravstvenoj ispravnosti površinskih voda … 2020*** —
   <https://www.batut.org.rs/download/izvestaji/Izvestaj%20povrsinske%20vode%202020.pdf>
   The only national table of surface-water sources used for public drinking-water supply, by district
   (`Табела 5`). It also states that **in Vojvodina groundwater is used as the source** („у Војводини као
   изворишта користе подземне воде“), which types all 46 Vojvodina LAU units.
2. **Batut, same report for 2012, Prilog 2** —
   <https://www.batut.org.rs/download/izvestaji/higijena/Izvestaj%20o%20zdravstvenoj%20ispravnosti%20povrsinskih%20voda%202012.pdf>
   Names the intake **and the municipality** for each surface water abstracted for supply (Gradac, Divčibare,
   Grlište, Gornji Banjani, Kumanica, Rzav, Radoinjsko jezero, Ribničko jezero, Vrutci, Raška, Brvenica,
   Novoselska reka, Ćelije, Rasina, Paljevštica, Zapadna Morava, Pridvorica, Vrla, Prvonek, Masurička reka,
   Brestovac, Vlasina, Šumanka, Barje, Gruža/Grošnica, Garaši, Jasnica, Sava/Dunav).
3. **Procena rizika od katastrofa u Republici Srbiji** (regional water systems) —
   <https://faolex.fao.org/docs/pdf/srb202292.pdf>
   Capacities and sources of the Rzav, Rasina, Barje, Bovan, Prvonek, Belgrade, Niš, Kragujevac, Srem and
   Ruma–Irig systems, and the municipalities each one serves.
4. Municipality/utility statements for individual towns: JKP Naissus (Niš), JKP Gradski vodovod Prokuplje,
   JKP Vodovod Kraljevo, GUP Bora, RTV Bor (Majdanpek), JKP BVK (Surčin), LEAP Šabac, and the Vodoprivreda
   paper on the Kosmaj–Mladenovac–Smederevo area.

## How the inference works (read before merging)

- **Vojvodina (46 units, incl. Novi Sad/Petrovaradin):** province-level statement in source 1 → Groundwater,
  confidence low (45 rows; Novi Sad is the existing pipeline Bank-filtration value).
- **Municipality-specific surface intake named in source 2 or 3:** Surface water, confidence medium
  (33 rows). Where the same municipality also has a documented large wellfield the note says so
  (Kragujevac: Brzan 350 l/s).
- **District surface count, all counted sources belonging to other municipalities:**
  Groundwater, confidence **low** (43 rows). This is a district-level (okrug) inference from an official
  national count, not a utility statement for that municipality. Any future municipal/utility evidence should
  override them.
- **Other low-confidence Groundwater (6 rows):** the three outer-Belgrade units (Lazarevac, Obrenovac, Sopot)
  and three Mačva plain municipalities (Bogatić, Vladimirci, Koceljeva) where no surface intake is reported and
  the district's single surface source is unidentified.
- **`needs check` (7):** Tutin, Loznica, Ljubovija, Mali Zvornik, Krupanj, Kladovo, Negotin. A source is named
  or a district count exists, but the intake type is not documented.

## Datasets checked and not usable

- **RZS open data** (`opendata.stat.gov.rs`, indicator `25010101` — „Захваћене питке воде“): gives groundwater
  vs surface (streams + reservoirs) abstraction, but only for **5 statistical regions**, not municipalities.
  It is the source already behind the national/regional average; not used here.
- **data.gov.rs**: no municipal water-source dataset (only SEPA water-quality monitoring data and a
  Kragujevac network dataset).
- **UTVSI / Udruženje vodovoda „Vodovodi u Srbiji 2023“**
  (<https://utvsi.com/wp-content/uploads/2025/03/JKP-ViK-Izvestaj_2023.-godina.pdf>): one row per utility with
  performance indicators (coverage, losses, treatment) but **no source type**. Useful only as the utility list.
- **Water Management Plan to 2027** („План управљања водама“, Sl. glasnik 33/2023,
  <https://faolex.fao.org/docs/pdf/srb247227.pdf>): groundwater exploitation by aquifer type nationally
  (`Табела III.6`), not by municipality.
- SEPA „Protokol o vodi i zdravlju“ (2014) and the State Audit Institution report (2019): national shares and
  a 5-municipality sample, not a municipal table.

## Merge warnings

- **Do not treat the 45 Vojvodina rows or the 43 district-inference rows as utility-level evidence.** They are
  correct in aggregate (Serbia is ~73 % groundwater) but a single municipality may still have a small surface
  intake.
- `current_category` / `current_value_type` are filled **only** for the 11 existing pipeline rows
  (10 Belgrade city municipalities + Novi Sad, `current_value_type=original`, `Bank filtration`). Those rows are
  copied from `data/places_cities_communes.csv` and are marked „existing pipeline original; not re-researched“.
- **Bank filtration (13):** 10 Belgrade city municipalities (high, BVK), Novi Sad (medium, 021.rs), Surčin
  (medium, BVK serves it), Barajevo (low, BVK regional system). Grocka is **Mixed** (part BVK, part local).
- **Niš (5 city municipalities):** Groundwater, medium — the karst springs (Studena, Ljuberađa) outweigh the
  Medijana artificial-recharge source, which under the project rule would count as surface water.
- **Kragujevac:** typed Surface water (Gruža + Grošnica) although the Brzan wellfield supplies 350 l/s.
- Populations are GISCO `POP_2021`; no duplicates; every `lau_id` matches `lau_2021_list.csv`.
- 7 rows stay grey (no category) until someone checks Tutin, Loznica, Ljubovija, Mali Zvornik, Krupanj,
  Kladovo and Negotin locally.
