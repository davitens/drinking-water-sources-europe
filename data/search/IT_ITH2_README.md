# Italy, Provincia Autonoma di Trento (NUTS-2 ITH2): main drinking-water source per comune

Output: `data/search/IT_ITH2.csv`, 166 rows, one per GISCO LAU 2021 unit with `LAU_ID` starting `022`
(the province of Trento). Population 544,745 (GISCO `POP_2021`), matching the province's ~545,000.

The municipality list is `data/search/IT_ITH2/municipalities.csv`; the builder is
`data/search/IT_ITH2/build_ith2.py` (it holds the per-comune intake counts and the evidence texts).

## Result

| Status | Comuni | Population |
|---|---|---|
| found | 139 | 480,344 |
| needs check | 19 | 55,470 |
| no source found | 8 | 8,931 |

| Category | Comuni |
|---|---|
| Groundwater | 139 |
| Surface water | 0 |
| Mixed | 0 |
| (blank) | 27 |

| Confidence | Comuni |
|---|---|
| low | 139 |
| (blank) | 27 |

Sourced population: **88%** of the file (`validate_countries.py`), above the 80% target.

**Every `found` row is `confidence = low`**: the category is read from the province's register of
drinking-water *intakes located in the comune*, not from a statement of what the utility delivers to it.
`notes` says "intake-level" on every row and gives the counts.

## The dataset used

Trentino is the one Italian province whose drinking-water intakes are published as an open, georeferenced
cadastre with the kind of intake explicit. It is the **Carta delle Risorse Idriche** of the Piano
Urbanistico Provinciale (art. 21 of the norms of implementation; approved by D.G.P. 2248/2008, updated by
D.G.P. 1941/2018, refreshed about every three years by the Servizio Geologico with APRIE). Its own
description says the map

> "individua le sorgenti, i pozzi e le acque superficiali utilizzate a scopo potabile con qualsiasi
> portata comprese le sorgenti di acque minerali attualmente in concessione nonché le sorgenti ritenute
> strategiche … che potrebbero costituire riserve future"

(identifies the springs, wells and surface waters used for drinking water at any yield, including mineral
springs in concession and springs held as future reserves), and the PTA 2022-2027 confirms it covers

> "le captazioni di acqua destinate all'uso potabile per l'alimentazione di acquedotti pubblici"

(the abstractions of water for drinking use that feed public aqueducts).

Three point layers, downloaded on 2026-12-10 (EPSG:25832, updated 2026-12-03):

| Layer | Points | Metadata page | Vector download |
|---|---|---|---|
| Sorgenti (tutelate) | 1,853 springs | https://siat.provincia.tn.it/geonetwork/srv/ita/catalog.search#/metadata/p_TN_f1c4eec0-911a-4f04-91dc-37da7fc552f1 | https://siatservices.provincia.tn.it/idt/vector/p_TN_f1c4eec0-911a-4f04-91dc-37da7fc552f1.zip |
| Pozzi (tutelati) | 157 wells | https://siat.provincia.tn.it/geonetwork/srv/ita/catalog.search#/metadata/p_TN_d3e0a406-dc82-4049-90e3-8bf365e4ebd1 | https://siatservices.provincia.tn.it/idt/vector/p_TN_d3e0a406-dc82-4049-90e3-8bf365e4ebd1.zip |
| Acque superficiali | 31 surface intakes | https://siat.provincia.tn.it/geonetwork/srv/ita/catalog.search#/metadata/p_TN_a387306b-ba44-4c6a-8836-fbd043956350 | https://siatservices.provincia.tn.it/idt/vector/p_TN_a387306b-ba44-4c6a-8836-fbd043956350.zip |

Supporting documents (not data sources for a row):

- PTA 2022-2027, Relazione di sintesi, p. 17 (the Carta as the reference for drinking-water abstractions;
  https://www.appa.provincia.tn.it/Documenti-e-dati/Documenti-tecnici-di-supporto/Piano-di-Tutela-delle-acque-2022-2027).
- Municipal boundaries used for the join: layer "Limiti comuni" of
  https://geoservices.provincia.tn.it/agol/rest/services/appa/Servizio_AGOL_Comuni_Provincia/MapServer/1
  (field `istat`, zero-padded to the 6-digit ISTAT/LAU code; 166 polygons).

### How it was joined and typed

The three layers carry **no municipality field**, so every point was joined to the municipal polygons
(point-in-polygon, `sjoin` in GeoPandas). Three springs fall outside every polygon (border cases); each
was assigned to the nearest comune (Capriana, Grigno, Tesero) — this is noted here, not in the rows.
Result: 1,853 springs, 157 wells and 31 surface intakes all placed in the 166 comuni.

Keyword rule applied (CONTRIBUTING.md, "How to read the source's words"): a list of intakes with **no
shares** only gives a category when every intake of the comune is of one kind.

- **139 comuni** have springs and/or wells and **no** surface-water intake. Springs and wells are both
  Groundwater → `Groundwater`, `found`, `confidence = low`.
- **19 comuni** have groundwater intakes *and* at least one surface-water intake (a stream or a lake).
  Two kinds, no volumes, no share → `needs check`, no category.
- **8 comuni** have no drinking-water intake of their own in the register → `no source found` (the
  absence is the documented finding; these are **not** "not searched" rows).

## Cross-checks

- The existing regional average in `data/places_it_average_communes.csv` for Trentino-Alto Adige is
  groundwater 98% / surface water 2% (ISTAT CensAcque2020 tav. 3). It was **not** copied into any row, but
  it agrees with the register: 2,010 groundwater intakes against 31 surface intakes (**98.5% / 1.5% by
  number of intakes**), and 139 of 166 comuni with groundwater only.
- Rovereto: the register gives 2 springs and 5 wells for the comune, and the comune's own release of
  12/08/2026 speaks of "una lieve flessione della sorgente di Spino" in a province where "diverse località
  del Trentino affrontano serie difficoltà per la siccità"
  (https://www.comune.rovereto.tn.it/Novita/Comunicati/Acqua-potabile-nessuna-emergenza-a-Rovereto-ma-si-raccomanda-un-uso-responsabile).
  The named spring matches the register; the comune page was opened but is not the row's source.
- Lavis and Mezzolombardo have no spring at all and 1 and 3 wells: both sit on the Rotaliana plain, where
  the register shows wells only.

## What was searched and rejected

- **ISTAT Censimento delle acque 2020** — regional only; it is the source of the existing average, not of
  a per-comune value.
- **Open Data Trentino (`dati.trentino.it`)** — 28 datasets for "acqua", all provincial indicators
  (water supplied per capita, leaks, abstraction for drinking use) or WISE-SoE quality reports; no table of
  supply sources per comune.
- **APPA Trento** (Agenzia provinciale per la protezione dell'ambiente) — the "Acqua" section and the
  SIA Acqua WebGIS publish monitoring of water bodies and of drinking-water *quality*, not the source of
  each acquedotto; its drinking-water reporting is aggregated. The PTA annexes give pressures on water
  bodies, not a per-comune source split.
- **ARERA** — operator performance indicators, no source type (as `docs/potential_sources.md` already notes).
- **"Derivazioni idriche attive"** (the province's register of 100k+ water abstractions, CC0,
  https://siatservices.provincia.tn.it/idt/vector/p_TN_0ee6892f-280f-4119-924b-2c37dd71e275.zip) — a very
  good register, but it has **no field for the use** of the water and no municipality field, so it cannot
  be filtered to drinking water. Rejected for that reason; the Carta delle Risorse Idriche is the
  drinking-water subset of the same cadastre and was used instead.
- **Geocatalogo SIAT (CSW)** — searched for acquedotto, servizio idrico, serbatoio, captazione,
  potabilizzazione, uso potabile: nothing beyond the Carta layers above.
- **APRIE / Provincia pages** (Ufficio gestione integrata acque, Agenzia per le risorse idriche e
  l'energia) — organisational pages, no per-comune source table. There is no public "Piano d'ambito" of
  the water service: the "Consorzio EGATO Trentino" found on the province site is the **waste** ATO, not
  water.

## What was not searched (time box)

Nothing is left as `not searched (time box)`: all 166 comuni are covered by the register. What was **not**
done is the per-comune web pass of CONTRIBUTING.md step 2 (individual utility and comune pages), except
Rovereto. Doing it would raise confidence for the largest comuni but should not change many categories:
in Trentino the acquedotti are communal or per-Comunità di valle and draw from springs in or next to the
village, and the register already names every drinking-water intake of the province.

## Municipalities that need a follow-up

`needs check` (19) — both kinds of intake in the comune, no shares published; largest first:
Levico Terme, Ledro, Primiero San Martino di Castrozza, Baselga di Pinè, Cavalese, San Giovanni di Fassa-Sèn
Jan, Pinzolo, Tesero, Moena, Ville di Fiemme, Borgo d'Anaunia, Tenno, Vermiglio, Bedollo, Segonzano,
Molveno, Mezzana, Lona-Lases, Pellizzano. Several are cases where one or two small stream intakes stand
beside dozens of springs (Levico Terme: 46 springs, 2 wells, Rio di Valle Scura; Primiero: 40 springs, 4
wells, Rio Neva); a utility statement (Comunità di valle / comune) would settle them, and most would
probably end as Groundwater.

`no source found` (8) — no drinking-water intake inside the comune, so the water is imported and its
origin is not published: Aldeno, Albiano, Romeno, Sanzeno, Terzolas, Carzano, Dambel, Cis. Aldeno,
Albiano and the others are small valley comuni next to Trento and the Val di Non; the acquedotto that
serves them (Trento's or the Comunità della Val di Non's) would have to be identified.

## Notes for the merge

- **All 139 found rows are intake-level (`confidence = low`).** They are not measurements of what reaches
  the taps. Treat them like the German/Polish abstraction tables (they rank below a supply register), not
  like SISE-Eaux.
- **The register's registration unit is the intake, not the network.** A comune whose aquedotto is fed
  from a spring in the neighbouring comune keeps that spring's count in the neighbouring comune, so a
  small comune can legitimately show 0 intakes (the 8 above).
- The layer includes **mineral springs in concession and springs held as future reserves**; both are
  groundwater, so they cannot turn a Groundwater row into another category, but they inflate the spring
  counts slightly.
- The three points outside all municipal polygons were snapped to the nearest comune; without that, three
  comuni would lose one spring each and no category would change (Tesero and Capriana have dozens of
  springs; Grigno keeps its springs).
- No duplicate `lau_id`; every one of the 166 listed municipalities has exactly one row;
  `python data/search/validate_countries.py IT_ITH2` passes.

## Five random `found` rows rechecked (2026-12-10)

Each was re-counted independently from the three downloaded layers and its URL opened again.

| lau_id | Comune | Category | What was confirmed |
|---|---|---|---|
| 022130 | Ospedaletto | Groundwater | 2 springs, 1 well, 0 surface intakes; all groundwater. Dataset page "Sorgenti (tutelate)" resolves (HTTP 200) and its abstract names the springs used for drinking water |
| 022241 | Cembra Lisignago | Groundwater | 9 springs, 1 well, 0 surface intakes; all groundwater |
| 022115 | Mezzano | Groundwater | 16 springs, 0 wells, 0 surface intakes (Mezzano, Val di Sole — not to be confused with Mezzana, which is `needs check`) |
| 022233 | Dimaro Folgarida | Groundwater | 3 springs, 0 wells, 0 surface intakes; all groundwater |
| 022062 | Cles | Groundwater | 9 springs, 0 wells, 0 surface intakes; all groundwater |
