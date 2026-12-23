# South Aegean (EL_SOUTH_AEGEAN): main drinking-water source per municipality

Output: `data/search/EL_SOUTH_AEGEAN.csv`, 194 LAU units (prefixes 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70). One row per municipality (dimos) in
`EL_SOUTH_AEGEAN/units_result.csv`, built by `EL/rbmp_region.py EL_SOUTH_AEGEAN 58,59,60,61,62,63,64,65,66,67,68,69,70` from `EL/rbmp_units.csv`, and expanded with
`expand_units.py EL_SOUTH_AEGEAN`.

## Result (2026-12-21)

| Status | Municipalities |
|---|---|
| found, Desalinated seawater (medium) | 12: Σύρου - Ερμούπολης (desalination 95%, groundwater 5%), Θήρας (desalination 51%, groundwater 49%), Τήνου (desalination 64%, groundwater 24%, surface 12%), Μήλου (desalination 91%, groundwater 9%), Σύμης (desalination 97%, water shipped in 2%, groundwater 1%), Νισύρου (desalination 100%), Κιμώλου (desalination 74%, water shipped in 13%, groundwater 13%), Φολεγάνδρου (desalination 94%, groundwater 6%), Μεγίστης (desalination 67%, groundwater 30%, water shipped in 3%), Χάλκης (desalination 100%), Σικίνου (desalination 69%, groundwater 26%, water shipped in 5%), Αγαθονησίου (desalination 100%) |
| found, Groundwater (medium) | 16: Ρόδου (groundwater 52%, surface 48%), Κω, Καλυμνίων (groundwater 99%, desalination 1%), Πάρου (groundwater 86%, desalination 14%), Άνδρου, Λέρου (groundwater 66%, desalination 34%), Καρπάθου, Σίφνου (groundwater 52%, desalination 47%, water shipped in 1%), Κέας, Αμοργού (groundwater 59%, desalination 36%, water shipped in 5%), Κύθνου (groundwater 85%, desalination 15%), Σερίφου, Αντιπάρου (groundwater 69%, desalination 31%), Ηρωικής Νήσου Κάσου, Τήλου, Ανάφης |
| found, Mixed (medium) | 5: Νάξου και Μικρών Κυκλάδων (groundwater 49%, surface 46%, desalination 5%), Μυκόνου (surface 47%, desalination 36%, groundwater 16%), Πάτμου (groundwater 47%, surface 29%, desalination 20%, water shipped in 4%), Ιητών (surface 48%, desalination 48%, groundwater 4%), Λειψών (groundwater 49%, desalination 42%, water shipped in 10%) |
| found, Surface water (medium) | 1: Αστυπάλαιας (surface 67%, groundwater 21%, desalination 12%) |

194 of 194 LAU units found, 100% of the population.

## How it was set
- River basin plans, 2nd revision, economic analysis (EL14): the table of abstractions per provider (DEYA or
  municipality) and water body, first figure = drinking water, split into surface (ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ) and groundwater
  (ΥΠΟΓΕΙΑ ΥΣ); in EL14 also desalination (Αφαλατώσεις) and shipped-in water (Μεταφορές).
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
