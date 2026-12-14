# Kanton Aargau (CH-AG): drinking-water source search

Switzerland has no cantonal register of supply zones with their intakes, so this file is built from
[trinkwasser.ch](https://trinkwasser.ch/karte), the SVGW platform where each water supplier publishes the origin of its
water, plus the suppliers' and municipalities' own pages for the places trinkwasser.ch does not cover.

`data/search/CH_AG.csv` has one row per Aargau Einwohnergemeinde: **210 rows** (GISCO LAU 2021, built by spatial join,
see `CH_AG/municipalities.csv`).

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 121 | 493,423 (72% of 685,845) |
| `needs check` | 17 | 51,967 (8%) |
| `no source found` | 72 | 140,455 (20%) |
| **total** | **210** | **685,845** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 121 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 110 |
| medium | 2 |
| low | 9 |

No `found` row is `Surface water` or `Mixed`: every Aargau supply area that publishes a split takes more than half of
its water from springs or wells. Lake water appears only in the bought-in share of a few Limmattal and Seetal supplies
(Zufikon's own production is 75% lake water, Seengen buys in 54%), and those are the rows left as `needs check`.

## Datasets used

| Dataset | URL | What it gave | Rows |
|---|---|---|---|
| trinkwasser.ch map and supplier pages (SVGW) | https://trinkwasser.ch/karte | Per supply area: spring / ground / lake / bought-in percentages published by the supplier, plus its own description of the intakes and of the municipalities it serves. 150 areas fall in the 210 municipalities. | 109 `found`, 13 `needs check` |
| Eniwa Wasser AG, supply area "Aarau - Küttigen - Eppenberg-Wöschnau - Erlinsbach AG" | https://trinkwasser.ch/de/versorger/713/eniwa-wasser-ag/3309/aarau-kuttigen-eppenberg-woschnau-erlinsbach-ag | "Eniwa beliefert zusätzlich die Gemeinden Küttigen, Eppenberg-Wöschnau und Erlinsbach AG"; split 100% groundwater | Küttigen, Erlinsbach (low) |
| Wasserversorgung Rheinfelden, "Gesamtes Stadtnetz, Industrie ost, Nachbargemeinden" | https://trinkwasser.ch/de/versorger/979/wasserversorgung-rheinfelden/3837/gesamtes-stadtnetz-industrie-ost-nachbargemeinden | supplies its neighbours "teilweise", among them Kaiseraugst; split spring 10% / ground 90% | Kaiseraugst (low) |
| Gemeinde Böztal, "Bözen, Effingen, Elfingen, Hornussen" | https://trinkwasser.ch/de/versorger/1268/gemeinde-boztal/3624/bozen-effingen-elfingen-hornussen | "rund 3000 Menschen in den Ortsteilen Bözen, Effingen, Elfingen und Hornussen … mit Quell- und Grundwasser" | Effingen, Elfingen, Hornussen (low) |
| VWV Bözberg, "Gemeinden Bözberg und Mönthal" | https://trinkwasser.ch/de/versorger/1203/vwv-bozberg/1084/gemeinden-bozberg-und-monthal | names Mönthal and the "Hochzone Villnachern"; 75% of its water is bought in | Mönthal, Villnachern (`needs check`) |
| Wasserverband Oberhof-Wölflinswil | https://trinkwasser.ch/de/versorger/1206/wasserverband-oberhof-wolflinswil/2058/oberhof-und-wolflinswil | association of Oberhof and Wölflinswil; 100% spring water | Oberhof (low) |
| Wasserversorgung Niederwil und Fischbach-Göslikon | https://trinkwasser.ch/de/versorger/1239/wasserversorgung-niederwil-und-fischbach-goslikon/3678/niederwil-fischbach-goslikon | one supply for both municipalities | Fischbach-Göslikon (low) |
| IKA Werkhof Birrfeld, "Birr und Birrhard" | https://trinkwasser.ch/de/versorger/854/ika-werkhof-birrfeld/3045/birr-und-birrhard | one supply for both municipalities | Birrhard (low) |
| Wasserversorgung Brugg | https://trinkwasser.ch/de/versorger/907/wasserversorgung-brugg/2551/wasserversorgung-brugg | "hauptsächlich aus drei Grundwasserpumpwerken"; split spring 4% / ground 96% | Brugg |
| Wasserversorgung Klingnau | https://trinkwasser.ch/de/versorger/1392/wasserversorgung-klingnau/2048/wasserversorgung-klingnau | groundwater from Döttingen's Unterwald works; split 100% groundwater | Klingnau |
| Wasserversorgung Oeschgen | https://trinkwasser.ch/de/versorger/1555/wasserversorgung-oeschgen/2988/oeschgen | "Quell- und Grundwasser"; split 100% groundwater | Oeschgen |
| Hausen AG | https://trinkwasser.ch/de/versorger/1190/hausen-ag/3940/hausen-ag | whole volume bought from REWA, "Quell- und Grundwasserfassungen" | Hausen (medium, utility-level) |
| Gemeinde Dottikon, Wasserversorgung | https://www.dottikon.ch/wasserversorgung/ | own groundwater works at Schützenhaus, springs at Tieffurt and Rotenbühl, a small bought-in part | Dottikon (medium) |
| Kanton Aargau, AfU, Leitbild Wasserversorgungen Aargau 2007 | https://www.ag.ch/media/kanton-aargau/bvu/umwelt-natur/grundwasser/trinkwasser/afu-leitbild-wasserversorgungen-ag.pdf | Cantonal context only (below); no per-municipality origin | 0 |

### Cantonal context (not used in rows)

The AfU's Leitbild 2007 puts the canton's abstraction in 1998/99 at **31.7% spring water, 67.2% groundwater and 1.2%
imported from outside the canton** ("Der Anteil des Quellwassers an der Gesamtgewinnung beträgt rund ein Drittel"), and
records that 17 supplies were spring-only, 43 had no groundwater intake of their own and 14 depended entirely on
bought-in water. That figure belongs in the README, not in a row.

## How the file was built

1. **Municipality list** (`CH_AG/build_municipalities.py`): the cantonal polygon of Aargau from the official swisstopo
   layer `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (geo.admin.ch MapServer, EPSG:4326), joined to the GISCO
   LAU 2021 CH polygons by **area overlap above 50%**, measured in EPSG:2056. A point-in-polygon test was not used: the
   LAU polygons are generalised to 1:1M and a representative-point test put Dietikon (ZH) and Olten (SO) inside
   Aargau. With the area test every selected unit is above 90% inside the canton and every rejected neighbour below
   10%, so the threshold is not delicate. The lake unit `CH9174 Hallwilersee (AG)` (population 0) was dropped, leaving
   210 municipalities. Eppenberg-Wöschnau (BFS 2574) touches the canton boundary but is a Solothurn municipality
   (swisstopo: `kanton SO`) — it is correctly outside, even though Eniwa supplies it with Aargau water.
2. **Region-wide pass** (`CH_AG/build_csv.py`): every supply area on trinkwasser.ch inside an Aargau municipality, with
   the latest reading that carries a complete split (the four percentages sum to at least 90; a few suppliers publish a
   stray reading such as "ground 1%", which is ignored and the previous complete reading used instead). A kind above
   50% wins; spring and groundwater count as Groundwater, lake water as Surface water; 50% or more bought in leaves the
   majority unknown. Municipalities whose areas disagree would be Mixed (none in the end). These rows start with
   `region-wide: trinkwasser.ch supplier readings` in `notes`.
3. **Bulk-supplier statements** for places with no area of their own whose supplier names them as served (table above):
   `confidence=low`, "utility-level" in `notes`.
4. **Gap pass**: the suppliers' own descriptions on trinkwasser.ch and, where reachable, the municipality's water page,
   largest population first.

## What was not found, and why

- **72% of the population, not the 80% target.** The missing places are concentrated in municipalities that are not on
  trinkwasser.ch at all: Reinach (8,781), Aarburg (8,376), Menziken (6,519), Gebenstorf (5,461), Seon (5,223), Berikon
  (4,756), Rudolfstetten-Friedlisberg (4,508), Sins (4,278), Widen (3,779), Ennetbaden (3,501), Beinwil am See (3,361),
  Unterkulm (3,134), Murgenthal (3,013), Turgi (3,004), Sarmenstorf (2,929), Boswil (2,873), Endingen (2,565),
  Hägglingen (2,445), Eiken (2,301). Their sites refused the search machine on 2026-12-10 (HTTP 403 from the shared
  municipal CMS, or no answer), and the Internet Archive had no snapshot of their water pages. 17 of the 72
  `no source found` rows carry that documented negative; the other 53 are `not searched (time box)`, plus 2 whose
  only trinkwasser.ch area has a misplaced point (warning 6).
- **`needs check` (17 rows, 51,967 people).** The reading gives the origin of the supplier's own water but 50% or more
  of the volume is bought from another supplier whose water is not described: Oftringen (14,101; 90% bought in), Zufikon
  (lake 75% of own production, 80% bought in), Seengen, Lupfig, Birmenstorf, Waltenschwil, Dintikon, Jonen, Mägenwil,
  Oberlunkhofen, Remetschwil, Bözberg, Hendschiken, Habsburg, plus Mönthal and Villnachern (part of the VWV Bözberg
  supply, 75% bought in). Döttingen is the seventeenth: its own page only says it is in a water association with
  Klingnau, and Klingnau's page shows the Unterwald well field is Döttingen's, but Döttingen publishes no split.
- **No Aargau register of supply zones exists** (checked: AfU Trinkwasserversorgung pages, the Leitbild, the AGIS
  public WMS, the Amt für Verbraucherschutz, SVGW, BFS, BAFU — see `data/search/CH/leads.md`).

## Warnings for the merge

1. **Trinkwasser.ch deep links in `data/places_ch_communes.csv` now return 404.** The supplier URLs there look like
   `…/de/versorger/{supplier}/{slug}/{reading}`, but the site now needs the area slug as well
   (`…/{reading}/{area-slug}`). All 130 URLs in `CH_AG.csv` were rebuilt from the map page's own tooltip links and
   return HTTP 200 (checked 2026-12-10).
2. **Two municipalities differ from `places_ch_communes.csv`.** Rupperswil and Wölflinswil are `Mixed` there and
   `Groundwater` here: `scripts/build_ch.py` takes the newest reading, and for 2026 those two suppliers entered a stray split
   ("ground 1%" and "spring 3%") that `classify()` turns into `Mixed`. Their last complete readings (2025, and 2024/2025)
   are 100% groundwater and 100% spring water. Ignoring readings whose split does not sum to about 100 would fix both.
   `current_category` in this file still carries the existing value, so nothing is overwritten.
3. **Utility-level rows.** Nine `found` rows rest on a supplier saying it serves the place (Küttigen, Erlinsbach,
   Kaiseraugst, Effingen, Elfingen, Hornussen, Oberhof, Fischbach-Göslikon, Birrhard) and one on a bulk purchase
   (Hausen); all are `confidence=low` or `medium` and say so in `notes`.
4. **LAU 2021 is not today's municipality list.** 210 Einwohnergemeinden in LAU 2021, about 197 today: Turgi merged
   into Baden in 2024 and several Zurzach-district municipalities merged in 2022–2023, so some rows are places that no
   longer exist as municipalities. They keep their LAU 2021 code, which is what the map joins on.
5. **`population`** is GISCO LAU 2021 `POP_2021`, not a current figure.
6. **Two trinkwasser.ch areas have a wrong point and are excluded.** Infrastruktur Zürichsee AG placed its
   "Meilen, Mittlere Versorgungszone" 24 km from its four sibling zones, inside **Oberrüti (AG)**, and Gemeinde Obergoms
   placed "Obergoms Hungerberg und Gerendorf" 111 km away, inside **Siglistorf (AG)**. `scripts/build_ch.py` has no such filter,
   so `data/places_ch_communes.csv` currently types Oberrüti and Siglistorf from these two points (`Groundwater`).
   `CH_AG.csv` leaves both as `no source found` and says why. Filtering areas whose name starts with another
   municipality's name, or areas far from their supplier's other areas, would fix `scripts/build_ch.py`.
7. **Year.** `year` is the year the supplier gave the reading. One supplier entered 2027 (Bremgarten) ahead of the
   calendar; it is recorded as published, not corrected.
8. **The `source_url` of a `region-wide` row is one supply area's page** (the newest one used). A municipality with
   several areas has all of them, with their shares and years, in `evidence`.

## Reproducing

```bash
python data/search/CH_AG/build_municipalities.py   # needs the LAU 2021 shapefile in the main checkout
python data/search/CH_AG/build_csv.py              # needs data/raw/ch_trinkwasser/karte.html (build_ch.py's download)
python data/search/validate_countries.py --require-leads CH_AG
```

`CH_AG/municipal_water.py`, `CH_AG/muni2.py` and `CH_AG/getpage.py` are the helpers used to open municipal pages from
this machine (DNS-over-HTTPS fallback, Internet Archive fallback). No downloaded page, PDF or spreadsheet is committed.
