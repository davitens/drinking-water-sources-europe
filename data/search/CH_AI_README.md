# Kanton Appenzell Innerrhoden (CH-AI): drinking-water source search

Appenzell Innerrhoden is the smallest canton and the easiest Swiss one to type: **five public water supplies serve
the five Bezirke, and all five publish their origin jointly once a year.** The cantonal page names the supply of every
Bezirk, and the joint *Trinkwasser-Information Appenzell Innerrhoden* prints one column per supply with the share of
treated spring water, groundwater and lake water. All six GISCO LAU units resolve to groundwater.

`data/search/CH_AI.csv` has one row per Innerrhoden municipality: **6 rows** (GISCO LAU 2021, built by spatial join;
see `CH_AI/municipalities.csv`). Population 16,128.

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 6 | 16,128 (100%) |
| `needs check` | 0 | 0 |
| `no source found` | 0 | 0 |
| **total** | **6** | **16,128** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 6 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 4 |
| medium | 2 |
| low | 0 |

**Every unit is Groundwater, and that is what the canton's own supplies report.** Four of the five supplies are 82–100%
groundwater (springs plus well fields); the fifth, Oberegg, is 94% spring water and 6% lake water bought from the
St. Gallen supply of Thal. Springs count as groundwater, so no row is `Mixed` and no row is `Surface water`.

| Bezirk (LAU 2021) | Supply | Origin 2025 |
|---|---|---|
| Appenzell | Energie- und Wasserversorgung Appenzell (EWA) | spring 90%, groundwater 10% |
| Rüte | Wasserkorporation Rüte (+ EWA in parts) | spring 67%, groundwater 33% |
| Schwende | Wasserkorporation Rüte (+ EWA in parts) | spring 67%, groundwater 33% |
| Schlatt-Haslen | WV Haslen-Enggenhütten (buys from WK Rüte) + WK Rüte | spring 67%, groundwater 33% |
| Gonten | Wasserkorporation Gonten | spring 18%, groundwater 82% |
| Oberegg | Wasserversorgung Oberegg | spring 94%, lake water 6% |

## Datasets and pages used

| Source | URL | What it gave | Rows |
|---|---|---|---|
| trinkwasser.ch (SVGW) — AI supply areas | https://trinkwasser.ch/karte | Only four markers inside the six units: **WV Appenzell** and the three Oberegg areas (St. Anton, Dorf, Blatten-Büriswilen). The two readings already in `data/places_ch_communes.csv` (Appenzell, Oberegg) were kept, not re-researched. | 2 |
| Trinkwasser-Information Appenzell Innerrhoden 2025 (joint consumer information of the five supplies, PDF) | https://publisher-ai.webcloud7.ch/feuerschaugemeinde/wasserversorgung/wasserqualitaet/downloads/berich2018.pdf/@@download/file/2025_Trinkwasserinformation_AI.pdf | The `Wassergewinnung` table: treated spring water 90 / 67 / 67 / 18 / 94%, groundwater 10 / 33 / 33 / 82 / –%, lake water – / – / – / – / 6% for Appenzell, Rüte, Haslen-Enggenhütten, Gonten, Oberegg, plus the note that Haslen-Enggenhütten buys from WK Rüte and Oberegg's lake water from Thal. | 4 (confirmed 2) |
| Kanton Appenzell Innerrhoden — Wasserversorgung | https://www.ai.ch/themen/versorgung-entsorgung/wasserversorgung | Attributions: "Die Bezirke Appenzell, Schwende-Rüte, Schlatt-Haslen, Gonten und Oberegg werden durch fünf Wasserversorgungen mit Trink- und Brauchwasser versorgt", one link per utility. | attribution |
| Wasserkorporation Rüte — Wassergewinnung und -verteilung | https://schwende-ruete.ch/wkr | "13 Quellen aus dem Fähnerengebiet liefern 2/3 der erforderlichen Wassermenge … Das restliche Drittel stammt von der Grundwasserfassung Pfannenstiel in Brülisau"; serves parts of the former Bezirke Schwende, Rüte, Appenzell and Schlatt-Haslen. | 2 |
| Bezirk Gonten — Wasserversorgung | https://www.gonten.ch/bezirk/dienstleistungen/wasserversorgung | "Die Bevölkerung und die Betriebe von Gonten beziehen ihr Wasser zum grösseren Teil von der Grundwasserfassung Wees, zum kleineren Teil von verschiedenen Quellen." | 1 |
| Bezirk Schlatt-Haslen — Wasserversorgung Haslen-Enggenhütten | https://schlatt-haslen.ch/wasserversorgung | "Der Wasserversorgung Haslen-Enggenhütten sind rund 191 Liegenschaften angeschlossen. Das restliche Gebiet von Schlatt-Haslen wird durch die Wasserkooperation Rüte versorgt." | attribution |
| Bezirk Oberegg — Wasserversorgung | https://oberegg.ch/verwaltung/abteilungen-aemter/wasserversorgung.html/81/unit/7 | "Das Wasser wird, soweit möglich, aus bezirkseigenen Quellen beschafft. Zur Absicherung der Versorgung besteht ein Anschluss für Seewasserbezug über die Wasserversorgungskorporation Vorderland." | attribution |
| Energie- und Wasserversorgung Appenzell — Wasser | https://kanton.ai.ch/feuerschaugemeinde/wasserversorgung | "Die Versorgung der EWA umfasst unter anderem eine Quellwasserfassung, ein Grundwasserpumpwerk und drei Reservoirs." | attribution |

Cantonal background for the README, not for rows: the canton reported that its five public supplies delivered
**1.65 million m³ of drinking water in 2023** (media release of 22 March 2024,
https://publisher-ai.webcloud7.ch/feuerschaugemeinde/news/medienmitteilung/medienmitteilung/medieninformation-trinkwasserqualitaet-2023/@@download/file/Medieninformation%20Trinkwasserqualitaet%202023.pdf),
and the 2026 drought releases record that spring yields and groundwater levels fell far enough for the supplies to
switch off the public fountains (12 October 2026,
https://publisher-ai.webcloud7.ch/feuerschaugemeinde/news/medienmitteilung/medienmitteilung/20261012-medienmitteilung-wasserversorgungen-trockenheit.pdf/@@download/file/20261012_Medienmitteilung_WV_AI_Trockenheit.pdf).

## How the file was built

1. **Municipality list** (`CH_AI/build_municipalities.py`): the canton polygon from the official swisstopo layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (geo.admin.ch MapServer, EPSG:4326), joined to the GISCO LAU
   2021 CH polygons by **area overlap above 50%** measured in EPSG:2056. No unit lies between 20% and 90% overlap, so
   the cut is not delicate. 6 units, population 16,128 — the expected number of Innerrhoden municipalities.
2. **Leads first** (`CH/leads.md`, twelve new CH-AI rows): the cantonal water-supply page, the joint annual
   Trinkwasser-Information, the Amt für Umwelt, the Gewässerschutz section, the five utilities' own pages, the
   trinkwasser.ch map, opendata.swiss and the cantonal geoportal. Six of them were checked before the first
   municipality.
3. **Current values**: the two municipalities with a trinkwasser.ch reading already in `data/places_ch_communes.csv`
   (Appenzell, Oberegg) keep their `current_category`/`current_value_type`; the same category was written to
   `found_category`. **They were not re-researched** — the 2025 cantonal sheet was opened only to confirm the stored
   reading.
4. **Gap pass**, largest first, for the four remaining units (Rüte, Schwende, Oberegg already had one, Gonten and
   Schlatt-Haslen). The joint 2025 sheet types all four; the utilities' own pages were opened as a second statement
   and to fix the attribution.
5. `CH_AI/build_csv.py` writes the file from `CURRENT` (the two kept values) and `MANUAL` (the four searched
   municipalities) — never edit `CH_AI.csv` by hand.

## What was not searched, and why

Nothing is left blank. All six units are `found`; no municipality was marked `not searched (time box)`.

Two things are deliberately absent:

- **No water body.** No row is `Surface water`, `Bank filtration` or `Mixed`, so `water_body` is blank everywhere by
  the rule. Oberegg's 6% lake water is a minority share inside a `Groundwater` row and is named in the evidence, not
  in `water_body`.
- **No hamlet-level detail.** The Bezirke are the municipalities here, and the supplies publish one balance per
  supply, not per village. The two merged units (Schwende, Rüte) and Appenzell share the same two networks.

## Warnings for the merge

1. **Appenzell and Oberegg must not be overwritten by a lower-ranked source.** Both already have a trinkwasser.ch
   original in `data/places_ch_communes.csv`. The rows here keep that value and cite the canton's 2025 sheet, which
   states the same split (Appenzell 90/10 spring/ground; Oberegg 94% spring, 6% lake water bought from Thal).
2. **Six LAU units, five Bezirke today.** GISCO LAU 2021 still has **Schwende (CH3105)** and **Rüte (CH3103)** as
   separate units; the two Bezirke merged into **Schwende-Rüte** in 2022. Both rows are typed from the same two
   supplies (WK Rüte 67/33, EWA 90/10), both groundwater, but how much of the district each network serves is not
   published — hence `confidence=medium` for those two rows. The next LAU edition will merge them.
3. **The 2024 edition of the joint sheet has different shares.** The copy still linked on gonten.ch
   (`…/2024 Pressebericht Trinkwasserqualitaet.pdf`) gives Appenzell 97/3, Rüte 83/17, Haslen 70/30 and Oberegg 95/5.
   This file uses the **2025 edition** for every row; do not mix the two years.
4. **Oberegg is `Groundwater` although 6% of its water is lake water.** The majority (94%) is spring water; the lake
   share is the security connection to the Vorderland corporation / WV Thal. If the maintainer wants that connection
   recorded as a water body, it is the Bodensee (Lake Constance) — the sources name no intake point, so no
   coordinates were written.
5. **The joint sheet's URL is a Plone `@@download` link** on the EWA host (`publisher-ai.webcloud7.ch`). If it moves,
   the stable landing page is https://kanton.ai.ch/feuerschaugemeinde/wasserversorgung/wasserqualitaet. The same 2025
   document is also hosted by the Bezirk Schlatt-Haslen at
   https://schlatt-haslen.ch/files/01_bezirk/Download-Dokumente/Wasserversorgung/2025%20Pressebericht%20Trinkwasserqualitaet.pdf.
6. **`population` is GISCO LAU 2021 `POP_2021`**, not a current figure.
7. **Municipality names** are the LAU 2021 names (`Rüte`, `Schwende`), not today's `Schwende-Rüte`.
8. **oberegg.ch answers 403 to repeated requests from this machine.** The district's water page and its Impressum
   loaded once (the water page was read and quoted); afterwards both returned 403, and the text proxy timed out on the
   Impressum. The Oberegg row therefore rests on the cantonal sheet, with the district page as a second statement read
   once. Its `reuse` row is `not checked` for that reason.

## Reuse terms

| `reuse` | `found` rows |
|---|---|
| `not stated` | 3 |
| `not allowed` | 3 |
| `allowed with conditions` | 0 |
| `not checked` | 0 |
| **total** | **6** |

The three `not stated` rows rest on the joint **Trinkwasser-Information 2025** (the EWA host's Impressum gives an
address and CMS credits only; the PDF carries no licence line). The three `not allowed` rows are **Gonten** and
**Rüte/Schwende**: both Impressos reserve the copyright and require written consent for any reproduction. Two
supporting pages were recorded separately: the canton's Impressum is `not stated` (footer "© 2026 Appenzell
Innerrhoden"), and **Oberegg's Impressum could not be read** (`not checked` — 403 direct, 422 via the text proxy).
All eight source names are in `data/search/CH/reuse.csv`.

## Reproducing

```bash
python data/search/CH_AI/build_municipalities.py   # needs the LAU 2021 shapefile in the main checkout
python data/search/CH_AI/build_csv.py
python data/search/validate_countries.py --require-leads CH_AI
```

`CH_AI/getpage.py` opens a page directly or through the `r.jina.ai` text proxy and prints its text (`--main` keeps
the content block). `CH_AI/scan.py` lists the water pages of a municipal site. No downloaded page, PDF or
spreadsheet is committed.
