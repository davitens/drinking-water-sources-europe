# Estonia (EE) — drinking-water source search

## Summary

- **Total municipalities (GISCO LAU 2021):** 79 (`data/search/EE/municipalities.csv`), total population 1,326,425.
- **Status:** 79 `found`, 0 `needs check`, 0 `no source found` (**100%** of municipalities, population, and surface area).
- **Categories:**
  - `Groundwater`: 75 municipalities
  - `Surface water`: 4 municipalities (`Tallinn` `0784`, `Narva linn` `0511`, `Maardu linn` `0446`, `Rae vald` `0653`)
- **Confidence:** 79 `high`.
- **Water bodies:** 2 of 4 surface-water rows named (`Ülemiste järv` for Tallinn; `Narva jõgi` for Narva). `Maardu linn` and `Rae vald` are left blank because `Veekasutus` records `Pinnavesi (jõed, järved)` without naming the lake/river. No intake coordinates were published in those sources.

## Main datasets and sources

1. **Keskkonnaportaal / Keskkonnaagentuur — Veekasutus (`t_awtabel004_curr`, 2024, CC-BY 4.0)**
   - Dataset page: https://keskkonnaportaal.ee/et/avaandmed/veekasutuse-andmestik
   - Machine-readable JSON API: `https://keskkonnaandmed.envir.ee/t_awtabel004_curr?aruandeaasta=eq.2024&olme=gt.0&limit=5000`
   - Gives annual domestic water use (`olme`, m³) by `kasutuspiirkond` (settlement, municipality, county) and `veeliik`.
   - Year **2024** matches all **79/79** GISCO LAU 2021 municipalities 1-to-1 (1,099 rows with `olme > 0`). (Year 2025 already reflects the Toila–Jõhvi merger.)
   - All 77 rows from `Veekasutus` start their `notes` with `region-wide: Keskkonnaportaal Veekasutus 2024 (t_awtabel004_curr)` so the map hatches them.
   - Surface-water majority municipalities from `Veekasutus 2024`:
     - **Maardu linn (`0446`, 15,284 pop):** 83.0% surface water (613,350 / 739,360 m³)
     - **Rae vald (`0653`, 21,765 pop):** 68.8% surface water (646,079 / 939,191 m³), 14.6% mixed, 16.6% groundwater
   - Minority surface-water municipalities (still `Groundwater`): Harku vald (91.2% GW / 8.8% SW), Saue vald (94.1% GW / 5.9% SW), Jõelähtme vald (95.5% GW / 4.5% SW), Viljandi vald (99.5% GW), Võru vald (99.95% GW).

2. **Direct utility statements**
   - **Tallinn (`0784`, 438,341 pop) — `Surface water` (`Ülemiste järv`):** [AS Tallinna Vesi](https://www.tallinnavesi.ee/en/water-consumer/drinking-water) states about 90% of consumers receive surface water from Lake Ülemiste and 10% regional groundwater. (Veekasutus logs Tallinna Vesi's deliveries as `Veevärgivesi (põhja-ja pinnavee segu)`.)
   - **Narva linn (`0511`, 53,424 pop) — `Surface water` (`Narva jõgi`):** [AS Narva Vesi](https://www.narvavesi.ee/) states Narva's drinking-water source is the upper reaches of the Narva River, confirming Veekasutus 2024's 99.2% surface-water share.

## What was not searched / caveats

- No municipalities remain unsearched (79/79 `found`).
- Reproducing `EE.csv`: run `python data/search/EE/build_ee.py` (caches 2024 JSON in `/tmp/ee_veekasutus_2024.json`; not committed).

## Reuse terms

Recorded in `data/search/EE/reuse.csv`:

| Reuse value | `found` rows | Sources |
|---|---|---|
| `allowed with conditions` | 77 | `Keskkonnaagentuur (Keskkonnaportaal, Veekasutus API)` (CC-BY 4.0, attribution required) |
| `not stated` | 2 | `AS Tallinna Vesi` (1), `AS Narva Vesi` (1) |

## Merge notes

- All 79 `lau_id` values preserve leading zeros and match `data/search/lau_2021_list.csv` exactly.
- `Tallinn` (`0784`) is also in `places_cities_communes.csv` with the same category (`Surface water`).
