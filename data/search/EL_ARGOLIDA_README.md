# Argolida regional unit (EL_ARGOLIDA): main drinking-water source per municipality

Output: `data/search/EL_ARGOLIDA.csv`, 75 LAU units (prefix 41). Searched per municipality (4 dimoi,
`EL_ARGOLIDA/units_result.csv`, written by `EL_ARGOLIDA/apply_sources.py`) and expanded with
`expand_units.py EL_ARGOLIDA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (medium) | 4: Argos-Mykines, Nafplio, Ermionida, Epidavros |

75 of 75 LAU units, 100% of the region's population.

## How it was set
- Ministry of Environment and Energy, River Basin Management Plan for the Eastern Peloponnese (EL03), 2nd revision,
  economic analysis, Table 4-4: drinking-water abstractions per provider in 2020, split into surface and groundwater
  (pdf p.40-42). All four utilities show groundwater only.

## Caveats
- Figures are for 2020.
- The table covers surface and groundwater abstractions only; it says nothing about desalination.

## Reuse terms
All found rows: `not checked` (`GR/reuse.csv`; the EL03 row is already there).
