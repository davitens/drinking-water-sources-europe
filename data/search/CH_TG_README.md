# Kanton Thurgau (CH-TG) — drinking-water source search

Canton-level file for the Swiss dataset. `data/search/CH_TG.csv` has **81 rows**, one per GISCO LAU 2021 unit
inside the canton: **80 political municipalities + 1 lake unit** (`Bodensee (TG)`, no inhabitants). Swiss LAU IDs
(`CH0001`…) do not encode the canton, so the list was built by geometry, not by an ID prefix.

## What is in the file

| Status | Rows | Population |
|---|---|---|
| `found` | 58 | 249,521 (89.3 % of the file's population) |
| `needs check` | 5 | 9,345 |
| `no source found` | 18 | 20,681 |
| of which: lake area, no supply of its own | 1 | 0 |
| of which: searched, nothing usable | 2 | 5,074 |
| of which: not searched (time box) | 15 | 15,607 |

| `found_category` | Rows |
|---|---|
| Groundwater | 33 |
| Surface water | 24 |
| Mixed | 1 |

| `confidence` | Rows |
|---|---|
| high | 36 |
| medium | 8 |
| low | 14 (11 utility-level or partial, 3 corporation/village-level — see warning 2) |

**Population coverage: 89.3 %** (249,521 of 279,547 people), up from 91,053 (32.6 %) in the first pass. The jump
comes from the **new trinkwasser.ch supplier pages**: the 21 municipalities that only carried an old
trinkwasser.ch original are now typed from the supplier's live page, and those values agree with the old originals
except Romanshorn and Roggwil (warning 3). Three more rows come from supplier pages that name a second commune
(Salmsach via EW Romanshorn, Hefenhofen via the joint REA area, Egnach from its own two areas), and seven from the
communes' own water pages.


## Municipality list

`data/search/CH_TG/municipalities.csv` (81 rows), built by `scripts/build_municipalities.py`:

1. the official canton polygon of Thurgau (FSO canton 20, 994 km²) from the swisstopo layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` through the geo.admin.ch API;
2. the 2,242 Swiss LAU 2021 polygons of `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (read-only, main checkout),
   reprojected to LV95, kept when their representative point falls inside the canton polygon;
3. area overlap as a check: the lowest share inside TG is 93.9 % (one unit) and only four units are below 97 %, so
   no unit is ambiguous.

Thurgau has no enclave, so no special geometry handling was needed (unlike St. Gallen).

## Datasets and statements used

Every row was read on the live page named in `source_url`; the wording is quoted and translated in `evidence`.

| Source | URL | Applies to | Kind of evidence |
|---|---|---|---|
| **trinkwasser.ch (SVGW) — supplier pages, new URL scheme** | `https://trinkwasser.ch/de/versorger/<supplier>/<slug>/<area-id>/<area-slug>`, e.g. https://trinkwasser.ch/de/versorger/1460/thurplus/3203/frauenfeld | 24 municipalities (second pass) | supply: the "Herkunft und Aufbereitung des Wassers" tab strip ("Quellwasser (x%)", "Grundwasser (y%)", "Seewasser (z%)", "Zugekauft (w%)") plus an "Einzugsgebiet" text that often names the partner communes and the delivery communes |
| trinkwasser.ch (SVGW) — map page data | https://trinkwasser.ch/karte | the join | 1,154 supply areas with coordinates and their area-page link (`var regions = [...]`); 26 of them fall inside a Thurgau LAU polygon, which is how each area was attached to its commune (`CH_TG/region_map.json`) |
| trinkwasser.ch (SVGW), old originals | https://www.trinkwasser.ch/karte | the 21 municipalities that already had one | kept in `current_category`/`current_value_type`; the deep link stored in `data/places_ch_communes.csv` stops after the area id and returns 404 |
| Energie Kreuzlingen — Trinkwasser-Information 2025 (PDF) | https://www.energiekreuzlingen.ch/application/files/3217/7148/5028/Trinkwasser-Information-2025_Energie-Kreuzlingen.pdf | Kreuzlingen | supply: "100 % aufbereitetes Wasser aus dem Bodensee" |
| Politische Gemeinde Tägerwilen — Trinkwasser-Information 2025 (PDF) | https://www.taegerwilen.ch/public/upload/assets/3116/2025.10.30%20Trinkwasser%20Info%20Bev%C3%B6lkerung.pdf?fp=1 | Tägerwilen | supply: "100% Wasser aus dem Bodensee, über Seewasserwerk Kreuzlingen" |
| Gemeinde Gottlieben — Trinkwasser-Information 2024 | https://www.gottlieben.ch/service/aktuelles/aus-der-gemeindekanzlei.html/11/news/979 | Gottlieben | supply: the joint Tägerwilen/Gottlieben sheet, 100 % lake water |
| Wasserversorgung Region Kreuzlingen (WRK) | https://www.wasserversorgung-region-kreuzlingen.ch/wasser | Ermatingen, Münsterlingen, Berg, Kemmental, Wigoltingen, Bottighofen, Salenstein, Birwinken, Wäldi, Raperswilen | utility: joint board with its own lake water works, 15 named members |
| Politische Gemeinde Langrickenbach — Trinkwasserqualität 2025 (PDF) | https://www.langrickenbach.ch/public/upload/assets/1024/Wasserqualit%C3%A4t_2025.pdf?fp=1 | Langrickenbach | supply: "100% aufbereitetes Wasser aus dem Bodensee" (group Thurgauer Oberland) |
| Politische Gemeinde Gachnang — Information zum Trinkwasser 2025 (PDF) | https://www.gachnang.ch/public/upload/assets/2758/Information%20zum%20Trinkwasser%202025.pdf?fp=1 | Gachnang | supply: "100 % aus Grundwasserstrom der Thur" |
| Politische Gemeinde Sulgen — Information zum Trinkwasser 2024 (official notice) | https://gewerbe-aachthurland.ch/wp-content/uploads/2024/09/Gemeindemitteilungen-September-2024.pdf | Sulgen, Erlen | supply: "100 % Thur-Grundwasser GWPW Auholz Sulgen", delivered to Erlen |
| Politische Gemeinde Bürglen — Informationen zum Trinkwasser 2025 (official notice) | https://www.buerglen-tg.ch/public/upload/assets/2473/10_Gemeindemitteilungen%20Oktober.pdf?fp=1759304375352 | Bürglen (TG) | supply: shares per village (69/11/20 %, Opfershofen and Leimbach 100 % each) |
| Stadt Steckborn — Technische Betriebe | https://www.steckborn.ch/aemter/24179 | Steckborn | supply: "durchschnittlich 55 Prozent Seewasser und 45 Prozent Quellwasser" |
| Gemeinde Horn — Wasserversorgung | https://www.horn.ch/dienstleistungen/32810 | Horn | supply: "Das Wasser stammt vom eigenen Grundwasserpumpwerk Langergeten" |
| Gemeinde Märstetten — Trinkwasserversorgung | https://www.maerstetten.ch/verwaltung/abteilungen/technische-gemeindewerke/trinkwasserversorgung.html/201 | Märstetten | supply: "stammt grösstenteils aus dem Thur-Grundwasser-Strom" |
| Gemeinde Felben-Wellhausen — Wasser | https://www.felben-wellhausen.ch/verwaltung/ver-und-entsorgung-.html/55 | Felben-Wellhausen | supply: "Mischung von Quell- und Grundwasser" + bought Frauenfeld groundwater |
| Politische Gemeinde Rickenbach — Information zur Wasserqualität | https://www.rickenbach-tg.ch/gemeinde/aktuelles/amtliche-publikationen-archiv/information-zur-wasserqualitaet-in-rickenbach.html | Rickenbach (TG) | supply: "besteht aus 100% Grundwasser" |
| Gemeinde Affeltrangen — Wasserversorgung | https://www.affeltrangen.ch/versorgung-entsorgung/wasser.html/55 | Affeltrangen | supply: RVM-Süd Thur groundwater, Lauchetal groundwater, springs in Buch/Märwil |
| Politische Gemeinde Wilen — Botschaft zur Gemeindeversammlung 2023 (PDF) | https://www.wilen.ch/_docn/4297865/Botschaft_zur_Gemeindeversammlung_2023.pdf | Wilen (TG) | supply: list of its groundwater pumping works and spring works |
| Gemeinde Tobel-Tägerschen — Information zur Trinkwasserqualität 2025 (PDF) | https://www.tobel-taegerschen.ch/userdata/gemeinde/Aktuelles/2025-gemeinde-tobel-taegerschen-information-zur-trinkwasserqualitaet.pdf | Tobel-Tägerschen | supply: "ca. 60% Grundwasser, ca. 40% Quellwasser" |
| Sitterbericht — Trink- und Brauchwassernutzung (PDF) | https://diesitter.ch/wp-content/uploads/2023/08/06_Trink-_und_Brauchwasser_lang_01.pdf | Zihlschlacht-Sitterdorf | utility: Vogelsang groundwater is "das wichtigste Standbein (3/4 der Wasserversorgung)" of the local corporation |
| Politische Gemeinde Bussnang — Hervorragende Qualität Bussnanger Trinkwasser 2025 (PDF) | https://bussnang.ch/images/pdf/aktuell/Hervorragende%20Qualitaet%20Bussnang.pdf | Bussnang (second pass) | supply: "Rund 58% … aus den Grundwasserfassungen Friltschen, Schlatt und Tannerwies. 10% aus der Quelle Itobel. 20% aus dem Netz Weinfelden und 12% … von der RVM-Süd" |
| Gemeinde Stettfurt — Technische Betriebe, Wasserversorgung | https://www.stettfurt.ch/verwaltung/technische-betriebe/wasserversorgung.html/107 | Stettfurt (second pass) | supply: all ~180,000 m³ from the RVM-Süd, "unbehandeltes Grundwasser aus dem Grundwasserstrom des Thurtals" |
| Gemeinde Neunforn — Informationen zur Trinkwasserqualität 2025 (PDF) | https://www.neunforn.ch/wp-content/uploads/2026/04/Information-Trinkwasserqualitaet-2025.pdf | Neunforn (second pass) | supply: "Quellen Rossbuck, Nussbaumen 45 %, Grundwasserreservoir Riet 36 %, Inseli 19 %" |
| Gemeinde Wagenhausen — Informationen zur Wasserversorgung 2024 (PDF) | https://www.wagenhausen.ch/public/upload/assets/2675/Wasserqualit%C3%A4t-2024.pdf?fp=1 | Wagenhausen (second pass) | supply: "60% … Rheinklingen, 35% aus den Quellen in Kaltenbach und 5% … Wiesental" |
| Gemeinde Schlatt — Trinkwasserqualität 2015/16 (PDF) | https://www.schlatt.ch/public/upload/assets/435/Trinkwasserqualitaet_2015-2016.pdf | Schlatt (TG) (second pass) | supply: "Anteil Quellwasser % 54/64" and "Anteil Grundwasser % 46/36" |
| Politische Gemeinde Amlikon-Bissegg — Informationen zum Trinkwasser 2024 (in Rechnung 2024) | https://www.amlikon-bissegg.ch/public/upload/assets/1622/Rechnung%202024.pdf?fp=2 | Amlikon-Bissegg (second pass) | supply: "Alle Bezüge … RVM-Süd … unbehandeltes Grundwasser aus dem Grundwasserstrom des Thurtals" |
| Gemeinde Uttwil — Trinkwasserinformation EW Romanshorn (PDF) | https://www.uttwil.ch/public/upload/assets/2088/Trinkwasserinfo%20EW%20Romanshorn.pdf?fp=7 | Uttwil (second pass) | supply (indirect): the commune publishes the Romanshorn lake water works analysis as its drinking-water information |
| Kanton TG — Koordinierte Trinkwasserversorgungsplanung 2018, Technischer Bericht (PDF) | https://umwelt.tg.ch/public/upload/assets/77304/20190304_KWVP_Technischer_Bericht.pdf?fp=4 | Berlingen (`needs check`) | the six lake water works of the canton with their concessions (Steckborn, Berlingen, Kreuzlingen, Kesswil, Romanshorn, Arbon) |
| Gemeinde Egnach — Wasserversorgung / Budget 2025 | https://www.egnach.ch/wasserversorgung | Egnach (superseded by the trinkwasser.ch reading) | own groundwater works Oberwiese/Olmishausen, lake water from Romanshorn and Arbon |
| St. Galler Tagblatt, 2 Aug 2018 | https://www.tagblatt.ch/ostschweiz/kreuzlingen/in-altnau-guettingen-und-langrickenbach-wird-das-wasser-knapp-ld.1042169 | Altnau (`needs check`) | the Thurgauer Oberland group supplies Altnau and takes its water from the Kesswil lake water works |
| Gemeinde Güttingen — amtliche Mitteilung | https://www.guettingen.ch/verwaltung/aktuelles-amtliche-mitteilungen/detail.html/109/news/1990 | Güttingen (`needs check`) | joint notices with the Thurgauer Oberland group |
| Gemeinde Matzingen — Entwarnung zur Trinkwasserqualität | https://www.matzingen.ch/politik-verwaltung/aktuelles/allgemein.html/207/news/2918 | Matzingen (`needs check`) | "Unsere Wasserversorgung erfolgt über das Pumpwasserwerk Lützelmurg" |
| Gemeinde Homburg — Wasserversorgung | https://www.homburg.ch/Amt/ID/18 | Homburg (`needs check`) | list of its four suppliers (own Geisshus/Ibtobel springs, six corporations, Seerücken West, Pfyn) without a share |
| Zweckverband Wasserversorgung Seerücken West — via Homburg's budget message (PDF) | https://www.homburg.ch/skin/frontend/PDF/BotschaftundEinladung_Budget20261.pdf | Homburg, Eschenz, Herdern, Hüttwilen, Mammern (context) | utility: Bannholz springs as the "Hauptstandbein" for "Gemeinden Eschenz, Herdern, Homburg, Hüttwilen und Mammern", plus a 600 m³/day lake-water right at Steckborn |

trinkwasser.ch does not answer this machine (TCP connect timeout on 185.117.168.181:443 on 2026-12-14); its pages
were read through the text reader `r.jina.ai`, the supplier pages with `X-Return-Format: html` because the plain-text
rendering drops the share tabs. The same route was used for the GOViS-hosted commune sites that answer with 403
(`uttwil.ch`, `stettfurt.ch`, `schlatt.ch`, `wagenhausen.ch`, `amlikon-bissegg.ch`).

Leads checked before and during the municipality passes are in `data/search/CH/leads.md` (13 Thurgau leads in the
first pass, 8 more in this one).


## Canton-level figures (README only, never in a row)

- "Das im Kanton Thurgau bereitgestellte Trinkwasser wird zu rund 60 % aus Quell- und Grundwasser und zu rund 40 %
  aus Seewasser gewonnen." — Amt für Umwelt, https://umwelt.tg.ch/gewaesserqualitaet-und-nutzung/wassernutzungen/trinkwasser.html/12552
- "Im Kanton Thurgau werden rund 33 Mio m³ Wasser pro Jahr gewonnen: Grundwasser 16 Mio. m³/Jahr (49 %), Seewasser
  13 Mio. m³/Jahr (40 %), Quellwasser 4 Mio. m³/Jahr (11 %). Seewasserwerke: total 17 … davon sechs im Kanton
  Thurgau." — Amt für Umwelt, Zahlen und Fakten,
  https://umwelt.tg.ch/gewaesserqualitaet-und-nutzung/wassernutzungen/trinkwasser/zahlen-und-fakten.html/13292
- "50% Grundwasser, 40% Seewasser aus dem Bodensee, 10% Quellwasser" for "rund 120 Wasserversorgungen" —
  Kantonales Laboratorium, https://kantlab.tg.ch/trinkwasser/wasserversorgung.html/3539
- "Es gibt im Kanton Thurgau insgesamt 123 Wasserversorgungskörperschaften (Stand Juni 2024). Davon sind 70
  Gemeindewasserversorgungen" — Amt für Umwelt, Wasserversorgungen,
  https://umwelt.tg.ch/gewaesserqualitaet-und-nutzung/wassernutzungen/trinkwasser/wasserversorgungen.html/12553
- The six cantonal lake water works and their concessions (2018): Steckborn 1,800 m³/d, Berlingen 800, Kreuzlingen
  27,600, Kesswil (Amriswil) 10,200, Romanshorn (Romanshorn-Bischofszell) 11,420, Arbon 25,920 — KWVP Technischer
  Bericht, Tabelle 5.
- "Im Thurgau werden rund 110'000 Personen mit Seewasser versorgt." — Amt für Umwelt interview in forumKirche,
  https://www.forumkirche.ch/de/article/der-see-ist-eine-wertvolle-trinkwasserquelle

These are cantonal or regional figures and were **not** applied to any municipality.

## What was not searched, and what could not be reached

- **15 municipalities, `not searched (time box)`** (15,607 inhabitants): Hauptwil-Gottshaus (1,993), Thundorf
  (1,488), Warth-Weiningen (1,333), Bettwiesen (1,226), Lommis (1,211), Wuppenau (1,118), Herdern (1,115),
  Uesslingen-Buch (1,084), Schönholzerswilen (846), Hüttlingen (842), Braunau (815), Dozwil (683), Mammern (659),
  Sommeri (610), Hohentannen (584). Nearly all publish a yearly "Information zum Trinkwasser" under TBDV art. 5
  that names the resource, so the rest is reachable commune by commune — that is the next pass. Mammern is the
  closest to a value: a 2019 Thurgauer Zeitung piece quotes "Mammerner trinken zu 95 Prozent Quell- und
  Grundwasser", but a newspaper summary was not used as a row.
- **Two hosting groups are unreachable from the search machine.** `horn.ch`, `steckborn.ch`, `wilen.ch`,
  `bottighofen.ch`, `altnau.ch` and `trinkwasser.ch` do not answer at all (TCP connect timeout over https);
  `uttwil.ch`, `stettfurt.ch`, `schlatt.ch`, `wagenhausen.ch`, `amlikon-bissegg.ch`, `bettwiesen.ch`,
  `warth-weiningen.ch` answer with a 403 page. All of them were read through the text reader `r.jina.ai`; the
  affected rows say so in `notes`. `thurgauerzeitung.ch` puts a Cloudflare check in front of every article, which is
  why the Müllheim newspaper report is not cited.
- **The cantonal Wasserversorgungsatlas is confidential** ("Der Wasserversorgungsatlas ist vertraulich … werden auf
  ein begründetes Gesuch hin an bezeichnete Personen ausgeliehen") — the one register that would type every supply.
  Candidate for the "Needs a human" list.
- **No per-municipality origin dataset exists in the cantonal open data.** 475 datasets on `data.tg.ch` (CC BY 4.0)
  were searched through the API; the closest is "Grundwasseraustritte, -fassungen und -Anreicherungsanlagen", a point
  layer of intakes (wrong level: location of abstraction, not who is supplied).
- The water-hardness sheet per municipality (`kantlab.tg.ch`) gives no origin; it was used only to see which
  communes buy from several supplies (multi-range hardness such as Amriswil 15-39 or Egnach 16-36 °fH).

## Warnings for the merge

1. **The 21 trinkwasser.ch originals are still in `current_category`/`current_value_type`** and are now also
   `found`, filled from the supplier's live area page (the deep link in `data/places_ch_communes.csv` stops after the
   area id and returns 404; the row carries the working URL). The merge must not prefer the old table's dead URL, and
   for the 21 rows the old and the new value agree except Romanshorn and Roggwil (warning 3).
2. **Fourteen `found` rows are `confidence=low`.** Ten are `utility-level` (the WRK bulk supplier: Ermatingen,
   Münsterlingen, Berg, Kemmental, Wigoltingen, Bottighofen, Salenstein, Birwinken, Wäldi, Raperswilen — a joint board
   of exactly these communes with a single lake water works, not measured per commune). One is corporation-level
   (Zihlschlacht-Sitterdorf), one village-level (Bürglen), one supply-area-level (Hefenhofen, whose reading is the joint
   REA area "Amriswil/Hefenhofen") and one partial (Roggwil, three supplies with no municipality-wide share).
3. **Two rows differ from the old trinkwasser.ch original, both explained.** (a) **Romanshorn**: the old reading was
   `Mixed` because the pipeline also counted the area "Gemeinde Mellikon" — an Aargau commune whose network point falls
   inside the Romanshorn polygon. The town's own area is "Seewasser (100 %)", so the row is **Surface water**.
   (b) **Roggwil (TG)**: the original (`Groundwater`, 2023) is only the Freidorf-Watt district reading (spring 65 %,
   lake 35 %); Arbon Energie names Roggwil as a partly supplied commune (lake water) and the Egnach utility supplies
   Betenwil, Erbel, Esserswil and Ebnet (90 % lake), so the commune is **Mixed** (`confidence=low`).
4. **Kreuzlingen's supply area is missing from `data/places_ch_communes.csv`** although the city has a value here:
   the supplier entry declares its water as 100 % "Zugekauft", and `scripts/build_ch.py` drops areas with a bought-in share
   of 50 % or more. The same mechanism probably hides other Thurgau communes that buy all their water from a group.
   The trinkwasser.ch supplier page for Kreuzlingen now states "Seewasser (100 %)", which agrees with the row.
5. **Egnach is no longer `needs check`:** the Wasserversorgung Egnach now publishes both of its areas (Niederzone West
   "Seewasser (100 %)", Neukirch-Egnach-Winden "Quellwasser (10 %), Seewasser (90 %)"), so it is **Surface water**.
   Altnau, Güttingen, Matzingen, Berlingen and Homburg stay `needs check`: their group, plant or supplier list is
   named but no reachable page states a share for the commune itself.
6. **Berlingen is `needs check`:** the canton lists a lake water works named after the commune, but naming a plant is
   not a supply statement, and the plant also feeds neighbours.
7. **Populations** are GISCO POP_2021 throughout; the utilities' own "versorgte Einwohner" figures (Kreuzlingen
   23,407; Tägerwilen 5,761 incl. Gottlieben; Langrickenbach 1,580; Gachnang 4,730; Bürglen 4,141; Neunforn 1,116;
   Wagenhausen ≈1,800) are not used, to keep one population source.
8. `Bodensee (TG)` is a GISCO lake unit with 0 inhabitants and no supply of its own.
9. **Readings are as old as each supplier's last entry**: 2021 for Wängi, Lengwil, Bichelsee-Balterswil,
   Basadingen-Schlattingen and Romanshorn, 2022 for Hüttwilen and Fischingen, 2023 for Münchwilen, Kesswil and
   Roggwil, 2024 for Weinfelden and Wagenhausen, 2025/2026 for the rest, and 2015/16 for Schlatt. The year column
   carries that reading year, not the access date.

## Reuse terms

Recorded in `data/search/CH/reuse.csv` (22 rows added in the first pass, 29 in this one); nothing was dropped
because of its terms.

| `reuse` | `found` rows resting on it |
|---|---|
| `not allowed` | 37 — the 10 WRK rows, **24 trinkwasser.ch area pages** (SVGW Impressum: "All further rights are reserved"), Langrickenbach, Felben-Wellhausen, Tobel-Tägerschen |
| `allowed with conditions` | 0 (Berlingen's `needs check` row rests on the KWVP report: private use free, commercial use needs the publisher's consent) |
| `not stated` | 1 (Kreuzlingen — Energie Kreuzlingen's Impressum has a liability disclaimer only) |
| `not checked` | 20 — the 13 communal sources of the first pass plus 7 from this one (Bussnang, Stettfurt, Neunforn, Wagenhausen, Schlatt, Amlikon-Bissegg, Uttwil), whose hosts have no Impressum at `/impressum`; Homburg (`needs check`) is recorded the same way |

`not allowed` sources: **trinkwasser.ch (SVGW)** (site Impressum: "Where not otherwise noted in the legend, the
copyright in the published images lies with the SVGW … All further rights are reserved"), **Wasserversorgung Region
Kreuzlingen (WRK)** ("© WRK 2026. Alle Rechte vorbehalten"), **Gemeinde Langrickenbach**, **Gemeinde
Felben-Wellhausen**, **Gemeinde Tobel-Tägerschen** (all: "Für die Reproduktion jeglicher Elemente ist die
schriftliche Zustimmung der Urheberrechtsträger im Voraus einzuholen"). The facts they state (which kind of water a
commune drinks) are quoted with attribution; their text and images may not be redistributed.

## Checked by hand after the build

Five `found` rows were re-opened and re-read (URL, quote, category) on 2026-12-14, all from the new
trinkwasser.ch pass and all through the text reader:

| Municipality | URL | Quote re-read | Category |
|---|---|---|---|
| Frauenfeld | trinkwasser.ch/de/versorger/1460/thurplus/3203/frauenfeld | "Der Grundwasseranteil am gesamten Wasserverbrauch beträgt 100 %" (tab "Grundwasser (100%)") | Groundwater ✔ |
| Arbon | trinkwasser.ch/de/versorger/1134/arbon-energie-ag/3863/arbon | tab "Seewasser (100%)"; "Arbon + Steinach = vollversorgt … Roggwil = teilversorgt" | Surface water ✔ |
| Weinfelden | trinkwasser.ch/de/versorger/776/technische-betriebe-weinfelden-ag/2829/gemeinde-weinfelden | "Die Technische Betriebe Weinfelden AG versorgt die Gemeinde Weinfelden mit Trinkwasser." (tabs "Quellwasser (7%), Grundwasser (93%)") | Groundwater ✔ |
| Sirnach | trinkwasser.ch/de/versorger/994/ew-sirnach-ag-8370-sirnach/3197/… | "Die Gemeinde Sirnach hat zwei Grundwasser-Pumpwerke, beide liegen an der Murg und eine Quellfassung in Littenheid" (tabs "Quellwasser (9%), Grundwasser (90%)") | Groundwater ✔ |
| Egnach | trinkwasser.ch/de/versorger/1265/wasserversorgung-egnach/3262/niederzone-west and /3259/neukirch-egnach-winden | tab "Seewasser (100%)" for Niederzone West, "Quellwasser (10%), Seewasser (90%)" for Neukirch-Egnach-Winden | Surface water ✔ |

On the plain-text rendering of a trinkwasser.ch page the share tabs are missing (jina drops the tab strip); the same
URL fetched with `X-Return-Format: html` shows them, which is how the tab quotes above were re-read. One fetch of
`…/1265/wasserversorgung-egnach/3259/neukirch-egnach-winden` returned the site's 404 page once and the full page on
the two retries — a transient, not a dead link.

Earlier recheck (2026-12-10): Kreuzlingen, Steckborn, Affeltrangen, Tobel-Tägerschen, Langrickenbach — those rows are
unchanged.

Validation: `python data/search/validate_countries.py --require-leads CH_TG` → ALL OK.

## Helper scripts (not committed data)

| File | Purpose |
|---|---|
| `CH_TG/build_municipalities.py` | canton polygon from geo.admin.ch + LAU 2021 spatial join → `municipalities.csv` |
| `CH_TG/build_csv.py` | assembles `data/search/CH_TG.csv` from the researched rows (source strings, quotes, reuse notes); `TW_PASS` holds the trinkwasser.ch area-page readings |
| `CH_TG/region_map.json` | the trinkwasser.ch map data (`var regions`) joined to the 81 LAU polygons: commune → supply areas (not committed) |

Downloaded PDFs (the KWVP technical report, the drinking-water information sheets) are not committed; their URLs
are in the table above.
