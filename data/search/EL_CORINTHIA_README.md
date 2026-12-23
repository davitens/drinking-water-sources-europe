# Corinthia regional unit (EL_CORINTHIA): main drinking-water source per municipality

Output: `data/search/EL_CORINTHIA.csv`, 123 LAU units (prefix 42). Searched per municipality (6 dimoi,
`EL_CORINTHIA/units_result.csv`, written by `EL_CORINTHIA/apply_sources.py`) and expanded with
`expand_units.py EL_CORINTHIA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (medium) | 6: Korinthos, Loutraki-Perachora-Agioi Theodoroi, Sikyonion, Velo-Vocha, Xylokastro-Evrostini, Nemea |

123 of 123 LAU units, 100% of the region's population.

## How it was set
- Ministry of Environment and Energy, River Basin Management Plan for the Northern Peloponnese (EL02), 2nd revision,
  economic analysis, Table 4-4: drinking-water abstractions per provider in 2020, split into surface and groundwater
  (pdf p.43-44). All five providers take their drinking water from groundwater only.
- Sikyonion also has 5,500 thousand m3 of surface water, all of it in the agricultural column.

## Loutraki (follow-up)
- Loutraki-Perachora-Agioi Theodoroi lies in the Attica district (EL06). Its economic analysis is at a different
  URL from the others (`EL06_2REV_P6.8_Oikonomiki_Analysi.pdf`). Tables 4.3-2 and 4.3-3 (2021): the municipal utility
  abstracts 3,090 thousand m3 of groundwater for drinking water and buys 678 from EYDAP, so 82% is its own groundwater.

## Caveats
- Figures are for 2020 (Loutraki: 2021).

## Reuse terms
All found rows: `not checked` (`GR/reuse.csv`; the EL02 row is already there).
