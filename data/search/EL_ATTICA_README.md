# Attica (EL_ATTICA): main drinking-water source per municipality

Output: `data/search/EL_ATTICA.csv`, 152 LAU units (prefixes 45-52). Searched per municipality (66 dimoi,
`EL_ATTICA/units_result.csv`, built by `EL_ATTICA/apply_eydap.py` then `EL_ATTICA/apply_rbmp.py`) and expanded with
`expand_units.py EL_ATTICA`.

## Result (2026-12-21, refined with the river basin plans)

| Status | Municipalities |
|---|---|
| found, Surface water (low, utility-level, EYDAP) | 58: 43 listed in EYDAP's connection data, 15 that buy all or most of their water from EYDAP (EL06 plan) |
| found, Groundwater (medium) | 5: Oropos (58% own groundwater), Spetses, Poros, Troizinia-Methana, Kythira |
| needs check | 2: Kifisia (own groundwater network plus EYDAP direct supply, shares unknown), Hydra (coastal water body, likely desalination, not stated) |
| no source found | 1: Agia Varvara |

147 of 152 LAU units, 97% of Attica's population.

## How it was set
- Category: EYDAP, https://www.eydap.gr/TheCompany/Water/WaterSources/ : raw water "κυρίως από επιφανειακούς υδατικούς
  πόρους" (mainly surface: Marathonas, Yliki, Mornos, Evinos). The boreholes are standby sources.
- Served municipalities: EYDAP open data, https://opendata.eydap.gr/new_connections.php?lang=EN, all 3,325 records for
  01/2025-12/2025. A municipality counts only if its own name, or the name of one of its municipal units, is listed
  (Athens also by the neighbourhood Kypseli). Matched names and postcodes are in each row's evidence.
- River basin plan for Attica (EL06, 2nd revision, economic analysis, Tables 4.3-2 and 4.3-3, 2021): for each municipal
  provider, its own abstractions (by water body, all groundwater) and the water it buys from EYDAP. This settles the 13
  municipalities Ethnos (9 March 2026) names as buying from EYDAP, plus Mandra-Eidyllia, Aegina and Agistri: all buy all
  their drinking water from EYDAP except Kropia (73% EYDAP) and Oropos (58% own groundwater).
- Kifisia: the plan shows the municipality's own network on groundwater, while EYDAP also supplies the area directly, so
  it moved from found to needs check.
- Spetses, Poros, Troizinia-Methana, Kythira, Hydra: Eastern Peloponnese plan (EL03, Table 4-4, 2020).

## Caveats
- A listed connection shows EYDAP supplies at least part of the municipality, not all of it.

## Reuse terms
All found rows: `not checked` (EYDAP's website policy not read). The served-area data is CC BY 4.0. The reuse file is
`GR/reuse.csv`, where the validator looks for Greek files.
