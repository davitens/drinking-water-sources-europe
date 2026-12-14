# Kanton Schaffhausen (CH-SH): drinking-water source search

Schaffhausen has **no register of supply zones with their intakes**. The canton's own web offer has no
per-municipality origin page (the sitemap's 644 addresses contain no "Trinkwasser" or "Wasserversorgung" page;
the Tiefbau/Gewässer department publishes protection zones and watercourse material, the Amt für Geoinformation
a map portal), and trinkwasser.ch — where Swiss utilities publish their shares voluntarily — carries only **6
supply areas inside the 26 municipalities**. What is left is the ordinary gap pass: each municipality's own
water page, and above all the yearly **Trinkwasser-Information** that most utilities publish as a PDF.

`data/search/CH_SH.csv` has one row per Schaffhausen municipality: **26 rows** (GISCO LAU 2021, built by spatial
join; see `CH_SH/municipalities.csv`). Population 82,348.

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 17 | 66,262 (80.5% of 82,348) |
| `needs check` | 0 | 0 |
| `no source found` | 9 | 16,086 (19.5%) |
| **total** | **26** | **82,348** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 17 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 11 |
| medium | 2 |
| low | 4 |

**Every `found` row is Groundwater.** That is not a shortcut: each row quotes a statement, and every statement
names wells, groundwater pumping works or springs — a groundwater catchment (Hallau "Grundwasserfassung
Wunderklingen"), two groundwater pumping works (Neunkirch, Gächlingen "Grundwasserpumpwerke «Chrummen Lande» und
«Erlen»"), spring water (Beringen "aus Quellwasser gewonnen"), groundwater plus spring (Ramsen "Grund-und
Quellwasser"), three groundwater works plus spring inflow (Schaffhausen), or an association that extracts
groundwater (Grundwassergewinnung Stadtforen). No lake or river intake is named anywhere in the canton: the
Rhine and Lake Constance are not used for drinking water in Schaffhausen.

## Datasets and pages used

| Source | URL | What it gave | Rows |
|---|---|---|---|
| trinkwasser.ch (SVGW) map and supplier pages | https://trinkwasser.ch/karte | Per supply area the supplier's own split (spring / ground / lake / bought in). Only 6 areas fall in the canton: Dörflingen, Löhningen, the RWV Reiat area (Lohn/Stetten/Büttenhardt), Thayngen/Reiat, Schleitheim, Stein am Rhein. All groundwater (98–100%). | 6 |
| Zweckverband Wasserversorgung Neunkirch – Gächlingen, Trinkwasser-Information 2026 | https://www.neunkirch.ch/public/upload/assets/3927/Information%20Bev%C3%B6lkerung%202026.pdf?fp=1 | "Herkunft des Wassers: 100 % aus den Grundwasserpumpwerken «Chrummen Lande» und «Erlen»", with the delivered volumes per member (Neunkirch 289,700 m³, Gächlingen 114,200 m³ in 2025). | 2 |
| Stadt Schaffhausen — Verwaltungsbericht 2017, water chapter of the Städtische Werke | https://www.stadt-schaffhausen.ch/_rte/dokument/5042593 | The city's yearly water balance: 4,027,421 m³ pumped from the groundwater works Rheinhalde, Warthau and Engestieg plus 69,965 m³ (Schaffhausen) and 59,282 m³ (Hemmental) of spring inflow, total 4,156,668 m³ — about 97% groundwater, 3% spring water. | 1 |
| Gemeinde Beringen — "Beringer Trinkwasser April 2026" | https://www.beringen.ch/uploads/files/pdf/Beringen%20Online/Dokumente/Tiefbau%20Dokumente/Beringer%20Trinkwasser%20April%202026.pdf | "Das Beringer Trinkwasser wird aus Quellwasser gewonnen"; catchments "Fassung Tal" and "Chääsergasse / Röhrenhalde". | 1 |
| Gemeinde Hallau — Wasserversorgung | https://hallau.ch/CMS/Webseite/x-22216305-DE.html | "Für den täglichen Wasserbedarf betreiben wir eine Grundwasserfassung in Hallau … Grundwasserschutzzone Wunderklingen". | 1 |
| Gemeinde Ramsen — Wasserversorgung | https://www.ramsen.ch/_rte/dienst/30281 | "setzt sich aus naturbelassenem Grund-und Quellwasser zusammen", two reservoirs, 38.7 °fH. | 1 |
| Gemeinde Hemishofen — "Unser Trinkwasser braucht Schutz" | https://www.hemishofen.ch/unser-trinkwasser-braucht-schutz/ | The Seewadel groundwater catchment is nitrate-loaded and out of service; the village depends on the Bruderhansenmoos **spring** on German territory. | 1 |
| Grundwassergewinnung Stadtforen (GWS) — association page hosted by Gemeinde Eglisau | https://www.eglisau.ch/de/politik-behoerden/ueberkommunale-zusammenarbeit/grundwassergewinnung-stadtforen/ | Eight member municipalities, among them **Buchberg and Rüdlingen** (SH); the association "bezweckt die Sicherstellung der Wasserbeschaffung für die angeschlossenen Gemeinden" and extracts groundwater. | 2 (utility-level) |
| RWV Reiat Wasserversorgung Lohn Stetten Büttenhardt — trinkwasser.ch supply area | https://trinkwasser.ch/de/versorger/910/rwv-reiat-wasserversorgung-lohn-stetten-buttenhardt/2795/rwv-reiat-wasserversorgung-lohn-stetten-buttenhardt | Area named after the three municipalities; 2025 reading Grundwasser 98%, zugekauft 2%. | 2 (utility-level) |

## How the file was built

1. **Municipality list** (`CH_SH/build_municipalities.py`): the Schaffhausen canton polygon from the official
   swisstopo layer `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (geo.admin.ch MapServer, EPSG:4326),
   joined to the GISCO LAU 2021 CH polygons by **area overlap above 50%** measured in EPSG:2056. No unit sits
   between 20% and 90% overlap, so the cut is not delicate. 26 units, population 82,348.
2. **Region-wide pass** (`CH_SH/build_csv.py`): every trinkwasser.ch supply area whose point falls inside a
   Schaffhausen LAU polygon, with the newest reading that has a complete split. A kind above 50% wins; spring
   and groundwater both count as Groundwater. Rows added this way start with `region-wide:` in `notes`.
3. **Municipality- and utility-level statements** in `MANUAL`: the Zweckverband Neunkirch–Gächlingen sheet, the
   city's water balance, the consumer PDFs of Beringen and Hallau, the pages of Ramsen and Hemishofen, and the
   two associations that name the municipalities they serve (GWS, RWV Reiat), the latter two with
   `confidence=low` and "utility-level" in `notes`.
4. **Gap pass** for what remained, five municipalities at a time, largest first. `CH_SH/getpage.py`,
   `CH_SH/findpages.py` and `CH_SH/scan.py` are the helpers: most Schaffhausen municipal sites run on the i-web
   CMS, whose page bodies are rendered in the browser, so pages were read through the `r.jina.ai` text proxy and
   the navigation's content ids (`/CMS/Webseite/x-<id>-DE.html`) were used to find the water page.

## What was not searched, and why

The nine `no source found` rows are documented negatives, each with what was opened:

| Municipality | Population | What was checked |
|---|---|---|
| Neuhausen am Rheinfall | 10,467 | The whole 117-page sitemap, /technische_betriebe, /downloads, the Werkreferat page: no water page, no separate utility site (wvn.ch, wasserversorgung-neuhausen.ch do not resolve), no area on trinkwasser.ch. |
| Wilchingen | 1,740 | Navigation and the "Erneuerung Wasserversorgung" page: a building commission, fees and permits; no origin, no Trinkwasser-Information. |
| Siblingen | 880 | Water pages are connection permits and laboratory reports (chemistry only). |
| Merishausen | 856 | 77 content pages scanned for Wasser/Trinkwasser/Versorgung: no water page. |
| Trasadingen | 598 | Home and sitemap: no water page. |
| Beggingen | 463 | Home: no water page. |
| Oberhallau | 438 | Wasserreglement and water fee pages only. |
| Buch (SH) | 332 | Home and WordPress sitemap: no water page. |
| Bargen (SH) | 312 | 178 content pages scanned: no water page. |

**Neuhausen am Rheinfall is the one substantial gap (12.7% of the canton).** A start would be asking the
municipality or the "Städtische Werke Schaffhausen und Neuhausen" (the joint works named in a 2014 council
document) for their consumer information sheet; the utility has no website of its own.

No search engine was usable from this machine on 2026-12-10 (DuckDuckGo, Bing, Brave, Ecosia, Qwant and public
SearXNG instances all answered with anti-bot pages or unrelated results), so pages were found by navigation,
`sitemap.xml` and the i-web navigation JSON instead. That is why several small sites were not chased further.

## Warnings for the merge

1. **`current_category` is preserved.** Five municipalities already had a trinkwasser.ch value in
   `data/places_ch_communes.csv` (Löhningen, Büttenhardt, Thayngen, Schleitheim, Stein am Rhein); the same
   category was written to `found_category` and the old value kept in `current_category`/`current_value_type`.
   They were not re-researched.
2. **Four utility-level rows** (Lohn, Stetten for RWV Reiat; Buchberg, Rüdlingen for GWS) rest on the supplier
   naming the municipality as served, not on a measurement for it; `confidence=low`, "utility-level" in `notes`.
3. **Schaffhausen city rests on the 2017 water balance.** Newer editions of the Verwaltungsbericht are published
   as split partial PDFs that were not opened in the time box. The category does not depend on the year: all
   three works are groundwater pumping works and the remainder is spring inflow.
4. **Hemishofen's active source is a spring on German territory** (Bruderhansenmoos), because its own Seewadel
   groundwater catchment is nitrate-loaded and out of service. Groundwater by the project's rule, but the intake
   is not in Switzerland.
5. **Dörflingen's reading is from 2022** (the only trinkwasser.ch reading in the canton older than 2025); it is
   still 100% groundwater, and the page shows no newer measurement.
6. **No `water_body` anywhere.** All rows are Groundwater, so no water-body follow-up arises from this file.
7. **`population`** is GISCO LAU 2021 `POP_2021`, not a current figure.
8. **Municipality names** are the LAU 2021 names, including the disambiguating suffixes (`Stetten (SH)`,
   `Lohn (SH)`, `Buch (SH)`, `Bargen (SH)`).
9. **The city site and Neuhausen's site do not answer a direct request from this machine** (195.65.10.x); the
   city pages and PDFs were read through the `r.jina.ai` text proxy, which renders the i-web page bodies. All
   quotes were read there, not from a search snippet.

## Reuse terms

| `reuse` | `found` rows |
|---|---|
| `allowed with conditions` (trinkwasser.ch, attribution) | 8 |
| `not stated` | 8 |
| `not checked` | 1 |
| **total** | **17** |

There is **no `not allowed`** source in this file. The eight `allowed with conditions` rows rest on trinkwasser.ch
(6 rows, its Impressum allows citing with correct attribution, all other rights reserved) and on the RWV Reiat
supply-area page on the same platform (2 rows). The eight `not stated` rows are the municipality PDFs/pages of
Neunkirch–Gächlingen, Beringen, Hallau, Ramsen, Hemishofen and the GWS page of Eglisau; their addresses have no
copyright or licence statement. The `not checked` row is the city of Schaffhausen's Verwaltungsbericht: the city's
legal-notice page could not be opened from this machine. All nine sources are in `data/search/CH/reuse.csv`.

## Reproducing

```bash
python data/search/CH_SH/build_municipalities.py   # needs the LAU 2021 shapefile in the main checkout
python data/search/CH_SH/build_csv.py              # needs data/raw/ch_trinkwasser/karte.html (build_ch.py's download)
python data/search/validate_countries.py --require-leads CH_SH
```

`CH_SH/getpage.py` (open a page, direct or through the text proxy), `CH_SH/findpages.py` (list the water pages of
an i-web CMS site from its navigation JSON) and `CH_SH/scan.py` (scan a site for origin keywords). No downloaded
page, PDF or spreadsheet is committed.
