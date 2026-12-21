# Central Greece (EL_CENTRAL_GREECE): main drinking-water source per municipality

Output: `data/search/EL_CENTRAL_GREECE.csv`, 601 LAU units (prefixes 27, 28, 29, 30, 31). One row per municipality (dimos) in
`EL_CENTRAL_GREECE/units_result.csv`, built by `EL/rbmp_region.py EL_CENTRAL_GREECE 27,28,29,30,31` from `EL/rbmp_units.csv`, and expanded with
`expand_units.py EL_CENTRAL_GREECE`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Surface water (low/medium) | 4: Λαμιέων (surface 85%, groundwater 15%), Θηβαίων (bought from EYDAP 100%), Δελφών (bought from EYDAP 77%, groundwater 23%), Τανάγρας (bought from EYDAP 100%) |
| found, Groundwater (medium) | 20: Χαλκιδέων (groundwater 90%, bought from EYDAP 10%), Λεβαδέων (groundwater 92%, bought from EYDAP 8%), Κύμης - Αλιβερίου (groundwater 93%, coastal water body 7%), Ιστιαίας - Αιδηψού, Λοκρών, Διρφύων - Μεσσαπίων, Μακρακώμης, Δωρίδος, Καρπενησίου, Ερέτριας, Στυλίδας, Καρύστου (groundwater 91%, coastal water body 9%), Καμένων Βούρλων, Μαντουδίου - Λίμνης - Αγίας Άννας, Ορχομενού, Δομοκού, Αμφίκλειας - Ελάτειας, Αλιάρτου-Θεσπιέων, Διστόμου - Αράχοβας - Αντίκυρας (groundwater 57%, bought from EYDAP 43%), Αγράφων |
| needs check | 1: Σκύρου (coastal water body 100%) |

600 of 601 LAU units found, 99% of the population.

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
