# Lithuania (LT) — drinking-water source search

## Summary

- **Total municipalities (GISCO LAU 2021):** 60 (`data/search/LT/municipalities.csv`), total population 2,795,680.
- **Status:** 60 `found`, 0 `needs check`, 0 `no source found` (**100%** of municipalities and population).
- **Categories:**
  - `Groundwater`: 58 municipalities
  - `Bank filtration`: 1 municipality (`Kauno miesto savivaldybė`, LAU_ID `19`)
  - `Surface water`: 1 municipality (`Klaipėdos miesto savivaldybė`, LAU_ID `21`)
- **Confidence:** 60 `high`.
- **Water bodies:** 2 of 2 non-groundwater rows named (`Neris; Nemunas` for Kaunas; `Karaliaus Vilhelmo kanalas` for Klaipėda). No official intake coordinates were published in those sources, so `water_body_lat` and `water_body_lon` are blank.

## Main datasets and sources

1. **AIVIKS annual water use accounting reports (`data.gov.lt` dataset 1783, 2023)**
   - Dataset page: https://data.gov.lt/datasets/1783/
   - Machine-readable CSV API: https://get.data.gov.lt/datasets/gov/aaa/vandens_naudojimas/VandensNaudojimas/:format/csv
   - Licence: **Creative Commons Attribution 4.0** (CC BY 4.0)
   - Used 2023 (the latest complete reporting year: 2,582 rows total, 1,757 rows with `patiekta_gyventojams > 0`), matching **60/60 municipalities** 1-to-1.
   - All 58 rows derived from AIVIKS carry `region-wide: AIVIKS dataset 1783 (2023)` at the start of `notes`, so the map hatches them cleanly.
   - **Elektrėnų savivaldybė (`42`):** reports 446.7 of 461.5 thousand m³ (96.8%) fresh groundwater and 14.7 thousand m³ (3.2%) fresh surface water from `AB "Ignitis gamyba" Elektrėnų kompleksas` (`Elektrėnų tvenkinys`). Still `Groundwater` (96.8% > 50%).
   - **Additional spot checks:** `UAB "Vilniaus vandenys"` (https://www.vv.lt/klientams/vandens-kokybe/) confirms 100% deep groundwater for Vilnius; `UAB "Šiaulių vandenys"` (https://www.siauliuvandenys.lt/vandens-tiekimas/) confirms exclusively groundwater from 18 artesian boreholes for Šiauliai.

2. **Utility overrides for bank filtration and artificial recharge**
   AIVIKS classifies any water abstracted from wells as `požeminis gėlas vanduo`, even when recharged by a river or canal. Checking the largest utilities caught two critical exceptions:
   - **Kaunas city (`19`, 293,277 pop) — `Bank filtration` (`Neris; Nemunas`):** `UAB "Kauno vandenys"` (https://www.kaunovandenys.lt/vandens-gavyba/) states all four municipal wellfields (Eiguliai and Kleboniškis on the Neris; Vičiūnai and Petrašiūnai on the Nemunas) are fed by river water filtering naturally through sand-gravel deposits for 3–12 months before entering well filters.
   - **Klaipėda city (`21`, 149,056 pop) — `Surface water` (`Karaliaus Vilhelmo kanalas`):** `AB "Klaipėdos vanduo"` 2025–2029 business plan, p. 3 (https://www.vanduo.lt/uploads/Veiklos%20planai/AB%20Klaip%C4%97dos%20vanduo%202025-2029%20m.%20veiklos%20planas.pdf) states that 2023 city supply was **65%** from III vandenvietė (artificial infiltration of surface water from the King Wilhelm Canal, fed by the Minija river) and **35%** from I vandenvietė (deep groundwater boreholes). Artificial recharge from surface water counts as `Surface water` under project rules.
   - **Klaipėda district (`55`, 62,648 pop):** kept as `Groundwater` (AIVIKS 2023 reports 851.4 thousand m³ fresh groundwater across 41 local district wellfields and small systems; the 57% combined city+district share cited in the Klaipėdos vanduo plan matches `0.65 * 6,318 / (6,318 + 851) = 57.3%`).

## What was not searched / caveats

- No municipalities remain unsearched (60/60 `found`).
- Minor towns near rivers could potentially have local bank-filtration effects not captured in AIVIKS's `požeminis gėlas vanduo` reporting category; future follow-ups can inspect individual utility pages if desired.
- Reproducing `LT.csv`: run `python data/search/LT/build_lt.py` (downloads dataset 1783 to `/tmp/lt_1783.csv` if not cached; raw file is not committed).

## Reuse terms

Recorded in `data/search/LT/reuse.csv`:

| Reuse value | `found` rows | Sources |
|---|---|---|
| `allowed with conditions` | 58 | `Aplinkos apsaugos agentūra (AIVIKS, data.gov.lt dataset 1783)` (CC BY 4.0, attribution required) |
| `not stated` | 1 | `UAB "Kauno vandenys"` (footer copyright only, no licence page found) |
| `not allowed` | 1 | `AB "Klaipėdos vanduo"` (footer: "Visos teisės saugomos" / all rights reserved) |

## Merge notes

- All 60 `lau_id` values match `data/search/lau_2021_list.csv` exactly (no leading-zero changes needed).
- `Vilniaus miesto savivaldybė` (`13`) is already covered in `places_cities_communes.csv` (same category, `Groundwater`); `build_search.py` and `build_map.py` handle precedence cleanly without duplicates.
