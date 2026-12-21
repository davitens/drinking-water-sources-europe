# Thessaly (EL_THESSALY): main drinking-water source per municipality

Output: `data/search/EL_THESSALY.csv`, 536 LAU units (prefixes 22, 23, 24, 25, 26). One row per municipality (dimos) in
`EL_THESSALY/units_result.csv`, built by `EL/rbmp_region.py EL_THESSALY 22,23,24,25,26` from `EL/rbmp_units.csv`, and expanded with
`expand_units.py EL_THESSALY`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (medium) | 19: Λαρισαίων, Βόλου, Τρικκαίων, Ελασσόνας, Τυρνάβου, Μετεώρων, Κιλελέρ, Αλμυρού (groundwater 67%, surface 33%), Φαρσάλων, Πύλης, Τεμπών, Φαρκαδόνας, Μουζακίου, Αγιάς, Νοτίου Πηλίου, Σκιάθου, Ζαγοράς - Μουρεσίου, Σκοπέλου, Αργιθέας |
| found, Surface water (medium) | 4: Καρδίτσας (surface 100%), Σοφάδων (surface 100%), Παλαμά (surface 100%), Λίμνης Πλαστήρα (surface 100%) |
| no source found | 1: Ρήγα Φεραίου () |
| needs check | 1: Αλοννήσου (coastal water body 66%, groundwater 34%) |

525 of 536 LAU units found, 98% of the population.

## How it was set
- River basin plans, 2nd revision, economic analysis (EL04, EL07, EL08): the table of abstractions per provider (DEYA or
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
