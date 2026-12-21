# Corinthia regional unit (EL_CORINTHIA): main drinking-water source per municipality

Output: `data/search/EL_CORINTHIA.csv`, 123 LAU units (prefix 42). Searched per municipality (6 dimoi,
`EL_CORINTHIA/units_result.csv`, written by `EL_CORINTHIA/apply_sources.py`) and expanded with
`expand_units.py EL_CORINTHIA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (medium) | 5: Korinthos, Sikyonion, Velo-Vocha, Xylokastro-Evrostini, Nemea |
| no source found | 1: Loutraki-Perachora-Agioi Theodoroi |

119 of 123 LAU units, 85% of the region's population.

## How it was set
- Ministry of Environment and Energy, River Basin Management Plan for the Northern Peloponnese (EL02), 2nd revision,
  economic analysis, Table 4-4: drinking-water abstractions per provider in 2020, split into surface and groundwater
  (pdf p.43-44). All five providers take their drinking water from groundwater only.
- Sikyonion also has 5,500 thousand m3 of surface water, all of it in the agricultural column.

## Not found
- Loutraki-Perachora-Agioi Theodoroi is not a provider in the EL02 or EL03 tables; it lies mostly in the Attica
  district (EL06), whose economic analysis was not at the URL pattern of the others (HTTP 404). loutraki.gr timed out;
  a parliamentary question about its boreholes refused the fetch (HTTP 403).

## Caveats
- Figures are for 2020.

## Reuse terms
All found rows: `not checked` (`GR/reuse.csv`; the EL02 row is already there).
