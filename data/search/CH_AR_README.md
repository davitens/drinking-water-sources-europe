# Kanton Appenzell Ausserrhoden (CH-AR): drinking-water source search

Appenzell Ausserrhoden has **no cantonal register of supply zones with their intakes**, and the canton says so
itself: "Als einer von wenigen Kantonen kennt der Kanton Appenzell Ausserrhoden keine kantonale Gesetzgebung zur
Versorgung der Bevölkerung mit Trink- und Brauchwasser" — as one of few cantons it has no cantonal legislation on
supplying drinking and process water, so the duty sits with each municipality (`Gemeindegesetz` art. 2, `Baugesetz`
art. 57). The Amt für Umwelt supervises, but its pages, its geoportal and the Swiss open-data catalogue carry no
per-municipality origin; the per-utility survey that would (the Ostschweizer Kennzahlenvergleich on
`waterstatistic.ch`) is password-protected.

`data/search/CH_AR.csv` has one row per Ausserrhoden municipality: **20 rows** (GISCO LAU 2021, built by spatial
join; see `CH_AR/municipalities.csv`). Population 55,445.

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 15 | 50,145 (90.4% of 55,445) |
| `needs check` | 3 | 4,068 (7.3%) |
| `no source found` | 2 | 1,232 (2.2%) |
| **total** | **20** | **55,445** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 14 |
| Mixed | 1 |
| Surface water | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 10 |
| medium | 4 |
| low | 1 |

**Fourteen of the fifteen `found` rows are Groundwater, and that matches the canton's own description.** The Amt für
Umwelt writes: "Die Grundwassernutzung aus Quellen ist im Kanton Appenzell Ausserrhoden die wichtigste
Trinkwasserressource. Untergeordnet werden vorhandene Lockergesteinsgrundwasserleiter, Grundwasser aus dem Rhein- und
dem Neckertal sowie Seewasser für die Versorgung der Bevölkerung mit Trinkwasser genutzt" — spring water is the most
important drinking-water resource, with unconsolidated-rock aquifers, groundwater from the Rhine and Neckertal valleys
and lake water used to a lesser degree. Every row still quotes its own source: a utility balance (Wolfhalden 83%
spring), a share table (Schwellbrunn 55/45 spring/ground), a spring+well statement (Bühler 68/32, Waldstatt 70/25,
Trogen "for the most part … own springs"), or the cantonal decision that names the works.

The one `Mixed` row is **Teufen**: the platform records spring 50% and 49% bought in, so no kind reaches a majority as
recorded (see warning 1). The lake water in the canton is Lake Constance (Bodensee), bought from the St. Gallen
corporations — RWSG, the Vorderland corporation and the Rorschach/WV Thal supplies.

## Datasets and pages used

| Source | URL | What it gave | Rows |
|---|---|---|---|
| trinkwasser.ch (SVGW) — the AR supply areas | https://trinkwasser.ch/karte | Eight areas with a reading fall inside the 20 municipalities (Gais, Heiden, Herisau, Lutzenberg ×2, Speicher, Teufen, Trogen, Walzenhausen). The six municipality readings already in `data/places_ch_communes.csv` were kept, not re-researched. | 6 |
| Gemeinde Herisau — "Wasser kommt bald nicht mehr vom Bodensee" | https://www.herisau.ch/_rte/information/3058366 | The town ends its Lake Constance intake and goes "back to its own water resources"; lake water is only the emergency leg. | 1 |
| Gemeinde Wolfhalden — Wasserversorgung, Bericht 2025 | https://www.wolfhalden.ch/public/upload/assets/2025/Wasserversorgung_Info%20Bev%C3%B6lkerung%20Bericht%202025_23.04.2026.pdf?fp=1 | Per-production volumes: lake water from the Vorderland corporation 19,712 m³ (17%), Najenriet springs 44,932 m³ (38%), Wässeren springs 55,012 m³ (45%). | 1 |
| Gemeinde Bühler — Wasserversorgung | https://www.buehlerar.ch/politik-verwaltung/verwaltung/aemter/wasserversorgung.html/208 | Springs in six areas cover "ca. 68% des Eigenverbrauches", the Hermoos groundwater "die restlichen 32%". | 1 |
| Ortskorporation Waldstatt — Wasserversorgung | https://ortskorporation.ch/ | "Das Wasser stammt zu 70% aus eigenen Quellen und ca. 25% aus Grundwasser von Urnäsch. Rund 5% wird von Herisau bezogen." | 1 |
| Gemeinde Trogen — Versorgung | https://www.trogen.ch/verwaltung/versorgung.html/124 | "Die Wasserbeschaffung erfolgt zum grössten Teil aus ca. 30 eigenen Quellen", plus stream intakes in dry spells. | 1 |
| Gemeinde Schwellbrunn — Wasserversorgungskommission | https://www.schwellbrunn.ch/kommissionen/17980 | Two own spring areas + the Beldschwendi groundwater pumping station; balance table "Quellwasser ca. 55% / Grundwasser ca. 45%". | 1 |
| appenzell24.ch — "Altes Reservoir genügt nicht mehr" | https://appenzell24.ch/news/altes-reservoir-genuegt-nicht-mehr/ | The Hinterland reservoir "is fed by five groundwater wells and by the Tüfenberg springs". | 1 |
| Regierungsrat AR — Grundwasserschutzzonen Möser, Hundwil | https://oereblex.ar.ch/api/attachments/1562 | The Stein supply's Möser springs cover "rund 50% des Wasserbedarfes der Gemeinde Stein"; the rest comes from the Hinterland corporation. | 1 |
| Regierungsrat AR — Grundwasserschutzzonen Tüfenberg und Füliweid | https://oereblex.ar.ch/api/attachments/998 | Names the Hinterland corporation's members (Urnäsch, **Hundwil**, Stein) and its wells in the Urnäsch valley floor. | 1 (utility-level) |
| nau.ch — "Wald AR: 4,7 Millionen Liter Wasser aus dem Bodensee bezogen" | https://www.nau.ch/ort/appenzell/wald-ar-47-millionen-liter-wasser-aus-dem-bodensee-bezogen-67213790 | Wald was "zu 100%" dependent on its own spring catchments until the Vorderland connection opened in April 2026; 4,709 m³ bought since. | 1 |
| Regierungsrat AR — Grundwasserschutzzonen Gigeren-Gupfloch | https://oereblex.ar.ch/api/attachments/1164 | Rehetobel's and Grub's own spring groups (Gigeren-Gupfloch ~25,000 m³/yr; Kaien) — without a share. | 2 (`needs check`) |
| trinkwasser.ch — Lutzenberg areas | https://trinkwasser.ch/de/versorger/1632/wasserversorgung-lutzenberg/3901/default | Haufen-Brenden 33/29/36 spring/ground/lake + 65% bought in; Wienacht-Tobel 100% lake water from Rorschach. | 1 (`needs check`) |

Cantonal figures for the README, not for rows: the Amt für Umwelt's "Rund 80% der öffentlichen Wasserversorgung werden
aus Grundwasser (inklusive Quellen) gedeckt" (Swiss figure) and the sentence quoted above on AR's spring dominance
(https://ar.ch/verwaltung/departement-bau-und-volkswirtschaft/amt-fuer-umwelt/gewaesserschutz/grundwasser/).

## How the file was built

1. **Municipality list** (`CH_AR/build_municipalities.py`): the canton polygon from the official swisstopo layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (geo.admin.ch MapServer, EPSG:4326), joined to the GISCO LAU
   2021 CH polygons by **area overlap above 50%** measured in EPSG:2056. **No unit sits between 20% and 90%
   overlap**, so the cut is not delicate. 20 units, population 55,445 — the expected number of Ausserrhoden
   municipalities.
2. **Leads first** (`CH/leads.md`, nine CH-AR rows): the cantonal office, its GWP/toolkit page (the survey is behind a
   password), its groundwater page, the PFAS/Trinkwasser page, opendata.swiss, two geoportal maps, the trinkwasser.ch
   supply areas and the Regierungsrat decisions. Six of the nine were checked before the first municipality.
3. **Current values**: the six municipalities with a trinkwasser.ch reading already in `data/places_ch_communes.csv`
   (Herisau, Gais, Speicher, Teufen, Heiden, Walzenhausen) keep their `current_category`/`current_value_type`; the
   same category was written to `found_category`. **They were not re-researched** (Herisau's news page was opened only
   as a second, independent statement).
4. **Gap pass**, largest first, with `CH_AR/getpage.py` (open a page directly or through the `r.jina.ai` text proxy) and
   `CH_AR/scan.py` (list a site's water pages). Most AR municipal sites do not answer this machine directly, so pages
   and PDFs were read through the proxy; the canton's gazette (`oereblex.ar.ch`) and ar.ch answer directly.
5. `CH_AR/build_csv.py` writes the file from `CURRENT` (the six kept values) and `MANUAL` (the fourteen searched
   municipalities) — never edit `CH_AR.csv` by hand.

## What was not searched, and why

| Municipality | Population | Status | What was checked |
|---|---|---|---|
| Reute (AR) | 704 | `no source found` | reute.ch "Wasserversorgung": water hardness (28 °fH) and the water warden's contact only; publications are the water regulation, a tariff sheet, a legionella leaflet and one laboratory report (chemistry only). No origin anywhere on the site. |
| Schönengrund | 528 | `no source found` | schoenengrund.ch does not answer this machine (TCP timeout, direct and through the text proxy); no other municipal page found. The only trace is Schwellbrunn's statement that it buys water from the Hydrantenkorporation Schönengrund — who supplies whom, not the origin. |

Three further municipalities are `needs check`, with a documented reason:

| Municipality | Population | What is missing |
|---|---|---|
| Rehetobel | 1,756 | The canton's 1998 decision documents the Gigeren-Gupfloch spring group (~25,000 m³/yr) but protects only "**ein Teil** des Grundwassers" of the supply; the rest of its sources and any share are not published, and the municipal site has no water page. |
| Lutzenberg | 1,299 | Two supply areas that contradict each other (one mixed spring/ground/lake, one 100% lake water from Rorschach), and the supplier's percentages add up to more than 100%, so neither reading types the municipality. The 2019 cantonal decision separately records that its own Ob der Bruggmühle / Gaismühle springs cover "ca. 40%" of demand. |
| Grub (AR) | 1,013 | Only the existence of its Kaien spring catchments is documented (in the neighbouring Rehetobel decision); no share, and www.grub.ch (own sitemap, 30 pages) has no water page. |

**Note on the four smallest entries:** Reute, Schönengrund, Grub and Lutzenberg are all members of the
Wasserversorgungskorporation Vorderland, whose other water is Lake Constance water, but neither the municipalities nor
the corporation publish a share, so nothing was inferred from the membership.

A general obstacle: **most Ausserrhoden municipal sites and several news sites do not answer this machine** (connection
timeouts or 403), so pages were read through the `r.jina.ai` text proxy. `appenzellerzeitung.ch` articles are paywalled
beyond the first lines and were therefore **not** used, even where the headline was informative.

## Warnings for the merge

1. **Teufen is recorded as `Mixed` although its own supplier's remarks point to groundwater.** trinkwasser.ch gives
   spring 50% and "Zugekauft" 49%; the supplier's note breaks that 49% into spring water from the Alpstein via the
   Regionalen Wasserversorgung Appenzell Mittelland (23.3%), Lake Constance water via the RWSG (16.4%), water from the
   Bühler supply (8.8%) and 0.7% via MS Schlössli. Read that way the mix is about 82% spring and 16% lake, i.e.
   **Groundwater**. The row keeps the pipeline's `Mixed` because the six current values were not to be re-researched;
   the maintainer may prefer to correct it.
2. **Trogen and Lutzenberg are missing from `data/places_ch_communes.csv` for a data-entry reason, not for want of a
   reading.** Trogen's 2025 reading is spring 80% / lake 20% but carries `bought_in: 1945` (percentages above 100), so
   `scripts/build_ch.py` classified it as unknown; Lutzenberg's two areas carry 65% and 100% bought in with totals above 100%.
   Trogen is typed here from its own website instead; Lutzenberg stays `needs check`.
3. **The `source_url`s in `data/places_ch_communes.csv` return 404.** `scripts/build_ch.py` writes
   `https://trinkwasser.ch/de/versorger/<supplier>/<slug>/<reading-id>`, but the working page is
   `…/<reading-id>/default` (checked for Gais, Speicher, Teufen, Heiden, Walzenhausen). The CSV here uses the working
   form. Herisau's reading page answers "Versorger konnte nicht gefunden werden" under both forms, so Herisau's row
   cites the town's own news page and the shares stay as stored in `places_ch_communes.csv`. This affects the whole
   Swiss file, not only AR.
4. **One utility-level row**: Hundwil rests on the cantonal decision that names it as a member of the
   Wasserversorgungskorporation Hinterland and on that corporation's wells and springs — `confidence=low`,
   "utility-level" in `notes`. No statement about Hundwil itself was found.
5. **Stein's main basis is a 2006 decision** (`rund 50%` own spring water), and its second half is the Hinterland
   corporation's groundwater. The kind does not depend on the year: the municipality's own Dorfbrunnen and Möser
   springs and the corporation's wells are all groundwater.
6. **Walzenhausen's water comes from wells in the neighbouring canton** (Gemeinschaftswasserversorgung
   St. Margrethen-Rheineck-Gaissau-Walzenhausen, Rhine foreland at St. Margrethen, SG), after PFAS was found in its own
   springs in March 2025.
7. **`water_body`**: only Teufen has one (`Bodensee (Lake Constance)`, the bought-in 16% lake share). No coordinates —
   the source names no intake point. No other found row is surface water, so no water-body follow-up arises.
8. **`population`** is GISCO LAU 2021 `POP_2021`, not a current figure.
9. **Municipality names** are the LAU 2021 names, including the disambiguating suffixes (`Teufen (AR)`, `Stein (AR)`,
   `Wald (AR)`, `Grub (AR)`, `Reute (AR)`).

## Reuse terms

| `reuse` | `found` rows |
|---|---|
| `not stated` | 7 |
| `allowed with conditions` (trinkwasser.ch, attribution) | 5 |
| `not allowed` | 2 |
| `not checked` | 1 |
| **total** | **15** |

Two `not allowed` sources: the **Gemeinde Herisau** Impressum ("written consent … must be obtained in advance for the
reproduction of any elements") and the **Gemeinde Wolfhalden** Impressum (all rights with the municipality, written
consent for reproduction). The seven `not stated` rows rest on the Bühler, Waldstatt, Schwellbrunn, appenzell24.ch and
nau.ch pages and on the canton's gazette decisions (the canton's Impressum asserts the copyright without granting any
reuse). The `not checked` row is Trogen, whose Impressum could not be opened (403 direct, 422 through the proxy). The
three `needs check` rows rest on trinkwasser.ch (`allowed with conditions`) and on the cantonal decisions
(`not stated`). All twelve source names are in `data/search/CH/reuse.csv`.

## Reproducing

```bash
python data/search/CH_AR/build_municipalities.py   # needs the LAU 2021 shapefile in the main checkout
python data/search/CH_AR/build_csv.py
python data/search/validate_countries.py --require-leads CH_AR
```

`CH_AR/getpage.py` opens a page directly or through the text proxy and prints its text (`--main` keeps the content
block). `CH_AR/scan.py` lists the water pages of a municipal site. No downloaded page, PDF or spreadsheet is committed.
