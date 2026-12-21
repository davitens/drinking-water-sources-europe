# Laconia regional unit (EL_LACONIA): main drinking-water source per municipality

Output: `data/search/EL_LACONIA.csv`, 168 LAU units (prefix 43). Searched per municipality (5 dimoi,
`EL_LACONIA/units_result.csv`, written by `EL_LACONIA/apply_sources.py`) and expanded with
`expand_units.py EL_LACONIA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (medium) | 5: Sparti, Monemvasia, Evrotas, East Mani, Elafonisos |

168 of 168 LAU units, 100% of the region's population.

## How it was set
- Ministry of Environment and Energy, River Basin Management Plan for the Eastern Peloponnese (EL03), 2nd revision,
  economic analysis, Table 4-4: drinking-water abstractions per provider in 2020, split into surface and groundwater
  (pdf p.40-42). All five providers show groundwater only.

## Caveats
- Figures are for 2020.

## Reuse terms
All found rows: `not checked` (`GR/reuse.csv`; the EL03 row is already there).
