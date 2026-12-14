# Kanton Graubünden / Grischun / Grigioni (CH-GR): drinking-water source search

Graubünden has no cantonal register of supply zones with their intakes, and no published distributor list like
Vaud's. What it does have is a very uniform pattern: **every commune runs its own water supply and publishes its
origin once a year in the information sheet the food law (TBDV Art. 5) obliges it to send its consumers**, usually as
a PDF called "Information zum Trinkwasser" / "Informationen zum Trinkwasser" / "Rapport aua da beiber". Those sheets,
plus the participating suppliers' readings on trinkwasser.ch, carry this file.

`data/search/CH_GR.csv` has one row per Graubünden municipality: **105 rows** (GISCO LAU 2021, built by spatial join,
see `CH_GR/municipalities.csv`).

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 49 | 162,760 (82 % of 199,021) |
| `needs check` | 1 | 1,502 (1 %) |
| `no source found` | 55 | 34,759 (17 %) |
| **total** | **105** | **199,021** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 49 |
| Surface water | 0 |
| Mixed | 0 |
| Bank filtration | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 25 |
| medium | 24 |
| low | 0 |

**No Graubünden municipality is typed `Surface water`**, and that is not an artefact of the search: the canton says
so itself. "Im Kanton Graubünden wird praktisch das ganze Trinkwasser aus dem Grundwasser gewonnen. Grundwasser umfasst
sowohl das natürlich austretende Wasser in Form von Quellen wie auch das Wasser, das im Untergrund zirkuliert"
(practically all drinking water comes from groundwater, which includes both springs and water circulating
underground), and "rund 2277 Fassungen (Quellen und Grundwasserbrunnen) durch die 369 öffentlichen
Trinkwasserversorgungen" (about 2,277 catchments — springs and groundwater wells — used by the 369 public supplies,
2024). Every commune statement found names springs, well fields or both.

## Datasets and sources used

| Source | URL | What it gave | Rows |
|---|---|---|---|
| trinkwasser.ch (SVGW) | https://trinkwasser.ch/karte | Per supply area: spring / ground / lake / bought-in shares published by the supplier. 72 areas with a reading fall inside Graubünden (21 suppliers), reaching 21 communes. | 17 `found` (4 of the 21 are handled elsewhere: Davos, Vals and Surses have their own commune statement, Celerina is `needs check`) |
| Commune and utility information sheets and water pages | see the `source_url` column | The commune's own statement of where its water comes from — mostly "100 % Quellwasser" or "Quellen und Grundwasser". | 32 `found` |
| Commune source registers (Vaz/Obervaz, Roveredo) | see the rows | The intake list of the commune's own supply (all springs), no volumes. | 2 of the 32 |
| Special cases searched because the trinkwasser.ch point was wrong | Vals, Surses | Commune statements that replace a misplaced supply-area point (see warnings). | 2 of the 32 |

Commune statements used (all opened and quoted in the CSV): Davos, Domat/Ems, Scuol, Klosters-Serneus, Poschiavo,
Zizers, Bonaduz, Thusis, Arosa, Maienfeld, Samedan, Vaz/Obervaz, Schiers, Felsberg, Roveredo (GR), Untervaz, Cazis,
Domleschg, Rhäzüns, Trin, Seewis im Prättigau, Tamins, Jenaz, Bever, Zillis-Reischen, Fläsch, Vals, Surses, St. Moritz,
Malans, Grüsch, Lumnezia.

Typical wording: Davos "Quellwasser (100 %): Das abgegebene Trinkwasser stammt zu 100 % aus den Quellgebieten …";
Cazis "Unser frisches und kühles Trinkwasser wird zu 100% aus unseren insgesamt 64 Quellen gefasst"; Thusis "aus 15
Quellen und 3 Grundwasserpumpwerken"; St. Moritz "ca. 45 % Quellwasser … ca. 55 % Grundwasser" (both groundwater);
Malans "Im Jahr 2025 konnte ca. 93 % des Trinkwassers aus Quellwasser gedeckt werden".

## How the file was built

1. **Municipality list** (`CH_GR/build_municipalities.py`): the cantonal polygon of Graubünden from the official
   swisstopo layer `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (geo.admin.ch MapServer, EPSG:4326,
   `searchField=ak`, `searchText=GR`), joined to the GISCO LAU 2021 CH polygons by **area overlap above 50 %** in
   EPSG:2056. A representative-point test was not used (the LAU polygons are generalised to 1:1M). 105 units,
   population 199,021. The overlap was clean: no unit sits between 2 % and 97 % overlap, so no unit is ambiguous.
2. **Leads first** (`CH/leads.md`, rows appended 2026-12-10): the cantonal water office (ANU), the food-safety office
   (ALT), the Gewässerschutzkarte, the geoportal, opendata.swiss, SVGW, BAFU, trinkwasser.ch, plus the commune list of
   the Amt für Gemeinden (the index that maps every commune to its website; `LAU_ID` is `CH` + BFS number, so the join
   is exact).
3. **Region-wide pass**: every trinkwasser.ch supply area whose point falls in Graubünden, read with `scripts/build_ch.py`'s
   rule (newest reading, spring + ground = Groundwater, lake = Surface water, ≥ 50 % bought in leaves the row
   unresolved). 17 rows come from it.
4. **Gap pass, largest first**: `CH_GR/commune_sites.py` (official commune → website table), `CH_GR/scan_gr.py` and
   `CH_GR/probe_paths.py` (open the commune site, its sitemap and its water pages, print the origin sentences), then
   the yearly TBDV sheets. 32 communes were typed from their own statements.

## What was not found, and why

- **`needs check` (1 row, 1,502).** **Celerina/Schlarigna**: the only trinkwasser.ch reading is "spring 4 %, ground
  1 %, lake 0 %, bought in 0 %" — the four shares add up to 5 %, so it is a stray entry, not a split (that is also why
  `scripts/build_ch.py` typed it "Mixed"). Celerina's network is joined to Samedan's (Samedan: over 85 % spring water in
  summer, 75 % groundwater in winter), but no Celerina-specific origin statement was found. The row keeps the old
  `Mixed` in `current_category` and is **not** a found value.
- **`no source found` (55 rows, 34,759).** All 55 are `not searched (time box)`: the 80 % population target was
  reached with the 49 found rows, and the rest are small communes (the largest, Breil/Brigels, has 1,728
  inhabitants). They are **not** documented negatives: most of them almost certainly publish a TBDV sheet too, and the
  method above (find the commune's water page, open the PDF) is what the next pass should repeat. The list, largest
  first: Breil/Brigels, Luzein, Bregaglia, Val Müstair, Grono, Albula/Alvra, Tujetsch, Zuoz, Trun, Silvaplana, Sumvitg,
  Brusio, Haldenstein, Sils im Domleschg, Safiental, Bergün Filisur, Jenins, Küblis, Valsot, San Vittore, Lostallo,
  Scharans, Samnaun, Sagogn, S-chanf, La Punt Chamues-ch, Fideris, Rheinwald, Cama, Lantsch/Lenz, Masein, Fürstenau,
  Medel (Lucmagn), Soazza, Rothenbrunnen, Castaneda, Flerden, Conters im Prättigau, Schmitten (GR), Madulain, Furna,
  Donat, Calanca, Avers, Rossa, Urmein, Sufers, Tschappina, Santa Maria in Calanca, Buseno, Ferrera,
  Casti-Wergenstein, Mathon, Rongellen, Lohn (GR).
- **What was tried for the largest communes**: the commune's own site (home page, sitemap, `/wasser`,
  `/wasserversorgung`, `/betriebe/wasser`, `/gemeindebetriebe/...`, `/trinkwasser`, ~40 paths per commune), the
  utility site, trinkwasser.ch and the cantonal pages. Many Bündner commune sites do not answer this machine at all
  (Chur, Davos, Domat/Ems, Klosters, Arosa, Maienfeld, Malans, Samedan, Untervaz, Felsberg, Schiers …); those were
  read through the `r.jina.ai` text reader, and the CSV notes say so where it matters. `www.gemeinde-andeer.ch`
  timed out entirely.
- **The cantonal geoportal is not usable as a register.** Its "Grundwasserfassungen und Quellen" layer is a point
  layer of intakes (and the map app is JavaScript-only); the canton publishes no per-commune origin table, and
  opendata.swiss has no Graubünden drinking-water dataset (the only "Trinkwasser" hit from the Standeskanzlei is a
  2021 federal vote). See `CH/leads.md`.

## Reuse terms

Recorded in `data/search/CH/reuse.csv` (33 rows appended for this canton):

| `reuse` | `found` rows |
|---|---|
| `not allowed` | 21 (17 trinkwasser.ch rows; Roveredo, Vaz/Obervaz, Zizers, Fläsch) |
| `not checked` | 17 |
| `not stated` | 11 |

`not allowed` sources: **trinkwasser.ch (SVGW)** — Impressum "Urheberrechte … Alle weiteren Rechte bleiben
vorbehalten"; **Kanton Graubünden (gr.ch)** — "Der gesamte Inhalt dieser Website ist urheberrechtlich geschützt (alle
Rechte vorbehalten)"; **Gemeinde Zizers** and **Gemeinde Vaz/Obervaz** — the Impressum assigns all rights exclusively
to the commune/operator; **Gemeinde Fläsch** — copyright in all contents lies with the commune; **Comune di
Roveredo** — "© tutti i diritti riservati". Nothing was dropped because of its terms.

## Warnings for the merge

1. **Three trinkwasser.ch points are misplaced and produce wrong values in `data/places_ch_communes.csv`.** The layer
   places a supply area in the commune that contains its point, and three areas sit in the wrong canton:
   - **Vals** is typed `Surface water` from "Zweckverband Wasserversorgung Region Kreuzlingen" (TG) — 100 % lake
     water, a Thurgau supply. Vals' own statement ("Vals bezieht sein Trinkwasser aus lokalen Bergquellen") is used
     here instead.
   - **Surses** is typed `Groundwater` from "TB St. Margrethen" (SG), a St. Gallen utility. The commune's own 2025
     sheet ("Herkunft des Wassers: 100 % Quellwasser") is used instead.
   - **Celerina/Schlarigna** is typed `Mixed` from a reading whose shares add up to 5 %.
   `scripts/build_ch.py` has no filter for these; other cantons may be affected by the same three areas.
2. **`current_category`/`current_value_type`** are copied from `data/places_ch_communes.csv` where a Graubünden
   commune is already there (21 communes). Those values were not re-researched; where the file now carries its own
   commune statement (Vals, Surses), the note says that the old value was not used.
3. **Two `found` rows rest on an intake list, not on a share**: Vaz/Obervaz (about 45 communal springs in the
   protection-zone report) and Roveredo (the aqueduct's springs in a municipal message). Both are `confidence=medium`
   and say so in `notes`. Every listed intake is a spring, so the *kind* is unambiguous even without volumes.
4. **Bever** is `Groundwater` although one hamlet (Spinas) takes brook water: the main settlement uses a well field
   and springs, the two networks are separate, and no share is published (medium confidence, explained in `notes`).
5. **LAU 2021 is not today's commune list.** 105 LAU units with a population; the canton's own list of 14.09.2026 has
   100 political communes (several mergers since 2021, e.g. Muntogna da Schons appears in the cantonal list but is not
   a separate LAU 2021 unit here). Rows keep the LAU 2021 code, which is what the map joins on.
6. **`population`** is GISCO LAU 2021 `POP_2021`, not a current figure.
7. **No water body column is filled**: there is no `Surface water`, `Bank filtration` or `Mixed` found row in this
   file, so `water_body`, `water_body_lat` and `water_body_lon` are empty everywhere. The Graubünden lake-shore
   communes that might plausibly take lake water (none found) are all typed from their own statements.
8. **Reuse terms of 17 commune sites are `not checked`**, not because they allow reuse but because their Impressum
   did not load from this machine within the time box. They are listed in `reuse.csv` with that verdict.

## Reproducing

```bash
python data/search/CH_GR/build_municipalities.py   # needs the LAU 2021 shapefile in the main checkout
python data/search/CH_GR/commune_sites.py         # official commune -> website table (/tmp/opencode)
python data/search/CH_GR/scan_gr.py --limit 40    # discovery: opens each commune site and prints origin sentences
python data/search/CH_GR/probe_paths.py           # tries ~40 water-page paths per commune
python data/search/CH_GR/build_csv.py             # needs data/raw/ch_trinkwasser/karte.html (build_ch.py's download)
python data/search/validate_countries.py --require-leads CH_GR
```

`scan_gr.py` and `probe_paths.py` are discovery helpers (read-only, nothing written); every sentence that reached
`CH_GR.csv` was re-opened and quoted by hand. No downloaded page, PDF or spreadsheet is committed.
