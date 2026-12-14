# Italy — Lazio (NUTS 2 ITI4): drinking-water source search

Lazio = the five provinces of Viterbo (056), Rieti (057), Roma (058), Latina (059) and Frosinone (060).
**378 municipalities**, 5,720,796 inhabitants (GISCO LAU 2021, `data/search/lau_2021_list.csv`).

Output: `data/search/IT_ITI4.csv`. Municipality list: `data/search/IT_ITI4/municipalities.csv`.
Helper scripts and the per-source extracts are in `data/search/IT_ITI4/`.

## Counts

| Status | Municipalities | Population |
|---|---|---|
| `found` | 335 | 5,638,128 |
| `needs check` | 1 (Ponza) | 3,311 |
| `no source found` | 42 | 79,357 |
| **total** | **378** | **5,720,796** |

| `found_category` | Count |
|---|---|
| Groundwater | 330 |
| Surface water | 2 (Caprarola, Montefiascone) |
| Mixed | 2 (Civitavecchia, Ronciglione) |
| Desalinated seawater | 1 (Ventotene) |
| blank (`needs check` / `no source found`) | 43 |

| `confidence` | Count |
|---|---|
| high | 38 |
| medium | 279 |
| low | 18 (Acquapendente, Fabrica di Roma, the 14 utility-level rows of the fourth pass, and Filettino and San Biagio Saracinisco in the fifth) |
| blank | 43 |

By province:

| Province | found | needs check | no source found |
|---|---|---|---|
| 056 Viterbo | 44 | 0 | 16 |
| 057 Rieti | 52 | 0 | 21 |
| 058 Roma | 117 | 0 | 4 |
| 059 Latina | 32 | 1 | 0 |
| 060 Frosinone | 90 | 0 | 1 |

## What the file rests on

Every `found` row quotes the operator's or the authority's own sentence for that municipality or
supply zone, with the Italian original next to the English gloss. Seventeen sources:

| Source | Unit | Rows | URL |
|---|---|---|---|
| Acea Ato 2 S.p.A. (ATO2 Roma), "Qualità dell'acqua" sheet per supply zone | Supply zone inside a municipality | 105 | zone map <https://www.aceaato2.a-acqua.it/qualita-acqua>; zone list `content/dam/acea-ato2/json/mappa-qualita-ato-2.json`; one PDF per zone (see `acea_ato2_zones.csv`) |
| Acea Ato 5 S.p.A. (ATO5 Frosinone), "Carta d'identità dell'acqua" per supply basin | Supply basin inside a municipality | 83 | <https://www.aceaato5.a-acqua.it/qualita-acqua>; basins `content/dam/acea-ato5/json/old/mappa-qualita-ato-5.json`; one PDF per basin (see `acea_ato5_basins.csv`) |
| Acqualatina S.p.A. (ATO4 Lazio Meridionale), "Qualità dell'acqua per Comune" | Municipality (some split into 2–3 zones) | 37 | <https://www.acqualatina.it/qualita-dellacqua-per-comune/> |
| Autorità di Bacino Distrettuale dell'Appennino Centrale (AUBAC), Osservatorio permanente sugli utilizzi idrici, report of May 2025 | Municipality (statements of the operator / the district authority) | 30 | <https://cms.aubac.it/sites/default/files/2025-06/Presentazione%20Osservatorio%20AUBAC%20Maggio%202025.pdf> |
| ATO 2 Lazio Centrale Roma, per-comune handover report ("Valore Residuo della gestione" of the operator that preceded Acea Ato 2) | Municipality | 1 (Ardea) | <https://ato2roma.it/sites/default/files/2025-07/16-12-2024_09-24_VR%20Idrica%20SpA%20al%2031.12.2023.pdf> |
| Talete S.p.A. (ATO1 Lazio Nord), "Elenco impianti" — register of the production sites per municipality | Municipality (the works that stand in it) | 27 | the file linked from <https://taletespa.eu/i-nostri-impianti/>, served at <https://taletespa.svelto.tech/wp-content/uploads/2024/06/elenco-impianti.pdf> |
| Talete S.p.A. (ATO1 Lazio Nord), "Bilancio di sostenibilità 2024" — "Ubicazione dei siti" table (code, plant name, address of every site) | Plant group, tied to a comune through its code or its plant names | 5 (Gradoli, Graffignano, Tuscania, Valentano, Vitorchiano) | <https://taletespa.portaletrasparenza.net/download/attachment/1398/6aa905bfa7e2b6.73464521.pdf> |
| Autorità di Bacino Distrettuale dell'Appennino Centrale (AUBAC), Osservatorio permanente sugli utilizzi idrici, report of September 2024 | Municipality (statements of the operator / the district authority) | 2 (Montalto di Castro, Monte Romano) | <https://cms.aubac.it/sites/default/files/2024-09/Presentazione%20Osservatorio%20Settembre%202024.pdf> |
| Ente di Governo dell'ATO3 Lazio Centrale Rieti / Acqua Pubblica Sabina S.p.A., Piano d'Ambito — "Qualità tecnica e programma degli interventi" (B-6), §2.2 per-comune reconnaissance | Municipality | 5 (Poggio Mirteto, Cittaducale, Poggio Nativo, Frasso Sabino, Collevecchio) | <https://www.ato3rieti.it/wp-content/uploads/2024/12/B-6.pdf> |
| ARPA Lazio (Sezione di Viterbo), "Attività di contrasto al degrado della qualità delle acque del lago di Vico" (2012) | Lake intake inside a municipality | 2 (Caprarola, Montefiascone) | <https://www.arpalazio.it/documents/20124/69790/Vico2012.pdf> |
| Municipal documents naming the intake: Comune di Mandela (notices on the water service), Comune di Ronciglione (ordinanza 13/2026), Comune di Onano (piano di protezione civile) | Municipality | 3 | see `source_url` of each row |
| Talete S.p.A. (ATO1 Lazio Nord), per-comune service notices in the operator's news archive (WordPress REST API) | Municipality (the work the notice is about) | 3 (Bassano Romano, Bassano in Teverina, Fabrica di Roma) | <https://taletespa.svelto.tech/wp-json/wp/v2/posts> |
| Acqua Pubblica Sabina S.p.A. (ATO3 Rieti), per-comune interruption notices | Municipality | 3 (Amatrice, Casaprota, Poggio Moiano) | <https://acquapubblicasabina.it/articoli> |
| Acqua Pubblica Sabina S.p.A., notice on the Consorzio Acquedottistico Marsicano (4/11/2025) | Group of 8 comuni served by one consortium | 4 (utility-level) | <https://acquapubblicasabina.it/articoli/prolungamento-disservizi-consorzio-acquedottistico-marsicano-aps-istituisce-unit/> |
| Ente di Governo dell'ATO3 Rieti, Piano d'Ambito, annex B-5 (Consorzio Acquedotto tra i comuni della Media Sabina), §1.2 | Group of 10 comuni served by one consortium | 10 (utility-level) | <https://www.ato3rieti.it/wp-content/uploads/2024/12/B-5.pdf> |
| Ente di Governo dell'ATO3 Lazio Centrale Rieti / Acqua Pubblica Sabina, "Aggiornamento del Piano d'Ambito dell'ATO 3 - Rieti" (14/06/2010), §2.4.4 "Sistemi idrogeologici e distribuzione delle risorse idriche" | Municipality (the comuni the springs of each hydrogeological system are abstracted for) | 6 | <https://acquapubblicasabina.it/media/utenti/pda.pdf> |
| ISPRA / ISTAT, "Carta Idrogeologica d'Italia 1:500.000" — Tabella Fuori Testo A, "Sorgenti captate - Captured Springs (ISTAT 2022)" | Captured spring, tied to a comune | 6 | <https://sgi3.isprambiente.it/download/idrogeologia/500K/Tabella%20A%20Sorgenti%20ISTAT.pdf> |

Numbers behind the rows:

- **ATO2** — 274 supply-zone sheets read; 105 municipalities have at least one zone listed
  (Acea Ato 2 serves 113 municipalities in Roma province). 38 rows are `high` because the
  whole municipality is one zone.
- **ATO5** — 180 supply basins over 86 municipalities; each basin's `DESCRIZ` reads
  `Comune di X (FR)  Fonte: …`.
- **ATO4** — 44 sheets over 38 municipalities (Latina is split into Nord, Sud/Est and Borghi Nord;
  Formia and Gaeta into two zones each; Anzio into the town and Lavinio).
- **AUBAC** — Rieti province and the Sabina municipalities of Roma province: Rieti, Montorio Romano,
  Nerola, Montelibretti, Palombara Sabina, Moricone, Monteflavio, Leonessa, Rivodutri, Colli sul Velino,
  Ascrea, Paganico Sabino, Collegiove, Fiamignano, Petrella Salto, Cantalice, Poggio Bustone, Vallinfreda,
  Contigliano, Greccio, Forano, Magliano Sabina, Castel Sant'Angelo, Cantalupo in Sabina, Stimigliano,
  Tarano, Toffia, Borgorose, plus Morro Reatino and Labro from the sentence on the Acqua Grossa spring
  ("comuni serviti Rivodutri, Morro Reatino, Labbro e Colli sul Velino").
- **Talete (ATO1)** — the register has 37 pages and 41 sections "Comune di X"; 27 of them have capture
  works (`- C.n` codes) and are typed here (25 in Viterbo province, 2 in Roma province). The other comuni
  whose section holds only tanks (`Marta`, `Ischia di Castro`, `Cellere`, `Arlena di Castro`, `Latera`,
  `Piansano`, `Proceno`, `Tessennano` …) stay `no source found` unless another document types them.
  `Acquapendente` is the only `low` row because the same section also records an "Acquedotto Hortus (SIIT)"
  interconnection whose origin the register does not give. Five comuni that the June 2024 register left
  with tanks only (`Gradoli`, `Tuscania`, `Valentano`, `Graffignano`, `Vitorchiano`) are typed from
  Talete's 2024 sustainability report, which lists the same code prefixes with the wells added.
- **Talete (ATO1), sustainability report** — the "Ubicazione dei siti" table has three columns only
  (code, plant name, address) and **no comune**. The code prefix (`E126`, `L310`, `L569` …) is therefore
  tied to a comune through the "Comune di X" headings of the June 2024 register, or, where the register
  has no section for the comune (Graffignano, Valentano, Vitorchiano), through plant names that the
  register, the AUBAC reports or the operator's own notices place in that comune (`TRATTAMENTO FLUORURI
  GRAFFIGNANO`, `SERBATOIO TARDANI`/`COSTE RUFINE`, `SERBATOIO VALENTANO`, `SERBATOIO TRUCCA` and
  `DEPURATORE … PAPARANO`). Each of those five `notes` says which link was used.
- **ATO3 (Rieti)** — annex B-6 of the Piano d'Ambito carries a section per comune acquired after 2010,
  each with a "SORGENTI:" bullet that names the sources: "il Comune si approvvigiona mediante una sorgente
  in località Tancia (Comune di Monte San Giovanni in Sabina)", "grazie a quattro sorgenti comunali (Ponzano
  Alta, Ponzano Bassa, Arco di San Lorenzo e Ciommaniconi)". Eleven comuni have their own section; the
  "Comuni della Sabina Romana" and "ex-SOGEA" sections are group statements and typed nothing.

A note on the ATO5 category: Acea Ato 5's 2025 sustainability report describes its sources as
"75 active, divided between wells, wellfields and springs" and its water as "about 51% from wells,
39% from springs and 12% from other aqueduct systems"
(<https://aceaato5.a-acqua.it/content/dam/acea-ato5/pdf/chi-siamo/2025/relazione-sostenibilita-acea-ato-5-2025.pdf>).
Groundwater is therefore about 90% of the volume, well above the 50% threshold.

A note on the Talete rows: the register is ordered by the **municipality in which each production site
stands**, and has no "comune served" column. A row therefore rests on the fact that the drinking-water
capture works located in that municipality are wells and/or springs — the ordinary reading of a municipal
aqueduct — not on a sentence that names the municipalities the works supply. Talete is the sole operator of
ATO1, the comuni are small, and where two comuni share a scheme the register records the works in both.
The four new rows of 2026-12-14 (`Mazzano Romano`, `Magliano Romano`) are in Roma province (058) but are
Talete customers, not Acea Ato 2 ones.

## Rows that are not plain groundwater

- **Ventotene (059033)** — `Desalinated seawater`, high. Acqualatina's sheet for the municipality is
  headed "Impianto Dissalazione" (desalination plant), with the Montagnozzo, Cimarone, Parata Grande
  reservoirs and the public fountains as sampling points.
  <https://www.acqualatina.it/download/ventotene/>
- **Civitavecchia (058032)** — `Mixed`, three supply zones: zone 1 is the Peschiera Capore aqueduct
  (limestone springs) "mixed with the waters of the Mignone river, treated" [miscelato con le acque
  del fiume Mignone potabilizzato]; zone 2 is "served with treated Mignone river water" alone
  [è servita delle acque del fiume Mignone potabilizzato]; zone 3 is a mixture from the Tuscia
  integrated water service and the Medio Tirreno consortium. No share is published.
  <https://www.aceaato2.a-acqua.it/content/dam/acea-ato2/pdf/it/mappe-qualita/civitavecchia_zona_1_centro.pdf>
- **Caprarola (056015)** — `Surface water`, medium. ARPA Lazio says the waters of Lake Vico "are drawn
  for drinking water by the municipalities of Caprarola and Ronciglione" and lists the drinking-water
  intake "opera di presa in loc. Santa Lucia – comune di Caprarola – lago di Vico".
  <https://www.arpalazio.it/documents/20124/69790/Vico2012.pdf>
- **Montefiascone (056036)** — `Surface water`, medium. The same ARPA report lists among the
  drinking-water abstraction points the "impianto di sollevamento 'Pompe Acquedotto' – comune di
  Montefiascone – lago di Bolsena". The statement covers that lake intake, not a measured share of the
  municipality; other local sources may exist.
- **Ronciglione (056045)** — `Mixed`, medium. The ordinances in force name three intakes of the public
  aqueduct: the network "servito dal lago di Vico" (surface), the network "dalla sorgente del Fogliano"
  (spring) and the "pozzo Capranica" treated at the Chianello plant (well). No share is published.
  <https://mycity.s3.sbg.io.cloud.ovh.net/4920081/ord_00013_05-02-2026.pdf>
- **Ponza (059018)** — `needs check`. The Acqualatina sheet gives the supply as "by tanker vessel"
  [a mezzo nave cisterna] and does not say where the water is abstracted.
  <https://www.acqualatina.it/download/ponza/>

Two further municipalities name a river next to springs and are typed `Groundwater`, because their
sheets call the river contribution occasional: Allumiere ("eventualmente miscelate con le acque del
fiume Mignone") and Tolfa ("saltuariamente aggiunte le acque del fiume Mignone"). The evidence text
says so.

## What the second pass (2026-12-14, evening) changed

- **Talete (ATO1) was solved by changing host, not by changing document.** `taletespa.eu` and `ato1vt.it`
  still time out (also through `r.jina.ai`, the Google Translate proxy and two CORS proxies), and the
  Wayback Machine has no copy of `wp-content/uploads/2024/06/elenco-impianti.pdf`; but the same WordPress
  tree answers on the operator's technical host `taletespa.svelto.tech`, where the PDF is live. The
  register was parsed with `pdfplumber` (words grouped by `top`, column split at x=100) into per-comune
  sections and `- C.n` capture works; the parse script is not committed, the 37-page PDF and the extracts
  are cached under `/tmp/opencode/`.
- **Acqua Pubblica Sabina's per-comune portal was finally opened** (`protocollo.acquapubblicasabina.it`):
  a `DropDownList1` of 77 comuni, a JSON map endpoint and 918 "F.P." sampling points with one certificate
  PDF each. It confirms the utility serves the comuni but never names a capture, so it adds no rows and is
  recorded in `IT/leads.md` as "no source type".
- **ATO3 (Rieti) site** (`ato3rieti.it`) — its document archive holds project files for seven comuni only;
  no per-comune register.
- **Regione Lazio open data, "Concessioni grandi derivazioni d'acqua"** — 105 concessions, free-text
  `RIFERIMENTO` naming works and comuni; only four potable VT/RI entries, useful as a cross-check
  (e.g. "Sorgente Pacce e pozzi (Comune di Morro Reatino)").
- **Consorzio Acquedotto Medio Tirreno** — the bulk supplier of Civitavecchia and Tarquinia names its works
  ("Sorgente di San Savino", "Le Sorgenti a Grotte di Castro") but not the kind of each supply.
- **AUBAC's Lazio slides of Sept 2025 and 2026** repeat the May 2025 statements and add the Acqua Grossa
  sentence used for Morro Reatino and Labro; the ATO1 section names only comuni in difficulty.
- **Regione Lazio, "Piano di azione per arsenico e fluoruri" (2025)** — one section per comune
  (Bagnoregio, Caprarola, Civitella d'Agliano, Fabrica di Roma, Farnese, Ronciglione, Tuscania) describing
  the plants and the new wells, but the text layer of the PDF is partly redacted, so no quotable
  per-comune sentence could be taken from it.

## What the third pass (2026-12-14, late) changed

Thirteen comuni moved from `no source found` to `found` (90 → 77), all `Groundwater`, all `medium`. No
existing row was changed or removed.

| Comune | Source | What it says |
|---|---|---|
| Soriano nel Cimino (056048) | Talete, "Elenco impianti", p. 26 | the section "Comune di SORIANO NEL CIMINO", missed in the earlier parse, lists seven springs ("SORGENTE ONTANETO", "SORGENTE VASUCCINO", "SORGENTE ACQUASPASA" …) and eight wells ("POZZO CICELLE", "POZZO S. EGIDIO 1", "POZZO CHIA CHIA" …) with two arsenic-removal plants |
| Gradoli (056028) | Talete, "Bilancio di sostenibilità 2024", p. 14 | "E126 - C1 POZZO CAMPO SPORTIVO", "E126 - C2 POZZO SAN VITTORE", "E126 - C3 POZZO PAOLOTTA" |
| Graffignano (056029) | same, p. 14 | "E128 - C2 POZZO 1 COSTE RUFINE", "C3 POZZO 2 COSTE RUFINE", "C4 POZZO SAN LORENZO", "C5 POZZO CORRADO", with "E128 - T1 TRATTAMENTO FLUORURI GRAFFIGNANO" and "SERBATOIO TARDANI" |
| Montalto di Castro (056035) | AUBAC, September 2024 | "da circa 26 l/s a 8 l/s di una delle sorgenti (Fontalsano) a servizio della rete idrica del centro storico … riattivazione in emergenza di un vecchio pozzo dismesso" |
| Monte Romano (056037) | same | "Monteromano: la sorgente di Grignano, in comune con Vetralla … deve essere sopperita dai pozzi" |
| Tuscania (056052) | Talete, "Bilancio di sostenibilità 2024", pp. 21 and 58 | "L 310 - C2 POZZO GUADIGLIOLO", "L 310 - C3 SORGENTE SAN SAVINO", "L 310 - C4 POZZO SOFIA", "L 310 - C1 POZZI LE QUERCETTE (N.2 POZZI)"; and "la sorgente e l'impianto di potabilizzazione San Savino, nel Comune di Tuscania" |
| Valentano (056053) | same, p. 21 | "L 569 - C.3 POZZO ROGGETTI", with "L 569 - A.1 SERBATOIO VALENTANO" |
| Vitorchiano (056060) | same, p. 26 | "M 086 - C1 POZZO BACHICO", "C2 POZZO SPINACETO 2", "C3 POZZO TRUCCA 1", "C4 POZZO TRUCCA 2", "C5 POZZO SPINACETO" feeding "M 086 - A1 SERBATOIO TRUCCA" |
| Cittaducale (057016) | ATO3, Piano d'Ambito, B-6, §2.2.6 | "quattro sorgenti comunali (Ponzano Alta, Ponzano Bassa, Arco di San Lorenzo e Ciommaniconi)" |
| Collevecchio (057021) | same, §2.2.13 | "fonti proprie grazie al Pozzo Torretta … viene acquistata acqua dal Consorzio della Bassa Sabina" |
| Frasso Sabino (057030) | same, §2.2.12 | "Il Comune non dispone di fonti proprie; l'approvvigionamento avviene esclusivamente dalle sorgenti Le Capore (ACEA)" |
| Poggio Mirteto (057053) | same, §2.2.4 | "una sorgente in località Tancia (Comune di Monte San Giovanni in Sabina)" |
| Poggio Nativo (057055) | same, §2.2.8 | "fonti proprie soltanto in situazioni di emergenza attraverso un pozzo in loc. Scalette … l'approvvigionamento principale" is bought from "il Consorzio Le Capore (ACEA)" |

Two host discoveries made the Viterbo block possible: **`taletespa.portaletrasparenza.net` answers 200 again**
(it was a 301 to google.com in the earlier pass) and serves the operator's sustainability reports, and the
"Elenco impianti" was re-parsed page by page, which recovered the Soriano nel Cimino section the first parse
had lost (the section spans the bottom of p. 26 with wrapped plant names).

What did **not** produce rows, and why:

- **ATO3 Rieti, annexes B-1 … B-7** — only B-6 carries per-comune sentences. B-5 (Consorzio Media Sabina)
  stays at group level ("tre pozzi realizzati in agro di Casperia" + "dodici sorgenti comunali"), so
  Casperia, Configni, Cottanello, Montasola, Montebuono, Poggio Catino, Roccantica, Selci, Torri in Sabina
  and Vacone cannot be typed from it.
- **AUBAC, Rapporto luglio 2026 (Lazio)** — the longest per-comune list for ATO3, but nearly every comune it
  names already had a row; it confirmed the Rieti rows and added none.
- **Regione Lazio, DGR 14/2026 (sorgente del "Pertuso")** — the safeguard study was filed by Acea Ato 2, so
  the spring feeds the Rome scheme, not the aqueduct of Filettino (which is on Acea's AUTOGESTIONE list):
  it cannot type Filettino, Trevi nel Lazio or Vallepietra.
- **Fara in Sabina and Montopoli di Sabina** — B-6 says both are supplied "attraverso forniture da terzi",
  without naming the kind: left `no source found`.
- **Scandriglia** — B-6 names "Sorgente Le Capore; Sorgente Castagnaro; Presa Acqua Pescara; Pozzo
  Montebello; Pozzo Montecalvo di Sotto": springs, a well and a "presa" the document does not define, so
  the kind cannot be settled; left `no source found`.
- **Grotte di Castro** — the sustainability report lists "POZZO GROTTE DI CASTRO" under an E128 code (the
  Graffignano group) next to the "POTABILIZZATORE GROTTE DI CASTRO", and also a "SOLLEVAMENTO GROTTE DI
  CASTRO LAGO" that may be a sewage lift; the attribution is too uncertain, so the comune was left out.
- **Soriano, Gradoli, Tuscania, Valentano, Vitorchiano** rest on Talete's own register/report; the report has
  no comune column, so each `notes` field records how the code prefix was tied to the comune.

## What the fourth pass (2026-12-14, late evening) changed

Twenty-one comuni moved from `no source found` / `no source found` to `found` (77 → 56), all
`Groundwater`: 17 in Rieti province, 3 in Viterbo, 1 in Frosinone. No existing row was changed or
removed. Fourteen of the 21 are **utility-level** rows (`low`, and the word "utility-level" is in
`notes`), because the document speaks for a consortium or a supplier rather than for the comune's own
works.

| Comune | Source | What it says |
|---|---|---|
| Casaprota (057011), Poggio Moiano (057054) | Acqua Pubblica Sabina, interruption notice of 21/10/2025 | "per lavori programmati di manutenzione del gestore ENEL presso le sorgenti "ACEA LE CAPORE" … sarà temporaneamente sospesa l'erogazione dell'acqua nel Comune di X … Le zone interessate sono: Intero territorio Comunale" — the whole municipality stops when those springs stop |
| Amatrice (057002) | same operator, notice of 01/11/2025 | "a causa del periodo stagionale di massima magra delle sorgenti … le sorgenti di Sette Fondi e Caprini stanno evidenziando un notevole calo … Le frazioni coinvolte, tutte servite dal medesimo acquedotto, sono: Preta, Cornillo Nuovo, Rocca Passa e Nommisci" |
| Pescorocchiano (057049), Nespolo (057046), Collalto Sabino (057018), Marcetelli (057036) | same operator, notice of 04/11/2025 on the Consorzio Acquedottistico Marsicano | "L'emergenza idrica del Consorzio Acquedottistico Marsicano (CAM), causata dello scarso livello delle sorgenti "Liri" e "Verrecchie" … I disservizi del CAM … generano ricadute negative sul servizio nei comuni di Petrella Salto, Fiamignano, Borgorose, Pescorocchiano, Nespolo, Collalto Sabino, Collegiove e Marcetelli serviti dallo stesso Consorzio" — the only kinds named for that consortium are two springs |
| Casperia (057012), Configni (057024), Cottanello (057026), Montasola (057039), Montebuono (057040), Poggio Catino (057052), Roccantica (057061), Selci (057065), Torri in Sabina (057070), Vacone (057072) | ATO3, Piano d'Ambito, annex B-5 (§1.2) | the Consorzio Acquedotto tra i comuni della Media Sabina, which §1.1 names as the operator of these ten comuni, draws "dai tre pozzi realizzati in agro di Casperia … (15/29/19 lt/s)" and "da 12 sorgenti comunali … circa 15 lt/s": wells plus springs, both groundwater, so the category does not depend on the share the annex withholds |
| Bassano Romano (056005) | Talete, notice of 18/07/2025 | "sono stati ultimati i lavori relativi al nuovo pozzo Montecastello … Per procedere con la messa in rete definitiva del nuovo pozzo … si renderà necessaria l'interruzione dell'impianto di distribuzione idrica" |
| Bassano in Teverina (056006) | Talete, notice of 27/03/2026 | "verrà effettuata una videoispezione del pozzo Crocicchia … sospensione temporanea dell'erogazione dell'acqua su tutto il territorio comunale" — one well's maintenance stops the whole comune |
| Fabrica di Roma (056024) — `low` | Talete, storm report of 03/07/2026 + Regione Lazio, Piano di azione arsenico e fluoruri, §3.2 | "il pozzo Selva a Fabrica di Roma"; "I 6 impianti presenti sul territorio n.6 sono tutti in funzione … Si prevede la realizzazione di un nuovo pozzo in località Salvani della portata di almeno 30 l/s" |
| Rocca d'Arce (060059) | Acea Ato 5, sheet RARC01 (1st semester 2026) | "La zona è servita dalla fonte: Madonna di Canneto + Forestelle + Cippone + Collelungo", with "la sorgente Madonna di Canneto sita nel comune di Settefrati" in the disinfection note; AUBAC lists the same four as "Sorgenti" |

Three host facts made the pass possible:

- **Talete's news archive is readable in bulk.** `taletespa.eu` still times out, but the same WordPress
  tree on `taletespa.svelto.tech` answers `/wp-json/wp/v2/posts` (494 posts, 2021-2026). Its per-comune
  notices name the production works (pozzi Montecastello, Crocicchia, Selva; the "Pozzo Pasquina" of
  Celleno, the "sorgente Grignano" of Vetralla), which is the only per-comune statement the operator
  publishes for the comuni whose register section holds tanks only.
- **Acqua Pubblica Sabina publishes one page per service notice** (`/articoli/<slug>/`, 1,041 pages, all
  fetched). For ATO3 these notices are the per-comune statement the Piano d'Ambito never gives.
- **Annex B-5 of the ATO3 plan does type the ten Media Sabina comuni.** The third pass recorded it as
  "group level, cannot be typed"; that is right about the *split* and wrong about the *kind*: the only
  works the annex attributes to the consortium are three wells and twelve springs, so no share is needed.

What did **not** produce rows, and why:

- **Regione Lazio, "Piano di azione per arsenico e fluoruri" (2025)** — one section per comune in
  infraction (Bagnoregio, Civitella d'Agliano, Fabrica di Roma, Farnese, Ronciglione, Tuscania) with the
  plants and the *new* wells planned ("realizzazione nuovo pozzo", "Trattamento FLUORO E ARSENICO"), but
  the text layer is partly redacted and no section says which kind of works feeds the comune today:
  used once, for Fabrica di Roma only, and as `low`.
- **Regione Lazio, DGR 1059/2025 and 380/2026 (surface waters designated for potabilisation)** — the
  regional list has five water bodies (Bolsena-Orto del Piatto at Montefiascone, Vico-Casilino at
  Ronciglione, Vico-S. Lucia at Caprarola, Mignone at Canale Monterano, Tevere-Grottarossa at Roma) and
  confirms the three `Surface water`/`Mixed` rows; it types nothing else.
- **AUBAC, all nine reports archived in `/tmp/opencode/aubac/`** — read again for every missing comune:
  the per-spring sentences repeat the May 2025 and July 2026 lists and name no new comune.
- **ATO3 annex B-6 group sections ("Comuni della Sabina Romana", "Comuni ex-SOGEA")** — both say only
  that "nessun Comune è autonomo" / "l'approvvigionamento principale deriva da fonti proprie", without
  the kind; Fara in Sabina and Montopoli di Sabina stay third-party-only statements.
- **Talete, "Elenco impianti", sections of the 19 Viterbo comuni still open** — re-parsed page by page:
  Arlena di Castro, Cellere, Ischia di Castro, Latera, Piansano, Proceno, Tessennano and Marta have
  sections that list tanks, partitors and sewage works only (`MARTA` lists five partitori and two
  sollevamenti, no capture). Bagnoregio, Castiglione in Teverina, Civitella d'Agliano, Farnese, Gallese,
  Lubriano, Orte, Sutri, Vasanello and Villa San Giovanni in Tuscia have no section at all.
- **Talete's per-comune quality sheets** — still not served on the technical host; `/qualita-delle-acque/`
  carries the general arsenic/fluoride text only.
- **Acqua Pubblica Sabina's sustainability report** — the 2023 report is announced by a news item but its
  PDF is not linked from the article or the trasparenza pages reachable here.
- **The six Roma-province comuni (Camerata Nuova, Cineto Romano, Riofreddo, Roccagiovine, Vallepietra,
  Vivaro Romano)** — Acea Ato 2's 2025 report confirms the seven comuni "hanno una gestione autonoma delle
  attività ai sensi del comma 5 dell'art. 148" and that in 2025 only Canterano and Percile were acquired,
  so no Acea sheet exists for them; searches of the comuni's own sites and of the Lucretili/Aniene
  material returned ordinances and park pages, never a source.

## What the fifth pass (2026-12-14, night) changed

Fourteen comuni moved from `no source found` to `found` (56 → 42), all `Groundwater`: 3 in Viterbo, 7 in
Rieti, 2 in Roma, 2 in Frosinone. No existing row was changed or removed apart from the three whose `notes`
gained a corroborating sentence. Two documents did the work: **§2.4.4 of the ATO3 Piano d'Ambito**, which the
earlier passes had read only for its scheme chapter, and the **ISPRA/ISTAT annex table of captured springs**,
which had not been looked for at all.

| Comune | Source | What it says |
|---|---|---|
| Accumoli (057001) | [ATO3, Piano d'Ambito, §2.4.4, p. 39](https://acquapubblicasabina.it/media/utenti/pda.pdf) | "Alcune di queste sorgenti hanno interesse locale in quanto sono attualmente captate per approvvigionamento idropotabile dei Comune di Amatrice e di Accumoli" (Monti della Laga) |
| Posta (057057) | same, pp. 40-41 | "risultano captate per approvvigionamento idrico di alcuni Comuni, quali Leonessa, Posta, Rivodutri, Cantalice, Poggio Bustone ed altri" (Monti Reatini); and "altre sono captate per l'approvvigionamento idrico di alcuni Comuni (Cittareale, Posta, Micigliano, Antrodoco, Borgovelino, Castel Sant'Angelo, Cittaducale)" |
| Cittareale (057017), Micigliano (057037), Antrodoco (057003), Borgo Velino (057008) | same, p. 41 | the same list of comuni supplied by the "sorgenti dell'allineamento orientale", between "Cittareale (nord), Micigliano e Castel Sant'Angelo (sud)"; the plan prints "Borgovelino" |
| Vallepietra (058108) | [Regione Lazio, Concessioni grandi derivazioni](https://dati.lazio.it/dataset/concessioni-grandi-derivazioni-d-acqua-dell-area-concessioni) | "ACEA ATO 2 (EX CONSORZIO ACQUEDOTTO DEL SIMBRIVIO) - POTABILE - DERIVAZIONI RELATIVE AI SEGUENTI PUNTI: a) SORGENTE CESE DEGLI ANGELI COMUNE DI VALLEPIETRA … f) SORGENTE PANTANO ALTA COMUNE DI VALLEPIETRA" |
| Grotte di Castro (056030) | same | "CONSORZIO ACQUEDOTTO MEDIO TIRRENO - POTABILE - DERIVAZIONI DALLE SORGENTI CAVAIUOLE (GROTTE DI CASTRO), SAN SAVINO (TUSCANIA), URLI (SAN LORENZO NUOVO)" |
| Bagnoregio (056003), Lubriano (056033), Monteleone Sabino (057041), Camerata Nuova (058014), Filettino (060034) `low`, San Biagio Saracinisco (060061) `low` | [ISPRA/ISTAT, "Sorgenti captate - Captured Springs (ISTAT 2022)"](https://sgi3.isprambiente.it/download/idrogeologia/500K/Tabella%20A%20Sorgenti%20ISTAT.pdf) | one line per captured spring with the comune, the captured flow and the annual withdrawal: "SORGENTE DEL PIDOCCHIO … 10 … Bagnoregio … 300000"; "SORGENTE SEPPIE … 30 … Lubriano … 946000"; "VENELLE … 11 … Monteleone Sabino … 346000"; "SORGENTE FIOIO … 20 … Camerata Nuova … 630720"; "PERTUSO … 345 … Filettino … 10869353"; "SORGENTE CAPO D'ACQUA … 78 … San Biagio Saracinisco" and "CIPPONE-COLLELUNGO … 68 … San Biagio Saracinisco" |

What made the pass possible:

- **The ATO3 Piano d'Ambito is not "wrong level" after all.** The earlier pass read Tabella 3.2 (which counts
  "Approvvigionamenti" per comune without their kind) and stopped there; §2.4.4, the hydrogeological chapter,
  name the comuni the springs of each system are abstracted for. The verdict in `IT/leads.md` is corrected in
  place and the new entry added below it.
- **The national census of captured springs was published as an annex to the Hydrogeological Map of Italy.**
  `sgi3.isprambiente.it/download/idrogeologia/500K/Tabella A Sorgenti ISTAT.pdf` holds 60 Lazio lines with
  `Denominazione sorgente`, portata captata (L/s), `Comune`, `Provincia`, `Regione` and prelievo annuo
  (m3/anno). Only the springs table is served (no wells table beside it), so it types a comune where the
  springs are the drinking-water abstraction the census records there.
- **The regional great-derivation register already named two of the open comuni.** Its `RIFERIMENTO` field
  gives the springs of the Simbrivio concession inside Vallepietra and the "sorgenti Cavaiuole (Grotte di
  Castro)" of the Consorzio Acquedotto Medio Tirreno; the earlier pass had quoted them in `leads.md` without
  building the rows.

What did **not** produce rows, and why:

- **The 19 (now 16) Viterbo comuni of Talete whose register section holds tanks only** — re-verified: Arlena di
  Castro (two serbatoi and a depuratore), Cellere (serbatoio alto/basso), Latera (serbatoio and partitore),
  Piansano (serbatoio nuovo/alto, depuratore), Proceno (partitore, serbatoio), Tessennano (two serbatoi, two
  partitori, depuratore), Ischia di Castro (three serbatoi), Marta (two partitori, five sollevamenti, a
  depuratore). Bagnoregio, Castiglione in Teverina, Civitella d'Agliano, Farnese, Gallese, Grotte di Castro,
  Lubriano, Orte, Sutri, Vasanello and Villa San Giovanni in Tuscia have **no section at all** in the 2024
  register; Grotte di Castro and Lubriano are now typed from other documents.
- **Talete's news archive, grepped comune by comune** (594 posts) — the notices name the *network* works
  ("Serbatoio Pasquino", "Centrale di Bisenzio", "Sorgente principale di Pian Castagnaio") and often the
  treatment ("Arsenico e Fluoruri", Gallese), never the kind of the capture that feeds the open comuni. The one
  exception, "sorgente principale di Pian Castagnaio" (09/12/2025), is a frazione of Acquapendente, not a LAU
  unit.
- **Acqua Pubblica Sabina's article archive, grepped comune by comune** (715 pages downloaded, of which 20
  mention a spring or a well) — the per-comune interruption notices name the ENEL/condotta works, not the
  capture; the only spring sentences are the Le Capore, Sette Fondi/Caprini and Liri/Verrecchie ones already
  used in the fourth pass.
- **ATO3 annexes B-1, B-2, B-3, B-4, B-5 and B-7** — B-2 is the transcript of the Conferenza dei Sindaci of
  28/12/2017 and gives the drought and tanker-water lists per comune ("Antrodoco, Ascrea, Borbona, Borgorose,
  …"), never a source; B-1, B-3, B-4 and B-7 carry no per-comune source data at all.
- **AUBAC, all four Lazio reports** (Sept 2024, May 2025, Sept 2025, July 2026) — grepped for all 56 open
  comuni: the only hits are the new-abstraction sentence ("nuove opere di captazione sui comuni di Civita
  Castellana, Bagnoregio, … Farnese, … Civitella d'Agliano"), which says works are being built, not what feeds
  the comune today, plus the San Biagio Saracinisco springs now used and the Peschiera/Capore statements.
- **Comunità Montana della Sabina, "Piano di Emergenza Intercomunale di Protezione Civile" (2017, 169 pp.)** —
  the inter-municipal civil-protection plan was the route that typed Onano, so it was tried for Mompeo,
  Salisano and the other nine comuni it covers: its "servizi" table names the water operator per comune
  ("Consorzio Acquedotto Media Sabina", ACEA), never the source.
- **Comune di Cineto Romano, "Piano di Emergenza Comunale"** — the comune publishes the PEC (2.22 MB) but the
  page and the plan's own description carry no acquedotto chapter; the historical "Pozzo delle Morge" page on
  the same site quotes Pliny and Frontinus.
- **Municipal sites of the four Roma comuni still open and of Paliano** — the homepages of Camerata Nuova,
  Riofreddo, Roccagiovine and Vivaro Romano answer 200 but the supply statement is not on them (the site
  sitemaps of Vivaro Romano and San Biagio Saracinisco were walked in full, 247 URLs, with no "acquedotto",
  "sorgente" or "pozzo" page). Paliano's site redirects, Vallepietra's and Filettino's do not resolve on
  `comune.<name>.<prov>.it`.

## Re-checked at the end of the fifth pass

Five `found` rows were reopened on 2026-12-14 and the URL, quote and category confirmed (all answered 200
with `application/pdf`):

| Municipality | Category | Sheet | What it says |
|---|---|---|---|
| Bagnoregio (056003) | Groundwater | [ISPRA/ISTAT, Tabella A](https://sgi3.isprambiente.it/download/idrogeologia/500K/Tabella%20A%20Sorgenti%20ISTAT.pdf), line 468 | "SORGENTE DEL PIDOCCHIO … 10 … Bagnoregio … Viterbo … Lazio … 300000" |
| Posta (057057) | Groundwater | [ATO3, Piano d'Ambito](https://acquapubblicasabina.it/media/utenti/pda.pdf), §2.4.4, p. 41 | "altre sono captate per l'approvvigionamento idrico di alcuni Comuni (Cittareale, Posta, Micigliano, Antrodoco, Borgovelino, Castel Sant'Angelo, Cittaducale)" |
| Vallepietra (058108) | Groundwater | [Regione Lazio, Concessioni grandi derivazioni](https://dati.lazio.it/dataset/concessioni-grandi-derivazioni-d-acqua-dell-area-concessioni), row PROVINCIA=RM | "a) SORGENTE CESE DEGLI ANGELI COMUNE DI VALLEPIETRA … f) SORGENTE PANTANO ALTA COMUNE DI VALLEPIETRA" |
| Filettino (060034) | Groundwater (`low`) | ISPRA/ISTAT, Tabella A, line 517 | "PERTUSO … 345 … Filettino … Frosinone" — the springs the Acea Ato 2 Simbrivio/Doganella concession draws |
| Viterbo (056059) | Groundwater | [Talete, Elenco impianti](https://taletespa.svelto.tech/wp-content/uploads/2024/06/elenco-impianti.pdf), p. 29 | section "Comune di VITERBO": "M 082 - C.1 SORGENTE MENSA ALTA" and 28 further capture works, springs and wells |

## Re-checked at the end of the fourth pass

Five `found` rows were reopened on 2026-12-14 and the URL, quote and category confirmed:

| Municipality | Category | Sheet | What it says |
|---|---|---|---|
| Viterbo (056059) | Groundwater | [Talete, Elenco impianti](https://taletespa.svelto.tech/wp-content/uploads/2024/06/elenco-impianti.pdf), p. 29 | section "Comune di VITERBO": "M 082 - C.1 SORGENTE MENSA ALTA", "C.2 SORGENTE MENSA BASSA", "C.3 SORGENTE RONCONE", "C.5 SORGENTE VOTAMARE" … among 29 capture works |
| Casperia (057012) | Groundwater | [ATO3, B-5](https://www.ato3rieti.it/wp-content/uploads/2024/12/B-5.pdf), §1.2 | "L'approvvigionamento idrico del Consorzio avviene con prelievo di acqua all'ingrosso dalle condotte di Acea per 25 lt/s e dai tre pozzi realizzati in agro di Casperia …" |
| Casaprota (057011) | Groundwater | [APS notice, 21/10/2025](https://acquapubblicasabina.it/articoli/avviso-di-interruzione-idrica-comune-di-casaprota-giorno-21-10-2025/) | "per lavori programmati di manutenzione del gestore ENEL presso le sorgenti "ACEA LE CAPORE"" |
| Bassano in Teverina (056006) | Groundwater | [Talete notice, 27/03/2026](https://taletespa.svelto.tech/blog/videoispezione-pozzo-crocicchia-comune-di-bassano-in-teverina/) | "verrà effettuata una videoispezione del pozzo Crocicchia" |
| Rocca d'Arce (060059) | Groundwater | [RARC01.pdf](https://www.aceaato5.a-acqua.it/content/dam/acea-ato5/pdf/mappe-qualita/RARC01.pdf) (1st semester 2026) | "La zona è servita dalla fonte: Madonna di Canneto + Forestelle + Cippone + Collelungo" |

All five URLs answered 200 on 2026-12-14 (`application/pdf` for the register, B-5 and RARC01;
`text/html` for the two operator notices).

## Re-checked at the end of the third pass

Five `found` rows were reopened on 2026-12-14 and the URL, quote and category confirmed (all answered 200,
`application/pdf`):

| Municipality | Category | Sheet | What it says |
|---|---|---|---|
| Viterbo (056059) | Groundwater | [Talete, Elenco impianti](https://taletespa.svelto.tech/wp-content/uploads/2024/06/elenco-impianti.pdf), p. 29 | the section "Comune di VITERBO" runs from "M 082 - C.1 SORGENTE MENSA ALTA" to "M 082 - C.28 POZZO SANTA MARIA GROTTE SANTO STEFANO", with the springs Mensa Alta/Bassa, Roncone, Capelaqua, Votamare, Respoglio, Settecannelle, Montecalvello, Pidocchio and the wells Balletti, Riotrae, Pratoleva 1-2, Monte Jugo 1-5 … |
| Morro Reatino (057045) | Groundwater | [AUBAC, May 2025](https://cms.aubac.it/sites/default/files/2025-06/Presentazione%20Osservatorio%20AUBAC%20Maggio%202025.pdf) | "Sorgente Acqua Grossa – Comune di Rivodutri – comuni serviti Rivodutri, Morro Reatino, Labbro e Colli sul Velino" |
| Affile (058001) | Groundwater | [affile_zona_1.pdf](https://www.aceaato2.a-acqua.it/content/dam/acea-ato2/pdf/it/mappe-qualita/affile_zona_1.pdf) (July 2026) | "L'intero Comune di Affile è servito dall'acquedotto del Simbrivio NASC, costituito da una collezione di fonti sotterranee riferibili ad acquiferi di natura calcarea." |
| Caprarola (056015) | Surface water | [ARPA Lazio, Vico 2012](https://www.arpalazio.it/documents/20124/69790/Vico2012.pdf), §2.2.1 | "1) opera di presa in loc. Santa Lucia – comune di Caprarola – lago di Vico" (drinking-water abstraction points of Lake Vico) |
| Sgurgola (060067) | Groundwater | [SGU02.pdf](https://www.aceaato5.a-acqua.it/content/dam/acea-ato5/pdf/mappe-qualita/SGU02.pdf) (1st semester 2026) | "La zona è servita dalla fonte: Tufano" |

## Not searched, and why

**42 municipalities have `no source found` / "not searched (time box)".** In practice:

- **Viterbo province, 16 of 60.** The operator, Talete S.p.A. (ATO1 Lazio Nord), still has no reachable
  per-comune quality sheet, but its **"Elenco impianti" plant register** (2024), its **2024
  sustainability report** and its **news archive** type 28 VT comuni (see above), and the ISPRA/ISTAT
  captured-springs table and the regional concession register type Bagnoregio, Grotte di Castro and
  Lubriano. The 16 still open are those whose register section holds only tanks and interconnections, or
  has no section at all, and whose works neither the sustainability report nor a notice distinguishes
  (`Arlena di Castro`, `Castiglione in Teverina`, `Cellere`, `Civitella d'Agliano`, `Farnese`, `Gallese`,
  `Ischia di Castro`, `Latera`, `Marta`, `Orte`, `Piansano`, `Proceno`, `Sutri`, `Tessennano`, `Vasanello`,
  `Villa San Giovanni in Tuscia`).
- **Rieti province, 21 of 73.** Acqua Pubblica Sabina's "Qualità dell'acqua per comune" page
  (<https://acquapubblicasabina.it/qualita-2/shop/qualita-dell-acqua-per-comune>) returns 200 but the body
  is an iframe to `protocollo.acquapubblicasabina.it`: it is a fountain-by-fountain quality lookup (918
  sampling points, all "F.P. …"), with one certificate PDF per point that names no capture. Annex B-5 types
  the ten Media Sabina comuni at group level, B-6 has a section for 11 comuni, the operator's notices type
  7 more, and §2.4.4 of the Piano d'Ambito plus the ISPRA/ISTAT captured-springs table type 7 more (see
  above). The 21 still open are the small Cicolano/Sabina comuni whose supply none of those documents
  states: Belmonte in Sabina, Borbona, Castel di Tora, Castelnuovo di Farfa, Colle di Tora, Concerviano,
  Fara in Sabina, Longone Sabino, Mompeo, Monte San Giovanni in Sabina, Montenero Sabino, Montopoli di
  Sabina, Orvinio, Poggio San Lorenzo, Pozzaglia Sabina, Rocca Sinibalda, Salisano, Scandriglia, Torricella
  in Sabina, Turania, Varco Sabino.
- **Roma province, 4**: Cineto Romano, Riofreddo, Roccagiovine, Vivaro Romano — all on Acea Ato 2's own
  "AUTOGESTIONE" list (the utility does not serve them), so the answer is in a municipal document.
  Vallepietra is now typed from the Simbrivio concession and Camerata Nuova from the captured-springs
  table; Magliano Romano and Mazzano Romano are typed from Talete.
- **Frosinone, 1**: Paliano. Acea Ato 5 does not serve it (its Carta dei servizi still lists the
  acquisition as outstanding). Filettino and San Biagio Saracinisco are now typed from the captured-springs
  table (`low`, see the fifth pass); Rocca d'Arce was typed from the operator's basin sheet `RARC01.pdf`.

The remaining rows are honest gaps, not documented negatives, unless `notes` says otherwise (the eight
rows where the operator itself states that it does not serve the comune now say so).

## What was tried on 2026-12-14 and did not give a per-municipality source

- **Talete S.p.A. (ATO1), the public domain** — `taletespa.eu` and `ato1vt.it` are unusable from here
  (timeouts), and the Wayback copies of the quality section hold only scanned images. The register PDF was
  never archived either; it was reached on the operator's technical host instead (see the second-pass
  section above). *Corrected at the end of the third pass:* `taletespa.portaletrasparenza.net`, which
  answered 301 to google.com earlier the same day, answers 200 and serves the sustainability reports; it is
  where the five new Talete rows come from.
- **Acqua Pubblica Sabina (ATO3), the per-comune quality portal** — opened and read on 2026-12-14; it
  gives sampling points and certificates, never a capture. Carta dei servizi 2024 and Piano d'Ambito 2010
  give no per-comune source type.
- **ARPA Lazio, "Attività di contrasto al degrado della qualità delle acque del lago di Vico" (2012)**
  — this one *did* work: it lists the drinking-water abstraction points by comune, which is where the
  Caprarola and Montefiascone rows come from.
  <https://www.arpalazio.it/documents/20124/69790/Vico2012.pdf>
- **ATO 2, per-comune handover reports ("Valore Residuo")** — a chapter per comune on the municipal
  network, naming the feeding works; used for Ardea, and the model for the eight Roma gaps once the
  right report is found. <https://ato2roma.it/sites/default/files/2025-07/16-12-2024_09-24_VR%20Idrica%20SpA%20al%2031.12.2023.pdf>
- **Regione Lazio, "Ricognizione delle captazioni e derivazioni a scopo idropotabile" (Tecnostudi, 2022)**
  — says the gestori supplied the captation names and discharges, but the PDF prints only the summary
  (30.43 mc/s; 6.03 from wells, 24.4 from springs); no per-captation table.
- **Regione Lazio, DGR 14/2026 and 299/2026 (sorgente del Pertuso)** — one deliberation per capture,
  with the comune where the spring is; types the scheme, not the comuni it supplies.

## What was tried and did not give a per-municipality source

- **ISTAT Censimento delle acque per uso civile 2020** — the tables (Tav. 1–43) give abstraction by
  kind of source only by region and by river-basin district; nothing per municipality. This is the
  table already used for the Italian regional average.
  <https://www.istat.it/tavole-di-dati/censimento-delle-acque-per-uso-civile-anno-2020/>
- **Open Data Lazio** (`dati.lazio.it`) — no water-supply dataset: a search for "acquedotto" returns
  one cultural-heritage photo archive.
- **ARPA Lazio, "Ambiente Lazio 2025"** — a table of the 79 supply zones sampled under the drinking-water
  control plan (zone name, sampling municipality, volume). The "comune di prelievo" is where the sample
  was taken, not the municipalities served, so it cannot type a municipality.
  <https://www.regione.lazio.it/sites/default/files/2026-01/Ambiente%20Lazio%202025.pdf>
- **Regione Lazio Garante del SII, six-monthly reports** — discuss criticalities per ATO, not the source
  of each municipality. <https://www.regione.lazio.it/sites/default/files/2026-04/RAPPORTO-SII-agosto-2025-febbraio-2026.pdf>
- **Acqua Pubblica Sabina, Piano d'Ambito (2010)** — hydrogeological study of the ATO3 sources, no
  per-municipality supply register. <https://acquapubblicasabina.it/media/utenti/pda.pdf>
- **Acea Ato 2 per-municipality pages** (`/dove-operiamo/comune?id=…`) — the "Dipendenza da piccole
  fonti" indicator is drawn by JavaScript and is not in the HTML, so it cannot be quoted.

## Merge warnings

15b. **Eight rows rest on a register of abstraction sites, not on a statement about a network.** Vallepietra
   and Grotte di Castro come from the regional great-derivation register and six more from the ISPRA/ISTAT
   captured-springs table. Like the 26 Talete rows, they record the *kind of the drinking-water works located
   in the comune*; `notes` says so for each. Filettino and San Biagio Saracinisco are `low` because the springs
   recorded there plainly feed a large external scheme (the Simbrivio/Doganella aqueducts and the Asta Aurunci)
   rather than a proven municipal network. No row rests on a guess about a volume share: neither document
   publishes one.

1. **No utility-level rows.** Every `found` row is a statement about that municipality or one of its
   supply zones; none applies a whole-utility figure to a municipality. The only utility-wide figure
   used is Acea Ato 5's well/spring split, and it is used only to name the *kind* of the sources that
   the per-municipality sheet already named.
2. **`high` vs `medium` for Acea Ato 2.** `high` means the municipality is a single supply zone;
   `medium` means several zones, where the quoted sheet is one of them and the rest are listed in
   `acea_ato2_zones.csv`. For the four municipalities where zones differ in kind, the row is `Mixed`
   and the other zone's PDF is repeated in `notes` (only Civitavecchia).
3. **Name spelling.** The ATO5 basin file writes `San Donato Val Comino` for LAU `San Donato Val di Comino`;
   the ATO2 sheets write `Montecompatri` and `Rocca S. Stefano`. All are mapped in `scripts/build_rows.py`
   (`ATO2_ALIAS`, `ALIAS` in `fetch_acea_ato5.py`). Check any future rerun for these three.
4. **Anzio and Nettuno** are in Roma province (058) but are served by Acqualatina (ATO4), and
   **Minturno, Castelforte, Spigno Saturnia, Santi Cosma e Damiano, Lenola, Vallecorsa, Giuliano di Roma**
   are in Frosinone province (060) with ATO4 sheets — the rows follow the operator, not the province.
5. **ATO5 overlap.** Acea Ato 5's basin map also covers three areas outside Lazio (Conca Casale,
   Rocca d'Evandro, both outside the region); they are ignored. For Ausonia the ATO5 sheet says only
   "Fonte: Acqualatina", so the row rests on the Acqualatina sheet instead.
6. **Population** is `POP_2021` from the LAU file for all 378 rows; none is missing.
7. **`current_category` / `current_value_type` are blank** on purpose: the existing pipeline value for
   Lazio is the ISTAT regional average in `data/places_it_average_communes.csv`, and that file is not a
   source for these rows.
8. The helper CSVs in `data/search/IT_ITI4/` (`acea_ato2_zones.csv`, `acea_ato5_basins.csv`,
   `acqualatina_sources.csv`) hold the full per-zone extracts, including zones of municipalities whose
   row quotes a different zone. They are text, not the downloaded PDFs.
9. **The 26 Talete rows rest on a plant register ordered by the comune of the works, not by the comune
   served** — see the note above. They are `medium` (one `low`: Acquapendente, whose section also holds an
   untold interconnection). If a later pass finds Talete's per-comune quality sheets, these rows should be
   replaced by them, not merely supplemented.
10. **Host.** The Talete `source_url` points at `taletespa.svelto.tech`, the operator's own WordPress tree,
    because `taletespa.eu` times out from this machine. The path is identical
    (`/wp-content/uploads/2024/06/elenco-impianti.pdf`) and the file is the one linked from
    `/i-nostri-impianti/`. `ato1vt.it` was still unreachable on 2026-12-14.
11. **Spelling in the register.** The section headings read `Civitacastellana` (LAU `Civita Castellana`),
    `CASTEL'S.ELIA` (LAU `Castel Sant'Elia`) and `BARBARANO ROMANO`; the rows quote the heading as printed.
    `Piancastagnaio` has its own section but is a frazione of Acquapendente, not a LAU unit, and is left out.
12. **Documents without a comune column.** Talete's "Bilancio di sostenibilità 2024" lists plants by code,
    name and address only, and annex B-6 of the ATO3 plan writes `Comune di X` in a section title, not in a
    table. The five Talete rows built on the report say in `notes` how the code was tied to the comune; the
    two ATO3 rows that would have needed an inference on the kind of source (Scandriglia, Montopoli di
    Sabina) were left out instead. No row rests on a guess about a volume share: none of these documents
    publishes one.
13. **Fourteen utility-level rows (added 2026-12-14, fourth pass).** The ten Media Sabina comuni rest on
    one sentence of ATO3 annex B-5 and the four CAM comuni on one sentence of an Acqua Pubblica Sabina
    notice: in both cases the statement is about the consortium that supplies them, not about the comuni's
    own works. They are `low`, and each `notes` field begins "utility-level". The categories are safe
    because every kind named in the two documents is groundwater (three wells and twelve springs for the
    Media Sabina; two springs, "Liri" and "Verrecchie", for CAM), so no share between kinds is needed.
14. **Scandriglia and Montopoli di Sabina stay open on purpose.** B-6 names springs, a well and an
    undefined "presa" for Scandriglia, and the operator's notice of 13/02/2026 supplies only its frazioni
    Ponticelli and Poggio Corese from the Le Capore springs; Montopoli di Sabina is "esclusivamente
    attraverso forniture da terzi". Both wait for a document that types the source of the whole comune.
15. **One `low` row rests on two documents.** Fabrica di Roma (`low`) is typed from a Talete news item
    naming the "pozzo Selva" and from §3.2 of the Regione Lazio arsenic/fluoride plan, which adds a planned
    well; neither says the well supplies the whole comune. The plan's own text layer has the plant names
    redacted, so no better quotation exists in it.

## Re-checked before committing

Five `found` rows were reopened on 2026-12-14 (evening pass) and the URL, quote and category confirmed:

| Municipality | Category | Sheet | What it says |
|---|---|---|---|
| Viterbo (056059) | Groundwater | [Talete, Elenco impianti](https://taletespa.svelto.tech/wp-content/uploads/2024/06/elenco-impianti.pdf), p. 29 | the section "Comune di VITERBO" lists 17 wells ("POZZO BALLETTI", "POZZO PRATOLEVA 1", "POZZO RIOTRAE", …) and 8 springs ("SORGENTE MENSA ALTA", "SORGENTE CAPELAQUA", …) among the capture works |
| Celleno (056019) | Groundwater | same register + [Talete notice, 25/05/2016](http://web.archive.org/web/20160315162441/http://www.taletespa.eu/comune-celleno-guasto-pozzo-pasquina-interruzione-flusso-idrico/) | register: wells "POZZO PASQUINA"; the notice: "una grave avaria dell'impianto elettrico del pozzo Pasquina nel Comune di Celleno … nell'intero abitato del Comune di Celleno" |
| Acquapendente (056001) | Groundwater (`low`) | same register, p. 1 | "POZZO CUPELLARA", "POZZO PIANTATA", "POZZO TERMINI", plus the untyped "ACQUEDOTTO HORTUS (SIIT)" — the reason the row is `low` |
| Morro Reatino (057045) | Groundwater | [AUBAC May 2025](https://cms.aubac.it/sites/default/files/2025-06/Presentazione%20Osservatorio%20AUBAC%20Maggio%202025.pdf) | "Sorgente Acqua Grossa - Comune di Rivodutri - comuni serviti Rivodutri, Morro Reatino, Labbro e Colli sul Velino" |
| Affile (058001) | Groundwater | [affile_zona_1.pdf](https://www.aceaato2.a-acqua.it/content/dam/acea-ato2/pdf/it/mappe-qualita/affile_zona_1.pdf) (July 2026) | "L'intero Comune di Affile è servito dall'acquedotto del Simbrivio NASC, costituito da una collezione di fonti sotterranee riferibili ad acquiferi di natura calcarea." |

All five URLs answered 200 on 2026-12-14 (`application/pdf`, except the archived Talete page, `text/html`).

Warnings from the 2026-12-14 pass:

1. **Acqualatina's `/download/<slug>/` links are HTML landing pages, not PDFs.** Every Acqualatina
   `source_url` in the file (37 rows) answers 200 with `content-type: text/html` (page title e.g.
   "Formia (Centro Storico)"), and the sheet itself is delivered by the site's file manager. The rows
   were built from the PDFs the `fetch_acqualatina.py` pass downloaded, but a reader following the URL
   gets the landing page, not the text. No quote was changed in this pass; the caveat is recorded here.
2. The 26 Talete rows added on 2026-12-14 rest on the operator's register of the works located in each
   comune, not on a per-comune quality sheet; the two AUBAC rows rest on the Acqua Grossa sentence. Each
   `notes` field says so.
3. Six `found` rows in Viterbo province still come from municipal, ARPA Lazio or Acea Ato 2 documents
   rather than from Talete (Onano, Ronciglione, Caprarola, Montefiascone, Oriolo Romano, Vejano).

All 228 distinct `source_url` values present in the CSV on 2026-12-10 were requested then and returned
HTTP 200 (the one 404, `MSGC01.pdf` for Monte San Giovanni Campano, is replaced by the zone-map page for
that basin, while the municipality's row cites a working basin PDF). The two URLs added on 2026-12-14
(the Talete register and the AUBAC May 2025 PDF, already used) answered 200 the same day.

## Reproducing

```bash
python data/search/IT_ITI4/fetch_acea_ato2.py      # 274 zone sheets  -> acea_ato2_zones.csv
python data/search/IT_ITI4/fetch_acea_ato5.py      # 180 basins       -> acea_ato5_basins.csv
python data/search/IT_ITI4/fetch_acqualatina.py    # 44 sheets        -> acqualatina_sources.csv
python data/search/IT_ITI4/build_rows.py           # -> data/search/IT_ITI4.csv
python data/search/validate_countries.py IT_ITI4
```

The three `fetch_*.py` scripts cache their PDFs under `/tmp/opencode/`; nothing downloaded is committed.

The Talete register is read with a throw-away script: `pdfplumber`, words grouped by `top` (tolerance 3)
and split into columns at x=100 (code), x=100-218 (plant name), x>218 (address); a section starts at a
line matching `^Comune di` (case-insensitive, name on the following line) and capture works are the rows
whose code ends `- C.n`. The 26 rows were written from that parse, then the evidence text was regenerated
from the same parse so that the quoted plant names are the register's own.
