# Eastern Macedonia and Thrace (EL_EAST_MACEDONIA_THRACE): main drinking-water source per municipality

Output: `data/search/EL_EAST_MACEDONIA_THRACE.csv`, 365 LAU units (prefixes 01, 02, 03, 04, 05, 06). One row per municipality (dimos) in
`EL_EAST_MACEDONIA_THRACE/units_result.csv`, built by `EL/rbmp_region.py EL_EAST_MACEDONIA_THRACE 01,02,03,04,05,06` from `EL/rbmp_units.csv`, and expanded with
`expand_units.py EL_EAST_MACEDONIA_THRACE`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| no source found | 2: Κομοτηνής (no row for this municipality's provider in the drinking-water abstraction table of any of the 14 district plans), Διδυμοτείχου (no row for this municipality's provider in the drinking-water abstraction table of any of the 14 district plans) |
| found, Groundwater (medium) | 19: Καβάλας, Ξάνθης, Δράμας, Ορεστιάδας, Παγγαίου, Νέστου, Αβδήρων, Αρριανών, Μύκης, Σουφλίου, Μαρωνείας - Σαπών, Δοξάτου, Ιάσμου, Θάσου, Προσοτσάνης, Τοπείρου, Κάτω Νευροκοπίου, Παρανεστίου, Σαμοθράκης |
| found, Surface water (medium) | 1: Αλεξανδρούπολης (surface 85%, groundwater 15%) |

316 of 365 LAU units found, 86% of the population.

## How it was set
- River basin plans, 2nd revision, economic analysis (EL11, EL12): the table of abstractions per provider (DEYA or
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
