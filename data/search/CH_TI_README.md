# Canton Ticino (CH-TI) — main drinking-water source per municipality

Output: `data/search/CH_TI.csv` — **115 rows**: the 111 inhabited comuni of the LAU 2021 list, the two
`Comunanza Cadenazzo/Monteceneri` units (shared communal property, population 0) and the two lake LAU
areas (`Lago di Lugano (ohne Campione, I)`, `Lago Maggiore`). Municipality list: `CH_TI/municipalities.csv`
(spatial join, see below); table built by `CH_TI/build_ch_ti.py`.

## Result in one line

**81 of 115 rows are `found` (196,068 people, 56 % of the file's population)**, 75 of them
**Groundwater** and 6 **Mixed**; 12 rows are `needs check` (23,365 people) and 22 are
`no source found` (132,058 people) — every one of them a documented negative: 12 comuni searched
without a usable origin statement, the six that already carry a trinkwasser.ch value and the four
zero-population `Comunanza`/lake units. **No comune is left `not searched`.**

| status | rows | people |
|---|---|---|
| found | 81 | 196,068 |
| needs check | 12 | 23,365 |
| no source found | 22 (all documented: 12 searched negatives, 6 with an existing trinkwasser.ch value, 4 zero-population units) | 132,058 |

| found_category | rows |
|---|---|
| Groundwater | 75 |
| Mixed | 6 |
| Surface water / Bank filtration | 0 |

| confidence | rows |
|---|---|
| high | 45 |
| medium | 30 |
| low | 6 |

Nothing in Ticino was typed from a national or cantonal average; every `found` row rests on the
municipality's, its utility's or the canton's own statement. **The file is still partial**: Ticino has ~110
small municipal water utilities, each publishing its own label, and the one cantonal register that holds
the data per comune (the PCAI comprensorio reports) is not online. Every comune has now been searched
once; what is missing is a *share* for the twelve `needs check` rows and an origin statement for the
twelve comuni that publish none.

### This pass (search/ch-ti6, 2026-12-14)

The fifth pass closed at 67 found (173,861 people, 49 %) with 8 `needs check` and 23 comuni not
searched. This sixth pass added **14 `found` rows (+22,207 people, 49 % → 56 %)** and **4
`needs check` rows**, and it **emptied the `not searched` list**: every comune of the file has now
been searched, and the remaining gaps are documented negatives.

* **New `found` rows (largest first):** Minusio (7,281), Gambarogno (5,136), Sorengo (1,835),
  Avegno Gordevio (1,512), Origlio (1,482), Mezzovico-Vira (1,377), Croglio (858), Onsernone (661),
  Ronco sopra Ascona (573), Brione sopra Minusio (480), Brusino Arsizio (459), Personico (331),
  Dalpe (171), Campo (Vallemaggia) (51).
* **`no source found` / `not searched` → `needs check`:** Arbedo-Castione (springs **plus a dam
  intake**, no share), Novaggio, Bedigliora and Curio (own springs **plus** CAIM, which also buys
  AIL water with a lake share).
* **`not searched` → documented negative:** Verzasca, Bedretto, Linescio, Cerentino.
* **The decisive source of this pass is the single comune's OPPD art. 5 label, which is often a
  plain text PDF or a page scan behind a normal page, not an image-only AIL sheet.**
  Thirteen of the fourteen rows rest on one: Minusio («Provenienza: sorgenti e falda»), Gambarogno
  (six zones, spring and groundwater), Sorengo (a *purchase* split 17 % spring / 49 %
  groundwater / 30 % lake), Mezzovico-Vira, Ronco sopra Ascona, Brusino Arsizio, Dalpe
  («origine: 100% acqua sorgiva»), Croglio («Falda 50% Sorgente 50%», in the Tresa per-quartiere
  sheet), Avegno Gordevio, Brione sopra Minusio (Minusio's label covers both), Origlio (100 % AIL
  purchase: 85.9 % Cusello **spring** + 14.1 % San Rocco **Vedeggio groundwater**) and Campo
  (cantonal message 8274, springs per frazione). Personico is typed from its monthly **water
  balance** («Portata sorgente» is the only input line).
* **Two findings that reopen the canton's structure.** (1) **Arbedo-Castione is fed in part by a
  dam**: «la captazione diga Traversagna (1951)» feeds the lower zone (Arbedo "Bassa" and
  Castione), so a Ticino comune can be spring **and** surface water with a share that varies
  «sensibilmente». (2) **Origlio, Sorengo and Brione sopra Minusio are `utility-level` rows**: they
  produce nothing and record the composition of the water they buy (AIL), which is the pattern for
  every AIL wholesale comune whose AAP publishes its consuntivo.
* **What did not work.** `verzasca.swiss` has a water service page, an albo and the 2025 regulation
  but no origin; `bedretto.ch` publishes only the *electricity* label; Linescio and Cerentino
  (shindesign CMS) have no water page at all; the Lema site (`lema.ch`, which now serves
  novaggio.ch, bedigliora.ch and curio.ch) has a water page without a label; the CAIM site's
  «Fonti di approvvigionamento» pages are placeholders; the Laboratorio cantonale's yearly report
  and the UPAAI pages give chemistry and cantonal shares only, never a comune's origin.
* **New leads:** the Tresa per-quartiere labels, the AIL purchase record of an AAP consuntivo, the
  full PCAI-MAL report hosted by Vernate, the CAIM consuntivo, the `handbook.aireon.ch` per-comune
  document index and the albo of the small comuni (see `CH/leads.md`, 16 Ticino rows).

### Fifth pass (search/ch-ti5, 2026-12-10)

The fourth pass closed at 64 found (171,039 people, 49 %) with 8 `needs check`. This fifth pass
added **3 `found` rows (+2,822 people)** and turned **6 rows from `not searched` into documented
searches**; the percentage stays at 49 % because the smallest comuni were left:

* **New `found` rows:** Lavertezzo (1,200), Ponte Tresa (773) and Monteggio (849). Lavertezzo's
  water commission states that the water it distributes «proviene dalle sorgenti della Val Pesta»,
  owned by Cugnasco-Gerra under the 1964 capture convention (its own page). Ponte Tresa and
  Monteggio come from the **PCAI Malcantone**
  final report, which names the base source of each supply area: the Basso Malcantone area
  («Caslano, Magliaso, Ponte Tresa e Pura») draws on the Magliasina delta aquifer, and the
  Monteggio–Sessa–Astano area «fa capo essenzialmente alla falda della Pevereggia». Both are
  comprensorio-level rows like Caslano's, `medium`.
* **`not searched` → documented search (still `no source found`):** Bissone, Cademario, Neggio,
  Isone, Gravesano (their own water pages are the supply regulation or a service description with
  no «Provenienza» line) and Bosco/Gurin (the cantonal message 7192 subsidies only its
  «Risanamento sorgenti», without describing the supply).
* **The act search is now indexed properly.** The Gran Consiglio's search for
  «approvvigionamento idrico» returns **42 acts** and is read completely in this pass (message,
  date, PDF link) with `CH_TI/gc_act_search.py`; its 38 subsidy acts are the only online list of
  Ticino's PCAI works. The two remaining messages that name uncoded comuni — **7097**
  (17.06.2015, Lavizzara/Breggia/**Minusio**, the Zotte reservoir) and **7192** (18.05.2016,
  Breggia/Faido/**Bosco Gurin**) — describe works, not origins: 7097 only hints that Minusio is
  fed by «i pompaggi dai pozzi di Tenero». No category was taken from either.
* **What did not work:** `www.tresa.ch` (successor of Croglio, Monteggio and Ponte Tresa) has no
  water page and no label online; the GOViS sites of Isone and Gravesano serve their «Acqua
  potabile» page as an empty shell; the Malcantone PCAI describes only the *base source* of its
  four areas, so Cademario, Novaggio, Bedigliora, Curio and Croglio (the twelve-comune area) stay
  open; the cantonal act search returns nothing usable for Sorengo, Origlio, Gravesano,
  Mezzovico-Vira, Bissone, Novaggio, Cademario, Curio, Isone, Ronco s. Ascona, Brione s. Minusio,
  Avegno Gordevio, Lavertezzo, Onsernone, Personico and Brusino Arsizio.

### Fourth pass (search/ch-ti4, 2026-12-10)

The third pass closed at 47 found (150,074 people, 43 %) with 6 `needs check`. This fourth pass added
**17 `found` rows (+20,965 people, 43 % → 49 %)** and turned two more rows into `needs check`:

* **New `found` rows:** Cadenazzo, Terre di Pedemonte, Acquarossa, Blenio, Lamone, Bedano, Giornico,
  Bodio, Quinto, Prato (Leventina), Lavizzara, Miglieglia, Sessa, Astano, Centovalli, Ponte Capriasca,
  Grancia (17 rows).
* **`no source found` → `needs check`:** Comano and Vezia, whose own OPPD labels name three source kinds
  without a share.
* **The decisive new source** is the **Gran Consiglio's own act search for «approvvigionamento idrico»**
  (42 acts): every PCAI subsidy message (M 6863 Acquarossa/Serravalle, 6849 Cadenazzo/Gambarogno, 6866
  Centovalli, 6609 Lavizzara, 6464 Miglieglia, 6459 Blenio, 6391 Sessa/Astano, 7420 Serravalle) opens with
  a «situazione iniziale delle opere» chapter that names the comune's springs, wells or lake intakes.
  **11 of the 17 new rows** rest on it. It is the closest thing to the missing cantonal register that is
  actually online, and it is the method to continue with.
* **The second pattern** is the **OPPD art. 5 label per quartiere**: after a merger the label is often
  published separately for each former comune (Giornico and Bodio), and some operators publish the labels
  for the comuni they serve (Quinto for Prato Leventina; trinkwasser.ch for Collina d'Oro e Grancia).
* **New leads:** the GC act search, the Centovalli label, Quinto's per-zone quality map, and
  trinkwasser.ch's embedded zone list (see `CH/leads.md`).

### Third pass (search/ch-ti3, 2026-12-10)

The second pass closed at 35 found (123,092 people, 35 %) with 8 `needs check`. This third pass added
**12 `found` rows (+26,982 people, 35 % → 43 %)** and cut `needs check` from 8 to 6:

* **New `found` rows:** Torricella-Taverne, Cugnasco-Gerra, Riva San Vitale, Maggia, Magliaso, Porza,
  Cureglia, Alto Malcantone, Pollegio, Massagno, Morcote, Savosa (12 rows, 26,982 people).
* **`needs check` → `found`:** Massagno (Mixed) and Morcote (Mixed), both from AIL's 2024 analysis.
  Muzzano stays `needs check` with better evidence (its own supply is 100 % bought water).
* **The decisive new source** is **AIL SA, «Analisi annuali 2024 dell'acqua potabile distribuita dalle AIL
  SA»**, which publishes, per *bacino*, the four-way split «da sorgenti / da falda / da lago e fiumi /
  acquistata». It is the closest thing Ticino has to a structured per-comune register, and it is what
  makes the two Mixed rows defensible.
* **The second decisive pattern** is the **OPPD art. 5 label** that most comuni publish as a PDF or a GOViS
  page with a line «Provenienza» or «Origine dell'acqua» (spring / groundwater / lake / mixture). It typed
  Torricella-Taverne, Cugnasco-Gerra, Riva San Vitale, Magliaso, Alto Malcantone, Pollegio. It is the
  method to continue with; the labels are found by site search (`/it/ricerca?cerca=etichettatura`) or by a
  web search for «etichetta acqua potabile <comune>».

### Second pass (search/ch-ti2, 2026-12-10)

The first pass reached 21 found (56,433 people, 16 %) with 9 `needs check`. This follow-up closed the
largest gaps and cut the `needs check` set to 8:

* **22 rows changed**: 14 from `needs check`/`no source found` to `found` (Locarno, Mendrisio, Losone,
  Stabio, Caslano, Paradiso, Tenero-Contra, Coldrerio, Muralto, Melano, Rovio, Maroggia, Sant'Antonino,
  Breggia — 66,659 people); 3 from `no source found` to `needs check` (Agno, Riviera, Orselina); 5
  `needs check` rows rewritten with better evidence and notes (Massagno, Melide, Muzzano, Morcote,
  Vico Morcote — their operators publish the kinds without a share, and no share was found).
* The decisive new source is the **Gran Consiglio subsidy reports** (one per subsidised supply work), which
  name the producer and the kind of water: that is how Locarno, Losone, Muralto, Tenero-Contra and part of
  Orselina were typed. It is reusable for the comuni still open (see "What is left").

## Municipality list

Swiss LAU IDs (`CH0001`…) do not encode the canton, so the list is a spatial join
(`CH_TI/build_municipalities.py`): the official canton polygon of the swisstopo/geo.admin.ch layer
`ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (feature `21`, 2,815 km²), the representative point
of every Swiss LAU 2021 polygon (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`, `CNTR_CODE == 'CH'`,
2,242 units) inside it. **115 units**; a cross-check with the area join (more than 50 % of the LAU area
inside the canton) returns exactly the same 115.

**Not 106.** The brief expected about 106 comuni; LAU 2021 is the 1 January 2021 state and still has
units that have merged since: Maroggia and Rovio (now Val Mara, 2022), Croglio, Monteggio, Ponte Tresa
and Sessa (now Tresa, 2022). They are kept because `lau_id` must be the LAU 2021 code. The two
`Comunanza Cadenazzo/Monteceneri` units (CH5391, CH5394) are shared communal property with population 0,
not comuni.

## Existing trinkwasser.ch values: 6 of 115

`data/places_ch_communes.csv` holds 514 trinkwasser.ch rows, but only **six** fall in Ticino:
**Lugano (Mixed, 2025), Bellinzona (Mixed, 2025), Collina d'Oro (Groundwater, 2025),
Monteceneri (Groundwater, 2025), Novazzano (Groundwater, 2022), Brissago (Groundwater, 2025)**.
Those six rows record `current_category` / `current_value_type = original` in this file and were **not**
re-researched, as the brief asks. `data/places_ch_communes.csv` was not modified.

## Datasets and leads (details in `data/search/CH/leads.md`)

Twelve Ticino leads were added before the first comune search, twelve more in the fourth and fifth
passes and sixteen in this sixth one (358 checked leads for Switzerland in total). The useful ones:

| Source | URL | What it gave |
|---|---|---|
| **Gran Consiglio — Rapporto 8617 R (30.10.2025)** | https://www4.ti.ch/fileadmin/POTERI/GC/allegati/rapporti/29491_8617%20R.pdf | LEA «si occupa della produzione e distribuzione dell'acqua potabile ai Comuni di Locarno, Losone e Muralto»; its Morettina wells «captano l'acqua dallo strato superiore della falda freatica» and are «l'indispensabile fonte di approvvigionamento». Typed Locarno, Losone, Muralto (and Orselina in part). |
| **AIL SA — Analisi annuali 2024 (PDF)** | https://www.ail.ch/dam/jcr:f7a7a5f7-2dee-4413-a50f-1d7082867aca/2024%20Analisi%20Acqua.pdf | **New in this pass.** Per-*bacino* shares «Origine da sorgenti / da falda / da lago e fiumi / acquistata». Lugano Integrata (Massagno included) 26/30/39/5, Morcote 43/0/0/57, Muzzano 0/0/0/100, Arogno 100/0/0/0, Cadempino 0/0/0/100, Manno 44/0/0/56, Pura 52/0/0/48. Typed Massagno and Morcote; these are the only published percentages in the canton. |
| **AIM — Etichettatura and per-comune consumer information** | https://www.aim.mendrisio.ch/web/acqua/qualita_sicurezza_consumi/etichettatura.html | **New.** One OPPD label per zone 2026, and for Riva San Vitale a one-pager «Origine dell'acqua: 100% acqua di falda (Pozzi Lümaghera)». Typed Riva San Vitale. |
| **Comune di Cugnasco-Gerra — Etichetta acqua 2025** | https://www.cugnasco-gerra.ch/Etichetta-acqua-2025-70f3a600?G2cid=527&i=1 | **New.** Both zones «Provenienza: Acqua di sorgente (100%)» (image-only PDF, read by rendering/OCR). |
| **Comune di Maggia — Acqua potabile, «Le nostre sorgenti»** | https://www.maggia.ch/it/acqua-potabile | **New.** One spring per frazione for the seven municipal aqueducts (Monte del Piano, Selva, Selva Al Ört, Ronchi, Galleria Ofima, Valeggia, Ronchini/Valegg Canigg). |
| **Comune di Magliaso — Etichetta 2025** | https://www.magliaso.ch/Informazini-sulla-qualita-dell-acqua-2019-849c6900 | **New.** «Origine dell'acqua: Acqua di falda». |
| **Comune di Porza / Comune di Cureglia — Etichetta 2025 (AQUATI 2.0)** | https://www.porza.ch/010625-Etichetta-qualita-acqua-Aquati-20-fd837300?i=1 | **New.** The two comuni republish AIL's mix with the percentages: «26% da sorgenti, 30% da falda, 39% da lago e da fiumi, 5% acquistata». Typed Porza and Cureglia `Mixed`. |
| **Comune di Torricella-Taverne — Territorio / Servizio acqua potabile** | https://www.torricella-taverne.ch/territorio | **New.** «L'ACQUA DEI NOSTRI MONTI sgorga da 16 sorgenti» plus AIL's Cusello springs in dry periods. |
| **Comune di Pollegio — Qualità dell'acqua 2026** | https://www.pollegio.ch/Qualit-dell-acqua-erogata-dal-Comune-di-Pollegio-2026-aa589800?i=1 | **New.** «Provenienza: Acqua sorgiva». |
| **Comune di Alto Malcantone — Qualità dell'acqua (2018 label)** | https://www.altomalcantone.ch/Qualit-dell-acqua-potabile-erogata-anno-2018-48313800 | **New.** «Provenienza: Acqua sorgiva» in both zones; the service page adds own springs + CAIM springs. |
| **Gran Consiglio — Rapporto 8611 R (30.10.2025)** | https://www4.ti.ch/fileadmin/POTERI/GC/allegati/rapporti/29488_8611%20R.pdf | **New.** Tenero-Contra: the Valle dei Mulini springs feed the upper network, the intercommunal Brere wells the lower one. Typed Tenero-Contra. |
| **Corriere del Ticino, 22.07.2026** — «Da dove arriva l'acqua del Mendrisiotto?» | https://www.cdt.ch/news/ticino/da-dove-arriva-lacqua-del-mendrisiotto-un-labirinto-sotto-i-piedi-434759 | **New.** The only text found that names the intake per comune, quoting the operators: Mendrisio (Prati Maggi wells, Paolaccio springs), Coldrerio (water from Novazzano and Stabio), Stabio (its own well), Chiasso (Rovagina spring supported by the Prà Tiro well). Typed Mendrisio and Coldrerio. |
| **Comune di Val Mara — MM 9-26 (29.10.2026)** | https://www.valmara.ch/MM-09-26-Approvazione-convenzione-Acquedotto-Regionale-del-Mendrisiotto-3406ac00?MasterId=g1_229&i=1&vis=3 | **New.** «L'approvvigionamento idrico di Val Mara si fonda sul pozzo di captazione di Sovaglia, sulle sorgenti di Rovio e Melano e … sul pozzo di Maroggia». Typed Melano, Rovio, Maroggia (low: the statement is per merged comune). |
| **PCAI Malcantone — rapporto conclusivo 2011** | https://bioggio.ch/MM-2012-05-concernente-la-costituzione-del-Consorzio-per-la-realizzazione-e-la-gestione-delle-opere-di-interesse-regionale-d-approvvigionamento-idrico-per-i-Comuni-di-Agno-Alto-Malcantone-Aranno-Bedigliora-Bioggio-Cademario-Croglio-Curio-Mi-6ac6ec00?i | **New.** The four Malcantone supply areas **with their base source**, e.g. «Basso Malcantone (Caslano, Magliaso, Ponte Tresa e Pura) … fa capo alla falda del delta della Magliasina». Typed Caslano. |
| **Comune di Losone — MM 055 (12.09.2023)** | https://www.losone.ch/MM-no-055-Mandato-di-prestazione-concessione-a-Locarnese-Ente-Acqua-LEA-per-la-gestione-totale-del-Servizio-di-approvvigionamento-e-distribuzione-dell-acqua-potabile-a-Losone-fdff9f00 | **New.** «Assoluta dipendenza dai pozzi di captazione alla Morettina»; typed Losone (high). Also describes what the PCAI comprensorio studies collect per comune. |
| **Locarnese Ente Acqua — Rendiconto esercizio 2024** | https://lea-ti.ch/media/1k3jgcd5/rendiconto-esercizio-2024.pdf | **New.** LEA's works: «i pozzi alla Morettina, il comparto delle sorgenti alla Cusorina e il serbatoio Paradiso». Confirms wells + springs, no lake intake. |
| **Azienda Comunale di Stabio (AMS)** | https://amstabio.ch/acqua/qualita | **New.** «Provenienza – Pozzo Santa Margherita (acqua di falda)»; the network page adds the 15 m well, the Savoy emergency well and the two San Pietro springs out of service. Typed Stabio. |
| **Comune di Breggia — Servizio approvvigionamento idrico** | https://www.comunebreggia.ch/Acqua-Potabile | **New.** Lists its five karst spring groups per frazione, plus AIM water for Roncapiano and Scudellate. Typed Breggia. |
| **Comune di Sant'Antonino — Azienda Acqua Potabile** | https://www.santonino.ch/ambiente-e-territorio/azienda-acqua-potabile | **New.** «circa il 95% … è il pompaggio della falda in zona Boschetti … le captazioni sorgive … circa il 5%». Typed Sant'Antonino. |
| **Comune di Paradiso — Guida del Comune (2010), capitolo Acquedotto** | http://www.paradiso.ch/pdf/pubblicazioni/opuscoloParadiso.pdf | **New.** The 2009 production table: springs 680,163 m³, lake 792,302 m³, AIL 95,969 m³. Typed Paradiso `Mixed`. |
| **Comune di Riviera — MM 4/2017** | https://www.comuneriviera.ch/Messaggio-Municipale-42017-Scioglimento-delle-aziende-comunali-acqua-potabile-di-Cresciano-Iragna-e-Lodrino-e-integrazione-del-servizio-di-distribuzione-dell-acqua-potabile-nella-gestione-ordinaria-del-nuovo-Comune-di-Rivierapdf-51347100?i=1 | **New.** «captazioni a riale, sorgenti e pozzi in falda» with a per-quarto table. Three kinds, no share → `needs check`. |
| Associazione Acquedotti Ticinesi (AAT) — member list | https://www.acquedotti.ch/soci/ | **Index, not an origin**: the operator of nearly every comune. |
| cca-lab.ch — «Etichette acqua distribuita» | https://www.cca-lab.ch/analisi-acque/etichette-acqua-distribuita/ | Hosts the water labels of **AIL SA** (32 zones) and **AGE SA** (5 attachments). The AIL PDFs are image-only (read by rendering/OCR). |
| AIL SA — Etichettatura 2026 | https://www.ail.ch/privati/acqua/informazioni/etichettatura.html | «Provenienza dell'acqua» per comune/quartiere. |
| AIL SA — La rete di distribuzione | https://www.ail.ch/privati/acqua/informazioni/la-rete-di-distribuzione.html | 103 springs on Monte Tamaro (Cusello), Vedeggio water table ≈ 25 % of the Lugano aqueduct's demand, Lake Ceresio as «riserva strategica». No share. |
| AGE SA — Etichettatura 2025 (attachments) | https://www.cca-lab.ch/etichettatura-acque/ | Which source feeds which Basso Mendrisiotto comune (Prà Tiro, Rovagina, Seseglio, Prà Grand). |
| Azienda Multiservizi Bellinzona (AMB) | https://www.amb.ch/privati/acqua/analisi-acqua-potabile-zone-di-ticino-e-bellinzona/ | One label per quartiere with «Provenienza»: `Acqua sorgiva e acqua di falda`, `Acqua sorgiva`, and for Moleno/Preonzo `Acqua da riale`. Note: **AMB does use stream water** in part of the Bellinzona comprensorio. |
| Locarnese Ente Acqua (LEA) | https://lea-ti.ch/it/informazioni/comprensorio-servito/ | Operator of Locarno, Losone and Muralto since 1.1.2024, with inhabitants and volumes. |
| Cantone Ticino — UPAAI / PCAI | https://www4.ti.ch/dt/da/spaas/upaai/temi/acqua-protezione-e-approvvigionamento/protezione-e-approvvigionamento/approvvigionamento-idrico/pcai/comprensori-e-stato-davanzamento | The PCAI status sheet (I1-R-1, January 2025): the 29 comprensori and their adoption dates. The comprensorio reports themselves are still not published. |
| Consorzio Acquedotto Regionale del Mendrisiotto (ARM) | https://www.consorzio-arm.ch/ | Ten member comuni; the lake plant at Riva San Vitale starts in 2027 and will cover up to 60 % of the district's demand. Not yet a current source. |
| Cantone Ticino — Laboratorio cantonale | https://www4.ti.ch/dss/dsp/lc/informazioni-e-servizi/dettaglio?tx_tichdsslabcantonale_lcschede%5Baction%5D=show&tx_tichdsslabcantonale_lcschede%5Bcontroller%5D=Scheda&tx_tichdsslabcantonale_lcschede%5Bidc%5D=x&tx_tichdsslabcantonale_lcschede%5Bscheda%5D=11&cHash=1048605d2dff7ff6d26ff91633fdba7c | Per-comune trace elements and hardness — chemistry only, never the origin. |
| Geoportale Ticino | https://map.geo.ti.ch/s/protezione_acque | The public water theme has waste layers only; no supply or intake layer. |

**No region-wide register exists in the open.** Unlike Geneva (one operator, four origin zones) or Vaud
(one commune → distributor table), Ticino publishes its origin data comune by comune in ~110 labels, and
the cantonal plan that holds the data per comune is not online. The best structured source found is
**AIL's 2024 annual analysis** (one share table per bacino, for the comuni inside the Lugano network);
after it come the **OPPD art. 5 labels** (one per comune) and the **Gran Consiglio's subsidy reports**,
one per subsidised supply work (see "What is left").

## Method

1. Municipality list by spatial join (`CH_TI/build_municipalities.py`).
2. Leads first (50 Ticino rows in `CH/leads.md`, 273 checked leads for Switzerland), then the operators:
   AIL, AGE/SIBM, AIM, AMB, LEA, AAT index, and — from this pass — the Gran Consiglio's PCAI subsidy
   messages and the OPPD art. 5 labels.
3. Gap pass, largest population first: the comune's own website (or its utility's), looking for
   `etichettatura`, `provenienza dell'acqua`, `sorgenti`, `falda`, `pozzi`, `captazione a lago`.
4. Reading rules applied as in `CONTRIBUTING.md`: springs and wells are **Groundwater**; a share above
   50 % (or "perlopiù"/"esclusivamente") gives that kind; a list of several kinds with no share is
   **`needs check`**, not `Mixed`.
5. `needs check` where several kinds are named without shares (Muzzano, Melide, Vico Morcote, Comano,
   Vezia), or the operator is known but part of the supply is undocumented (Orselina), or three kinds are
   listed (Riviera, Agno).
6. Where the cantonal message lists every section's intake and all of them are springs or wells, the row
   is `Groundwater` without a share — the category cannot be anything else (Acquarossa, Lavizzara,
   Miglieglia, Sessa, Astano, Cadenazzo).

## What is left

* **No comune is `not searched` any more.** Only the four zero-population units (the two
  `Comunanza Cadenazzo/Monteceneri` and the two lake areas) keep that note, and they have no supply.
* **12 `needs check`** (23,365 people): Agno, Riviera, Comano, Vezia, Melide, Muzzano, Orselina, Vico
  Morcote (each names its operator and several source kinds without a share), plus — new in this
  pass — **Arbedo-Castione** (springs + the Traversagna dam, «il rapporto tra le diverse fonti varia
  sensibilmente») and **Novaggio, Bedigliora, Curio** (own springs + CAIM, whose water is spring and
  Gerre-well groundwater but which also buys AIL water with a 39 % lake share). A share is what is
  missing for all twelve.
* **12 comuni searched with no usable statement**: Biasca, Serravalle (its water service publishes
  only the analytical tables of the three sections; the cantonal message describes the Ludiano
  section alone), Bissone, Cademario, Neggio, Isone, Gravesano, Bosco/Gurin (message 7192 subsidies
  only its spring rehabilitation) and — new in this pass — **Verzasca, Bedretto, Linescio,
  Cerentino**. Six further `no source found` rows are the comuni that already carry a trinkwasser.ch
  value (Lugano, Bellinzona, Collina d'Oro, Monteceneri, Novazzano, Brissago), recorded but not
  re-researched.
* **The cantonal register is still closed**: the PCAI comprensorio reports (spring yields, groundwater and
  surface-water concessions per comune) exist but are not published; asking UPAAI remains the single
  highest-value action. What *is* online is the Gran Consiglio's subsidy series, one message per
  comprensorio/work, which describes the same supply situation from the cantonal side — see "This pass".
* **The act search is exhausted for this canton.** Its 42 acts are all read; the two that still paid
  off are 8274 (Campo, used in this pass) and 7097 (Minusio, Zotte reservoir, a hint at the Tenero
  wells). Keyword searches of the same index for `PCAI`, `acquedotto`, `acqua potabile` and for each
  open comune's name add nothing new. Continuing therefore means the single-comune route below, not
  the cantonal one.
* **Next method that works** (in this order): (1) the comune's **OPPD art. 5 label**, per comune **and
  per quartiere** after a merger (Giornico/Bodio, and now Tresa/Croglio) — some operators publish it for
  the comuni they serve (Quinto for Prato Leventina, trinkwasser.ch for Collina d'Oro e Grancia,
  Minusio for Brione sopra Minusio); (2) the **AAP consuntivo** of a comune that buys its water: it
  records the m³ bought per source and the kind of each source (Origlio's 85.9/14.1 Cusello/San
  Rocco split), the cheapest route for the AIL wholesale comuni still open; (3) the comuni's own
  **messaggi municipali** (the credit requests for an acquedotto always open with the state of the
  works); (4) **AIL's annual analyses**, one block per bacino; (5) the **PCAI comprensorio reports**
  — the Malcantone one is online twice (Bioggio MM 2012-05 and the fuller copy on vernate.ch) and
  gives the CAIM volumes per comune, not their origin. Note that `www4.ti.ch` and `m4.ti.ch` answer a
  bot challenge to browser user agents: the PDFs open with a plain `curl`, while most comune sites
  need a browser user agent.
* **New in this pass:** `handbook.aireon.ch/ticino/<comune>/acque` indexes the water documents of a
  comune (mostly albo entries) and is the fastest way into the small comuni's PDFs; the site search
  `?s=acqua potabile` finds the unlinked label page of a WordPress comune (that is how Tresa's 2026
  per-quartiere sheet was found).
* **Cadenazzo, Terre di Pedemonte, Serravalle and Comano publish only analytical reports** (sampling
  points such as «Pozzo Comunella», «Sorgenti Capoli», «Prestinaio», «Mantino», «Sassone») with no
  «Provenienza» line; for Cadenazzo and Terre di Pedemonte the cantonal messages filled the gap, for
  Serravalle and the Malvaglia/Semione sections of it nothing was found.
* **The Mendrisiotto lake plant changes the answer from 2027**: ARM's intake at Riva San Vitale will
  supply up to 60 % of the district, and Coldrerio, Castel San Pietro and Breggia will then be supplied
  entirely or mostly by lake water (CdT 10.11.2026). The rows record today's sources — Riva San Vitale is
  still 100 % groundwater from the Lümaghera wells.

## Merge warnings

1. **Bellinzona conflicts with the existing value.** trinkwasser.ch gives Bellinzona `Mixed` (2025);
   AMB's own per-zone labels say «Provenienza: Acqua sorgiva e acqua di falda» for the main network but
   `Acqua da riale` (stream water) for Moleno/Preonzo, i.e. the comprensorio really does mix kinds. The
   row keeps the existing value (the brief says not to re-research the six covered comuni) and the
   conflict is written into its `notes`.
2. **Lugano is `Mixed` in trinkwasser.ch and would not be better from AIL.** AIL's labels give a
   four-kind mixture with no shares, so a fresh search would land on `needs check`, not on a category.
3. **Paradiso, Porza, Cureglia, Massagno, Morcote and Savosa are `Mixed`.** Paradiso is `low` (2009
   volumes: lake 50.5 %, springs 43.3 %, AIL 6.2 %; the lake plant was replaced in 2024). Porza and
   Cureglia are `high`: their own labels publish AIL's split 26/30/39/5, so no kind is above half.
   Massagno is `high`: AIL's 2024 analysis gives the same split for the Lugano Integrata bacino, which
   explicitly includes Massagno. Morcote is `medium`: 43 % own spring water plus 57 % bought from AIL,
   read from the same table. Savosa is `low` and `utility-level` (supplied by Paradiso's utility).
4. **Utility-level rows.** Locarno, Losone, Muralto (LEA), Mendrisio (AIM), Tenero-Contra, Caslano,
   Melano/Rovio/Maroggia (whole Val Mara), the AGE rows and Savosa rest on the operator's or the canton's
   statement, not on a per-comune share; `notes` say `utility-level` where that applies.
5. **The Val Mara trio is `low`**: the statement covers the merged comune, and the LAU units Melano,
   Rovio and Maroggia predate the merger.
6. **Orselina is supplied by LEA only in part** («approvvigionando anche in parte»): `needs check`.
7. **AIL labels are image-only PDFs** (re-read by rendering/OCR on 2026-12-10); re-open before quoting.
8. **LAU 2021 vs today**: six LAU units here have since merged (Maroggia, Rovio, Croglio, Monteggio,
   Ponte Tresa, Sessa). Three of them (Maroggia, Rovio, Melano) are typed from the Val Mara statement and
   two more from the cantonal reports (Sessa from messaggio 6391, Bodio from Giornico's label); Croglio,
   Monteggio and Ponte Tresa stay `not searched (time box)`; the successor comuni (Val Mara, Tresa) are
   not in the LAU list.
9. **No lake LAU area is typed**: `CH9710` and `CH9711` have population 0 and no supply.
10. Municipality names follow LAU 2021 (`Prato (Leventina)`, `Bosco/Gurin`).
11. **Two `needs check` rows in this pass are new, not a downgrade**: Comano and Vezia were `no source
    found` before and now carry their own published label, which names the source kinds without a share.
    No `found` row was changed or downgraded in this pass.
12. **Ponte Capriasca's origin line is from 2017.** The current (2026) analysis sheets of the comune are
    scanned and print no «Provenienza» line, so the 2017 «Organizzazione acquedotti» sheet is the only
    published origin record; the category (spring + groundwater) is unaffected by its age.
13. **Blenio is `medium`, not `high`.** The cantonal message documents Olivone's springs in detail
    («Complessivamente le sorgenti coprono il fabbisogno idrico di Olivone») and names the five Sezioni'
    aqueducts, but describes only Olivone's intakes; no surface water is named for the comune.
14. **Grancia is `low` and `utility-level`**: it has no supply of its own and sits in the Collina d'Oro
    zone, whose 100 % groundwater statement is the supplier's for the whole zone.
15. **Ponte Tresa and Monteggio rest on a comprensorio-level statement.** The PCAI Malcantone names the
    *base source* of four supply areas, not a share and not a per-comune volume; the rows say
    `comprensorio-level` in `notes` and are `medium`, like Caslano's. Their `lau_id`s predate the 2022
    merger into Tresa, and the successor comune publishes no origin (see `CH/leads.md`), so the two rows
    describe the supply area the LAU unit belonged to, not today's Tresa network.
16. **Croglio stays open**, although it is one of the six merged LAU units: it sits in the Malcantone
    report's twelve-comune area, whose base source the report does not name, and Tresa has no water page.
17. **Six rows changed from `not searched` to a documented negative** (Bissone, Cademario, Neggio, Isone,
    Gravesano, Bosco/Gurin). None of them was `found` before, so **no `found` row was changed or
    downgraded in this pass**.
18. **Sorengo, Origlio and Brione sopra Minusio are `utility-level`.** None of the three produces
    water: Sorengo and Origlio buy all of theirs from AIL and Brione sopra Minusio is on Minusio's
    network. Their `notes` say so; the shares are the operator's or the comune's purchase record.
    **Sorengo is the one row where groundwater wins only because 17 % spring + 49 % groundwater is
    66 %**: AIL's lake share is 30 % and is named in the evidence.
19. **Croglio is typed from the merged comune's per-quartiere label** («Falda 50% Sorgente 50%»), which
    also strengthens the two comprensorio-level rows of Monteggio and Ponte Tresa written in the fifth
    pass (those two rows were left as they were, as instructed). The LAU unit Croglio predates the
    2022 merger into Tresa.
20. **Arbedo-Castione is the first Ticino comune with a named surface-water intake**: the
    «captazione diga Traversagna (1951)» feeds the lower zone. It stays `needs check` because the
    comune writes that «il rapporto tra le diverse fonti varia sensibilmente» and publishes no share;
    a Mixed category would need that share.
21. **Novaggio, Bedigliora and Curio are `comprensorio-level`**, and they are an upgrade, not a
    downgrade: all three were `not searched` before. Their own springs are groundwater and so are
    CAIM's Gradiccioli springs and Gerre wells, but CAIM also buys AIL water, whose Lugano mix is
    39 % lake and rivers, so the category cannot be set without a share.
22. **Personico is typed from a water balance, not from an OPPD label**: «Portata sorgente 75'426» m³
    is the only input line of the November 2026 bulletin. That is enough (no other kind exists there),
    but a later label would be a better source.
23. **Avegno Gordevio keeps a secondary surface intake.** Its OPPD label (Avegno zone) says «Acqua
    sorgiva», and Gordevio is spring-fed with a groundwater well as drought backup, but the comune's
    periodical also names «la presa sul Rial Grande» as the secondary feed of the Avegno reservoir —
    no share, hence `medium` rather than `high`.

## Reuse terms (see `data/search/CH/reuse.csv`)

| reuse | found rows (validator count) |
|---|---|
| not allowed | 40 |
| not stated | 34 |
| allowed with conditions | 6 (Losone MM 055, Giornico's two labels, Quinto's two pages, Lamone: non-commercial + attribution) |
| not checked | 1 (Castel San Pietro: its footer rendered as binary, terms not read) |

Sources behind `found` rows that are **not allowed**: **AIL SA** (ail.ch, "All Rights Reserved", including
the 2024 analysis), **AGE SA** (age-sa.ch, «TUTTI I DIRITTI RISERVATI»), the **Cantone Ticino** (ti.ch
legal notice: reuse only on prior written request — this now includes the eight Gran Consiglio messages
cited in these passes: 6849, 8351, 6863, 6459, 6609, 6464, 6391 and **8274**), the **Corriere del Ticino**
(«Riproduzione riservata»), the **Comune delle Centovalli** («© 2026 … Tutti i diritti riservati»), and the
comuni of Ascona, Capriasca, Airolo, Lumino, Mergoscia, Aranno, Vacallo, Coldrerio, Paradiso, **Alto
Malcantone, Pollegio, Savosa, Lavertezzo, Sorengo, Mezzovico-Vira, Minusio, Arbedo-Castione and
Personico**, whose footers say «tutti i diritti riservati». Comuni
with only a bare © or no line at all (Gordola, Cevio, Faido, Canobbio, Manno, Vernate, Melide, Bioggio,
Stabio, Agno, Breggia, Sant'Antonino, Riviera, Val Mara, **Torricella-Taverne, Cugnasco-Gerra, Maggia,
Magliaso, Porza, Cureglia, Riva San Vitale/AIM, Bedano, Comano, Vezia, Ponte Capriasca, Gambarogno,
Onsernone, Ronco sopra Ascona, Brusino Arsizio, Tresa, Avegno Gordevio, Origlio, Dalpe, and the
trinkwasser.ch zone page used for Grancia**) are `not stated`, as are the **PCAI Malcantone report**
(published as an attachment of Bioggio's municipal message 2012-05 and again on vernate.ch; none of the
three carries a licence or a copyright line) and the **CAIM** accounts (malcantoneh2o.ch carries no
copyright line). The facts (a category derived from a published label) are recorded; republishing the
wording needs the maintainer's decision.

## Five rechecked `found` rows (2026-12-14, sixth pass)

Each URL was re-opened after the file was written and the quoted wording compared with the live document
(PDFs re-downloaded; the two page scans re-OCRed).

| lau_id | municipality | category | What was checked | Result |
|---|---|---|---|---|
| CH5225 | Sorengo | Groundwater | sorengo.ch, OPPD sheet — «Provenienza 100% acquisto AIL», «Origine acqua; da sorgenti 17%, da falda 49%, da lago 30%, acquistata 4%» | ✔ verbatim (2024 edition) |
| CH5398 | Gambarogno | Groundwater | gambarogno.ch, qualità 2025 — «Provenienza: Acqua sorgiva e acqua di falda» (Contone, Magadino, Quartino, San Nazzaro), «Acqua di falda» (Piazzogna), «Acqua sorgiva» (Gerra) | ✔ all six zones |
| CH5208 | Origlio | Groundwater | origlio.ch, MM 2025 — «151'041 m³ di cui 21'349 m³ San Rocco 14.1% / 129'692 m³ Cusello 85.9%»; «L'acqua fornita dal serbatoio San Rocco … proviene dalla falda freatica del Piano del Vedeggio» | ✔ verbatim |
| CH5071 | Dalpe | Groundwater | dalpe.ch albo — «origine: 100% acqua sorgiva», intakes «Sorgenti Ram» | ✔ verbatim |
| CH5178 | Croglio | Groundwater | tresa.ch 2026 sheet, p. 3 — «Zona di distribuzione Croglio», «Provenienza Falda 50% Sorgente 50%» | ✔ re-OCRed, identical |

## Six rechecked `found` rows (2026-12-10, fifth pass)

Each URL was re-opened after the file was written and the quoted wording compared with the live page
(PDFs re-downloaded and re-parsed).

| lau_id | municipality | category | What was checked | Result |
|---|---|---|---|---|
| CH5112 | Lavertezzo | Groundwater | lavertezzo.ch, ACAP page — «L’acqua fornita all'utenza di Lavertezzo, proviene dalle sorgenti della Val Pesta» | ✔ verbatim |
| CH5213 | Ponte Tresa | Groundwater | PCAI Malcantone PDF, p. 2 — «Il comprensorio del Basso Malcantone (Caslano, Magliaso, Ponte Tresa e Pura) che fa capo alla falda del delta della Magliasina (Golf)» | ✔ verbatim |
| CH5202 | Monteggio | Groundwater | same PDF — «Il comprensorio dei Comuni Monteggio-Sessa e Astano che fa capo essenzialmente alla falda della Pevereggia (piana di Sessa e Monteggio)» | ✔ verbatim |
| CH5091 | Ascona (third-pass row) | Groundwater | ascona.ch — «Nel 2025 sono stati prodotti ca. 1’400’000mc … ca. 850’000mc di acqua da sorgente e di 550’000mc si acqua di falda» | ✔ still correct |
| CH5266 | Stabio (second-pass row) | Groundwater | amstabio.ch/acqua/qualita — «Provenienza - Pozzo Santa Margherita (acqua di falda)» | ✔ verbatim |
| CH5310 | Cevio (first-pass row) | Groundwater | cevio.ch — «L’acqua erogata è esclusivamente di provenienza sorgiva»; main source «la sorgente del Chial, in Valle Bavona» | ✔ still correct |

## Five rechecked `found` rows (2026-12-10, fourth pass)

Each URL was re-opened after the file was written and the quoted wording compared with the live page
(PDFs re-downloaded and re-parsed).

| lau_id | municipality | category | What was checked | Result |
|---|---|---|---|---|
| CH5003 | Cadenazzo | Groundwater | M6849 PDF — «Cadenazzo è approvvigionato dalla sorgente Pianturina e dai due pozzi ‘Scuole’ e ‘Prati grandi’» | ✔ verbatim |
| CH5222 | Sessa | Groundwater | 6391M PDF — «proprie sorgenti Bonzaglio, Mirabello, Messerli e Suino e dal pozzo Campagna» | ✔ verbatim |
| CH5323 | Lavizzara | Groundwater | 6609m PDF — «era garantito unicamente dalle proprie sorgenti» | ✔ verbatim |
| CH5397 | Centovalli | Groundwater | Etichetta 2026 PDF — «Zona di distribuzione: Comune di Centovalli», «Provenienza: Acqua sorgiva» | ✔ |
| CH5079 | Quinto | Groundwater | tiquinto.ch service page — «Tutte le frazioni del Comune di Quinto si forniscono di acqua di sorgente» | ✔ |
| CH5212 | Ponte Capriasca | Groundwater | Organizzazione acquedotti PDF — «Provenienza: Acqua sorgiva» / «Acqua sorgiva e di falda» | ✔ both lines |
| CH5108 | Gordola (first-pass row) | Groundwater | gordola.ch — «12 sorgenti … Valle del Carcale», «Tutta l’acqua erogata proviene dalle sorgenti» | ✔ still correct |

## Files

| File | Contents |
|---|---|
| `data/search/CH_TI.csv` | the search table (115 rows) |
| `data/search/CH_TI/municipalities.csv` | LAU 2021 list from the spatial join (115 units) |
| `data/search/CH_TI/build_municipalities.py` | builds the municipality list |
| `data/search/CH_TI/build_ch_ti.py` | writes the CSV from the evidence collected below |
| `data/search/CH_TI/crawl_municipal_sites.py` | the crawler (homepage + one nav level + sitemap) that found the water pages of 91 comuni; it writes to `/tmp`, no page is committed |
| `data/search/CH_TI/gc_act_search.py` | **new:** reads the Gran Consiglio's act search for `approvvigionamento idrico` (or any keyword) and lists the act numbers with their PDF links; `--pdf <allid>` prints one message. The act search is the only online index of Ticino's PCAI subsidy messages |
| `data/search/CH/leads.md` | 47 Ticino leads appended (358 checked leads for Switzerland in total) |
| `data/search/CH/reuse.csv` | 13 rows added in this pass (54 Ticino rows in total) |
