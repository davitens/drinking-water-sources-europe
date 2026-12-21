# Aetolia-Acarnania (EL_AETOLIA_ACARNANIA): main drinking-water source per municipality

Output: `data/search/EL_AETOLIA_ACARNANIA.csv`, 240 LAU units (prefix 38). Searched per municipality (7 dimoi,
`EL_AETOLIA_ACARNANIA/units_result.csv`, built by `EL_AETOLIA_ACARNANIA/apply_sources.py`) and expanded with
`expand_units.py EL_AETOLIA_ACARNANIA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Surface water (medium) | 1: Agrinio (85% surface: Kastraki reservoir, Lake Trichonida) |
| found, Groundwater (medium) | 6: Messolonghi, Nafpaktia, Aktio-Vonitsa (74%), Amfilochia, Xiromero, Thermo |

240 of 240 LAU units, 100% of the population.

## How it was set
- River basin plan for Western Sterea Ellada (EL04, 2nd revision, economic analysis, Table 4-4, 2020, pdf p.49-53):
  abstractions per provider and water body, first column drinking water.
  https://wfdver.ypeka.gr/wp-content/uploads/2026/04/EL04_2REV_P6_8_Oikonomiki_Analysi.pdf (file name P6_8, not P4.8).
- Each municipality has one provider (a DEYA or the municipality itself), so the provider row is the municipality row.

## Caveats
- 2020 figures. The table shows abstractions only, so it does not show water bought from another provider.

## Reuse terms
All found rows: `not checked` (no licence statement seen in the PDF). Row in `GR/reuse.csv`.
