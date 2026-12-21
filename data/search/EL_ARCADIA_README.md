# Arcadia regional unit (EL_ARCADIA): main drinking-water source per municipality

Output: `data/search/EL_ARCADIA.csv`, 252 LAU units (prefix 40). Searched per municipality (5 dimoi,
`EL_ARCADIA/units_result.csv`, written by `EL_ARCADIA/apply_sources.py`) and expanded with
`expand_units.py EL_ARCADIA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (medium) | 5: Tripoli, North Kynouria, Megalopoli, Gortynia, South Kynouria |

252 of 252 LAU units, 100% of the region's population.

## How it was set
- Ministry of Environment and Energy, River Basin Management Plans, 2nd revision, economic analysis: drinking-water
  abstractions per provider in 2020, split into surface and groundwater. Eastern Peloponnese (EL03, Table 4-4, pdf
  p.40-41) for Tripoli, North and South Kynouria; Western Peloponnese (EL01, Table 4-3, pdf p.40) for Gortynia and
  Megalopoli. All five show groundwater only.
- The Methydrio water-works association is listed with 0 abstractions.

## Caveats
- Figures are for 2020.
- The North Kynouria quote keeps the PDF's text as extracted (a Latin "E" inside ΒΟΡEΙΑΣ).

## Reuse terms
All found rows: `not checked` (`GR/reuse.csv`).
