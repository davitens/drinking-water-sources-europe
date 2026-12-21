# Messinia regional unit (EL_MESSINIA): main drinking-water source per municipality

Output: `data/search/EL_MESSINIA.csv`, 280 LAU units (prefix 44). Searched per municipality (6 dimoi,
`EL_MESSINIA/units_result.csv`, written by `EL_MESSINIA/apply_sources.py`) and expanded with
`expand_units.py EL_MESSINIA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (medium) | 6: Kalamata, Trifylia, Messini, Pylos-Nestor, Oichalia, West Mani |

280 of 280 LAU units, 100% of the region's population.

## How it was set
- Ministry of Environment and Energy, River Basin Management Plan for the Western Peloponnese (EL01), 2nd revision,
  economic analysis, Table 4-3: drinking-water abstractions per provider in 2020, split into surface and groundwater
  (pdf p.40-41). All six providers show groundwater only (springs and boreholes; the table does not separate them).
- The two water-supply associations in Messinia (Kalamata-Messini-West Mani, and "Kapetan Telos Agras") are listed
  with 0 abstractions.

## Caveats
- Figures are for 2020.

## Reuse terms
All found rows: `not checked` (`GR/reuse.csv`; the EL01 row is already there).
