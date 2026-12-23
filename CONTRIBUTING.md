# Contributing: filling the drinking-water source search

This guide is written for a collaborator's agent (any Claude model; it assumes nothing beyond web search, page
fetching, Python with pandas, and git). Read it fully before you start, then work through it step by step.

You fill **one country, or one region of a large country, at a time**. For each you write one CSV with the main
drinking-water source of every municipality, open a pull request, and move on to the country in your lane where you can
add the most of Europe's population (section 1).

## 0. Read first (in this order)

1. `data/search/ASSIGNMENTS.md`: which countries are yours. **Only work on countries in your lane.**
2. `data/search/BRIEF.md`: the row rules, the CSV columns and the workflow. Everything there applies.
3. `README.md`: project rules (every value has a source; no buffers; no guessing; originals before averages).
4. `docs/potential_sources.md`: datasets already researched. Check it before searching.
5. One finished example: `data/search/BE.csv` with `data/search/BE_README.md`, or `MK.csv` with `MK_README.md` for a
   country with little structured data.

## 1. Pick and claim a country

```bash
git checkout main && git pull
```

1. **Take the country where you can add the most of Europe's population**: among the countries in your lane in
   `data/search/ASSIGNMENTS.md`, the one with the most people still without an original value on the map (on a
   labelled average or on nothing), as a share of Europe's population. Rank them from `data/coverage.csv` on the
   updated `main`:

   ```python
   import pandas as pd
   c = pd.read_csv("data/coverage.csv")
   europe = c.loc[c.CNTR_CODE == "ALL", "population"].item()
   c = c[c.CNTR_CODE != "ALL"].assign(gain_pct=lambda d: (d.population - d.population_original) / europe * 100)
   print(c.sort_values("gain_pct", ascending=False)[["CNTR_CODE", "population", "gain_pct"]].to_string(index=False))
   ```

   Go down that list and take the first country in your lane that:
   - has no `data/search/<CC>.csv` on `main` (or, for a split country, still has regions without a file),
   - has no open pull request whose title starts with `[<CC>]` (check the repository's Pull requests tab, or
     `gh pr list --state open`),
   - has no remote branch `search/<cc>...` with an **open** pull request (`git ls-remote origin "refs/heads/search/*"`,
     then `gh pr list --state open`). Branches of merged or closed pull requests do not count: continue the country
     on a new branch (`search/<cc>2`, `search/<cc>-<region>`). Look at `wip/<cc>...` branches first: they hold
     unfinished work left by an earlier agent that you may continue.

   Skip the countries marked "no search needed" in `ASSIGNMENTS.md` (their per-zone datasets are not counted in
   `coverage.csv`). The order of the countries in `ASSIGNMENTS.md` does not matter; only the ranking does. A country listed under "To
   fix first" still comes first. Say in the claim's pull-request text which country you took and its `gain_pct`.
2. Decide the size of the job:
   - **Up to about 600 municipalities:** do the whole country in one pull request.
   - **More than about 600:** split by region (NUTS 2 or NUTS 3, a province, or a code prefix of `LAU_ID`), and do one
     region per pull request. Take the region with the **most people still without an original value** first (its
     `POP_2021` in `data/search/lau_2021_list.csv`, minus the municipalities that already have an original value:
     rows of the country's files on `main` with status `found`). Name the region with a short code, e.g. `PT_PT11` or
     `EL_EL30`.
3. **Claim it immediately, before any searching.** Create the branch, push it, and open a **draft** pull request:

   ```bash
   git checkout -b search/pt11          # search/<cc> or search/<cc>-<region>, lower case
   git commit --allow-empty -m "[PT] claim: Norte (PT11)"
   git push -u origin search/pt11
   ```

   Open a draft pull request from that branch to `main`, titled `[PT] Norte (PT11): drinking-water source search`.
   From then on, nobody else works on it.
4. If two claims collide (the other side opened one first), the older pull request keeps the country; close yours and
   pick the next one.

## 2. Build the municipality list

`data/search/lau_2021_list.csv` holds every GISCO LAU 2021 unit (`CNTR_CODE, LAU_ID, LAU_NAME, POP_2021`).
Greece is `EL` there, but write `GR` in your CSV's `country` column.

```python
import pandas as pd
m = pd.read_csv("data/search/lau_2021_list.csv", dtype={"LAU_ID": str})
m = m[m["CNTR_CODE"] == "PT"]                    # then filter to your region if you split
m.to_csv("data/search/PT_PT11/municipalities.csv", index=False)
```

- `lau_id` in your CSV must be exactly `LAU_ID` from this file (same leading zeros). Otherwise the row never reaches the
  map.
- Countries without LAU units (Kosovo, the UK) are in the maintainer's lane; you will not need them.

### Search units (when the country has them)

In some countries the LAU units are much smaller than the level that runs the water supply (Portugal: 3,092 freguesias,
but water is run by 308 concelhos). If `data/search/units/<CC>.csv` exists, **search each unit once, not each LAU
unit**:

1. Write one row per unit to `data/search/<STEM>/units_result.csv`, with the same columns as the country files, but
   `lau_id` = the `unit_id` (e.g. `PT-1312`) and `municipality` = the `unit_name` (e.g. `Porto`).
2. Run `python data/search/expand_units.py <STEM>`. It writes `data/search/<STEM>.csv` with one row per LAU unit,
   copies each unit's row to its LAU units, and notes "concelho-level value (Porto, PT-1312), applied to its LAU units".
   Units you did not search become `not searched (time box)`.
3. Work through the units by `unit_pop`, largest first. Never edit `<STEM>.csv` by hand; edit `units_result.csv` and
   run the script again.

If a source gives a value for a single freguesia that differs from its concelho, tell the user in the pull request
instead of editing the file.

## 3. Search

Follow the workflow in `BRIEF.md`:

0. **Start from the known sources.** Read `data/search/<CC>/leads.md` if it exists (leads already checked for your
   country, by anyone), the section for your country in `docs/potential_sources.md` and the notes in `ASSIGNMENTS.md`.
1. **Leads first (at most about 1 hour), before any municipality.** See "Leads first" below. Do not search a single
   municipality until `data/search/<CC>/leads.md` has at least 5 checked leads. If a lead is `usable`, map it to the
   municipalities and record the URL in the README.
2. **Gap pass.** For the municipalities (or search units) still empty, go one by one, **largest population first**:
   utility page, municipality page, regulator report, water-quality report, local news that names the intake.
3. **Stop at about 80% of the population.** The validator prints "sourced population: X% of the file's population".
   Once it reaches about 80%, stop: the remaining small places keep the labelled average on the map, which is fine. Mark
   them `not searched (time box)` and open the pull request.
4. **Time box.** Spend at most about 3 hours of work per pull request, even if 80% is not reached. When time runs out,
   write the rows you have, mark the rest as in step 3, and open the pull request (respecting the minimum below). A
   partial file with honest gaps is useful; a country left half-done on a branch is not.

### Leads first

One table for a whole country beats days of searching municipality by municipality, so look for it first, and write
down what you checked so nobody checks it again.

1. **Ask the broad question first**, before any municipality, in English and in the country's language: "Which
   datasets or registers identify the drinking-water source (groundwater, river, which river) per municipality,
   utility or supply zone, covering the whole country?" List every candidate, at least 5 to 10. Always include:
   - the drinking-water regulator and the health ministry's annual drinking-water report;
   - the association of water utilities (e.g. EDEYA in Greece, AdP in Portugal) and its member list;
   - the 3 to 5 largest utilities and the bulk suppliers;
   - the national open-data portal (search "ύδρευση", "abastecimento", "pitná voda"… there);
   - the river basin management plans (their pressure chapters often list drinking-water abstractions by user);
   - the statistical office and the environment agency.
2. **Check each lead for at most about 10 minutes.** Open it (a search snippet is not a check) and give it one verdict:

   | Verdict | Meaning |
   |---|---|
   | `usable` | Gives the source kind (or shares) per municipality, utility or supply zone |
   | `partial` | Covers part of the country, or gives served areas or intakes without the kind |
   | `login` | Needs an account or a request. Add it to "Needs a human" in your pull request text |
   | `no source type` | Opens, but says nothing about where the water comes from |
   | `wrong level` | Water bodies, basins or protected areas, not who is supplied. Matching by location would be a buffer: do not |
   | `unreachable` | Did not load (say what you tried) |
   | `not checked` | Listed but not opened yet (does not count toward the 5) |

   Look behind map dashboards: many load a public JSON (in the browser, the network requests). That counts as opening
   the lead if you record its URL.
3. **Write `data/search/<CC>/leads.md`**, one per country, shared by all its regions (add to it, never delete another
   agent's rows):

   ```markdown
   | Lead | URL | Checked | Verdict | What it gives |
   |---|---|---|---|---|
   | EDEYA YDOR dashboard | https://ydor.edeya.gr/dashboard | 2026-12-10 | login | Supply zones and sources behind a sign-in |
   ```

   `data/search/EL/leads.md` is a complete example. The pull-request check fails if the country of your file has no
   `leads.md` with at least 5 checked leads.
4. **Read a usable lead for the whole region at once** (see "Region-wide pass" below) before searching any
   municipality.
5. **Then search municipality by municipality**, only the ones still empty, starting from the `partial` leads.

### Region-wide pass

The fastest results come from one database or statement read for a whole region, not from municipality pages. Spain is
the worked example: the health ministry's register (SINAC) lists every supply network per municipality with its
intakes by type; reading all 52 provinces with one script typed 4,847 municipalities (half the population) in one
session, where months of municipality searches had typed about 2,000.

1. **Look for the register behind the reports.** Health ministries and regulators usually keep a register of supply
   zones or networks with their intakes (SINAC in Spain, YDOR in Greece, ERSAR in Portugal, drinking-water registers
   under the EU Drinking Water Directive). Check whether this repository already has a copy or a reader for it
   (`scripts/build_*.py`, `data/search/<CC>/`) before downloading it again.
2. **Read it with a script**, once for the whole region, into your search file. Save the script in `data/search/<CC>/`
   so it can be re-run; do not commit the downloaded pages.
3. **Apply the reading rules in the script, not by eye:**
   - a network or zone whose intakes are all of one kind takes that kind;
   - a network with several kinds and no shares stays unresolved, unless the operator's own statement gives a majority
     (below);
   - a municipality takes a kind when networks of that kind serve more than 50% of its supplied population, counting
     the unresolved ones in the total; otherwise `needs check`.
4. **Large operators and bulk suppliers next.** For networks with several kinds, look for the 3 to 5 largest operators'
   own statements ("more than 90% of the water comes from our reservoirs"): annual report, sustainability report,
   "where our water comes from" page. Apply a statement only to the networks that operator runs (as the register names
   it) and only where that network has an intake of the stated kind; `confidence=low`, "utility-level" in `notes`.
5. **Mark every row filled this way**: start its `notes` with `region-wide: <dataset name>`, e.g.
   `region-wide: SINAC network intakes 2026; 2 of 2 networks groundwater`. The map hatches these municipalities, so the
   region-wide pass can be told apart from the place-by-place search. Rows you searched one by one do not get the mark.
6. **Then the gap pass** for what is left, largest first.

Each `found` row still needs its own `source_url`: the register's page for that municipality or network if there is
one, otherwise the register's entry page plus the network name in `evidence`.

### Surface water: name the water body

When a row's category is `Surface water`, `Bank filtration` or `Mixed`, write in `water_body` the river, lake,
reservoir or canal the water is taken from, as the source names it (e.g. `Zadorra reservoirs (Ullibarri-Gamboa, Santa
Engracia)`, `Danube (bank filtration, Csepel island)`). Several water bodies: separate them with `; `, the main one
first. Leave it blank if the source does not name one; do not guess it from a map, from proximity or from the
utility's name. Groundwater rows leave all three columns blank.

If the source, or an official register of that intake, dam or water body (national dam register, water-body register,
drinking-water protection zones, WISE), gives coordinates, write them in `water_body_lat` and `water_body_lon`: decimal
degrees WGS84, latitude first, one pair per water body in the same order, separated by `; ` (e.g. `42.95; 43.05` and
`-2.58; -2.42`). Use the intake point if given, otherwise the dam for a reservoir; for a river with no intake point
given, leave them blank. Write in `notes` where the coordinates come from (`coords: <URL>`) if it is not the row's
`source_url`. Do not estimate coordinates by clicking on a map.

For values already on the map without a water body, see "7. Water-body pull requests" below.

The validator checks that the three columns have the same number of items and that the coordinates fall inside Europe.
Files written before 2026-12-10 without these columns still pass with a warning; add the columns when you next edit
such a file.

### Reuse terms: can we publish it?

The dataset and the paper will be public, so for every source you use, record whether its owner allows reuse.
**Record only; never drop a row, a lead or a value because of its terms.** The maintainer decides later what goes into
the public release.

1. **Where to look**, for each source (dataset, register, utility site, report): a licence on the dataset page or in
   the open-data portal's metadata (CC BY, CC0, ODbL, a national open licence such as Licence Ouverte, IODL, DL-DE),
   the site's "terms of use", "legal notice", "copyright", "Impressum", "aviso legal", "note legali", "mentions
   légales" page, and the footer or first pages of a PDF ("all rights reserved", "may be reproduced provided the
   source is cited"). Spend at most about 5 minutes per source.
2. **Write `data/search/<CC>/reuse.csv`**, one per country, shared by its regions (add rows, never delete others'):

   ```csv
   source_name,terms_url,reuse,licence,quote,checked,notes
   Example Environment Agency,https://agency.example/legal-notice,allowed with conditions,,"Reproduction is authorised provided the source is acknowledged",2026-12-10,attribution
   Example Water Utility,,not stated,,,2026-12-10,no terms page or licence found on the site or in the report
   ```

   (Fictional rows showing the format; every row you write must come from a page you opened.)

   - `source_name`: exactly as in the `source_name` column of your search file, so each `found` or `needs check` row
     can be matched to its terms. One row per source name. Many small sources of one kind (e.g. 300 municipal
     websites) may share one row per name only if you checked a sample; say which in `notes`.
   - `reuse`, one of:

     | Value | Meaning |
     |---|---|
     | `allowed` | Open licence or explicit permission to reuse and redistribute (CC0, CC BY, ODbL, national open licence) |
     | `allowed with conditions` | Reuse allowed with conditions: attribution, non-commercial, no derivatives, share-alike. Put the conditions in `notes` |
     | `not allowed` | Reuse or redistribution is forbidden, or "all rights reserved" with no reuse permission |
     | `not stated` | You looked and found no licence or terms |
     | `not checked` | Not looked at yet |

   - `licence`: the licence's name if there is one. `terms_url`: the page where you read it (blank only for `not stated`
     or `not checked`). `quote`: the terms' own words, translated, original wording in brackets if short.
     `checked`: the date.
3. **Facts vs copies.** A category we derive ("groundwater") from a page is a fact, but write the terms exactly as the
   source states them and do not judge them yourself. If a source says something about the facts it contains, or about
   databases ("extraction prohibited"), quote it.
4. **Summarise in your README**, under "Reuse terms": how many `found` rows rest on each `reuse` value, and name the
   `not allowed` sources.
5. **Earlier work:** for countries or regions you already merged without a `reuse.csv`, add one in a small separate
   pull request after your current one.

`python data/search/validate_countries.py <CC>` lists `found` and `needs check` source names that are missing from
`reuse.csv` (a warning now; it may become an error later).

### Minimum work before a pull request

A file where (almost) every row is `not searched (time box)` adds nothing to the map and blocks the region for others.
Before you open a pull request:

- Search the **20 most populous municipalities or search units** of the file (all of them if fewer) **one by one**, each with at least
  its water utility's own site and the municipality's site. Record what you found or did not find for each.
- **Search snippets do not count.** Open the page. If a page or PDF cannot be loaded (too large, 404), look for the same
  statement elsewhere: the utility's HTML pages, a smaller report, the annual water-quality report, a municipal plan.
- Large utilities that supply many municipalities (e.g. a metropolitan bulk supplier) usually list the municipalities
  they serve and their intakes. Use those pages, with `confidence=low` and "utility-level" in `notes`.
- If after all this fewer than 5 rows are `found`, do **not** merge. Write in the pull request what blocked you, then
  **close it** (do not leave it open) and delete the branch, so the region is free again. Add one line for it under
  "Blocked" in your next pull request's text.
- Record the reuse terms of every source behind a `found` or `needs check` row in `<CC>/reuse.csv` (see "Reuse
  terms"). Do not leave out a row because its source does not allow reuse.
- **One claim at a time.** Never have more than one open pull request. Claim the next region only after the current
  one is merged or closed. Do not claim regions in advance.

### Rules you must not break

- **Open every URL you put in the CSV, and check that the page says what your evidence says.** Never build a URL from a
  pattern, never cite a search-result page, never cite a page you did not load.
- **Quote the source's own words** in `evidence` (translated into English, original wording in brackets if short).
- **Never invent** a category, URL, quote, share, year or population. If you are not sure, use `needs check` and say
  why in `notes`.
- **A utility statement applies to a municipality only if the utility serves it.** Then set `confidence=low` and say
  "utility-level" in `notes`.
- **Categories:** `Groundwater` (wells, boreholes, springs), `Surface water` (rivers, lakes, reservoirs, artificial
  recharge), `Mixed` (no kind above 50%). Use `Bank filtration` or `Desalinated seawater` only when the source says so.
- **How to read the source's words:**
  - A share above 50% gives that kind.
  - **"Mainly", "mostly", "essentially", "the main source is"** (principalmente, essencialmente, sobretudo, κυρίως,
    hauptsächlich, převážně…) count as a majority: use that kind, `confidence=medium`, and quote the word.
  - **Using both kinds is not `Mixed`.** "We take water from 6 rivers and one well field" does not say that neither is
    above 50%. Use `Mixed` only when the source gives shares with no kind above 50%, or says both are about equal. If
    only a list of intakes is given, use the kind of the intake the source calls main or largest; if none is called
    main, set `needs check`.
  - Standby or emergency sources ("reserve boreholes") do not count.
- **A bulk or regional supplier's statement applies to every municipality it names as served** (client list, map of
  the served area, the municipality's own page saying it buys from that supplier): use the supplier's majority kind,
  `confidence=low`, "utility-level" in `notes`. If a supplier's whole service area is one region and an official page
  says so (e.g. "supplies the whole of Attica"), that counts as naming every municipality of the region.
- **No averages in this file.** National or regional figures go in the README, not in rows; the maintainer decides
  whether to use them.
- Do not use Eurostat as a source for a municipality.

## 4. Write the files

All inside `data/search/`, nowhere else:

| File | Contents |
|---|---|
| `<CC>.csv` or `<CC>_<REGION>.csv` | The search table, header exactly as in `BRIEF.md`. One row per municipality of the country or region: `found`, `needs check` or `no source found`. Municipalities you did not reach: `no source found` with `notes` = `not searched (time box)` |
| `<CC>_README.md` or `<CC>_<REGION>_README.md` | Counts by status, category and confidence; the main datasets (URLs); what was not searched; warnings for the merge (utility-level rows, ID problems) |
| `<CC>/leads.md` | The leads you checked (see "Leads first"); one per country, shared by its regions |
| `<CC>/reuse.csv` | Reuse terms of every source you used (see "Reuse terms"); one per country, shared by its regions |
| `<CC>/` or `<CC>_<REGION>/` | Your helper scripts and `municipalities.csv`. **Do not commit downloaded PDFs, spreadsheets or crawled pages** (they are git-ignored); put their URLs in the README instead |

Do **not** edit `scripts/build_map.py`, `scripts/build_search.py`, `README.md`, `ASSIGNMENTS.md`, `data/places_*`, `data/coverage.csv`,
or `output/`. The map and coverage files are rebuilt automatically after your merge; the pull-request check fails if
anything outside `data/search/` changes.

A country without GISCO LAU units needs a boundary file and an entry in `BOUNDS` in `scripts/build_search.py`; those are in the
maintainer's lane.

## 5. Check

```bash
python data/search/validate_countries.py PT_PT11
```

Fix everything it reports: missing columns, duplicate `lau_id`, IDs not in the LAU list, `found` rows without URL or
evidence, unknown categories or statuses, list municipalities missing from the CSV.

Then re-open **five random `found` rows** and check URL, quote and category once more. Note in the pull request that
you did this.

## 6. Open the pull request, then continue

```bash
git add data/search/PT_PT11.csv data/search/PT_PT11_README.md data/search/PT_PT11/ data/search/PT/leads.md data/search/PT/reuse.csv
git commit -m "[PT] Norte (PT11): 86 municipalities, 61 found"
git push
```

Mark the draft pull request **ready for review** and fill in the template (counts, datasets, what is left, the five
rows you rechecked).

**Then merge it yourself, which updates the map:**

1. Wait for the check **Validate search files** on the pull request (a minute or two). If it fails, read its log, fix
   the file on the same branch and push; the check runs again.
2. When it is green, merge the pull request (**Squash and merge**, or `gh pr merge --squash --delete-branch`).
3. The action **Rebuild map** then runs on `main` by itself: it adds your file to the map, updates
   `output/map_europe_lau.png` (shown on the repository's front page) and `data/coverage.csv`, and commits them. You do
   not run `scripts/build_map.py` and never commit the map yourself. If that action fails, say so in a comment on your pull
   request.
4. **Update the progress line.** The same action rewrites the line under the first paragraph of `README.md`
   ("Europe done: N% of the surface has a sourced value"). When it has finished, open `README.md` on `main` and check
   that the figure changed with your region (`git pull`, then read the line, or look at the repository's front page).
   Do not edit that line by hand: it sits between `<!-- area-done -->` markers and is overwritten on every rebuild. If
   it did not change although your region added `found` rows, say so in a comment on your pull request, with the
   number before and after.
5. **Close your worktree** right after the merge, before anything else. If you worked in a git worktree (see
   "Several agents on one computer"), leave it and remove it:

   ```bash
   cd /path/to/the/main/checkout            # not inside the worktree
   git worktree remove .worktrees/<name>    # add --force only if git status there showed nothing you need
   git worktree prune
   ```

   Do the same when a pull request is **closed** without merging. A merged or closed pull request must never leave a
   folder behind on the computer.

**Check for new rules** after every pull request, before claiming the next one. The maintainer may change the rules
while you work:

```bash
git checkout main
git rev-parse HEAD > /tmp/rules_before      # where you were
git pull
git diff "$(cat /tmp/rules_before)" HEAD -- CONTRIBUTING.md data/search/BRIEF.md data/search/ASSIGNMENTS.md
```

If that shows any change, re-read the changed files completely and follow the new version from now on (including
any instruction to redo earlier work). Tell the user in one line what changed.

Then **go back to step 1** and claim the next region or country: rank again from `data/coverage.csv` on the updated
`main`, since every merge changes it. Each new branch starts from this updated `main`, not from your previous branch.

If the maintainer comments on a merged pull request, fix it in a new small pull request for the same file.

## 7. Water-body pull requests

A second kind of task: name the river, lake or reservoir behind surface-water values that are already on the map.
`data/water_body_gaps.csv` is the queue (rewritten after every merge): one row per municipality whose value is `Surface
water`, `Bank filtration` or `Mixed` and has no water body yet, largest population first, with the `table` the value
comes from, the `intake` place if one is already known, and the value's `source_url`.

1. **Claim** a country from the "Water bodies" table in `data/search/ASSIGNMENTS.md`, as in step 1: branch
   `waterbody/<cc>`, draft pull request titled `[<CC>] water bodies`. It counts as your one open claim.
2. **Work largest first.** For each row (or each group of rows that share a source):
   - re-open the row's `source_url` and look for the intake's name;
   - if it names none, look for the operator's own statement of where its water comes from ("captación", "Herkunft
     des Wassers", "provenienza dell'acqua", "sursa de apă"…), its annual or sustainability report, its supply-system
     page, or the drinking-water register of the region;
   - a bulk supplier's or operator's statement applies to a municipality only if the same source (or another official
     page) names that municipality as served, as for categories. Say "utility-level" in `quote` if so.
   - Do not change the category. If what you read contradicts it, note it in the pull request text instead.
3. **Write `data/search/water_bodies/<CC>.csv`**, one per country (add rows, never delete others'):

   ```csv
   country,lau_id,table,water_body,intake,water_body_lat,water_body_lon,quote,source_url,checked
   ES,41091,places_es_communes.csv,"Aracena, Zufre, La Minilla, El Gergal, Cala and Melonares reservoirs",EMASESA,,,"utility-level: 'los 6 embalses de los que disponemos'",https://www.emasesa.com/gestion-del-agua/instalaciones/embalses/,2026-12-10
   ```

   - `lau_id` and `table` exactly as in the queue (`lau_id` is `GISCO_ID` without the country prefix). The `table`
     makes the name attach to the value the map shows.
   - `water_body`, coordinates: as in "Surface water: name the water body" above (names as the source gives them, `; `
     between several, main first; coordinates only from the source or an official register, never estimated).
   - `intake`: the intake, plant or system the source names, when it names no water body (e.g. `Lustin (VIVAQUA)`);
     a later row can then resolve it.
   - `quote`: the source's own words naming the water body (translated, original in brackets if short).
   - Record each new source's reuse terms in `<CC>/reuse.csv` ("Reuse terms").
4. **Check** with `python data/search/validate_countries.py` (it checks every water-body file), open the pull request,
   merge it when the check is green, as in step 6. The map and the queue are rebuilt after the merge.
5. **Stop the country** when the remaining rows have no source that names the water body; list what you tried in the
   pull request text, so the next claim does not repeat it.

Not in the queue on purpose: France (the register's link from treatment plant to intake is not open data) and the
district abstraction statistics of Germany and Poland (they cannot name a water body). Do not claim those.

## Git safety

- **Never force-push** (`git push --force`, `--force-with-lease`) and never push to `main`. Your work reaches `main`
  only through a merged pull request.
- If a push is rejected because the branch moved, run `git pull --rebase` on that branch and push again.
- Never delete or rewrite another person's branch.

## Several agents on one computer (the maintainer's own agents)

The maintainer's agents follow the same steps: claim with a branch and a draft pull request, one pull request per
country or region, nothing outside `data/search/`, merge when the check is green, and the map rebuilds itself on `main`.

One checkout can be on only one branch at a time, so **each agent works in its own git worktree**, never in the main
checkout. Worktrees go **inside** the main checkout, in the git-ignored `.worktrees/` folder, never as sibling folders
next to it (`../source_dataset-*`):

```bash
git fetch origin
git worktree add .worktrees/it-itc4 -b search/it-itc4 origin/main
cd .worktrees/it-itc4      # the agent works only here
```

Reuse one worktree for your next pull request instead of making another (`git switch -c search/it-itc5 origin/main`
once the previous branch is pushed). As soon as the pull request is merged or closed, remove the worktree
(step 5 of the merge): `git worktree remove .worktrees/it-itc4`. Before stopping, `git worktree list` must show none of yours left.
`data/raw/` does not exist in a worktree; search agents do not need it (the municipality list is
`data/search/lau_2021_list.csv`).

## Stop when

Your lane is empty, or the user stops you. Before stopping, make sure every claimed branch has a pull request that is
either ready for review or closed with a comment explaining why, and that `git worktree list` shows no worktree of
yours whose pull request is merged or closed (remove those as in step 5).
