# Western Macedonia (EL_WEST_MACEDONIA): main drinking-water source per municipality

Output: `data/search/EL_WEST_MACEDONIA.csv`, 387 LAU units (prefixes 14, 15, 16, 17). One row per municipality (dimos) in
`EL_WEST_MACEDONIA/units_result.csv`, built by `EL/rbmp_region.py EL_WEST_MACEDONIA 14,15,16,17` from `EL/rbmp_units.csv`, and expanded with
`expand_units.py EL_WEST_MACEDONIA`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Groundwater (medium) | 7: Κοζάνης (groundwater 64%, surface 36%), Εορδαίας, Βοΐου, Αμυνταίου (groundwater 68%, surface 32%), Σερβίων (groundwater 80%, surface 20%), Δεσκάτης, Νεστορίου |
| found, Surface water (medium) | 6: Καστοριάς (surface 90%, groundwater 10%), Φλώρινας (surface 85%, groundwater 15%), Γρεβενών (surface 77%, groundwater 23%), Άργους Ορεστικού (surface 88%, groundwater 12%), Βελβεντού (surface 100%), Πρεσπών (surface 70%, groundwater 30%) |

387 of 387 LAU units found, 100% of the population.

## How it was set
- River basin plans, 2nd revision, economic analysis (EL05, EL08, EL09): the table of abstractions per provider (DEYA or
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
