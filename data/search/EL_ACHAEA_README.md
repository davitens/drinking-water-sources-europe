# Achaea regional unit (EL_ACHAEA): main drinking-water source per municipality

Output: `data/search/EL_ACHAEA.csv`, 245 LAU units (prefix 37). Searched per municipality (5 dimoi,
`EL_ACHAEA/units_result.csv`, written by `EL_ACHAEA/apply_sources.py`) and expanded with
`expand_units.py EL_ACHAEA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (medium) | 4: Aigialeia, West Achaea, Kalavryta, Erymanthos |
| found, Groundwater (low) | 1: Patras |

245 of 245 LAU units, 100% of the region's population.

## How it was set
- Ministry of Environment and Energy, River Basin Management Plan for the Northern Peloponnese (EL02), 2nd revision,
  economic analysis, Table 4-4: drinking-water abstractions per provider in 2020, split into surface and groundwater
  (pdf p.43-45). Aigialeia, West Achaea (DEYA Dymaion), Kalavryta and Erymanthos show groundwater only. Patras
  (DEYAP) shows 30.2 of 45.1 million m3 groundwater (67%).
- DEYA Dymaion is matched to West Achaea through the national register of public bodies (mitos.gov.gr, org 91321).

## Caveats
- Figures are for 2020. Patras is low: the Peiros-Parapeiros dam was coming into service then, and DEYAP has said it
  will use the dam water to the maximum and keep the Glafkos river and boreholes in reserve. If that has happened,
  Patras is now mainly surface water. Check a recent DEYAP report.
- Tried first, no source stated: DEYAP's site (timed out twice), the Erymanthos municipal site (a 2023 technical
  study about public spaces), search for DEYA Aigialeias, DEYA Dymaion and Kalavryta. The ΕΜΣΥ abstraction register
  was not used to set any category (see `EL/leads.md`).

## Reuse terms
All found rows: `not checked` (`GR/reuse.csv`).
