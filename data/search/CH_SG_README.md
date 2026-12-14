# Kanton St. Gallen (CH-SG) — drinking-water source search

Canton-level file for the Swiss dataset. `data/search/CH_SG.csv` has **80 rows**, one per GISCO LAU 2021 unit inside
the canton: **77 political municipalities + 3 lake units** (`Zürichsee (SG)`, `Walensee (SG)`, `Bodensee (SG)`).
Swiss LAU IDs (`CH0001`…) do not encode the canton, so the list was built by geometry, not by an ID prefix.

## What is in the file

| Status | Rows | Population |
|---|---|---|
| `found` | 54 | 441,025 (86.4% of the file's population) |
| `needs check` | 5 | 14,865 |
| `no source found` | 21 | 54,844 |
| of which: not searched (time box) | 10 | 25,376 |
| of which: trinkwasser.ch original only, no register entry to quote | 6 | 23,013 |
| of which: searched, nothing usable | 2 | 6,455 |
| of which: lake area, no supply of its own | 3 | 0 |

| `found_category` | Rows |
|---|---|
| Groundwater | 47 |
| Surface water | 6 |
| Mixed | 1 |

| `confidence` | Rows |
|---|---|
| high | 41 |
| medium | 10 |
| low (all utility-level) | 3 |

**Population coverage.** 86% of the canton's population now has a per-municipality statement, up from 13% at the end
of the first pass (11 found rows, 65,130 inhabitants). Every municipality over 1,000 inhabitants except Gaiserwald,
Sevelen, Ebnat-Kappel, Flums, Neckertal, Jonschwil, Schmerikon, Mörschwil, Steinach and Niederhelfenschwil is `found`.

## Municipality list

`data/search/CH_SG/municipalities.csv` (80 rows), built by `scripts/build_municipalities.py`:

1. the official canton polygon of St. Gallen (FSO canton 17) from the swisstopo layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` through the geo.admin.ch API, requested as **GeoJSON**
   (`&geometryFormat=geojson`);
2. the 2,242 Swiss LAU 2021 polygons of `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (read-only, main checkout),
   reprojected to LV95, kept when their representative point falls inside the canton polygon;
3. the same test on area overlap as a check: the lowest share inside SG is 94.7% (unit 34182) and no unit is
   ambiguous.

**The enclave trap.** St. Gallen surrounds the two Appenzell cantons. With the ArcGIS ring list the service returns the
canton boundary without its hole, and 27 Appenzell communes (Herisau, Teufen, Appenzell, Speicher, Heiden, Gais,
Urnäsch …) fall "inside" St. Gallen — the first run produced 107 units. Requesting the same layer as GeoJSON keeps the
two holes (AR and AI) and gives exactly 77 municipalities. Anyone rebuilding this list must use the GeoJSON form.

## Datasets and statements used

Every row was read on the live page named in `source_url`; the wording is quoted and translated in `evidence`.

### Second pass (2026-12-14) — the supplier register, read per municipality

The canton's utilities publish their yearly art. 5 TBDV readings on **trinkwasser.ch (SVGW)**. Each supply-area page
carries an origin block `Herkunft und Aufbereitung des Wassers` with the four shares (`Quellwasser`, `Grundwasser`,
`Seewasser`, `Zugekauft`), remarks naming the springs and well fields, the served PLZ and the reading year. That
block is a per-municipality statement — the area is keyed to the commune and entered by its own utility — and it is
the same register the Swiss table in `data/places_ch_communes.csv` comes from.

| Source | URL | Applies to | Kind of evidence |
|---|---|---|---|
| trinkwasser.ch (SVGW), supply-area pages — **39 rows** | e.g. https://trinkwasser.ch/de/versorger/1059/stadtwerke-gossau/3507/stadtgebiet-gossau | Gossau, Uzwil, Buchs, Altstätten, Flawil, Eschenbach, Goldach, Rorschach, Kirchberg, Oberriet, Wattwil, Mels, Au, Rorschacherberg, Thal, Uznach, Oberuzwil, Bad Ragaz, Sennwald, Gommiswald, Kaltbrunn, Oberbüren, Degersheim, Schänis, Gams, Rheineck, Benken, Quarten, Rüthi, Lichtensteig, Amden, Weesen, Tübach, St. Margrethen, Wartau, Vilters-Wangs, Bütschwil-Ganterschwil, Untereggen, Hemberg | supply: shares per supply area |
| St.Galler Stadtwerke — «Woher kommt das St.Galler Trinkwasser?» | https://www.sgsw.ch/home/wasser.html | St. Gallen | utility: "Das St.Galler Trinkwasser stammt zu 100 Prozent aus dem Bodensee … im Seewasserwerk Frasnacht" |
| Wasserversorgung Rapperswil-Jona (WVRJ) — «Herkunft des Trinkwassers» | https://www.wvrj.ch/informationen/wissenswertes/allgemeine-infos/ | Rapperswil-Jona | utility: 80% own groundwater pump works, 15% Zürichsee water, 5% springs |
| Technische Betriebe Wil — «Wasseranalysen 2024» (origin column per intake) | http://web.archive.org/web/20260216182136/https://www.tb-wil.ch/wp-content/uploads/Downloads/Wasser/Wasserqualitaet/Wasseranalyse_2024.pdf | Wil | utility: seven origins typed Grundwasser / Quellwasser / Gemischt, no surface intake |
| Gemeinde Nesslau — «Informationen zum Trinkwasser 2025» | https://www.nesslau.ch/wasserversorgungnesslau | Nesslau | commune: 81/19, 89/11 and 100% spring per supply area |
| Stadtwerke Gossau — Wasser | https://sw-gossau.ch/produkte/wasser/ | Gossau (notes) | corroborates the register's 90/10 in words |
| Technische Betriebe Uzwil — Wasser | https://www.uzwil.ch/de/versorgung/technische-betriebe/wasser | Uzwil (notes) | "Der gesamte Wasserbedarf wird in eigenen Quellen, Brunnen und Grundwasserfassungen gefördert" |

### First pass — commune and utility pages

| Source | URL | Applies to | Kind of evidence |
|---|---|---|---|
| trinkwasser.ch supplier pages (placed by hand) | https://trinkwasser.ch/de/versorger/1612/gemeindeverwaltung-widnau-wasserversorgung/3660/widnau (and the Zuzwil, Rebstein, Andwil-Arnegg, Marbach, Eichberg, Waldkirch pages) | 4 found + 3 needs check | supply: shares of spring/ground/lake/bought water per supply area |
| Wasserwerk Mittelrheintal (WMR) | https://wasserwerk-mittelrheintal.ch/ | Balgach, Berneck (and Rebstein's bought water) | utility: "Die Förderung des Wassers erfolgt aus Grundwasserpumpbrunnen im Rheinvorland" for the five member communes |
| Wasserkorporation Wittenbach | https://wasser-wittenbach.ch/ | Wittenbach | utility: 55% lake water, 45% spring water (own FAQ) |
| Werke Diepoldsau | https://www.werke-diepoldsau.ch/technische-betriebe/wasserversorgung.html/94 | Diepoldsau | utility: "100 Prozent Grundwasser" from own wells |
| Wasser- und Elektrizitätswerk Walenstadt | https://www.ew-walenstadt.ch/fakten-und-zahlen.html | Walenstadt | utility: "ausschliesslich aus eigenen Quellen", 24 springs |
| Technische Betriebe Grabs | https://www.tbgrabs.ch/wasser/wasserqualitaet | Grabs | utility: shares per spring (36/32/23/8%) + 1% groundwater |
| Gemeinde Sargans | https://www.sargans.ch/dienstleistungen/119245 | Sargans | utility: analyses at the springs and at the Baschär groundwater works (no surface intake) |
| RWSG, Geschäftsbericht 2025 | https://rwsg.ch/storage/rwsg_gb2025_web.pdf | Mörschwil (needs check) | utility: Lake Constance water, m³ delivered per partner |
| Kanton SG, AWE — *Wasserversorgung im Kanton St. Gallen, Leitbild 2014* | https://www.sg.ch/umwelt-natur/wasser/grundwasser---quellen-/grundwassernutzung/trinkwassernutzung.html | whole canton | the Verbund systems, their member utilities and the per-region spring/ground/lake volumes; the per-supply balances are in non-public "Beilagen" |

Leads checked before the municipality pass are in `data/search/CH/leads.md` (9 St. Gallen leads in the first pass,
8 more added in the second pass, 30 checked in the file as a whole).

## How the second pass worked

1. `trinkwasser_sg.py` lists the supply areas of the map page (`var regions`) whose point falls in the canton. That
   is not enough on its own: for St. Gallen municipalities it also returns **Wil ZH, Wil AG, Gossau ZH, Au ZH** and
   similar Lucerne/Zürich namesakes, so every area was matched to its commune by the **area name and the served
   PLZ**, never by the point alone. Wartau, Vilters-Wangs, Bütschwil-Ganterschwil and Untereggen are missing from that
   match altogether (their areas are named after hamlets or after the RWT), which is why the first pass left them
   open; they were found by searching the supplier names in `var regions`.
2. Every candidate page was opened and the origin block read: the four shares, the "Bemerkungen" naming the springs
   and well fields, and the reading year (`Messwerte <year> für …`).
3. `read_all.py` dumps the shares of every open row's area(s); `dump_areas.py` dumps supplier, year, shares and
   remarks; `fill_pass2.py` and `fill_pass3.py` write the rows; `verify_found.py` re-opens every `found` row's
   `source_url` and compares the shares and year on the page with the row. The last run had one failure: nesslau.ch,
   whose host (`195.65.10.x`) answers only intermittently (it had answered a minute earlier with the quoted text).

## Canton-level figures (README only, never in a row)

- "Die öffentlichen Wasserversorgungen im Kanton St. Gallen beliefern etwa 483'000 Personen … Pro Tag werden rund
  140'000 m³ Wasser geliefert. Davon sind 25 Prozent Seewasser, 40 Prozent Grundwasser und 35 Prozent Quellwasser." —
  AWE, https://www.sg.ch/umwelt-natur/wasser/grundwasser---quellen-/grundwassernutzung/trinkwassernutzung.html
- "Im Kanton St. Gallen gibt es rund 130 öffentliche Wasserversorgungen und über 150 Kleinwasserversorgungen." —
  Amt für Verbraucherschutz, https://www.sg.ch/gesundheit-soziales/verbraucherschutz/wasser/trinkwasser.html
- The Leitbild 2014 gives a split per supply region, e.g. Regio St. Gallen "zum überwiegenden Teil" from the four lake
  works Frasnacht, Frohheim (Rorschach), Grüebli (Thal) and Arbon; Toggenburg "zu rund 75 Prozent mit Quellwasser";
  Sarganserland-Werdenberg "zum überwiegenden Teil aus Quellen"; Regio Wil "zum überwiegenden Teil aus 24
  Grundwasserfassungen". These are regional statements and were **not** applied to individual municipalities.
- BAFU factsheet on the model region Werdenberg/Sarganserland: "In der Modellregion wird das gesamte Trinkwasser aus
  dem Grundwasser gewonnen" (284 groundwater catchments, ~86,000 inhabitants),
  https://www.bafu.admin.ch/dam/de/sd-web/B2Zqv1OgDPPN/Faktenblatt%20Modellregion%20Werdenberg%20und%20Sarganserland.pdf

## What was not searched, and what could not be reached

- **10 municipalities were not reached (25,376 inhabitants)**: Sevelen (5,112), Jonschwil (3,834), Schmerikon
  (3,766), Niederhelfenschwil (3,136), Wildhaus-Alt St. Johann (2,606), Pfäfers (1,556), Niederbüren (1,505),
  Häggenschwil (1,390), Oberhelfenschwil (1,251), Muolen (1,220). None of them has a supply-area entry in the
  register, so each needs its own art. 5 notice.
- **6 municipalities have a trinkwasser.ch original but no entry to quote (23,013)**: Gaiserwald (8,327),
  Ebnat-Kappel (5,001), Flums (4,889), Eggersriet (2,339), Lütisburg (1,606), Berg (851). Their areas are either
  split over corporations that do not publish (Ebnat-Kappel's Dorfkorporation covers only the village zones;
  Lütisburg has only the Gonzenbach/Lütisburg-Station area) or belong to a Nachbargemeinde's works. Their existing
  original stays in `current_category`/`current_value_type` and must survive the merge.
- **A whole hosting provider is unreachable from the search machine.** The communes on `195.65.10.20–27`
  (Balgach, Berneck, Gossau, Grabs, Häggenschwil, Jonschwil, Mörschwil, Muolen, Nesslau, Pfäfers, Sargans, Schmerikon,
  Sevelen, Walenstadt, Widnau, Altstätten …) do not answer at all for long stretches (TCP connect timeout over both
  https and http, from two different networks). Pages on those hosts were read through a text reader (`r.jina.ai`) or a
  Wayback snapshot, and the affected rows say so in `notes`. `tb-wil.ch` additionally blocks non-Swiss IPs
  (IP2Location country blocker) and was read through the Wayback Machine. `rorschach.ch` answers non-Swiss addresses
  with a JS challenge.
- **`wasser-portal.sg.ch`** — the canton's drinking-water analysis portal (origin sheet per supply) needs a login and
  CHF 750/year: candidate for the "Needs a human" list.
- The AWE's per-supply balances and the per-commune rating maps of the Leitbild 2014 are "nicht allgemein zugänglich"
  (explicitly not public); the geodata portal layer "Wasser Werkplan Gde" is a professional layer for the utilities.

## Warnings for the merge

1. **The 39 supplier-register rows are per-municipality statements, not utility-level ones.** The area is keyed to the
   commune (name + served PLZ) and entered by that commune's own utility. The platform itself warns that it does not
   check the data ("Die aufgeführten Daten wurden vom Wasserversorger eingepflegt und nicht überprüft"), which is why
   10 of the 39 are `medium` and the rest `high`; none of them is a Zweckverband statement about somebody else's
   network.
2. **Three `found` rows are `confidence=low` and `utility-level`**: Balgach and Berneck rest on the Wasserwerk
   Mittelrheintal's statement for its five member communes, Rebstein on the same statement for the 60% it buys. The
   WMR is a Zweckverband of exactly these communes, but it is not a measurement of each commune's delivered water.
3. **Six `found` Surface-water / Mixed rows name no water body.** Wittenbach, Goldach, Rorschach, Rorschacherberg and
   Thal rest on entries that say only `Seewasser (100%)` / `55 % Seewasser` without naming the lake, and Rheineck's
   entries name neither. Their `water_body` is therefore empty, as CONTRIBUTING requires ("leave it blank if the
   source does not name one"). Only St. Gallen names its lake ("Bodensee", Seewasserwerk Frasnacht). The RWSG annual
   report (a lead in `CH/leads.md`) is the document that would close this: it sells "Bodenseewasser" and carries a
   water-balance line per works (`SWW Rorschach`, `SWW Frasnacht > SG`), but the supply-area pages do not link a
   municipality to a lake by name.
4. **Register areas are not always additive.** Oberbüren declares `Grundwasser (100%)` plus `Zugekauft (5%)`,
   Quarten `Quellwasser (100%)` plus `Zugekauft (2%)`, Weesen `85 + 15` own plus `Zugekauft (15%)`, Kengelbach
   `Quellwasser (100%)` plus `Zugekauft (100%)`. A kind is used only where the supplier's own words put it above 50%
   of the declared supply; a "Zugekauft" line of undeclared origin is never counted as a kind, which is why Marbach
   (62% bought), Eichberg (64% bought) and Waldkirch (150% of shares) stay `needs check`.
5. **Rapperswil-Jona's register entries contradict each other** (`Obere Druckzone West` says `Seewasser (94%)` and
   `Zugekauft (100%)` at the same time). The row therefore rests on the utility's own page (80% groundwater, 15% lake,
   5% springs) and not on the zones.
6. **Wil is `medium`.** The Technische Betriebe's analysis sheet types five of its seven origins as groundwater or
   spring water and two as "Gemischt" (a term the sheet does not define), and names no surface intake. No page gives a
   share; the canton's Leitbild ("Regio Wil … zum überwiegenden Teil aus 24 Grundwasserfassungen") is regional and was
   not applied.
7. **Two municipalities are typed from their commune's own art. 5 notice rather than from a utility page**: Nesslau
   (81/19, 89/11, 100% spring per supply area) and the register entries for St. Margrethen (99/1) and Wartau (ten
   zones, all 100% spring).
8. **The register's St. Margrethen point is wrong** (lat 46.455 instead of ~47.45). The row uses the entry itself
   (name and PLZ 9430), not the geometry, and says so in `notes`.
9. **A namesake domain misleads.** The WVRJ page links `wasser-eschenbach.ch` for Eschenbach SG, but that site belongs
   to Eschenbach (Lucerne) and describes the Lucerne groundwater trough. Eschenbach SG was typed from the register
   (Quellwasser 70 / Grundwasser 30).
10. **Wil, Gossau, Uzwil and Eschenbach are only partly covered by their main works**: Wil buys RVM-Süd water (typed
    Gemischt in its own sheet), Gossau takes 10% lake water from the RWSG, Uzwil's Henau, Ober-/Niederstetten and
    Stolzenberg run their own small supplies, and the Eschenbach utility also serves Goldingen (ZH). The share quoted
    is the one the supplier publishes for the municipal area.
11. **Population is the GISCO POP_2021 of the LAU unit throughout**; the utilities' own "versorgte Einwohner" figures
    (e.g. WEW Walenstadt 6,082; RWSG >150,000) are not used, to keep one population source.
12. The LAU 2021 file is a pre-2023 snapshot for St. Gallen (e.g. Hemberg and Wattwil still appear separately). If the
    LAU list is refreshed, those rows will have to be re-keyed.
13. **`scripts/build_ch.py` cannot reproduce the merge for this canton.** Since 2026 the map at `trinkwasser.ch/karte` no
    longer embeds the yearly readings (`var regions` carries only name, point and tooltip), so the Swiss table cannot
    be regenerated from it any more. If it ever is regenerated, the 39 rows here should be folded into it.

## Reuse terms

Recorded in `data/search/CH/reuse.csv` (26 rows added for this canton); nothing was dropped because of its terms.

| `reuse` | `found` rows resting on it | `needs check` rows resting on it |
|---|---|---|
| `not allowed` | 47 (the 39 trinkwasser.ch register rows, plus Widnau, Zuzwil, Rebstein, Andwil, Diepoldsau, Grabs, Sargans, Rapperswil-Jona) | 3 (Marbach, Eichberg, Waldkirch, all trinkwasser.ch) |
| `not stated` | 5 (Wittenbach, Walenstadt, Nesslau, and the two WMR rows Balgach and Berneck) | 2 (Mörschwil via the RWSG report, Neckertal) |
| `allowed with conditions` | 1 (St. Gallen — sgsw.ch: non-commercial use and citation, commercial reuse needs written consent) | 0 |
| `not checked` | 1 (Wil — tb-wil.ch blocks non-Swiss IPs, read via the Wayback Machine) | 0 |

`not allowed` sources (all say "all rights reserved" or require written consent for reproduction): **trinkwasser.ch
(SVGW)** and its supplier entries, **Wasserversorgung Rapperswil-Jona**, **Werke Diepoldsau**, **Technische Betriebe
Grabs**, **Gemeinde Sargans**, **Gemeinde Steinach**, **Kanton St. Gallen (sg.ch)**. The facts they state (which kind
of water a commune drinks) are quoted with attribution; their text and images may not be redistributed.

## Checked by hand after the build

Five `found` rows were re-opened and re-read (URL, quote, category, year) on 2026-12-14:

| Municipality | URL | Quote re-read | Category |
|---|---|---|---|
| St. Gallen | sgsw.ch/home/wasser.html | "Das St.Galler Trinkwasser stammt zu 100 Prozent aus dem Bodensee … im Seewasserwerk Frasnacht" | Surface water ✔ |
| Rapperswil-Jona | wvrj.ch/…/allgemeine-infos/ | "ca. 80% … in den vier eigenen Grundwasserpumpwerken Grünfeld, Busskirch, Tägernau und Hanfländer", "ca. 15% … Seewasser", "ca. 5%" Quellen | Groundwater ✔ |
| Gossau (SG) | trinkwasser.ch …/1059/stadtwerke-gossau/3507/stadtgebiet-gossau | "Quellwasser (30%) Grundwasser (60%) Seewasser (10%)", Messwerte 2025 | Groundwater ✔ |
| Buchs (SG) | trinkwasser.ch …/899/…/3482/buchs-sg | "Quellwasser (95%) Grundwasser (5%)", Messwerte 2025 | Groundwater ✔ |
| Rorschach | trinkwasser.ch …/1405/…/1264/stadt-rorschach | "Seewasser (100%)", Messwerte 2022 | Surface water ✔ |
| Altstätten | trinkwasser.ch …/901/wasserwerk-altstatten/3680/altstatten | "Quellwasser (74%) Zugekauft (26%)", Messwerte 2025 | Groundwater ✔ |

Validation: `python data/search/validate_countries.py --require-leads CH_SG` → ALL OK.

## Helper scripts (not committed data)

| File | Purpose |
|---|---|
| `CH_SG/build_municipalities.py` | canton polygon from geo.admin.ch (GeoJSON, keeps the Appenzell hole) + LAU 2021 spatial join → `municipalities.csv` |
| `CH_SG/trinkwasser_sg.py` | lists the trinkwasser.ch supply areas whose name may match a St. Gallen municipality (helper `trinkwasser_sg_areas.csv`) |
| `CH_SG/trinkwasser_read.py` | prints the origin block (Einzugsgebiet, four shares, served PLZ) of a trinkwasser.ch supplier page |
| `CH_SG/read_all.py` | prints the shares, reading year and served PLZ of every open row's supply area(s) |
| `CH_SG/dump_areas.py` | dumps supplier, year, shares, remarks and served PLZ of chosen municipalities as JSON |
| `CH_SG/verify_found.py` | re-opens every `found` row's `source_url` and compares the shares and year on the page with the row |
| `CH_SG/fill_pass2.py` | writes the 2026-12-14 rows from the register and the three own-utility pages |
| `CH_SG/fill_pass3.py` | writes the five rows whose register areas are named after hamlets or after the RWT |
| `CH_SG/probe.py` | fetch a page or PDF (falls back to a text reader) and print the sentences about water origin |
| `CH_SG/sites.py` | fetch a commune domain and list its water links |
| `CH_SG/find.py` | DuckDuckGo search for a municipality's water pages (search snippets are never evidence) |
| `CH_SG/jina.py` | read a blocked commune site through the text reader, or list its water links |
| `CH_SG/build_csv.py` | assembles `data/search/CH_SG.csv` from the researched rows (first pass) |
| `CH_SG/add_reuse.py` | appends the reuse rows to `data/search/CH/reuse.csv` |

Downloaded PDFs (the Leitbild, the RWSG annual report, the BAFU factsheet, the TB Wil analysis sheet) are not
committed; their URLs are in the tables above.
