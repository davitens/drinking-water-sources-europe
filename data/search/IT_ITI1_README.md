# Italy — Toscana (NUTS 2 ITI1): drinking-water source search

Toscana = the provinces of Massa-Carrara (045), Lucca (046), Pistoia (047), Firenze (048), Livorno (049),
Pisa (050), Arezzo (051), Siena (052), Grosseto (053) and Prato (100).
**273 municipalities**, 3,668,333 inhabitants (GISCO LAU 2021, `data/search/lau_2021_list.csv`).

Output: `data/search/IT_ITI1.csv`. Municipality list: `data/search/IT_ITI1/municipalities.csv`.
Helper scripts and the per-source extracts are in `data/search/IT_ITI1/`.

## Counts

| Status | Municipalities | Population |
|---|---|---|
| `found` | 268 | 3,649,739 |
| `needs check` | 0 | 0 |
| `no source found` | 5 | 18,594 |
| **total** | **273** | **3,668,333** |

Sourced population (status `found`): **99%** of the file's population.

| `found_category` | Count |
|---|---|
| Groundwater | 199 |
| Mixed | 57 |
| Surface water | 11 |
| Desalinated seawater | 1 (Isola del Giglio) |
| blank (`no source found`) | 5 |

| `confidence` | Count |
|---|---|
| high | 35 |
| medium | 121 |
| low | 112 |
| blank | 5 |

The 112 `low` rows are the utility-level ones: GAIA (45), Nuove Acque (34), ASA (32) and one
Publiacqua row (Lastra a Signa).

By province:

| Province | found | needs check | no source found |
|---|---|---|---|
| 045 Massa-Carrara | 16 | 0 | 1 (Zeri) |
| 046 Lucca | 33 | 0 | 0 |
| 047 Pistoia | 20 | 0 | 0 |
| 048 Firenze | 38 | 0 | 3 |
| 049 Livorno | 19 | 0 | 0 |
| 050 Pisa | 37 | 0 | 0 |
| 051 Arezzo | 36 | 0 | 0 |
| 052 Siena | 34 | 0 | 1 (Monteroni d'Arbia) |
| 053 Grosseto | 27 | 0 | 0 |
| 100 Prato | 7 | 0 | 0 |

## What the file rests on

Tuscany has one water authority (Autorità Idrica Toscana, AIT) and seven operators. The AIT page
"Qualità dell'acqua erogata" lists all seven and links to each one's water-quality section:
<https://www.autoritaidrica.toscana.it/it/page/87964>. Each operator publishes its own supply
information, and that is what the rows rest on:

| Operator | Comuni | Unit of the evidence | URL |
|---|---|---|---|
| Publiacqua S.p.A. (ATO3 Medio Valdarno) | 46 | Municipality, or the supply zone serving it | <https://www.publiacqua.it/qualita/firenze> (one page per comune) and the quality tool <https://www.publiacqua.it/acqua-territorio/intorno-a-te/qualita> |
| Acque S.p.A. (ATO2 Basso Valdarno) | 55 | Homogeneous supply zone ("zona di fornitura omogenea", codes RISnnn) | <https://qualita.acque.net/PortaleUtentiAllacci/Client/qualita-acqua>; the per-zone text is served by `.../server/appservices/ApplicationWS.asmx/GetRISDescription`, the zone polygons by `GetBasins` |
| Acquedotto del Fiora S.p.A. (ATO6 Ombrone) | 54 | Supply zone of the quality map (one sheet per zone, with a "Descrizione del sistema idrico") | <https://www.fiora.it/azienda/acqua-e-territorio/qualita-dellacqua/>; the polygons are `wp-content/plugins/kaliacqua/public/poligoni.kml`, the text is returned by `wp-admin/admin-ajax.php` (action `get_info_layer`) |
| Nuove Acque S.p.A. (ATO4 Alto Valdarno) | 35 | Utility (company-wide split in the annual report); Arezzo by name | <https://nuoveacque.it/qualita-dell-acqua/> and the annual reports under <https://nuoveacque.it/chi-siamo/bilanci/> |
| ASA S.p.A. (ATO5 Toscana Costa) | 32 | Utility (intake counts) | <https://www.asaspa.it/territorio-e-sostenibilita/territorio/> |
| GAIA S.p.A. (ATO1 Toscana Nord) | 45 | Utility (source counts and volumes) | <https://www.gaia-spa.it/index.php/qualita-dell-acqua/qualita-dell-acqua> and the 2025 sustainability report |
| Geal S.p.A. (Lucca) | 1 | Utility (whole network) | <https://www.geal-lucca.it/acquedotto-lucca/> |

Numbers behind the rows:

- **Publiacqua** — 46 comuni, of which 35 have a per-comune page (`/qualita/<comune>`, e.g. Firenze,
  Scandicci, Rufina) and 11 are covered by the zone sheet of the quality tool. The operator's 2025
  sustainability report gives the company split ("over 60% from surface water").
- **Acque** — 247 supply zones, 239 with an origin sentence; 55 comuni. The zone polygons were
  intersected with the operator's own comune polygons (ArcGIS `WMS_AC/Portale_Allacci/MapServer/2`);
  a comune takes the origin of the zones that cover it, and `Mixed` where the zones it lies in differ.
- **Acquedotto del Fiora** — 260 zones in the KML, 239 with a description, 54 comuni. The sheets say
  which adduction main (Fiora, Vivo, Arbure) or which local source feeds each zone. The three mains
  carry spring water from the Monte Amiata aquifer, as the operator's own page explains:
  "AdF preleva l'acqua ... dalle sorgenti di falda, dai campi pozzi, dalle captazioni superficiali
  (invasi, mari)" and "il fabbisogno ... coperto dall'acqua del Monte Amiata è di circa il 55%"
  (<https://www.fiora.it/azienda/acqua-e-territorio/impianti-reti-e-altri-servizi>). Their sheets are
  therefore typed `Groundwater` unless they name reservoirs (`invasi`), which happen in Follonica,
  Rapolano Terme and San Casciano dei Bagni — the same three the operator names in its 2019
  investment report.
- **GAIA** — 2025 sustainability report: 1,153 sources (997 springs, 19 surface intakes, 137 wells);
  46% of the volume from springs and 52.3% from wells. Applied to all 45 comuni it serves.
- **ASA** — "329 Pozzi / 153 Sorgenti / 5 Captazioni superficiali" for 32 comuni.
- **Nuove Acque** — 2025 report: 306 wells (19.6% of the volume), 580 springs (10.6%), 15 surface
  intakes plus imports from the Vivo aqueduct and the Montedoglio dam (69.8%).

## Rows that are not plain groundwater

- **Isola del Giglio (053012)** — `Desalinated seawater`, medium. The AdF sheets for Giannutri and
  Giglio Porto say the system "è alimentato unicamente dal dissalatore per acqua di mare".
- **Firenze (048017)**, **Prato (100005)**, **Bagno a Ripoli, Fiesole, Impruneta, Signa, Figline e
  Incisa, Barberino di Mugello, Barberino Tavarnelle** — `Surface water`: the Arno, the Bilancino,
  Migneto and Calvanella reservoirs and the Fabbrica lakes.
- **Cavriglia (051013)** — `Mixed`, high: the operator's own sheet calls the supply "acqua miscelata
  di varia origine … di pozzi, di sorgente, superficiale (dagli invasi Orma del Diavolo e Scaglie)".
- **Pontassieve (048033)** — `Mixed`, medium: the town from the Sieve river, the other localities from
  wells and springs.
- **Arezzo (051002)** — `Surface water`, medium: "come tutta la rete di distribuzione aretina,
  alimentato dall'acqua di Montedoglio" (TTV, 23 January 2025).
- **Follonica, Rapolano Terme, San Casciano dei Bagni** — `Mixed`: their AdF sheets list "pozzi,
  sorgenti e invasi" together.

## Not searched, and why

Five municipalities are `no source found`:

- **Zeri (045017)** — the only Massa-Carrara comune GAIA does not serve ("16 Comuni della Provincia di
  Massa-Carrara (tutti tranne Zeri)"); no operator page found in the time box. `not searched (time box)`.
- **Firenzuola, Marradi, Palazzuolo sul Senio (048018, 048026, 048031)** — the three Mugello comuni
  that are not in Publiacqua's list of 46 and not in any other operator's list. Not searched.
- **Monteroni d'Arbia (052017)** — no supply zone of AdF's quality map matches the comune and no other
  operator lists it. `not searched (time box)`.
- **Pontassieve (048033)** is `Mixed`: its turn is fed by the Sieve river and most of the other
  localities by wells and springs, so no kind is above 50%.

## What was tried and did not give a per-municipality source

- **ISTAT Censimento delle acque per uso civile 2020** — abstraction by kind of source by region and
  river-basin district only; it is the table behind the existing regional average, not a source for
  these rows.
- **Regione Toscana open data (`dati.toscana.it`)** — a search for "acqua potabile" returns only two
  fountain (fontanello) datasets (Prato, Firenze); no supply-source dataset.
- **ARERA / AIT reports** — performance and quality indicators per operator, no source type.
- **Nuove Acque per-comune pages** — the "Ricerca acquedotto-comune" form needs a POST that the site
  would not accept from this machine, and `nuoveacque.it` PDFs could not be downloaded here (the server
  resets TLS connections from curl/urllib), so the company-wide split and the Arezzo news item are used
  instead. The operator's 2020 and 2023 annual reports do name Arezzo, Cortona and Castiglion
  Fiorentino as supplied from the Montedoglio reservoir; the PDF could not be opened here, so only
  Arezzo is typed `Surface water`, on the openable news page.
- **ASA per-comune PDFs** — the map at <https://www.asamap.it/etichette> lists one "etichetta" per
  acquedotto and comune (ACQnnn) but the label carries analytical parameters only, not the source type.
- **GAIA per-comune data** — the quality section embeds a Power BI report (not scrapable, not
  quotable), so the utility-level figures are used.

## Merge warnings

1. **Utility-level rows, confidence `low`.** GAIA (45), Nuove Acque (34) and ASA (32) publish only a
   company-wide split; those 111 rows apply it to every comune the operator serves and say
   "utility-level" in `notes`. They are better than the regional average but must not outrank a
   per-municipality source if one appears later.
2. **Acque and AdF rows are zone-level, not comune-level.** A comune takes the category of the supply
   zones that cover it (Acque: intersection of the zone polygons with the operator's comune polygons;
   AdF: the zone sheet filed under the comune). For comuni split across several zones of different
   kinds the row is `Mixed` and the evidence says how many zones of each kind there are. Volumes per
   zone are not published, so the 50% rule could not be applied by volume.
3. **Magliano in Toscana (053013)** — AdF files the sheet "Magliano - Montiano - Pereta" under
   Grosseto, but all three names are localities of Magliano in Toscana. The row uses that sheet and
   says so in `notes`; check it if AdF ever republishes the map.
4. **Isola del Giglio** is typed `Desalinated seawater` on the strength of its two zone sheets
   (Giannutri and Giglio Porto); the second sheet is also a desalination plant, but the category rests
   on the zone text, not on volumes.
5. **Name spellings.** AdF, Acque and Nuove Acque use older comune names: "Rio Marina" and
   "Rio nell'Elba" (now `Rio`, 049021), "Castelnuovo Val di Cecina" (`Castelnuovo di Val di Cecina`),
   "Piteglio"/"San Marcello Pistoiese" (now `San Marcello Piteglio`), "Pratovecchio"/"Stia"
   (`Pratovecchio Stia`), "Laterina"/"Pergine Valdarno" (`Laterina Pergine Valdarno`),
   "Castelfranco di Sopra"/"Pian di Scò" (`Castelfranco Piandiscò`), "San Giovanni d'Asso" (now part of
   `Montalcino`). All are mapped in `assign.py`; a rerun needs those aliases.
6. **Cross-border operators.** Acque also serves Montecarlo, Porcari, Altopascio, Capannori and Villa
   Basilica (Lucca province) and several Pistoia comuni; GAIA serves two Pistoia comuni (Abetone
   Cutigliano, San Marcello Piteglio). The rows follow the operator, not the province.
7. **Population** is `POP_2021` from the LAU file for all 273 rows; none is missing.
8. **`current_category` / `current_value_type` are blank** on purpose: the existing pipeline value for
   Toscana is the ISTAT regional average in `data/places_it_average_communes.csv`, which is not a
   source for these rows.
9. The helper CSVs in `data/search/IT_ITI1/` (`fiora_zones.csv`, `acque_zones.csv`,
   `acque_comune_zones.csv`, `publiacqua_ajax.csv`) hold the full per-zone extracts. They are text,
   not the downloaded PDFs.

## Re-checked before committing

Five `found` rows were reopened on 2026-12-10 and the URL, quote and category confirmed:

| Municipality | Category | Source | What it says |
|---|---|---|---|
| Firenze (048017) | Surface water | [publiacqua.it/qualita/firenze](https://www.publiacqua.it/qualita/firenze) | "L'approvvigionamento idrico nel comune di Firenze è assicurato per circa il 90% dall'impianto dell'Anconella, che rende potabile l'acqua del fiume Arno" |
| Empoli (048014) | Groundwater | [qualita.acque.net](https://qualita.acque.net/PortaleUtentiAllacci/Client/qualita-acqua) | Zone RIS240: "La risorsa idrica distribuita nella zona di fornitura omogenea denominata RIS240-FARFALLA è alimentata prevalentemente da acqua sotterranea di pozzo" |
| Grosseto (053011) | Groundwater | [fiora.it qualità dell'acqua](https://www.fiora.it/azienda/acqua-e-territorio/qualita-dellacqua/) | Zone "Batignano - Braccagni - Bon. Olivetone": "Il sistema idrico è alimentato unicamente dalla risorsa della Dorsale di adduzione FIORA" |
| Massa (045010) | Groundwater | [GAIA bilancio 2025](https://www.gaia-spa.it/images/GESTORE/Bilanci/doc-pdf/Bilancio_2025/Bilancio_di_Sostenibilit%C3%A0_2025.pdf) | "997 sorgenti, 19 captazioni superficiali e 137 pozzi attivi ... il prelievo da sorgenti si attesta a circa il 46% del totale, mentre quello da pozzi al 52,3%" |
| Cecina (049007) | Groundwater | [ASA territorio](https://www.asaspa.it/territorio-e-sostenibilita/territorio/) | Intake figures "329 Pozzi / 153 Sorgenti / 5 Captazioni superficiali" for the 32 comuni served |

All 41 distinct non-`ajax` URLs in the CSV were requested on 2026-12-10: every Publiacqua, Fiora,
Acque, GAIA, Geal and TTV URL returned HTTP 200. The 13 Publiacqua quality-service URLs
(`/ajax/qualita/get/scheda?comune=…`) were each called and returned HTTP 200 with the quoted zone
sheet. The two `nuoveacque.it` and one `asaspa.it` addresses were loaded with a browser-side fetcher
(the sites reset `curl`/`urllib` TLS connections from this machine); they are the pages quoted.

## Reproducing

```bash
python data/search/IT_ITI1/scan_publiacqua.py         # /qualita/<comune> pages      -> publiacqua_scan.csv
python data/search/IT_ITI1/fetch_publiacqua_ajax.py   # zone sheet per comune        -> publiacqua_ajax.csv
python data/search/IT_ITI1/fetch_acque.py             # 247 zones, origin text       -> acque_zones.csv
python data/search/IT_ITI1/map_acque_zones.py         # zone polygons x comuni       -> acque_comune_zones.csv
python data/search/IT_ITI1/fetch_fiora.py             # 260 zones, sheet text        -> fiora_zones.csv
python data/search/IT_ITI1/assign.py                  # comune -> operator
python data/search/IT_ITI1/build_rows.py              # -> data/search/IT_ITI1.csv
python data/search/validate_countries.py IT_ITI1
```

The scripts read from `/tmp/opencode/iti1/` and write there; nothing downloaded is committed.
