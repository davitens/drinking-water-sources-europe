#!/usr/bin/env python3
"""Round 7 decisions: per-comune supply statements read from the PGT elaborati
served by Regione Lombardia's PGTWEB portal (and, for Cairate, from the PGT
deposited by the comune on the Halley Lombardia portal).

`cat` is given only where the elaborato states what feeds the municipal
aqueduct and names no intake of another kind. Where the elaborato names both
kinds without a share, `cat` is None: the row keeps `needs check` and only its
evidence is enriched.

The apply script (apply_round7.py) locates `quote` in the cached text of
`idfile` (or of the local `text` file) and refuses to write the row when the
sentence is not found.
"""

PGT = ("Regione Lombardia, PGTWEB - archivio dei PGT comunali "
       "(elaborati del PGT: componente geologica, documento di piano, piano dei servizi)")

D = {}

D["017024"] = dict(
    cat="Groundwater", idfile=114898, idpiano=32214, year=2010,
    quote="ove sono inoltre riportate le opere di captazione a scopo idropotabile costituite da sorgenti",
    en="The hydrogeological map of the PGT shows the drinking-water abstraction works of the "
       "comune, which are springs.",
    notes="comune-level: the geological relation of the PGT ('Norme geologiche', §Inquadramento "
          "idrogeologico) describes the hydrogeological map of Bovegno as carrying \"le opere di "
          "captazione a scopo idropotabile costituite da sorgenti\"; no well or surface intake is "
          "named in the relation; elaborato '07.DdP.Nta.All.D.NormeGeologiche' in PGTWEB (piano 32214).")

D["017027"] = dict(
    cat="Groundwater", idfile=150315, idpiano=30881, year=2010,
    quote="Acquedotto “POIA”, alimentato dalle sorgenti Coren Miser e Qua de Re; • Acquedotto “Fontana”, alimentato dalla sorgente omonima o “Canale Edison”",
    en="The municipal supply system is made of the POIA aqueduct, fed by the Coren Miser and Qua "
       "de Re springs, and the Fontana aqueduct, fed by the spring of the same name (or Canale "
       "Edison).",
    notes="comune-level: §Idrogeologia of the geological relation states that \"il sistema di "
          "approvvigionamento idrico può essere così schematizzato\" and lists the two municipal "
          "aqueducts with their springs only; no well or surface intake is named; elaborato "
          "'GEO Relazione geologica 2013' in PGTWEB (piano 30881).")

D["017030"] = dict(
    cat="Groundwater", idfile=157176, idpiano=32063, year=2010,
    quote="la sorgente Fus che rappresenta l’unica fonte di alimentazione dell’acquedotto comunale di Brione",
    en="The Fus spring is the only source feeding the municipal aqueduct of Brione.",
    notes="comune-level: the geological relation names the Fus spring in Val di Fus as \"l'unica "
          "fonte di alimentazione dell'acquedotto comunale di Brione\", captured in a 75 m gallery; "
          "no well or surface intake is named for the aqueduct; elaborato 'relaizone Geologica "
          "Generale' in PGTWEB (piano 32063).")

D["017049"] = dict(
    cat="Groundwater", idfile=201463, idpiano=64700, year=2014,
    quote="L’approvvigionamento idrico del comune di Cerveno è basato sulla captazione d’acqua di numerose sorgenti che sgorgano immediatamente a monte dell’abitato",
    en="The water supply of the comune of Cerveno is based on the capture of the water of many "
       "springs that emerge immediately uphill of the built-up area, with the Pratotondo hamlet "
       "served by other springs above it.",
    notes="comune-level: §1.3 \"Elementi idrogeologici\" of the geological relation gives the "
          "municipal supply as spring captures only (the springs above the village and those above "
          "Pratotondo); the relation also delimits the respect zones of \"sorgenti e pozzi\", but "
          "no well is listed among the sources of the acquedotto; elaborato '1 Relazione' in "
          "PGTWEB (piano 64700).")

D["017080"] = dict(
    cat="Groundwater", idfile=269923, idpiano=82440, year=2016,
    quote="Nel comune di Gottolengo si riscontra la presenza di due pozzi di captazione ad uso idropotabile",
    en="In the comune of Gottolengo there are two wells abstracting for drinking use, one north of "
       "the built-up area by the sports field and one south of the historic centre; the southern "
       "well is now disused and the other one is in operation. The aqueduct services are run by A2A.",
    notes="comune-level: §4.8 \"Approvvigionamento idrico: pozzi e acquedotto\" of the VAS "
          "environmental report counts two drinking-water wells (one active) and adds that \"I "
          "servizi dell'acquedotto sono in capo alla società A2A\"; no spring or surface intake is "
          "named; elaborato 'Rapporto Ambientale' in PGTWEB (piano 82440).")

D["017094"] = dict(
    cat="Groundwater", idfile=221415, idpiano=67720, year=2014,
    quote="L’approvvigionamento idrico del Val Gosa comune di Losine è basato sulla captazione d’acqua delle tre principali sorgenti ubicate a ovest dell’abitato",
    en="The water supply of the comune of Losine is based on the capture of the water of the three "
       "main springs located west of the built-up area.",
    notes="comune-level: §1.4 \"Elementi idrografici - Sorgente\" of the geological relation gives "
          "the municipal supply as the three main springs west of the village, in the Val Gosa; no "
          "well or surface intake is named for the acquedotto; elaborato '01 - Relazione' in "
          "PGTWEB (piano 67720).")

D["017095"] = dict(
    cat="Groundwater", idfile=168472, idpiano=3446, year=2009,
    quote="SORGENTE GALBAREDO (n 1) La sorgente viene interamente utilizzata per l'acquedotto comunale",
    en="The Galgaredo spring is used entirely for the municipal aqueduct.",
    notes="comune-level: the geological relation of the PGT censuses the captured springs of "
          "Lozio and states that the Galgaredo spring \"viene interamente utilizzata per "
          "l'acquedotto comunale\", with its measured yield (2.0-4.0 l/s); no well or surface "
          "intake is named; elaborato '01 RELAZIONE 2007' in PGTWEB (piano 3446).")

D["017110"] = dict(
    cat="Groundwater", idfile=73424, idpiano=3625, year=2009,
    quote="Il Comune di Monno si approvvigiona di acqua potabile mediante quattro sorgenti poste all’interno del territorio comunale",
    en="The comune of Monno draws its drinking water from four springs located inside the "
       "municipal territory.",
    notes="comune-level: §12 \"Sorgenti e acquedotto\" of the VAS synthetic report states the four "
          "springs of the municipal supply; no well or surface intake is named; elaborato 'VAS - "
          "Sintesi non tecnica' in PGTWEB (piano 3625).")

D["017122"] = dict(
    cat="Groundwater", idfile=27278, idpiano=4606, year=2009,
    quote="La rete di distribuzione è alimentata da due pozzi localizzati nel centor abitato id Offlaga e Cignano",
    en="The distribution network is fed by two wells located in the built-up areas of Offlaga and "
       "Cignano.",
    notes="comune-level: §Acquedotto of the Piano dei Servizi relation states that the distribution "
          "network is fed by two wells, one in Offlaga and one in Cignano; no spring or surface "
          "intake is named; elaborato 'S.1 - Relazione' in PGTWEB (piano 4606).")

D["017126"] = dict(
    cat="Groundwater", idfile=13536, idpiano=20029, year=2010,
    quote="Attualmente l’acquedotto comunale è alimentato dai due pozzi ad uso idropotabile ubicati rispettivamente presso le scuole (pozzo denominato Orz- A, via Matteotti) e in via Aldo Moro (pozzo denominato B)",
    en="The municipal aqueduct is currently fed by the two wells for drinking use, one by the "
       "schools (well Orz-A, via Matteotti) and one in via Aldo Moro (well B).",
    notes="comune-level: the section \"I POZZI COMUNALI\" of the geological component states the "
          "two wells that feed the municipal aqueduct (Orz-A and B); no spring or surface intake is "
          "named; elaborato 'COMPONENTE GEOLOGICA - RELAZIONE DESCRITTIVA' in PGTWEB (piano 20029).")

D["017139"] = dict(
    cat="Groundwater", idfile=4369, idpiano=32320, year=2010,
    quote="L’acqua potabile è garantita dalle vicine sorgenti",
    en="Drinking water is guaranteed by the nearby springs.",
    notes="comune-level: the integration of the agronomic relation of the PGT states that the "
          "drinking water of Pertica Alta comes from the nearby springs; the geological component "
          "names no well or surface intake of the acquedotto. The statement is one line long, "
          "hence the weaker wording of the evidence; elaborato 'P.1b.7_Integrazione relazione "
          "agronomica' in PGTWEB (piano 32320).")

D["017165"] = dict(
    cat="Groundwater", idfile=254866, idpiano=84583, year=2016,
    quote="L'acquedotto di Roncadelle è alimentato dal pozzo S. Giulia",
    en="The aqueduct of Roncadelle is fed by the S. Giulia well, built in 1975, 105 m deep, with a "
       "discharge of 70 l/s and about 1,103,700 mc a year; the well has been managed by A2A since "
       "1 July 2008.",
    notes="comune-level: §7.2 of the geological relation states that the municipal aqueduct is fed "
          "by the S. Giulia well and gives its characteristics and yield; the other wells censused "
          "in the same section are private or industrial; no spring or surface intake is named; "
          "elaborato 'Relazione geologica' in PGTWEB (piano 84583).")

D["017172"] = dict(
    cat="Groundwater", idfile=66984, idpiano=31907, year=2011,
    quote="L’approvvigionamento idrico del Comune di San Gervasio Bresciano è garantito da 1 pozzo comunale che alimenta la rete dell’acquedotto civico a servizio sia del capoluogo sia della frazione Casacce",
    en="The water supply of the comune of San Gervasio Bresciano is guaranteed by 1 municipal well "
       "that feeds the civic aqueduct serving both the capoluogo and the Casacce hamlet.",
    notes="comune-level: the geological, hydrogeological and seismic component of the PGT states "
          "the single municipal well that feeds the aqueduct of the capoluogo and of Casacce; no "
          "spring or surface intake is named; elaborato 'COMPONENTE GEOLOGICA - IDROGEOLOGICA E "
          "SISMICA - RELAZIONE GEOLOGICA GENERALE' in PGTWEB (piano 31907).")

D["017186"] = dict(
    cat="Groundwater", idfile=344542, idpiano=112360, year=2019,
    quote="L’acquedotto comunale in esercizio è dotato di un unico pozzo, in Via Don Salvoni, che alimenta l’annesso serbatoio di rilancio",
    en="The municipal aqueduct in operation has a single well, in Via Don Salvoni, which feeds the "
       "booster reservoir, and the aqueduct is managed by COGEME.",
    notes="comune-level: §3.8 \"I servizi a rete\" of the Piano dei Servizi relation states that "
          "the aqueduct has a single well in Via Don Salvoni, with the network managed by COGEME; "
          "no spring or surface intake is named; elaborato 'P0a - Relazione di piano' in PGTWEB "
          "(piano 112360).")

D["017191"] = dict(
    cat="Groundwater", idfile=47832, idpiano=31916, year=2010,
    quote="il quale riportava il seguente elenco delle sorgenti utilizzate dall’acquedotto comunale di Treviso bresciano",
    en="The 1995 council act reproduced the list of the springs used by the municipal aqueduct of "
       "Treviso Bresciano: fontana di sotto, fontana di sopra, ruffo 1, ruffo 2, croce 1, "
       "valledrane, san martino, comegne, presepark and rondaione.",
    notes="comune-level: the geological relation of the PGT reproduces the list of the ten springs "
          "used by the municipal aqueduct (from the 1995 council act on the respect zones) and "
          "names no well or surface intake; elaborato 'Relazione geologica' in PGTWEB (piano 31916).")

D["012029"] = dict(
    cat="Groundwater", idfile=None, idpiano=None, year=2008,
    text="/tmp/opencode/cairate_idro.txt",
    src=("Comune di Cairate (VA), PGT — \"Ridelimitazione della fascia di rispetto dei pozzi "
         "comunali secondo il criterio temporale — Relazione idrogeologica\", hosted on the "
         "Halley Lombardia PGT portal"),
    url=("https://www.hlservizicloud.it/pgt/sites/default/files/users/012029/PGT/"
         "08-Fascia_Rispetto_Pozzi_Idrici/01-Relazione%20idrogeologica.pdf"),
    quote="I pozzi idropotabili presenti sul territorio comunale sono: - 3: Peveranza, Via Cattaneo (fermo per inquinamento) - 4: Bolladello, piazza Noè (fermo per inefficienza) - 5: Via Angera (attivo) - 6: via Palermo (attivo) - 8: via Lucca ( fermo per inquinamento) - 21/6: Ex-cartiera, via per Lonate ( attivo)",
    en="The drinking-water wells of the comune are six: Peveranza (out of service for pollution), "
       "Bolladello (out of service), Via Angera (active), via Palermo (active), via Lucca (out of "
       "service for pollution) and the ex-Cartiera well on the road to Lonate (active); the "
       "municipal wells are managed by AMSC di Gallarate.",
    notes="comune-level: the hydrogeological relation that redefines the respect zones of the "
          "municipal wells lists every drinking-water well of Cairate (three of six active) and "
          "states that \"I pozzi di proprietà comunale sono gestiti dalla Società AMSC di "
          "Gallarate\", the operator of the ATO Varese scheme that Tabella 49 records as 62 wells "
          "for the whole Gallarate group; the PGT's Piano dei Servizi schedules the same municipal "
          "capture works as four \"Pozzo idrico\" sheets and names no spring or surface intake.")

D["108024"] = dict(
    cat="Groundwater", idfile=334269, idpiano=88142, year=2016,
    quote="Il pozzo n. 28 Feg appartiene ad un privato (industria mobili Feg) ma è allacciato alla rete acquedottistica",
    en="The geological relation censuses the municipal wells of Giussano: 10 active public wells "
       "plus the private Feg well (n. 28) connected to the aqueduct; Table 5.3 gives 2,591,902 mc "
       "pumped from the wells in 2006 against 569,243 mc bought from the neighbouring aqueducts "
       "(CIAB 446,236 mc, 14.1%, and Mariano Comense-Verano Brianza-Arosio 123,007 mc, 3.9%) over "
       "3,161,145 mc released into the network, i.e. \"ben il 18 % del volume d'acqua erogato\" "
       "purchased and 82% from the comune's own wells.",
    notes="comune-level with a share: the PGT's geological relation (Table 5.3, 2006 volumes) gives "
          "82% of the water released into the network from the 8 municipal wells and 18% bought "
          "from the neighbouring aqueducts; ATS Brianza states that Giussano is \"servito "
          "parzialmente dall'Acquedotto Brianteo\" (Lake Como water) without a share, so the lake "
          "share is inside the 18% purchased and no share of the whole volume is published for it. "
          "Elaborato '1 Relazione geologica idrogeologica e sismica' in PGTWEB (piano 88142).")

# rows that stay `needs check`: the elaborato names both kinds, no share
DOC = {}

DOC["012086"] = dict(
    idfile=149479,
    quote="Attualmente l’approvigionamento idrico del comune di Lavena Ponte Tresa è garantito da 2 pozzi idropotabili ubicati nel settore settentrionale del territorio comunale (nell’area in prossimità dell’incrocio tra via Luino e Via Argine Dovrana) e da due gruppi sorgentizi denominati Sorgenti Piacco e Sorgenti Prevue",
    en="the comune's own PGT states that the supply \"è garantito da 2 pozzi idropotabili ... e da "
       "due gruppi sorgentizi denominati Sorgenti Piacco e Sorgenti Prevue\", and that a capture of "
       "the water of Lake Lugano was a project (\"c'è un nuovo progetto di captazione delle acque "
       "dal lago Ceresio\"), while the ATO Varese Piano d'Ambiente lists an existing surface intake "
       "on the Lago di Lugano at Lavena Ponte Tresa and Tabella 49 records 2 wells, 6 springs and 1 "
       "surface intake for the scheme; the two documents disagree and no share is published.",
    notes="comune-level: the PGT names wells and springs only (both groundwater) but the ATO "
          "Varese documents record an existing lake intake for the same comune; both kinds with no "
          "share, so the row stays needs check. PGTWEB elaborated 'Relazione tecnica', piano 32102.")

DOC["017076"] = dict(
    idfile=167662,
    quote="il territorio di Gargnano è servito con sistema acquedottistico costituito principalmente da n°2 pozzi – Pozzo Fontanelle e Pozzo S.Carlo, n°10 sorgenti di cui n°4 servono la rete di distribuzione indipendente di Costa – Mignone – Rocca (Rete n°2), le altre (di cui n°3 localizzate in comune di Toscolano Maderno) servono la rete n°1 dell’abitato e due prese su corpo idrico superficiale",
    en="the comune's PGT states that the water supply system is made of 2 wells (Fontanelle and "
       "S. Carlo), 10 springs and \"due prese su corpo idrico superficiale\": both kinds, no share.",
    notes="comune-level: wells, springs and two surface intakes without a share, so the row stays "
          "needs check. PGTWEB elaborato '00_Gargnano_Relazione_PGT', piano 54940.")

DOC["108008"] = dict(
    idfile=86729,
    quote="Occorre inoltre evidenziare che sul territorio comunale è praticamente cessato l’emungimento per usi potabili, in quanto il Comune di Besana in Brianza ha delegato al Consorzio per l’Acqua Potabile di Milano l’approvvigionamento idrico",
    en="the comune's geological relation states that abstraction for drinking use has practically "
       "ceased in the municipal territory because the comune delegated the water supply to the "
       "Consorzio per l'Acqua Potabile di Milano (Gruppo CAP, wells only), while ATS Brianza "
       "states that Besana in Brianza is \"servito parzialmente dall'Acquedotto Brianteo\" (Lake "
       "Como water) without a share.",
    notes="comune-level: the PGT names an external groundwater operator (CAP) as the supplier, ATS "
          "Brianza names the Brianteo lake aqueduct for a part of the comune; both kinds with no "
          "share, so the row stays needs check. PGTWEB elaborato 'Relazione geologica generale', "
          "piano 7826.")

DOC["017096"] = dict(
    idfile=447618,
    quote="Il sistema di approvvigionamento è composto da 10 sorgenti e da 5 pozzi",
    en="the PUGSS relation of the PGT states that \"Il sistema di approvvigionamento è composto da "
       "10 sorgenti e da 5 pozzi\" (both groundwater), while the geological relation read in round 3 "
       "adds \"n. 1 corpo idrico superficiale (Serpendolo)\".",
    notes="comune-level: springs and wells plus, in the geological component, one surface water "
          "body; both kinds with no share, so the row stays needs check. PGTWEB elaborato "
          "'Relazione generale del P.U.G.S.S', piano 124221.")
