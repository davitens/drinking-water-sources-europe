# Kanton Obwalden (CH-OW): drinking-water source search

Obwalden is a **spring canton**: every one of its seven municipalities takes its drinking water from springs and
wells, and no public supply in the canton uses a lake or a river. The canton's own GIS publishes the spring and
groundwater catchments (Quell- and Grundwasserfassungen) and the protection zones, and the 2026 cantonal report on
drinking-water hydropower counts **37 water supplies** in the seven municipalities — 28 of them private
associations — so a "municipality" is usually several small networks rather than one.

`data/search/CH_OW.csv` has one row per Obwalden LAU 2021 unit: **7 rows**, all `found`. Swiss LAU ids do not
encode the canton, so the list was built with a spatial join of the GISCO LAU 2021 polygons with the swisstopo
cantonal boundary (`CH_OW/build_municipalities.py`); no unit sits near the 50 % cut. Two lake units
(Vierwaldstättersee (OW), Sarnersee) were dropped because they carry no population. Total population 37,930
(`POP_2021`).

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 7 | 37,930 (100 %) |
| `needs check` | 0 | 0 |
| `no source found` | 0 | 0 |
| **total** | **7** | **37,930** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 7 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 6 (Sarnen, Alpnach, Giswil, Engelberg, Lungern, Sachseln) |
| medium | 1 (Kerns) |
| low | 0 |

Population is GISCO `POP_2021`, as `data/search/lau_2021_list.csv` gives it. No row is Surface water, Bank
filtration or Mixed, so the three `water_body` columns are empty throughout.

## Datasets used

| Dataset | URL | What it gave | Rows |
|---|---|---|---|
| **Gemeinde Sarnen — Information über die Qualität und die Herkunft des Trinkwassers 2026** (PDF) | https://www.sarnen.ch/_docn/7042759/Information_2026.pdf | "Herkunft und Behandlung des Wassers in der gesamten Gemeinde Sarnen: 99 % Quellwasser … 1 % Grundwasser" — the whole municipality, spring + groundwater. | 1 |
| **Gemeinde Kerns — Wasserversorgung Kerns** | https://www.kerns.ch/uebersichtwasserversorgung | "Die Versorgung der Gebiete Kerns Dorf, Ämlischwand und Melchtal wird vollumfänglich durch Quellwasser sichergestellt"; the communal supply (about 4,900 of 6,295 inhabitants) and every named intake (Steiniquellen, Blüemlistalden, Fomatt, Heumattli, Feldli, Schwandholz) are springs. | 1 |
| **Gemeinde Alpnach — Wasser, allgemeine Informationen (Trinkwasserqualität 2025)** | https://www.alpnach.ch/dienstleistungen/16147 | "Herkunft des Wassers: 51 % des Trinkwassers aus der Quelle Heiti, 49 % der Trinkwassers aus der Grundwasserfassung Feld (Artesischer Brunnen)". | 1 |
| **trinkwasser.ch (SVGW) — Wasserversorgung Giswil, supply area Dorf Giswil/Grossteil/Kleinteil/Mörlialp** | https://trinkwasser.ch/de/versorger/651/wasserversorgung-giswil/2929/dorf-giswilgrossteilkleinteilmorlialp | "Quellwasser (100%)" for the 2025 reading, catchment "Kleinteiler- u. Grossteilerberg". Not previously in `data/places_ch_communes.csv`. | 1 |
| **trinkwasser.ch (SVGW) — Wasserversorgung AG Engelberg, supply area Engelberg** | https://trinkwasser.ch/de/versorger/1138/wasserversorgung-ag-engelberg/3719/engelberg | 2026 reading spring 95 %, ground 5 %, lake 0 %, bought in 0 %. Already the value in `data/places_ch_communes.csv`. | 1 |
| **trinkwasser.ch (SVGW) — Wasserversorgung Sachseln, supply area Sachseln** | https://trinkwasser.ch/de/versorger/1118/wasserversorgung-sachseln/2927/sachseln | 2025 reading spring 80 %, ground 20 %; the supplier adds that ~80 % comes from the Mettental springs and 20 % from the Sarnen groundwater pumping station. Already the value in `data/places_ch_communes.csv`. | 1 |
| **trinkwasser.ch (SVGW) — Wasserversorgung Lungern-Obsee, supply area Schweiz** | https://trinkwasser.ch/de/versorger/686/wasserversorgung-lungern-obsee/2673/schweiz | 2024 reading spring 95 %, ground 5 %; the supplier: "Wir beziehen unser Wasser hauptsächlich aus dem Karstgebiet (Quellfassungen) um unsere Gumme". The other Lungern areas in the existing value are 100 % spring (Lungern Dorf, WV Bürglen/Kaiserstuhl). Already the value in `data/places_ch_communes.csv`. | 1 |
| **Kanton Obwalden — Potenzialabschätzung Trinkwasserkraftwerke (Amt für Raumentwicklung und Energie, 30.06.2026)** | https://www.ow.ch/_docn/452776/Potenzialabsch%C3%A4tzung_Trinkwasserkrafte_Obwalden.PDF | Structural reference only (no origin): Table 1 counts the supplies per municipality and the text names the special cases. Used in `notes`, not as a value. | 0 |

### How a row was read

1. A share above 50 % gives the kind. Springs and wells/boreholes are both **Groundwater**, so every Obwalden row
   is Groundwater: the cantonal supplies are springs (Sarnen 99 %, Giswil 100 %, Kerns 100 % of the communal
   areas), or springs plus a well (Alpnach 51 % spring / 49 % artesian well; Sachseln 80 % spring / 20 %
   groundwater; Engelberg 95 % spring / 5 % groundwater; Lungern 95–100 % spring).
2. No source mentions a lake, a river or artificial recharge for a public supply. The only surface water is the
   **Melchsee**, used as a winter top-up by the small Melchsee-Frutt alpine supply in Kerns (a few dozen users),
   which is why Kerns stays Groundwater but with `confidence=medium` and the caveat in `notes`.
3. The three municipalities that already had a trinkwasser.ch value (Engelberg, Lungern, Sachseln) are marked
   `current_category=Groundwater`, `current_value_type=original`; the `notes` say they were **not re-researched**,
   only re-read. The other four were researched from the commune or supplier page.

## What was not searched

Nothing: all seven municipalities are `found`. The canton is small enough that the whole population is covered
(100 %), and the remaining work would be naming the individual private supplies, not the kind.

## Warnings for the merge

1. **Three existing `data/places_ch_communes.csv` values are reused, not re-researched** — Engelberg (CH1402),
   Lungern (CH1405) and Sachseln (CH1406). Their `current_category`/`current_value_type` are recorded; the three
   rows simply repeat the trinkwasser.ch reading with a working URL.
2. **The URLs in `data/places_ch_communes.csv` now return 404.** They are missing the supply-area slug at the end
   (`…/3719` instead of `…/3719/engelberg`). The CSV gives the working URLs. This affects other cantons' rows in
   that file too; it is a `scripts/build_ch.py`/site-change issue, not specific to Obwalden.
3. **Several supplies per municipality.** The canton counts 37 supplies in seven municipalities (Sarnen 6, Kerns 7,
   Sachseln 3, Alpnach 1, Giswil 5, Lungern 3, Engelberg 11), 28 of them private associations. A row describes the
   **main / communal** supply, which serves the large majority; the small private networks are assumed to be
   springs like the rest of the canton, but none of them publishes a share. Alpnach is the only municipality with a
   single supply.
4. **Kerns is `medium`**, not `high`: the "entirely spring water" statement covers Kerns Dorf, Ämlischwand and
   Melchtal (the communal supply, ~4,900 of 6,295 inhabitants); the independent Melchsee-Frutt supply takes the Tali
   spring and **tops it up with Melchsee lake water in winter**, and two further supplies on the Melchsee-Frutt are
   independent of the commune.
5. **Giswil edge cases:** individual objects in the municipality are supplied by out-of-canton utilities
   (Sörenberg, Eisee/Brienzerrothorn), and Langis/Glaubenberg has three single-consumer supplies. They do not
   change the municipal value but explain why the sum of supplies exceeds the communal network.
6. **No populations were added by hand**; all come from `POP_2021` in the LAU list. The cantonal report gives 2026
   population figures (39,271 for the canton), which were **not** used.
7. **No merged communes** and no duplicate IDs: the seven LAU 2021 units are the seven current municipalities.

## Reuse terms

`data/search/CH/reuse.csv` has a row for each of the seven sources behind a `found` row.

| `reuse` | `found` rows |
|---|---|
| `allowed with conditions` | 4 (the four trinkwasser.ch supply-area pages; attribution) |
| `not allowed` | 2 (Gemeinde Sarnen, Gemeinde Alpnach — written consent required) |
| `not stated` | 1 (Gemeinde Kerns — Impressum with no copyright or licence line) |

`not allowed` sources: the municipalities of **Sarnen** and **Alpnach**, whose Impressum requires the written
consent of the rights holder for any reproduction. Nothing was dropped for its terms; the shares and the origin
statements are quoted as facts.

## Files

- `data/search/CH_OW.csv` — the 7 rows.
- `data/search/CH_OW/municipalities.csv` — the LAU 2021 list (7 units, 37,930 inhabitants).
- `data/search/CH_OW/build_municipalities.py` — the spatial join (swisstopo canton boundary × GISCO LAU 2021).
- `data/search/CH_OW/build_csv.py` — writes the CSV from the evidence recorded in it (re-run after any edit).
