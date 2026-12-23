# Crete (EL_CRETE): main drinking-water source per municipality

Output: `data/search/EL_CRETE.csv`, 578 LAU units (prefixes 71, 72, 73, 74). One row per municipality (dimos) in
`EL_CRETE/units_result.csv`, built by `EL/rbmp_region.py EL_CRETE 71,72,73,74` from `EL/rbmp_units.csv`, and expanded with
`expand_units.py EL_CRETE`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Mixed (medium) | 1: Ηρακλείου (surface 50%, groundwater 50%) |
| found, Groundwater (medium) | 21: Χανίων, Ρεθύμνης (groundwater 80%, surface 20%), Αγίου Νικολάου (groundwater 65%, surface 35%), Χερσονήσου (groundwater 53%, surface 47%), Ιεράπετρας (groundwater 86%, surface 14%), Μαλεβιζίου (groundwater 96%, surface 4%), Φαιστού (groundwater 99%, surface 1%), Σητείας, Μινώα Πεδιάδας, Αρχανών - Αστερουσίων, Γόρτυνας, Μυλοποτάμου, Κισσάμου, Αγίου Βασιλείου, Αμαρίου (groundwater 94%, surface 6%), Βιάννου, Καντάνου - Σελίνου, Οροπεδίου Λασιθίου, Ανωγείων, Σφακίων, Γαύδου |
| found, Surface water (medium) | 1: Αποκορώνου (surface 67%, groundwater 33%) |
| no source found | 1: Πλατανιά () |

527 of 578 LAU units found, 97% of the population.

## How it was set
- River basin plans, 2nd revision, economic analysis (EL13): the table of abstractions per provider (DEYA or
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
