# Sicilia (ITG1) — main drinking-water source per comune

Output: `data/search/IT_ITG1.csv` — **390 rows**, one per GISCO LAU 2021 unit of the nine Sicilian
provinces (`LAU_ID` prefixes 081 Trapani, 082 Palermo, 083 Messina, 084 Agrigento, 085 Caltanissetta,
086 Enna, 087 Catania, 088 Ragusa, 089 Siracusa), total population 4,840,876 (POP_2021).
The list is `data/search/IT_ITG1/municipalities.csv`; the generators are
`data/search/IT_ITG1/build_csv.py` (rows), `fetch_siciliacque.py` and `parse_prga.py` (inputs).
No PDF, spreadsheet or crawled page is committed.

## Counts

| Status | Rows |
|---|---|
| found | 382 |
| needs check | 6 |
| no source found | 2 |
| **total** | **390** |

Sourced population: 4,809,024 of 4,840,876 (99%).

| found_category | Rows |
|---|---|
| Groundwater | 241 |
| Mixed | 117 |
| Surface water | 24 |
| blank (needs check / no source found) | 8 |

| Confidence | Rows |
|---|---|
| medium | 96 |
| low | 286 |
| blank | 8 |

| Province (LAU prefix) | found | needs check | no source found | total |
|---|---|---|---|---|
| 081 Trapani | 23 | 1 | 0 | 24 |
| 082 Palermo | 81 | 1 | 0 | 82 |
| 083 Messina | 104 | 2 | 2 | 108 |
| 084 Agrigento | 41 | 2 | 0 | 43 |
| 085 Caltanissetta | 22 | 0 | 0 | 22 |
| 086 Enna | 20 | 0 | 0 | 20 |
| 087 Catania | 58 | 0 | 0 | 58 |
| 088 Ragusa | 12 | 0 | 0 | 12 |
| 089 Siracusa | 21 | 0 | 0 | 21 |

Eight of the nine provinces are complete. The eight remaining rows are the two smallest Aeolian
comuni (Malfa, Santa Marina Salina — never mentioned in the regional plan) and six comuni whose only
documented source is outside this file's three categories (desalination and tanker delivery: Ustica,
Lampedusa e Linosa, Pantelleria, Lipari, Leni) plus Camastra, whose single named source is flagged
unusable by the ATO plan.

## What the evidence is

There is **no open table of the drinking-water source per comune** published by ISTAT, ARERA or ARPA
Sicilia. Five original sources were used instead.

### 1. Siciliacque — per-comune supply zone and its source (119 rows)

Siciliacque S.p.A. is the regional wholesale (sovrambito) supplier: it captures, treats and delivers
water to the municipal reservoirs of 1.3 million Sicilians in the provinces of Agrigento,
Caltanissetta, Enna, Trapani and parts of Palermo, Messina and Ragusa. Its quality page publishes,
for each comune it serves, the **Zona di Fornitura Idro-potabile (ZFI)** and, for each ZFI, the
**"Fonte di approvvigionamento della ZFI"**:

`https://www.siciliacque.it/chi-siamo/qualita-dell-acqua/` (the map data is the `window.poiData`
array in that page; `fetch_siciliacque.py` extracts it: 121 comune labels → 118 distinct comuni and
26 ZFI).

The 26 ZFI are single-kind or two-kind lists, e.g. `Sorgente Alcantara` (one spring), `Potabilizzatore
Ancipa` (one reservoir), `Potabilizzatore Garcia + Pozzi Favara di Burgio` (reservoir + well field).
Classification: **potabilizzatore = Surface water**, because Siciliacque's own infrastructure page
names the raw water of each plant — "Blufi fiume Imera meridionale; Troina invaso Ancipa; Piano Amata –
invasi Fanaco, Leone; Sambuca invaso Garcia; Gela invasi Ragoleto e Disueri"
(`https://www.siciliacque.it/chi-siamo/infrastrutture/`); **sorgente / pozzi / galleria drenante =
Groundwater**. A ZFI that mixes the two kinds, or a comune served by two ZFIs of different kinds, is
`Mixed` (Siciliacque publishes no share for a zone).

All of these rows are `confidence=low` and say **"utility-level"**: the ZFI is the bulk delivery
zone, and the comune's own distribution may add local sources.

### 2. Regione Siciliana, PRGA 2006 — per-comune resource lists (151 rows)

The regional water-supply plan (Piano Regolatore Generale degli Acquedotti, published as All. 17 of
the Piano di Tutela delle Acque) contains, for each of the nine ATOs, a "Tabella XX/C – Comuni
dell'ATO" and the R1–R4 tables of **wells, springs, reservoirs and river diversions**, each with the
"Bacino di utenza della risorsa" — the comuni and frazioni that receive that water — and the annual
volume used for drinking water:

`https://www.regione.sicilia.it/system/files/2021-07/all.17%20-%20prga.pdf` (1.8 MB, 18,500 lines of
text; `parse_prga.py` extracts 1,810 resources and 827 (resource, utenza) pairs covering 164 comuni).

`confidence=medium` when three or more resources of one kind are named for the comune and no resource
of the other kind; `low` otherwise.

**Known limitation, stated in `notes` of every such row:** the plan's reservoir (R3) and river
diversion (R4) tables point to the "tabelle di dettaglio" (SA/A1–A11, AG/A1–A6 …) instead of naming
the comuni they feed. The first pass could not read those tables and therefore put six Palermo-province
comuni on `needs check`; **the third pass found them in the same PDF** (see §5) and settled all six.

### 3. Operator statements (36 rows)

| Comune(s) | Operator | Statement | Category | Confidence |
|---|---|---|---|---|
| Palermo | AMAP (ATO 1) | "le acque di invaso contribuiscono mediamente per circa il 50% degli approvvigionamenti"; the rest is 4 springs (Scillato, Risalaimi, Gabriele, Presidiana), 21 wells and 2 river diversions | Mixed | medium |
| 34 other AMAP comuni | AMAP (ATO 1) | same statement; the comuni are on AMAP's published list of 49 managed comuni | Mixed | low (utility-level) |
| Messina | AMAM | Fiumefreddo aqueduct draws from two underground galleries (Bufardo, Torrerossa), Santissima from 11 spring groups / over 50 springs; wells supplement; "senza … volumi di stoccaggio quali dighe ed invasi" | Groundwater | medium |
| Siracusa | Comune / city assessor | "il prelievo dalla falda acquifera nell'area del Comune di Siracusa consente di soddisfare la domanda idropotabile"; wells meet almost the whole demand for most of the year | Groundwater | medium |
| Marsala, Mazara del Vallo, Petrosino | Comune of Mazara / Siciliacque project report | "hanno come unica fonte di approvvigionamento idrico acque profonde emunte da pozzi" | Groundwater | medium |

URLs: `https://www.amapspa.it/impianti-storia-e-progetti/andamento-riserve-idriche-disponibili-negli-invasi/`,
`https://www.amapspa.it/l-azienda/gestione-del-servizio-idrico-integrato/`, `https://www.amam.it/lacqua/`,
`https://www.siracusanews.it/siracusa-gradenigo-lc-captazione-acque-dallanapo-lassessore-raimondo-inattuabile-sarebbe-di-scarsa-qualita/`,
`https://mazara-del-vallo-api.municipiumapp.it/s3/20120/allegati/sito-web/tributi/idrico/carta-servizi-servizio-idrico-integrato.pdf`,
`https://va.mite.gov.it/File/Documento/667148`.

### 4. ATO plans, for comuni with no evidence above (83 rows, second pass 2026-12-11)

Applied only to comuni that had no Siciliacque, operator or PRGA 2006 row.

| Province | Source | What it says | Rows | Confidence |
|---|---|---|---|---|
| Siracusa | ATI Siracusa, Piano d'Ambito (2023), Tabella 9 | volume from wells and from springs **per comune** (2019); "l'approvvigionamento idro-potabile avviene esclusivamente dagli acquiferi sotterranei" (89% wells, 11% springs) | 13 | medium |
| Messina | ATI Messina, Piano d'Ambito (2022) | ATO production "per la quasi totalità derivanti da pozzi (74,2 Mm3) e sorgenti (30,2 Mm3) e in minima parte da dissalazione (2,5 Mm3)"; "non essendo presenti invasi e relativi potabilizzatori" | 38 | low (utility-level) |
| Catania | PRGA aggiornamento 2010, Relazione Generale, Tabella 9.1.1 | "La risorsa disponibile nel territorio delle province di Catania e Messina proviene esclusivamente da corpi idrici sotterranei": 212.9 Mm3 wells, 47.6 Mm3 springs | 27 | low (utility-level) |
| Ragusa | same table | 43.0 Mm3 wells, 10.1 Mm3 springs, 0.6 Mm3 one reservoir (99% groundwater) | 5 | low (utility-level) |

URLs: `https://www.regione.sicilia.it/system/files/2023-06/ALL.%2017_piano-ato-siracusa_def-v05_EM_signed.pdf`,
`https://www.dropbox.com/s/1ddbp4pt5dggyku/Relazione%20PDA.pdf` (the link the Region lists for the Messina plan),
`https://www.regione.sicilia.it/system/files/2022-01/A.01_Rel_Gen.pdf`.

### 5. PRGA 2006 — the per-comune synthesis and the detail tables (53 rows, third pass 2026-12-14)

The gap the first pass left (49 `no source found`, mostly Palermo and Agrigento) was not a gap in the
sources: it was a parsing gap. The same PDF holds two tables the first pass did not read:

- **"Tabella XX/C – Comuni dell'ATO"**, the *sintesi per comune*: for every comune of every ATO it
  gives the comune's own aqueduct ("D: Acquedotto di Favara"), the sources the plan assigns to it
  ("Gruppo pozzi (n. 2 pozzi)"), and the inter-municipal or sovrambito schemes that deliver to it
  ("I: Acquedotto Voltano", "I: Acquedotto Sovrambito Fanaco - Madonie Ovest"),
- **"Tabelle XX/A"** (inter-municipal aqueducts) and **"Tabelle SA/A"** (sovrambito aqueducts), which
  answer the "Vedi tabella di dettaglio XX/An" cells with each aqueduct's own "Fonti di
  approvvigionamento" and resource codes.

Both are ordinary ruled tables: `pdfplumber`'s `extract_tables()` reads them reliably, while the text
layer scrambles the columns (which is why a text-based parser missed them). Result: every comune of
Palermo, Agrigento, Enna and Trapani now has the aqueduct and the sources the plan attributes to it.

The classification follows the same rule as the Siciliacque rows: **one kind named → that kind; both
kinds named, no share published → `Mixed`**. Examples: the *Acquedotto Voltano* (AG/A1) is fed by
seven wells, seven springs and drainage galleries, the "Presa Fluente Verdura" and the "Invaso
Castello", so every comune it supplies alone is `Mixed`; the *Complesso Jato* (PA/A3) is fed only by
the "Derivazione Madonna del Ponte" and the "Invaso Poma", so a comune that also has its own wells
(Cinisi, Terrasini) is `Mixed` for the same reason.

Six rows that the first pass had left `needs check` because "the AMAP metropolitan statement cannot be
excluded" were settled this way: Altofonte (spring + the Biviere wells), Castelbuono (10 springs),
Contessa Entellina (1 well + 8 springs), Gratteri (4 springs), Pollina (1 well) and Trabia (9 wells)
have **no** reservoir or river intake anywhere in the plan's per-comune table or in the aqueduct that
delivers to them, so they are `Groundwater`.

### 6. ATI Agrigento Piano d'Ambito (2023), used to date the PRGA resources

The 2023 plan re-walks the same resource codes per comune and states whether each is in use
(Tabella 2 for wells, Tabella 4 for springs, Tabella 8 for the Siciliacque volume per comune):
"il pozzo Rinazzi (codice risorsa: 19AG00 G0030 P0001) ed il pozzo Lucchicello (codice risorsa:
19AG00 G0048 P0001) non siano utilizzabili a scopo potabile"; all three Racalmuto wells P-SB1/2/3
likewise; Menfi's Sorgente Misilbesi "non sia attualmente utilizzata" and the Sorgente Favarotta "in
utilizzabile … a causa della condotta di adduzione fortemente danneggiata"; Santo Stefano Quisquina's
two Prisa springs no longer counted. This did not change any category (the same comuni are `Mixed`
through the Voltano, Tre Sorgenti or Fanaco schemes anyway) but it forced **Camastra** back to
`needs check`: its only named source is the Rinazzi group, which the ATO plan says cannot be used.
`https://www.atiag9.it/wp-content/uploads/2026/11/Piano-dambito-SII-ATI-AG_110_def.pdf`

## Datasets and pages examined

| Source | URL | What it gives |
|---|---|---|
| Regione Siciliana, PRGA 2006 — Tabella XX/C (per-comune synthesis) | https://www.regione.sicilia.it/system/files/2021-07/all.17%20-%20prga.pdf | Per-comune aqueduct and the sources the plan assigns to it — **used in the third pass** |
| Regione Siciliana, PRGA 2006 — Tabelle XX/A and SA/A | same PDF | The resource list of each inter-municipal and sovrambito aqueduct — **used in the third pass** |
| Siciliacque, Qualità dell'acqua (map) | https://www.siciliacque.it/chi-siamo/qualita-dell-acqua/ | Per-comune ZFI and the source of each ZFI — **used** |
| Siciliacque, Infrastrutture | https://www.siciliacque.it/chi-siamo/infrastrutture/ | Raw water of each potabilizzatore (river/reservoir), 6 reservoirs, 5 plants, 7 well fields, 9 spring groups — **used** |
| Siciliacque, Sorgenti e pozzi | https://www.siciliacque.it/sorgenti-pozzi-siciliacque-dove-sono/ | 42% of Siciliacque's water comes from wells and springs; names the main well fields and spring groups — used for the README |
| ATI Agrigento (AG9), Piano d'Ambito SII (2023) | https://www.atiag9.it/wp-content/uploads/2026/11/Piano-dambito-SII-ATI-AG_110_def.pdf | Tabelle 2/4: per-comune wells and springs with an "in esercizio / non utilizzabile" status; Tabella 8: Siciliacque volume per comune — **used to date 6 rows** |
| ATI Trapani (ATO 7), Piano d'Ambito — Aggiornamento 2021 | https://www.ati.trapani.it/ATITRAPANI/po/mostra_news.php?id=5&area=H | Tabella 9: per-comune "Comunale / Siciliacque" for captazione+adduzione and the six inter-municipal schemes — checked, not used in a row |
| Regione Siciliana, PRGA 2006 (PTA All. 17) | https://www.regione.sicilia.it/system/files/2021-07/all.17%20-%20prga.pdf | Wells, springs, reservoirs and diversions per comune, with volumes — **used** |
| ARPA Sicilia, PTA All. 15 (censimento acque superficiali potabili) | https://www.regione.sicilia.it/system/files/2021-07/all.15%20-%20cens%20e%20class%20acque%20potabili.pdf | Surface sources, their potabilizzatore and managing body — cross-check only |
| ARPA Sicilia WebGIS, acque destinate alla potabilizzazione | https://webgis.arpa.sicilia.it/lizmap/lizmap-web-client/lizmap/www/index.php/view/ | Monitoring points at the intakes; no supply link to comuni |
| ARPA Sicilia, Annuario dei dati ambientali 2022 | https://www.snpambiente.it/wp-content/uploads/2022/12/Annuario-Dati-Ambientali-ARPA-Sicilia-Edizione-2022-4.pdf | 17 surface sources used for drinking water, with classification and plant |
| Open Data Regione Siciliana (CKAN) | https://dati.regione.sicilia.it/dataset | No dataset with the source of each supply; only "Volumi invasati nelle dighe", waste and meteo |
| MASE, Organizzazione del SII al 31/12/2024 | https://www.mase.gov.it/portale/documents/d/guest/sii_allegato_2-pdf | The nine ATOs, their boundaries and their operators — used for the ATO/province mapping |
| AMAP (ATO 1 Palermo) | https://www.amapspa.it/l-azienda/gestione-del-servizio-idrico-integrato/ | The 49 comuni AMAP manages — **used** |
| A.M.A.M. (Messina) | https://www.amam.it/lacqua/ | Messina's two aqueducts, springs and wells — **used** |
| Iblea Acque (ATO 4 Ragusa), Relazione programmatica 2024 | https://iblea-acque.portaletrasparenza.net/download/attachment/110/6a8ebd90eeaaa5.32492746.pdf | 34 springs, 163 wells, 1 reservoir (S. Rosalia) in the ATO — not used per comune |
| Aretusacque (ATO 8 Siracusa) | https://www.aretusacque.a-acqua.it/ | Operator of 19 comuni of Siracusa; no per-comune source |
| ISTAT, Censimento delle acque 2020 | https://www.istat.it/tavole-di-dati/censimento-delle-acque-per-uso-civile-anno-2020/ | Regional only — already the `current_category` average |

**Dead ends:** no per-comune supply register from ARERA (operator performance only) or ARPA Sicilia
(monitoring networks, not supply); the Open Data portal has no water-source dataset; AMAP, AMAM and
Iblea publish water-quality pages per comune but not the source of each comune; the Trapani ATO plan is
published only as signed `.p7m` envelopes (`openssl smime -verify -noverify -inform DER` opens them, but
its per-comune tables give the operator, not the source kind); Sicily's four "autogestione" comuni have
no operator statement at all.

## Regional figures (README only, never in a row)

- ISTAT Censimento delle acque 2020, table 3 (already used by `scripts/build_it_average.py`): for Sicilia the
  regional split of the water abstracted for drinking water is **83% groundwater (springs and wells),
  15% surface water, 1% sea**, majority rule → `Groundwater`, which is what every one of these 390
  comuni already carries in `data/places_it_average_communes.csv` and in `current_category` here.
  This search did not re-derive that split; the new per-comune rows show that the average is a poor
  description of the south and centre of the island, where Siciliacque's reservoirs dominate.
- Siciliacque: 42% of the water it puts into the bulk network comes from wells and springs, the rest
  from reservoirs, river intakes and (historically) desalination
  (https://www.siciliacque.it/sorgenti-pozzi-siciliacque-dove-sono/).
- Siciliacque's own 2006 slide gives 35.0% reservoir, 4.6% river intake, 21.5% desalinated, 38.9%
  springs and wells (Festival dell'Acqua 2019,
  https://festivalacqua.org/wp-content/uploads/atti2019/Mutamenti%20climatici/09%20-%20Massimo%20Burruano%20-%20Mutamenti%20climatici%20-%2011_15.pdf).

## What was not searched

- **Two comuni are still `no source found`: Malfa (976) and Santa Marina Salina (843)**, the two
  smallest Aeolian comuni. The PRGA's per-comune table for the ATO of Messina does not list them at
  all (their neighbours Lipari and Leni are listed as desalination and tanker comuni), the ATI Messina
  statement is ATO-wide, and no municipal page was opened for them. They are the only blanks a
  per-comune pass over the municipal websites could close.
- **Six comuni are `needs check` for the same reason**: the only source any document names for them is
  desalination or a tanker — Ustica (1,291), Lampedusa e Linosa (6,373), Pantelleria (7,391), Lipari
  (12,334), Leni (684) — plus Camastra (1,960), whose single named well group the 2023 ATO plan marks
  unusable. This file uses only Groundwater, Surface water and Mixed; the dataset schema does carry a
  `Desalinated seawater` category, and a maintainer has to decide whether these five should take it.
- No comune-by-comune pass over municipal websites, per-comune water-quality PDFs (AMAP, AMAM, Iblea,
  Aretusacque publish one per comune) or local news. That is the obvious next step for the last eight
  rows, and would also let the rows now typed from the 2006 plan be dated to the present.
- The three ATOs without a gestore unico (Messina, Trapani, Siracusa) and Catania (SIE not yet
  operating the whole province) have no single operator statement to lean on, which is why they are
  the weakest part.

## Merge warnings

- **286 of the 382 `found` rows are `confidence=low`**: 119 are utility-level (Siciliacque ZFI) or
  bulk-supply, 34 are the AMAP statement applied to a comune AMAP manages without a per-comune split,
  53 are the 2006 PRGA per-comune synthesis (an allocation plan, not a measurement — some of its
  resources were already out of service when it was written), and the rest are one-or-two-resource
  PRGA lists. 96 rows are `medium`.
- **The 2006 rows are the bulk of the Palermo and Agrigento provinces** and they are now the file's
  weakest family after the AMAP rows: the plan names the aqueducts, but it is 20 years old and the
  kinds it gives (especially `Mixed` for the Voltano and Fanaco systems) are the plan's own resource
  lists, not metered shares. The ATI Agrigento plan shows how much moved: the Favara, Naro, Racalmuto
  and Camastra wells it lists are no longer usable for drinking water.
- **The AMAP rows are the second weakest family.** The ~50% reservoir figure is for AMAP's whole
  metropolitan system; for an inland comune on AMAP's list (Corleone, Caccamo, San Mauro
  Castelverde…) `Mixed` may overstate the surface share. The maintainer may prefer to drop the AMAP
  rows and keep the regional average for those comuni.
- **PRGA rows are 2006 data** (`year = 2006`) and are an allocation plan, not a measurement; they
  rank below a current operator statement and below the Siciliacque ZFI, which is why they are only
  used where nothing more recent exists.
- The Siciliacque and PRGA sources **disagree in places** (e.g. Palermo: PRGA names only the Gabriele
  spring and a well, Siciliacque/AMAP say about half the metropolitan supply is reservoir water). The
  more recent operator statement wins in those rows.
- **Siciliacque does not serve every comune it lists as a "comune" page**: three labels in its map
  are not comuni ("Castelvetrano (Marinella di Selinunte)", "Gela Serbatoio (Montelungo)",
  "Vicari." with a full stop); they were mapped onto the comuni they belong to.
- **In the 53 new rows the sources are the plan's own words**, translated and quoted: the resource
  names are Italian ("Gruppo pozzi (n. 2 pozzi)"), the aqueduct names are the plan's ("Complesso
  acquedottistico Scanzano - Risalaimi"). Nothing was added from a second document except the ATI
  Agrigento 2023 status of six Agrigento resources, which the `notes` of those rows say.
- `population` is POP_2021 from the GISCO LAU 2021 list, not the operator's or ISTAT 2001 figure.
- `lau_id` is the 6-digit ISTAT/GISCO code with leading zeros, untouched.
- `current_category` / `current_value_type` repeat what `data/places_it_average_communes.csv` already
  puts on these comuni (`average`); the CSV does not add an average of its own.

## Rechecked rows (six `found` rows re-opened on 2026-12-14)

| lau_id | Comune | Category | Source | What was checked |
|---|---|---|---|---|
| 084017 | Favara | Mixed | PRGA 2006, Tabella AG/C + AG/A1 | the table gives "D: Acquedotto di Favara — Gruppo pozzi (n. 2 pozzi)" and "I: Acquedotto Voltano"; the Voltano row of Tabella AG/A1 lists the 7 wells, 7 springs/galleries, "Presa Fluente Verdura" and "Invaso Castello". The ATI Agrigento 2023 plan's Tabella 2 marks the same group "Non utilizzabile a scopo potabile" — added to the row's notes |
| 082048 | Misilmeri | Mixed | PRGA 2006, Tabella PA/C + PA/A4 | the per-comune table gives "D: Complesso acquedottistico Scanzano - Risalaimi", "D: Complesso Acquedottistico Scillato - Presidiana" and Pozzo Marcianò / Pozzo Militello; Tabella PA/A4 lists "Sorgente Risalaimi, Invaso Piana degli Albanesi, Invaso Scanzano, Invaso Rosamarina, Derivazione Eleuterio" |
| 086006 | Catenanuova | Groundwater | PRGA 2006, Tabella EN/C + EN/A1 | "D: Acquedotto di Catenanuova — Pozzo C.da Castellace" and "I: Acquedotto intercomunale Centuripe"; Tabella EN/A1 lists Nocera Superiore / Mediana / Inferiore, Cucchiara, Pozzo Ciappe and Pozzi Cardà — all groundwater |
| 081005 | Castellammare del Golfo | Groundwater | PRGA 2006, Tabella TP/C + TP/A1 + TP/A2 | the table gives Pozzo Inici, Pozzo Fraginesi, Pozzo Romito plus the frazioni' springs, and "I: Acquedotto Consortile Alcamo-Castellammare" / "I: Acquedotto Mirto di Alcamo"; TP/A1 lists the Cannizzaro and Chiusa spring groups, TP/A2 the "sorgente Mirto" |
| 082007 | Balestrate | Mixed | AMAP | the page still carries "Le acque di invaso contribuiscono mediamente per circa il 50% degli approvvigionamenti idrici", so the `Mixed` + `low` row stands |
| 083076 | Rometta | Groundwater | PRGA 2006, Tabella ME/C + ME/R1 | corrected: the row named "Pozzo Scarcelli", the "Sorgente Olivarella-Maniace" and the "Sorgente Calvaruso", which the same tables assign to Villafranca Tirrena and Rodì Milici. It now names Pozzo Sant' Andrea 1 and 2, Pozzo Battaglia and the "Gruppo Sorgenti Brignoli" (19ME00 G0077 S0001), which the plan does assign to Rometta |
