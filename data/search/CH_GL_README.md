# Kanton Glarus (CH-GL): drinking-water source search

Glarus has **three municipalities** — Glarus, Glarus Nord and Glarus Süd — and **no public register of
supply zones with their intakes**. The canton says so itself: drinking-water supply is the municipalities'
business ("Der Bereich der Trinkwasser- und Löschwasserversorgung liegt in der Zuständigkeit der Gemeinden
beziehungsweise der Wasserversorgungen"), and its own office only runs emergency supply and supervises the
protection zones. The cantonal geoportal publishes the *points* of the groundwater and spring catchments
(layer "Grundwasser- und Quellfassungen") — where water is abstracted, never who is supplied.

trinkwasser.ch, where Swiss utilities publish their shares voluntarily, covers **two** of the three
municipalities: 14 supply areas of "Wasserversorgung Glarus - Nord" and one of "Technische Betriebe Glarus".
**Glarus Süd has no area on the platform at all** — no reading, not even an empty one — so the third
municipality was searched separately and is typed from its own yearly consumer information.

`data/search/CH_GL.csv` has one row per Glarus municipality: **3 rows** (GISCO LAU 2021, built by spatial
join; see `CH_GL/municipalities.csv`). Population 40,590.

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 3 | 40,590 (100% of 40,590) |
| `needs check` | 0 | 0 |
| `no source found` | 0 | 0 |
| **total** | **3** | **40,590** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 3 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 3 |
| medium | 0 |
| low | 0 |

| Municipality | Population | Status | Category | Source |
|---|---|---|---|---|
| Glarus Nord | 18,626 | found | Groundwater | trinkwasser.ch reading (existing value, not re-researched) |
| Glarus | 12,511 | found | Groundwater | trinkwasser.ch reading (existing value, not re-researched) |
| Glarus Süd | 9,453 | found | Groundwater | the municipality's own Trinkwasserqualität 2024 sheet |

**Every `found` row is Groundwater, and that is not a shortcut.** The canton abstracts drinking water from
springs and from groundwater pumping works only: its WMS layer is called "Grundwasser- und Quellfassungen",
the cantonal protection-zone page speaks of "Trinkwasserfassungen (Quell- und Grundwasserfassungen) von
öffentlichem Interesse", and no source anywhere in the canton names a lake or river intake. Walensee,
Klöntalersee and Linth are not used for drinking water here. Every row quotes a statement anyway: the
supplier's own per-area split (spring + groundwater) for Glarus and Glarus Nord, and the two groundwater
pumping works plus spring water for Glarus Süd.

## Datasets and pages used

| Source | URL | What it gave | Rows |
|---|---|---|---|
| trinkwasser.ch (SVGW) map and area pages | https://trinkwasser.ch/de/karte | Per supply area the supplier's own split (spring / ground / lake / bought in). 15 areas fall in the canton. Every area is groundwater (spring 60–100%, ground 0–40%, lake 0%, bought in 0–2%). | 2 |
| trinkwasser.ch — Wasserversorgung Glarus - Nord, area Niederurnen | https://trinkwasser.ch/de/versorger/976/wasserversorgung-glarus-nord/2917/niederurnen | The area page's own wording: "Das Einzugsgebiet umfasst Niederurnen/ Ziegelbrücke und wird mit Quellwasser (Quelle Täli) und mit Grundwasser (GWPW Feld) versorgt." The Bilten page adds "über die Quellfassung ca. 60% (Hämmerliberg- Ussbühl) und über den Verbund Niederurnen ca. 40%". | 1 (Glarus Nord) |
| trinkwasser.ch — Technische Betriebe Glarus, area Gemeinde Glarus | https://trinkwasser.ch/de/versorger/681/technische-betriebe-glarus/3442/gemeinde-glarus | "Herkunft und Aufbereitung des Wassers: Quellwasser (90%) Grundwasser (10%)"; Einzugsgebiet 8750 Glarus, Riedern, 8754 Netstal, 8755 Ennenda. | 1 (Glarus) |
| Gemeinde Glarus Süd — *Information über die Trinkwasserqualität von Glarus Süd 2024* (PDF, 2 pp.) | https://www.glarus-sued.ch/public/upload/assets/59562/Information%20%C3%BCber%20die%20Trinkwasserqualit%C3%A4t%20von%20Glarus%20S%C3%BCd%202024.pdf?fp=1740032754075 | "Herkunft des Wassers: Das Trinkwasser stammt, nebst den Grundwasserpumpwerken Wyden in Schwanden und unterer Boden in Mitlödi, aus Quellwasser." Plus 120 samples in 2024, 20% untreated / 80% UV, and the hardness and nitrate table of all 24 supply zones. | 1 (Glarus Süd) |
| Gemeinde Glarus Süd — Abteilung Wasserversorgung | https://www.glarus-sued.ch/ansprechpartner/tiefbau-und-werke/abteilung-wasserversorgung.html/3757 | The four supply areas and their villages — Sernftal (Engi, Matt, Elm), Schwanden (Mitlödi, Sool, Schwändi, Schwanden, Nidfurn, Haslen, Leuggelbach), Grosstal (Luchsingen, Hätzingen, Diesbach, Betschwanden, Rüti, Linthal), Braunwald. Used to check that the 2024 sheet covers the whole municipality. | 0 (context) |

Cantonal leads (all documented in `data/search/CH/leads.md`, none with a per-municipality origin): the
Amt für Umweltschutz und Energie's "Trinkwasserversorgung in schweren Mangellagen" and
"Grundwasserschutz und -nutzung" pages, the KVU-Ost *GWP-Leitfaden 2017* (the joint eastern-Swiss guideline
that prescribes a water balance per supply — the reports themselves are not published), the cantonal WMS/WFS
(`https://wms.geo.gl.ch/`, 871 layers, of which the drinking-water-relevant ones are catchment points and
protection zones), opendata.swiss (18 Glarus datasets, no drinking-water origin), and the fact that Glarus'
drinking-water inspection is done by the **Veterinär- und Lebensmittelamt Graubünden** (VLA), which publishes
the duty behind the Glarus Süd sheet but no data.

## How the file was built

1. **Municipality list** (`CH_GL/build_municipalities.py`): the Glarus canton polygon from the official
   swisstopo layer `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (geo.admin.ch MapServer,
   `searchText=GL`, EPSG:4326), joined to the GISCO LAU 2021 CH polygons by **area overlap above 50%**
   measured in EPSG:2056. No unit sits between 20% and 90% overlap, so the cut is not delicate. Three units,
   population 40,590.
2. **Region-wide pass** (`CH_GL/build_csv.py`): every trinkwasser.ch supply area whose point falls inside a
   Glarus LAU polygon, with the newest reading that has a complete split. 15 areas; 14 in Glarus Nord, 1 in
   Glarus, none in Glarus Süd. Rows added this way start with `region-wide:` in `notes`. Both municipalities
   already had the same value in `data/places_ch_communes.csv`, and those values were **not re-researched**:
   they are recorded in `current_category`/`current_value_type` and the same category is written to
   `found_category`.
3. **Gap pass — one municipality.** Glarus Süd (9,453 people, 23% of the canton): the municipality's site
   (gl.ch, glarus-sued.ch and glarus.ch all answer 403 to this machine and were read through the `r.jina.ai`
   text proxy), its navigation, the Abteilung Wasserversorgung page, and the Online-Schalter of Tiefbau und
   Werke, where the yearly Trinkwasserqualität sheet is filed as product 576. The 2024 edition is the newest
   one there on 2026-12-10.

`CH_GL/getpage.py` is the helper (direct request, else the text proxy, with retries, because these sites
answer "403 – Zugriff verweigert" to this machine and the proxy occasionally times out). Nothing is
committed from the downloads.

## What was not searched, and why

Nothing: all three municipalities have a value, so the file is complete and the sourced population is 100%.
Two limits are worth knowing:

- **Glarus and Glarus Nord were not re-researched** (they already had an original trinkwasser.ch value). Their
  rows are the platform's readings, not a fresh municipal statement. The supplier's own area-page wording was
  read as a cross-check and agrees (spring + groundwater, no lake water).
- **Glarus Süd rests on one document**, the municipality's 2024 consumer information. It covers the whole
  municipality and names the intakes, but it is not repeated per supply zone, and no newer edition is
  published. The two groundwater pumping works (Wyden, Unterer Boden) and the springs are not quantified
  against each other — which does not matter here, because both count as groundwater.

## Warnings for the merge

1. **`current_category` is preserved.** Glarus and Glarus Nord already had a trinkwasser.ch value in
   `data/places_ch_communes.csv` (`Groundwater`, type `original`); the same category is in `found_category` and
   the old value in `current_category`/`current_value_type`. They were not re-researched.
2. **The two `source_url`s in `places_ch_communes.csv` are truncated and answer 404.** For CH1630 and CH1632
   the file carries `.../wasserversorgung-glarus-nord/2917` and `.../technische-betriebe-glarus/3442`, while
   trinkwasser.ch needs the slug after the id
   (`.../2917/niederurnen`, `.../3442/gemeinde-glarus`). This file carries the full addresses; the category is
   the same in both files, so nothing on the map changes. A `scripts/build_ch.py` follow-up would fix the platform
   URLs for every canton, not only Glarus.
3. **Glarus Süd is absent from trinkwasser.ch.** The platform has 15 Glarus areas and none for the
   municipality that holds 23% of the canton's population. Any coverage figure read off the platform
   understates Glarus.
4. **One `not allowed` source.** Glarus Süd's Impressum reserves copyright; the row is kept anyway
   (`CONTRIBUTING.md`, "Reuse terms"), the maintainer decides what goes into the public release.
5. **No `water_body` anywhere.** All three rows are Groundwater, so no water-body follow-up arises from this
   file, and none of the 82 CH rows in `data/water_body_gaps.csv` comes from Glarus.
6. **`population`** is GISCO LAU 2021 `POP_2021`, not a current figure.
7. **`lau_id`s do not encode the canton** (`CH1630`, `CH1631`, `CH1632`): they come from the spatial join, not
   from a range.
8. **Cantonal aggregate for the README, not for a row:** the canton publishes no share of groundwater in its
   drinking water, only the statement that public drinking-water catchments are spring and groundwater
   catchments. The federal 80% groundwater / 20% lake figure in `scripts/build_national_average.py` is a national
   average and is not used here.

## Reuse terms

| `reuse` | `found` rows |
|---|---|
| `allowed with conditions` (trinkwasser.ch, attribution) | 2 |
| `not allowed` (Gemeinde Glarus Süd) | 1 |
| **total** | **3** |

The `not allowed` source is **Gemeinde Glarus Süd — Information über die Trinkwasserqualität von Glarus Süd
2024**: its Impressum reserves copyright ("Jede vom Urheberrechtsgesetz nicht zugelassene Verwendung bedarf
vorheriger schriftlicher Zustimmung Die Gemeinde Glarus Süd") and allows printing and downloading for
personal, private, non-commercial use only. The two `allowed with conditions` rows rest on trinkwasser.ch,
whose Impressum allows citing the documents and the website provided the source is correctly cited, with all
other rights reserved; the percentages there are entered by the suppliers themselves. Both rows are in
`data/search/CH/reuse.csv`.

## Reproducing

```bash
python data/search/CH_GL/build_municipalities.py   # needs the LAU 2021 shapefile in the main checkout
python data/search/CH_GL/build_csv.py              # needs data/raw/ch_trinkwasser/karte.html (build_ch.py's download)
python data/search/validate_countries.py --require-leads CH_GL
```

`CH_GL/getpage.py` opens a page directly or through the `r.jina.ai` text proxy. No downloaded page, PDF or
spreadsheet is committed.
