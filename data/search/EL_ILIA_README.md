# Ilia regional unit (EL_ILIA): main drinking-water source per municipality

Output: `data/search/EL_ILIA.csv`, 220 LAU units (prefix 39). Searched per municipality (7 dimoi,
`EL_ILIA/units_result.csv`, written by `EL_ILIA/apply_sources.py`) and expanded with `expand_units.py EL_ILIA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Surface water (medium) | 2: Pyrgos (60%), Ancient Olympia (59%) |
| found, Groundwater (medium) | 5: Ilida, Andravida-Kyllini, Pineios (100%), Zacharo (64%), Andritsaina-Krestena (56%) |

220 of 220 LAU units, 100% of the region's population.

## How it was set
- Ministry of Environment and Energy, River Basin Management Plans, 2nd revision, economic analysis: drinking-water
  abstractions per provider in 2020, split into surface and groundwater. Western Peloponnese (EL01, Table 4-3, pdf
  p.39-40) for Pyrgos, Ancient Olympia, Zacharo and Andritsaina-Krestena; Northern Peloponnese (EL02, Table 4-4, pdf
  p.44-45) for Ilida, Andravida-Kyllini and Pineios.
- The surface water of Pyrgos and Ancient Olympia is from river water body EL0129R000206011N (Alfeios basin). News
  search results name the Erymanthos treatment plant as the source for both; the article refused the fetch (HTTP 403),
  so the plan's code is given instead of a river name.

## Caveats
- Figures are for 2020.
- Andritsaina-Krestena (56%), Ancient Olympia (59%) and Pyrgos (60%) are near half: one dry year or a new intake could
  change the majority.

## Reuse terms
All found rows: `not checked` (`GR/reuse.csv`).
