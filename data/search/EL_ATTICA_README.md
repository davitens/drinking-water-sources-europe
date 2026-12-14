# Attica (EL_ATTICA): main drinking-water source per municipality

Output: `data/search/EL_ATTICA.csv`, 152 LAU units (prefixes 45-52). Searched per municipality (66 dimoi,
`EL_ATTICA/units_result.csv`, built by `EL_ATTICA/apply_eydap.py`) and expanded with `expand_units.py EL_ATTICA`.

## Result (2026-12-11)

| Status | Municipalities |
|---|---|
| found, Surface water (low, utility-level) | 44 |
| needs check (own network, buys wholesale from EYDAP) | 13 |
| no source found (Agia Varvara, Mandra-Eidyllia, 7 island municipalities) | 9 |

68 of 152 LAU units, 87% of Attica's population.

## How it was set
- Category: EYDAP, https://www.eydap.gr/TheCompany/Water/WaterSources/ : raw water "κυρίως από επιφανειακούς υδατικούς
  πόρους" (mainly surface: Marathonas, Yliki, Mornos, Evinos). The boreholes are standby sources.
- Served municipalities: EYDAP open data, https://opendata.eydap.gr/new_connections.php?lang=EN, all 3,325 records for
  01/2025-12/2025. A municipality counts only if its own name, or the name of one of its municipal units, is listed
  (Athens also by the neighbourhood Kypseli). Matched names and postcodes are in each row's evidence.
- Needs check: the 13 municipalities named by Ethnos (9 March 2026) as owning their network and buying from EYDAP, even
  where EYDAP also lists connections there, because their own sources' share is not stated.

## Caveats
- A listed connection shows EYDAP supplies at least part of the municipality, not all of it.

## Reuse terms
All 68 found rows: `not checked` (EYDAP's website policy not read). The served-area data is CC BY 4.0. The reuse file is
`GR/reuse.csv`, where the validator looks for Greek files.
