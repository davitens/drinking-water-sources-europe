# Country research brief — main drinking-water source per municipality

## Mission

Produce a complete, evidence-based CSV for **one country** listing the main drinking-water source of every municipality (or equivalent LAU/local administrative unit).

This is part of a Europe-wide dataset. Other agents are working on other countries in parallel. **You own only your country.**

## Read first

Working directory: the repository root.

Before starting, check `data/search/ASSIGNMENTS.md` (who owns which country) and follow the claim and pull-request steps in `CONTRIBUTING.md`, so two people never search the same country. Work on your own branch (in your own git worktree under `.worktrees/` if other agents share the computer; remove it as soon as its pull request is merged or closed), never on `main`, and never force-push.

Read these before searching:

1. `README.md` — project rules, precedence, current coverage.
2. `data/municipality_source_search.csv` — the existing search log. Use its columns, style and evidence standard. Do **not** edit it.
3. `docs/potential_sources.md` — candidate datasets already researched.
4. `scripts/build_map.py` — how precedence and categories are applied.

## Hard rules

- **Every value needs evidence.** A category without a source URL and a quoted/paraphrased statement is not allowed.
- **No buffers, no spatial interpolation, no guessing.** If a municipality has no statement, mark `no source found`.
- **Source precedence:** supply registers / utility statements > abstraction statistics > national/regional averages. Averages only when no original exists, and mark `current_value_type = average`.
- **Category:** `Groundwater`, `Surface water`, or `Mixed`.
  - Springs count as **Groundwater**.
  - Artificial recharge counts as **Surface water**.
  - Majority rule: a kind above 50% wins; otherwise `Mixed`. "Mainly / essentially" counts as a majority; using both kinds is not `Mixed` (details in `CONTRIBUTING.md`, "How to read the source's words").
- **Status:** `found` (category + evidence), `needs check` (a source is named but type/share is unclear), `no source found` (documented search, nothing usable).
- **Confidence:** `high`, `medium`, `low`. Use `low` for utility-level or partial/village-level evidence and say so in `notes`.
- Do **not** fabricate a category, URL, quote, percentage or population.
- **Water bodies of values already on the map** are a separate task with its own file (`data/search/water_bodies/<CC>.csv`) and queue (`data/water_body_gaps.csv`): `CONTRIBUTING.md`, "7. Water-body pull requests"; lanes in `ASSIGNMENTS.md`.
- **Record the reuse terms of every source you use** (licence, terms of use, "all rights reserved") in `data/search/<CC>/reuse.csv` with `reuse` = `allowed`, `allowed with conditions`, `not allowed`, `not stated` or `not checked` (`CONTRIBUTING.md`, "Reuse terms"). The dataset will be public, so the maintainer needs this; **never leave out a row because its source does not allow reuse**.
- Do **not** add anything to `scripts/build_map.py`, `places_*_communes.csv`, or the master search CSV. Your output is a separate country file.

## Output schema

Write exactly this header:

```csv
country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon
```

- `country`: ISO2 (`AT`, `BE`, `BA`, `ME`).
- `lau_id`: stable local ID. For AT/BE use `LAU_ID` from the GISCO LAU 2021 shapefile. For BA/ME use the ID from your municipality-list source (geoBoundaries `shapeID`, GADM ID, or a stable slug) and say which in `notes`.
- `municipality`: local name.
- `population`: only if from a citable source; otherwise blank.
- `current_category` / `current_value_type`: leave blank or `none` unless you are also recording an existing pipeline value.
- `found_category`: `Groundwater`, `Surface water`, `Mixed`, or blank.
- `evidence`: 1–3 sentences with the key statement. Include the source's own words where possible.
- `source_name`: institution/utility/dataset.
- `source_url`: direct URL to the page/PDF/table. No search-result URLs.
- `year`: publication/data year, or `undated`.
- `status`: `found`, `needs check`, `no source found`.
- `notes`: caveats, share, utility-level attribution, list-source ID, etc. Rows filled from a region-wide database start with `region-wide: <dataset name>`.
- `water_body`: for `Surface water`, `Bank filtration` or `Mixed`, the river, lake, reservoir or canal the water is taken from, as the source names it; several separated by `; `, main one first. Blank if the source does not name one (never guessed) and for groundwater.
- `water_body_lat`, `water_body_lon`: decimal degrees WGS84 of the intake (or the dam of a reservoir), one per water body in the same order, separated by `; `, only when the source or an official register gives them; source in `notes` as `coords: <URL>` if it is not `source_url`. Blank otherwise (`CONTRIBUTING.md`, "Surface water: name the water body").

Output path: `data/search/<CC>.csv` for a whole country, or `data/search/<CC>_<REGION>.csv` for one region of a large country (e.g. `data/search/AT.csv`, `data/search/PT_PT11.csv`).

Helper scripts/files go in `data/search/<CC>/`. Do not write outside your country's files.

## Municipality list

- **Countries with GISCO LAU units** (all EU and EFTA countries, AL, MK, RS): read `data/search/lau_2021_list.csv` (exported from the GISCO LAU 2021 shapefile), filter `CNTR_CODE` (Greece is `EL`), and use `LAU_ID`, `LAU_NAME`, `POP_2021`. Austria has ~2,095 LAU units; Belgium ~581.
- **Bosnia and Herzegovina (BA):** the 2021 GISCO LAU file does not include BA. Use a stable municipality list such as geoBoundaries `BIH ADM2` (`https://www.geoboundaries.org/api/current/gbOpen/BIH/ADM2/`) or Wikipedia's list of municipalities. Record the list source and ID in `notes`.
- **Montenegro (ME):** same approach; geoBoundaries `MNE ADM1`/`ADM2` or the official list of 25 opština. Record the list source and ID in `notes`.

If `data/search/units/<CC>.csv` exists, search per unit (concelho, municipality, utility area) and expand with `data/search/expand_units.py` (see `CONTRIBUTING.md`, "Search units"). Aim for about 80% of the population with a sourced value, largest places first.

Validate at the end with `python data/search/validate_countries.py <CC or CC_REGION>`: every municipality in the list appears exactly once.

## Workflow

1. **Build the municipality list** and save it under `data/search/<CC>/municipalities.csv`.
2. **Leads first.** Before any municipality, list and check at least 5 candidate datasets (regulator, health ministry report, utilities' association, largest utilities, open-data portal, river basin management plans, statistical office) and write them to `data/search/<CC>/leads.md` with a verdict each (`CONTRIBUTING.md`, "Leads first"; example `data/search/EL/leads.md`). The pull-request check requires it.
   - **Region-wide pass:** if a lead is a register of supply zones or networks with their intakes (like SINAC in
     Spain), read it with a script for the whole region before any municipality, apply the reading rules in the
     script, then add the largest operators' own statements for networks with several kinds. Start the `notes` of
     every row filled this way with `region-wide: <dataset name>`; the map hatches them (`CONTRIBUTING.md`,
     "Region-wide pass").
   - If a dataset covers all/most municipalities, map it carefully. Do not assume a utility-level value applies to a municipality unless the dataset/utility says so; if it is utility-level, set `confidence=low` and explain in `notes`.
3. **Gap pass.** For municipalities not covered, search municipality by municipality:
   - official municipality site (search for `ujësjellës`/`wasser`/`eau`/`water`, `burim`/`Quelle`/`source`, `pus`/`put`/`Brunnen`, `liqen`/`See`/`lac`, `lum`/`Fluss`/`rivière`),
   - utility/regulator pages and PDFs,
   - national/regional statistics,
   - local news only when it names the intake and type.
4. **Record every municipality**, including `no source found`. A documented negative is valuable.
5. **Finish with a summary** in `data/search/<CC>_README.md`: counts by status/category/confidence, dataset URLs, coverage gaps, and anything the merge step should know; a "Reuse terms" section with the number of `found` rows per `reuse` value and the `not allowed` sources.

If you cannot finish every municipality in this session, the CSV must still be valid and you must report exactly which municipalities remain. Do not stop after the first batch.

## Country hints (not exhaustive)

- **Austria:** Statistik Austria, BML/Umweltbundesamt, `data.gv.at`, provincial water suppliers, WAS (Wasserversorgungsunternehmen). Look for "Trinkwasser", "Wasserversorgung", "Wasserbilanz", "Grundwasser" per Gemeinde.
- **Belgium:** VMM (Flanders) water statistics/`Waterboek`, SPGE (Wallonia), Bruxelles Environnement/Hydria, `opendata.vlaanderen.be`, `odwb.be`. Look for "drinkwater", "eau potable", "groundwater/surface water" per commune.
- **Bosnia and Herzegovina:** entity statistical offices (FBiH, Republika Srpska), entity water agencies, cantonal utilities, `fzs.ba`, `rzs.rs.ba`. Expect little structured data; one-by-one may be the main path.
- **Montenegro:** MONSTAT, `gov.me`, Vodovod utilities, municipal sites. 25 municipalities; one-by-one is feasible.

## Report back

Return:

- output path,
- total municipalities in the list,
- counts: `found` / `needs check` / `no source found`,
- category counts,
- confidence counts,
- the main dataset(s) found (URLs),
- the list of remaining municipalities, if any,
- the reuse terms: `found` rows per `reuse` value, and the `not allowed` sources,
- any merge warnings (duplicate IDs, missing populations, utility-level rows).
