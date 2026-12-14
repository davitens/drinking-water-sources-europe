# Italy, Autonome Provinz Bozen / Provincia Autonoma di Bolzano (NUTS-2 ITH1): main drinking-water source per comune

Output: `data/search/IT_ITH1.csv`, 116 rows, one per GISCO LAU 2021 unit with `LAU_ID` starting
`021` (the province of Bolzano/Bozen). Population 533,715 (GISCO `POP_2021`), matching the
province's ~534,000.

The municipality list is `data/search/IT_ITH1/municipalities.csv`; the builder is
`data/search/IT_ITH1/build_ith1.py` (it holds the per-comune evidence table).

## Result

| Status | Comuni | Population |
|---|---|---|
| found | 116 | 533,715 |
| needs check | 0 | 0 |
| no source found | 0 | 0 |

| Category | Comuni |
|---|---|
| Groundwater | 116 |
| Surface water | 0 |
| Mixed | 0 |
| (blank) | 0 |

| Confidence | Comuni | Population |
|---|---|---|
| medium | 99 | 500,897 |
| low | 17 | 32,818 |

**Every row is Groundwater**, and that is not a shortcut: the provincial water plan says the
province's ~500 public mains are fed by about 2,000 springs and about 50 wells, and the
protection plans of the individual supplies name springs (`Quelle`/`Sorgente`) and deep wells
(`Tiefbrunnen`/`Pozzo`) only — no surface-water intake appears anywhere in the provincial
drinking-water register. Springs count as Groundwater under the project rules.

## The datasets and how the comuni were typed

No dataset gives "source per comune" in one table. What exists is a **per-supply register**, and
it was turned into per-comune rows:

| Source | What it gives | URL | Year |
|---|---|---|---|
| **Trinkwasserschutzpläne / Piani di tutela** of the Landesagentur für Umwelt (one PDF per public drinking-water supply) | The `Trinkwasserbezugsquellen` of that supply, each marked `Quelle`/`Sorgente` or `Tiefbrunnen`/`Pozzo`, with the supply's code (`WSGA/…`, `WSG/…`) and the comuni it serves | e.g. https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_30.pdf | 1996–2023 (per plan) |
| **Trinkwasserschutzgebiete / Aree di tutela dell'acqua potabile**, WFS `p_bz-Hydrology:DrinkingWaterSafeZones` (CC0) | 2,770 protection-zone polygons with the abstraction plant (`IMP_NAME_D`, e.g. `WSGA/48/0: Pausental`) and the link to each plan PDF | https://geoservices1.civis.bz.it/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature&typeName=p_bz-Hydrology:DrinkingWaterSafeZones | daily |
| Metadata record of the same dataset | Owner, licence, purpose ("water resources intended for public drinking-water supply") | https://geonetwork1.civis.bz.it/geonetwork/srv/api/records/p_bz:Hydrology:DrinkingWaterSafeZones | 2007–2025 |
| **Gesamtplan für die Nutzung der öffentlichen Gewässer, Teil 1**, Kap. 7.1 Trinkwassernutzung (D.P.R. 22.06.2017) | The province-wide statement, plus the five exceptions (Bozen and Leifers: wells; Meran, Bruneck, Brixen: large springs, wells only supplementary) | https://assets-eu-01.kc-usercontent.com/71daab00-137f-01d0-946b-d82e951fb8f4/577783b5-85be-436d-bccd-a4cddecfa30a/04_WNP_BZ_Teil_1_Aktuelle_Situation_22.06.2017.pdf (p. 67–68) | 2017 |
| **Ergebnisse der Wasseranalysen 2016–2025** (Landesagentur für Umwelt) | The list of public drinking-water mains (`Kodex TWL`) per comune, with the sampling points | https://assets-eu-01.kc-usercontent.com/71daab00-137f-01d0-946b-d82e951fb8f4/234f93cd-5590-4b42-ad82-2aa3a9597474/03-TabErgebnisse-Wasseranalysen-risultati-analisi-2025-2016.xlsx | 2025 (2016–2025) |

### How the register was joined to the comuni

1. Downloaded all 2,770 protection-zone polygons (WFS, EPSG:25832) and the 116 municipal
   polygons (`p_bz-AdministrativeUnits:Municipalities`, which carries `ISTAT_CODE`).
2. Assigned every zone to the comune containing its representative point (largest overlap where
   the point fell outside), giving, per comune, the set of abstraction plants whose protection
   area lies there.
3. Downloaded the protection plan (PDF) of the plant with the most zones in each comune, and read
   its `Trinkwasserbezugsquellen` block. 104 comuni produced a readable plan; the 15 comuni whose
   plan lists deep wells are the valley-floor places (Andrian, Neumarkt/Laag, Nals, Burgstall,
   Tscherms, Baumgarten, Schenna, Lana-Oberdorf, Aldein/Jochgrimm, Villanders, Lenzer Wiese,
   Castlebell, Pizzini, Meran hospital, Leifers/Marconi), the rest are springs.
4. The five comuni the provincial plan names explicitly (Bozen, Leifers = wells; Meran, Brixen,
   Bruneck = large springs) are typed from the plan and, for Meran and Bruneck, from their own
   utility pages, because the register's PDFs for them cover single plants only.

## Rows that rest on a utility or on the province, not on a comune measurement

- **Meran (021051)** — Stadtwerke Meran: "Die Stadt Meran bezieht ihr Wasser hauptsächlich aus
  den umliegenden Bergen … Das Meraner Trinkwasser stammt aus 24 verschiedenen Quellen", deep
  wells only "In Ausnahmefällen oder bei Knappheit des Quellwassers"
  (https://swmeran.it/de/dienstleistungen/wasserversorgung/). `utility-level`, confidence medium.
- **Bruneck (021013)** — the municipality, reporting Stadtwerke Bruneck: "Bruneck wird komplett
  mit Quellwasser versorgt, Tiefbrunnen werden nur im Notfall genutzt … Das Wasser stammt aus
  mehreren Quellen, z. B. der Steinwiesenquelle und Quellen am Kronplatz"
  (https://www.gemeinde.bruneck.bz.it/de/Neuigkeiten/Pressemitteilungen/Klares_Gut_kostbar_und_nachhaltig_Brunecks_Trinkwasser_im_Rampenlicht_1).
  `utility-level`.
- **17 comuni are `confidence = low` and rest on the province-wide sentence of the 2017 plan**
  ("Die restlichen Ortschaften des Landes werden fast ausschließlich von Quellen gespeist"):
  Anterivo/Altrei, Castelrotto/Kastelruth, Cortina sulla strada del vino/Kurtinig, Lauregno/Laurein,
  Moso in Passiria/Moos, Naz-Sciaves/Natz-Schabs, Plaus, Ponte Gardena/Waidbruck,
  San Candido/Innichen, San Pancrazio/St. Pankraz, Santa Cristina Valgardena,
  Sluderno/Schluderns, Tubre/Taufers, Valdaora/Olang, Villabassa/Niederdorf, Velturno/Feldthurns,
  Senale-San Felice. Twelve of them have a protection plan whose text could not be read (the PDF
  holds only the legal part, not the source list); five were rejected because the plan found in
  their territory belongs to another comune's supply (Plaus, St. Christina, Tubre, Velturno) or is
  a mineral spring (Valdaora). **32,818 people (6.1%).**
- **All 116 rows are Groundwater**, so no row changes the colour of the map relative to a
  groundwater average; what the rows add is a per-comune source document. If the maintainer wants
  only measurements, keep the 99 rows that cite a protection plan and drop the 17 low ones.

## Regional figures (README only, never in a row)

- Gesamtplan 2017, Kap. 7.1: more than 500 public mains, about 2,000 springs and about 50 wells;
  around 90% of the water is distributed without treatment, 6.5% is decarbonised and 3.5%
  disinfected.
- Landesagentur für Umwelt / SALTO (2022): about 2,000 springs and 80 wells feed the public
  network, run by 184 bodies (comuni, municipal works, cooperatives); 830 protection areas cover
  11% of the province.
- The existing `data/places_it_average_communes.csv` value for Bolzano (ISTAT *Censimento delle
  acque* 2020, regional split) was **not** copied into any row.

## What was searched and rejected

- **ISTAT Censimento delle acque 2020** — regional only; it is the source of the average already in
  the map, so it adds nothing per comune.
- **ASTAT / Landesinstitut für Statistik** — not checked within the time box; the provincial
  water statistics it publishes are supply volumes, not source types.
- **ARERA** — operator performance and tariffs, no source type (as noted in `docs/potential_sources.md`).
- **Open Data portal `data.civis.bz.it`** — the water-related datasets are the geodata listed
  above; no per-comune supply-type table was found there.
- **PFAS and pesticide reports of the Landesagentur** (e.g.
  https://assets-eu-01.kc-usercontent.com/71daab00-137f-01d0-946b-d82e951fb8f4/16f87402-6d5e-4e63-8622-9222346b7abd/03-PFAS_2025_Tabelle3_Trinkwasser-acque-potabili-11_06_2026.pdf)
  — they name abstraction points and their codes (`Q01` spring, `T01` deep well) for ~22 comuni;
  useful as a cross-check, not needed once the protection plans were parsed.
- **Municipal websites** — crawled for the 98 comuni whose site could be found; most publish only
  water-quality analyses or the water tariff, not the origin. Lana (brochure on "Quellen"), Mals
  ("Verzeichnis der Trinkwasserleitungen und -quellen") and Kastelruth (the two water cooperatives
  supply "Quellwasser") have relevant pages, but the protection plans were better evidence for
  these comuni, and the Kastelruth page could not be re-read cleanly (client-side rendering), so
  Kastelruth is one of the 17 low-confidence rows.

## What was not searched

Nothing was left unreached: all 116 comuni have a row. What is *not* covered is the level below
the supply: which well field or spring feeds which village inside a large comune (Bozen has 14
wells, Meran 24 springs and 6 wells, Brixen several spring groups). That is why the medium rows
say "one of the public supplies of the comune" and why 12 rows fall back to the province.

## Notes for the merge

- **No averages were copied** from `data/places_it_average_communes.csv`; all 116 rows are
  `status = found` with their own document.
- **99 rows are abstraction-site level** (`confidence = medium`): the protection plan describes the
  sources of a public supply whose protection area lies in the comune. For a comune with several
  supplies this is one of them, not a weighted measurement.
- **17 rows are province-wide** (`confidence = low`), listed above. They are honest but weak; the
  maintainer may prefer to leave them on the regional average.
- **Names** are the LAU 2021 bilingual names verbatim (`Bolzano/Bozen`,
  `Appiano sulla strada del vino/Eppan an der Weinstraße`, …). GISCO writes the Italian name first
  for every comune except a few; the CSV keeps the file's spelling so the join works.
- **Two comuni share a plan**: Kurtatsch/Margreid (021024) and Cortina/Kurtinig (021025) — the
  first cites WSG/18 "Kurtatsch – Margreid", the second fell back to the province plan.
- **Duplicate check**: 116 rows, 116 unique `lau_id`, 101 distinct source URLs (the province plan
  and a few shared plans repeat). `python data/search/validate_countries.py IT_ITH1` passes.

## Five rows rechecked against the live documents (2026-12-10)

| lau_id | Comune | Category | What was confirmed |
|---|---|---|---|
| 021058 | Nova Levante/Welschnofen | Groundwater | `wa_563.pdf`, plan WSGA/563 "Latemar": the six quoted sources (Quelle Knappenstube 1–3, …) are the `Trinkwasserbezugsquellen` of the plan |
| 021061 | Ortisei/St. Ulrich | Groundwater | `wg_643.pdf`, plan WSG/643 "Quelle Col dala Ceures": the single named source is a `Quelle` |
| 021029 | Egna/Neumarkt | Groundwater | `wg_837.pdf`, plan WSG/837 "Tiefbrunnen Laag neu": the named source is a `Tiefbrunnen` (well) |
| 021071 | Rasun-Anterselva/Rasen-Antholz | Groundwater | `wa_763.pdf`, plan WSGA/763 "Hochraut": Quelle Rauter 1–3 |
| 021050 | Meltina/Mölten | Groundwater | `wa_329.pdf`, plan WSGA/329 "Patoi": Quelle Patoi 1–3 |

Each of the five URLs was downloaded again and the quoted names were found verbatim in the PDF
text. A second random batch of five was rechecked the same way, all confirmed:
021070 Racines/Ratschings (`wa_710.pdf`, "Gorgelerquelle (Quelle)"), 021082 San Martino in
Badia (`wg_828.pdf`, "dl Tedesc (Quelle)"), 021067 Prato allo Stelvio (`wa_311.pdf`, Sandquelle
untere/mittlere), 021022 Chiusa/Klausen (`wa_719.pdf`, Trattnerquelle obere, Trattner-Hauptquelle)
and again 021058; the quote of the 2017 plan ("fast ausschließlich von Quellen") was also
confirmed in the plan PDF used by the 20 plan-based rows.
