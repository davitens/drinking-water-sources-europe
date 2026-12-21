# Ionian Islands (EL_IONIAN_ISLANDS): main drinking-water source per municipality

Output: `data/search/EL_IONIAN_ISLANDS.csv`, 278 LAU units (prefixes 32, 33, 34, 35, 36). One row per municipality (dimos) in
`EL_IONIAN_ISLANDS/units_result.csv`, built by `EL/rbmp_region.py EL_IONIAN_ISLANDS 32,33,34,35,36` from `EL/rbmp_units.csv`, and expanded with
`expand_units.py EL_IONIAN_ISLANDS`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (low/medium) | 6: Κεντρικής Κέρκυρας και Διαποντίων Νήσων, Ζακύνθου, Λευκάδας, Βόρειας Κέρκυρας, Νότιας Κέρκυρας, Μεγανησίου |
| no source found | 1: Παξών () |
| needs check | 4: Αργοστολίου (coastal water body 52%, groundwater 48%), Ληξουρίου (coastal water body 52%, groundwater 48%), Σάμης (coastal water body 52%, groundwater 48%), Ιθάκης (coastal water body 54%, groundwater 46%) |

195 of 278 LAU units found, 80% of the population.

## How it was set
- River basin plans, 2nd revision, economic analysis (EL02, EL04, EL05): the table of abstractions per provider (DEYA or
  municipality) and water body, first figure = drinking water, split into surface (ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ) and groundwater
  (ΥΠΟΓΕΙΑ ΥΣ).
  PDF URLs and table numbers: `EL/rbmp_extract.py` (DISTRICTS). The PDFs are not committed.
- `EL/rbmp_extract.py` reads every plan's table into `EL/rbmp_units.csv`: per municipality, its provider rows (matched by
  name), the figures by kind, page and exact quote. `EL/rbmp_region.py` sums them per municipality: a kind above 50%
  sets the category (medium); no kind above 50% gives Mixed; Mixed only from these shares.
- Every quote was checked against the PDF text (all 304 quotes in `EL/rbmp_units.csv` found).
- Rows are marked `region-wide: RBMP ...` in `notes`.

## Caveats
- 2020 figures (EL06, EL07, EL10: 2021). Abstractions only: water bought from another provider is not in the table,
  except EL07, whose Table 4.3-3 gives purchases from EYDAP (counted as surface water, utility-level, low).
- needs check: a coastal water body as the main source (the plan does not say it is desalinated), shipped-in water as
  the main source, figures that do not add up, or kinds without amounts.
- no source found: the municipality's provider has no row in any of the 14 plans.

## Reuse terms
All found rows: `not checked` (no licence statement seen in the PDFs). Rows in `GR/reuse.csv`.
