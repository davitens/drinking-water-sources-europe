#!/usr/bin/env python3
"""Round 5 decisions: per-comune statements from PGTWEB elaborati (Brescia, Varese,
Monza e Brianza) and from Lereti's own plant pages (Como, Brunate).

Each entry is verified against the cached text of the elaborato before the rows
are written: see verify.py.
"""

BASE = "https://www.multiplan.servizirl.it/pgtwebn/#/public/dettaglio-piano/{}/dati-generali"
PGT = "Regione Lombardia, PGTWEB - archivio dei PGT comunali"

# lau_id: dict(cat, quote, en, src, url, year, notes, idfile, water_body)
D = {}

D["017014"] = dict(
    cat="Groundwater", idfile=477145, idpiano=128643, year=2026, water_body="",
    quote="Le fonti di approvvigionamento idropotabile del comune di Bedizzole sono attualmente costituite da 3 pozzi pubblici.",
    en="The drinking-water sources of the comune of Bedizzole currently consist of 3 public wells.",
    src="Comune di Bedizzole, PGT — componente geologica, idrogeologica e sismica, Relazione illustrativa (2026), §4.3 Fonti di approvvigionamento idrico pubbliche",
    notes="comune-level: the PGT geological report's own chapter \"4.3 Fonti di approvvigionamento idrico pubbliche\" says the municipal supply is 3 public wells and names no spring or surface intake; elaborato 'SG A01 RI - RELAZIONE ILLUSTRATIVA' in PGTWEB (piano 128643).")

D["017037"] = dict(
    cat="Groundwater", idfile=474417, idpiano=112400, year=2026, water_body="",
    quote="L’approvvigionamento idrico comunale è fornito dai seguenti pozzi: • Pozzo Bargnanina (n.1) - terminato nel 1985",
    en="The municipal drinking-water supply is provided by the following wells: well Bargnanina no. 1, completed in 1985 …",
    src="Comune di Capriano del Colle, PGT — componente geologica, Relazione (2026)",
    notes="comune-level: the chapter lists the municipal wells one by one (Pozzo Bargnanina n.1 and the others) and names no spring or surface intake; elaborato 'A01SG Relazione comp.geologica,idroge' in PGTWEB (piano 112400).")

D["017043"] = dict(
    cat="Groundwater", idfile=437494, idpiano=128724, year=2024, water_body="",
    quote="L’approvvigionamento idrico comunale è fornito da 3 pozzi: Alpino 1, Alpino 2 e Boscone, situati nel settore settentrionale del territorio comunale, gestiti dall’A.S.M. Brescia S.p.A.",
    en="The municipal drinking-water supply is provided by 3 wells — Alpino 1, Alpino 2 and Boscone — in the northern part of the comune, managed by A.S.M. Brescia S.p.A.",
    src="Comune di Castenedolo, PGT — Documento di Piano, Relazione (variante 2024)",
    notes="comune-level: the Documento di Piano relazione names the three municipal wells managed by ASM Brescia and no spring or surface intake; elaborato 'Relazione_DdP' in PGTWEB (piano 128724).")

D["017056"] = dict(
    cat="Groundwater", idfile=209317, idpiano=69880, year=2015, water_body="",
    quote="La rete acquedottistica comunale è alimentata dal pozzo in via Buscarino e dal pozzo presso Loc. Ingussano.",
    en="The municipal aqueduct is fed by the well in via Buscarino and by the well near località Ingussano.",
    src="Comune di Coccaglio, Piano dei Servizi — Relazione (variante 2015)",
    notes="comune-level: the same page states that AOB2 srl \"assicura l'acqua potabile all'utenza attraverso lo sfruttamento dei pozzi presenti sul territorio amministrativo\"; two wells are named, no spring or surface intake; elaborato 'U634A01PGS_02_r00_relazione' in PGTWEB (piano 69880).")

D["017066"] = dict(
    cat="Groundwater", idfile=108237, idpiano=31976, year=2012, water_body="",
    quote="L’approvvigionamento idrico del territorio comunale è garantito da 2 pozzi idrici che alimentano la rete dell’acquedotto civico a servizio sia del capoluogo sia delle frazioni Quinzanello, Boldeniga, Corticelle Pieve.",
    en="The water supply of the comune is guaranteed by 2 wells that feed the municipal aqueduct serving both the capoluogo and the hamlets Quinzanello, Boldeniga and Corticelle Pieve.",
    src="Comune di Dello, PGT — Relazione geologica generale (2012)",
    notes="comune-level: the geological report states the supply is two wells, one of which is described in the following pages; no spring or surface intake is named; elaborato 'Relazione geologica generale' in PGTWEB (piano 31976).")

D["017107"] = dict(
    cat="Groundwater", idfile=320924, idpiano=83420, year=2019, water_body="",
    quote="L’approvvigionamento idrico comunale è fornito da 3 pozzi (Mazzano, Molinetto e Ciliverghe), situati rispettivamente a nord, al centro e a sud del territorio, gestiti dall’A.S.M. Brescia S.p.A.",
    en="The municipal drinking-water supply is provided by 3 wells (Mazzano, Molinetto and Ciliverghe), north, centre and south of the comune, managed by A.S.M. Brescia S.p.A.",
    src="Comune di Mazzano, PGT — Quadro conoscitivo, Relazione (variante 2019)",
    notes="comune-level: the quadro conoscitivo names the three municipal wells and no spring or surface intake; elaborato 'A01RQCO_REV.01_2014' in PGTWEB (piano 83420).")

D["017129"] = dict(
    cat="Groundwater", idfile=439191, idpiano=142020, year=2024, water_body="",
    quote="La rete dell’acquedotto di Padenghe sul Garda è costituita da 6 pozzi distribuiti sul territorio comunale e serve la quasi totalità della popolazione estendendosi per circa 50,4 km.",
    en="The aqueduct of Padenghe sul Garda consists of 6 wells distributed over the comune and serves almost the whole population, over about 50.4 km.",
    src="Comune di Padenghe sul Garda, PGT — Piano dei Servizi, Relazione (PUGSS, 2024)",
    notes="comune-level: the Piano dei Servizi gives the municipality's aqueduct as six wells serving almost the whole population; the operator is GardaUno S.p.A.; no spring or lake intake is named for the comune; elaborato 'PdS_PUGSS_All M_RELAZIONE' in PGTWEB (piano 142020).")

D["017170"] = dict(
    cat="Groundwater", idfile=431967, idpiano=124562, year=2024, water_body="",
    quote="La rete dell’acquedotto di Salò si sviluppa per 85.000 m ed è costituita da 4 pozzi, 6 serbatoi, 3 impianti di disinfezione e 5 impianti di pompaggio distribuiti sul territorio comunale e comuni limitrofi.",
    en="The aqueduct of Salò runs for 85,000 m and consists of 4 wells, 6 reservoirs, 3 disinfection plants and 5 pumping stations spread over the comune and neighbouring comuni.",
    src="Comune di Salò, PGT — Piano dei Servizi, Relazione (PUGSS, 2024)",
    notes="comune-level: the Piano dei Servizi gives the municipality's aqueduct as four wells (operator GardaUno S.p.A.) and names no spring or lake intake; elaborato 'All_A3_PdS_RELAZIONE_PUGSS' in PGTWEB (piano 124562).")

D["017174"] = dict(
    cat="Groundwater", idfile=309918, idpiano=107220, year=2019, water_body="",
    quote="L’approvvigionamento idrico comunale è fornito da 3 pozzi e una sorgente: Pozzo Uberti, Pozzo Micca, Pozzo Poncione e Sorgente Bassinale tutti gestiti dall’A.S.V.T.",
    en="The municipal drinking-water supply is provided by 3 wells and one spring — Pozzo Uberti, Pozzo Micca, Pozzo Poncione and Sorgente Bassinale — all managed by A.S.V.T.",
    src="Comune di Sarezzo, PGT — Piano delle Regole, Relazione (2019)",
    notes="comune-level: the Piano delle Regole relazione names three wells and one spring, all groundwater, with no surface intake; elaborato 'Relazione_PdR' in PGTWEB (piano 107220).")

D["017187"] = dict(
    cat="Groundwater", idfile=407068, idpiano=84303, year=2023, water_body="",
    quote="Sotto il profilo dell’approvvigionamento idrico ad uso idropotabile il territorio di Toscolano Maderno è servito con sistema acquedottistico costituito da n°3 pozzi – Pozzo Scuole (n°2 pozzi), Pozzo Marconi, Pozzo Dubbini e n°2 sorgenti – Sorgente acqua salata e Sorgente Vesegna.",
    en="For drinking-water supply the territory of Toscolano Maderno is served by an aqueduct made up of 3 wells — Pozzo Scuole (2 wells), Pozzo Marconi, Pozzo Dubbini — and 2 springs, Sorgente acqua salata and Sorgente Vesegna.",
    src="Comune di Toscolano Maderno, PGT — Relazione tecnica idrogeologica (variante 2023)",
    notes="comune-level: the technical report gives the municipal aqueduct as 3 wells plus 2 springs, all groundwater (springs on the Garda morainic slope), and names no lake intake even though the comune faces Lake Garda; elaborato 'G. - Relazione tecnica' in PGTWEB (piano 84303).")

D["017199"] = dict(
    cat="Groundwater", idfile=155230, idpiano=52080, year=2014, water_body="",
    quote="L’approvvigionamento idrico comunale è fornito da 4 pozzi (Fucine, Caroli, ex LMI e via Repubblica), gestiti dalla Azienda Servizi Valtrompia s.p.a..",
    en="The municipal drinking-water supply is provided by 4 wells (Fucine, Caroli, ex LMI and via Repubblica), managed by Azienda Servizi Valtrompia S.p.A.",
    src="Comune di Villa Carcina, PGT — componente geologica, Relazione geologica (2014)",
    notes="comune-level: §7.2.3 \"Fonti di approvvigionamento idrico pubblico\" names four municipal wells; the same report mentions the Gallia spring captured by the acquedotto as a minor source, so both are groundwater and no surface intake is named; elaborato 'RELAZIONE GEOLOGICA' in PGTWEB (piano 52080).")

D["017164"] = dict(
    cat="Groundwater", idfile=293764, idpiano=109443, year=2014, water_body="",
    quote="All’interno del territorio comunale, prevalentemente nella zona N-occidentale, sono ubicati alcuni pozzi utilizzati per l’approvvigionamento di acqua destinata al consumo umano.",
    en="Within the comune, mainly in the north-western part, there are some wells used for the abstraction of water intended for human consumption.",
    src="Comune di Roè Volciano, PGT — componente geologica, Relazione (2014)",
    notes="comune-level: the chapter \"7.4 Opere di captazione per l'approvvigionamento idropotabile\" describes only wells as the potable abstractions of the comune, with no spring or lake intake named; elaborato '32. relazione' in PGTWEB (piano 109443).")

D["017197"] = dict(
    cat="Groundwater", idfile=427087, idpiano=137960, year=2021, water_body="",
    quote="Le sorgenti captate che alimentano la rete acquedottistica comunale sono tutte localizzate al di fuori del comune e, in particolare, sono rappresentate da: - Valle Duppo in Comune di Casto; - Vaiale in Comune di Lavenone; - Acqua Bianca in Comune di Pertica Bassa.",
    en="The captured springs that feed the municipal aqueduct all lie outside the comune: Valle Duppo in the comune of Casto, Vaiale in Lavenone and Acqua Bianca in Pertica Bassa.",
    src="Comune di Vestone, PGT — Rapporto preliminare (SUAP, 2021)",
    notes="comune-level: the report states that the municipal aqueduct is fed by three captured springs, all outside the comune, and that the network is managed by A2A Ciclo Idrico; springs only, no surface intake; elaborato 'U763 01-SUAP A01 R00 RAPPORTO PRELIMINARE' in PGTWEB (piano 137960).")

D["012032"] = dict(
    cat="Groundwater", idfile=60152, idpiano=32069, year=2012, water_body="",
    quote="La rete acquedottistica di Cardano al Campo attinge da 6 pozzi identificati con i numeri da 1 a 6, dei quali solo 5 funzionanti.",
    en="The aqueduct of Cardano al Campo draws on 6 wells numbered 1 to 6, of which only 5 are working.",
    src="Comune di Cardano al Campo, PGT — \"Verifica disponibilità idrica\" (2012)",
    notes="comune-level: the water-availability study prepared for the PGT, with data supplied by the operator AMSC S.p.A. of Gallarate, gives the municipal network as six wells (five working), no spring or lake intake; elaborato 'Verifica disponibilità idrica' in PGTWEB (piano 32069).")

D["012055"] = dict(
    cat="Groundwater", idfile=345593, idpiano=83480, year=2021, water_body="",
    quote="L’acquedotto di Comerio è alimentato principalmente dalla sorgente Fontanone e dalle sorgenti Molina site in Barasso e in misura minore dalle sorgenti Ranco site sul territorio comunale",
    en="The aqueduct of Comerio is fed mainly by the Fontanone spring and by the Molina springs in Barasso and, to a lesser extent, by the Ranco springs on the municipal territory.",
    src="Comune di Comerio, PGT — componente geologica, Relazione (variante 2021)",
    notes="comune-level: §4.3 \"Opere di captazione ed individuazione delle aree di salvaguardia\" describes the municipal aqueduct as fed by springs (Fontanone, Molina, Ranco); the PUGSS relazione adds one drilled well at Biciccera; all groundwater, no surface intake; elaborato 'SG_relazione' in PGTWEB (piano 83480).")

D["012088"] = dict(
    cat="Surface water", idfile=223766, idpiano=72761, year=2016, water_body="Lake Maggiore",
    quote="L’acquedotto di Leggiuno è alimentato direttamente tramite una derivazione di acqua superficiale costituita dal Lago Maggiore.",
    en="The aqueduct of Leggiuno is fed directly by a surface-water derivation from Lake Maggiore.",
    src="Comune di Leggiuno, PGT — Relazione tecnica (variante 2016)",
    notes="comune-level: §7.3 \"Censimento pozzi e sorgenti\" states that the comune has no drinking-water wells or springs and that the aqueduct is fed by a lake intake on Lake Maggiore near the Eremo di S. Caterina del Sasso; §7.4.2 repeats it; elaborato 'Relazione tecnica' in PGTWEB (piano 72761). The only Varese comune of the Besozzo-Gavirate-Leggiuno scheme whose own PGT settles the kind.")

D["012016"] = dict(
    cat="Groundwater", idfile=116646, idpiano=10986, year=2013, water_body="",
    quote="Il Comune di Bodio Lomnago risulta di fatto privo di opere di approvvigionamento idrico ad uso idropotabile (pozzi e sorgenti) e la rete risulta alimentata dall’acquedotto provinciale del “Barza”, che viene gestito dalla società ASPEM S.p.A.",
    en="The comune of Bodio Lomnago has in practice no drinking-water abstraction works of its own (wells or springs) and its network is fed by the provincial \"Barza\" aqueduct, managed by ASPEM S.p.A.",
    src="Comune di Bodio Lomnago, PGT — Relazione tecnica (2013)",
    notes="comune-level + scheme: the PGT states the comune is fed by the Barza provincial aqueduct, and the ATO Varese Piano d'Ambito (Tabella 49) records \"ACQUEDOTTO PROVINCIALE BARZA\" as 6 wells, no spring and no surface intake (https://www.atovarese.it/wp-content/uploads/2021/03/R01-RELAZIONE-GENERALE_rev01-BIS-al-26-marzo.pdf); elaborato 'Relazione Tecnica 2013' in PGTWEB (piano 10986).")

D["012116"] = dict(
    cat="Groundwater", idfile=33746, idpiano=9905, year=2008, water_body="",
    quote="il comune di Ranco attinge le proprie risorse idriche ad uso idropotabile mediante allacciamento all’acquedotto provinciale di Barza",
    en="the comune of Ranco draws its drinking-water resources by connection to the Barza provincial aqueduct",
    src="Comune di Ranco, PGT — Relazione geologica (aprile 2008)",
    notes="comune-level + scheme: the PGT relazione states that the comune draws its drinking water from the Barza provincial aqueduct (its own Lungolago well is disused and the old spring is excluded from the network), and the ATO Varese Piano d'Ambito (Tabella 49) records \"ACQUEDOTTO PROVINCIALE BARZA\" as 6 wells, no spring and no surface intake (https://www.atovarese.it/wp-content/uploads/2021/03/R01-RELAZIONE-GENERALE_rev01-BIS-al-26-marzo.pdf); elaborato 'RELAZIONE APRILE 2008' in PGTWEB (piano 9905).")

D["013075"] = dict(
    cat="Surface water", idfile=None, idpiano=None, year=2026, water_body="Lake Como",
    quote="L’impianto di potabilizzazione del monte Baradello, gestito da Lereti, è un'infrastruttura strategica per la città di Como, trattando quasi la totalità dell’acqua destinata agli usi civili (circa 12 milioni di metri cubi all'anno)",
    en="The Baradello treatment plant, run by Lereti, is a strategic infrastructure for the city of Como, treating almost all the water intended for civil uses (about 12 million cubic metres a year)",
    src="Lereti S.p.A., Impianto di potabilizzazione Baradello",
    url="https://www.leretispa.it/visita-impianti/impianto-potabilizzazione-baradello",
    notes="city-level: the operator's page adds \"Dopo aver reso potabile l'acqua del lago di Como all'interno dell'impianto del Baradello, Lereti la distribuisce alla città attraverso le tre reti principali dell'acquedotto di Como: Como Centro, Como Est e Como Sud\", and Lereti's plants page says the Baradello plant \"preleva acqua dal Lago di Como\" (https://www.leretispa.it/acqua/impianti-di-distribuzione-dell-acqua). The same operator counts 12 wells and 2 lake intakes for the Como+Brunate perimeter (Como Acqua, 2026), so a minor well share exists; the treatment plant is stated to cover almost all civil-use water.")

D["013032"] = dict(
    cat="Surface water", idfile=131318, idpiano=20162, year=2010, water_body="Lake Como",
    quote="L'approvvigionamento idropotabile del Comune di Brunate è garantito da una presa a lago, localizzata in località Crotto del Nino (Comune di Blevio), che eroga all'incirca 250.000 mc/anno.",
    en="The drinking-water supply of the comune of Brunate is guaranteed by a lake intake at Crotto del Nino (comune of Blevio) delivering about 250,000 m3 a year.",
    src="Comune di Brunate, PGT — Relazione (2010)",
    notes="comune-level: the PGT relazione adds that \"a tutt'oggi, l'acquedotto comunale attinge esclusivamente dalla presa a lago ubicata in località Crotto del Nino\" (the Pertugio spring is only being restored and its water was used in the past); elaborato 'Brunate_RelazionePGT10' in PGTWEB (piano 20162). Operator LeReti S.p.A.")

D["108053"] = dict(
    cat="Groundwater", idfile=443877, idpiano=110301, year=2024, water_body="",
    quote="L’approvvigionamento di acqua potabile per il comune di Cornate d’Adda è garantito da n. 2 pozzi pubblici gestiti da Brianzacque.",
    en="The drinking-water supply of the comune of Cornate d'Adda is guaranteed by 2 public wells managed by BrianzAcque.",
    src="Comune di Cornate d'Adda, PGT — Relazione e norme della componente geologica (ottobre 2024)",
    notes="comune-level: the 2024 geological report (§5.3 \"Pozzi pubblici e fasce di rispetto\") states the municipal supply is two public wells managed by BrianzAcque; ATS Brianza still lists the Alzaia di Cornate d'Adda surface intakes among BrianzAcque's surface-water cases, which are works inside the comune and not a share of its supply; elaborato 'CORNATE_RELAZIONE_NORME_OTTOBRE_2024' in PGTWEB (piano 110301).")

D["017013"] = dict(
    cat="Groundwater", idfile=113826, idpiano=30220, year=2013, water_body="",
    quote="L’approvvigionamento idrico del Comune di Bassano Bresciano è garantito da 2 pozzi comunali che alimentano la rete dell’acquedotto civico.",
    en="The water supply of the comune of Bassano Bresciano is guaranteed by 2 municipal wells that feed the municipal aqueduct.",
    src="", notes="comune-level: the PGT relazione's services chapter (gas, water, sewer) gives the aqueduct as two municipal wells and names no spring or surface intake; elaborato 'PGT_Re' in PGTWEB (piano 30220).")

D["017017"] = dict(
    cat="Groundwater", idfile=467572, idpiano=157243, year=2025, water_body="",
    quote="L’approvvigionamento delle acque e’ garantito da sorgenti naturali (sorgente Fontanoni e sorgente Le Volte) a profondità variabili e da un pozzo di compenso per la sorgente Le Volte (Pozzo Tassara)",
    en="The water supply is guaranteed by natural springs — Fontanoni and Le Volte — and by a compensation well for the Le Volte spring (Pozzo Tassara).",
    src="", notes="comune-level: the VAS rapporto ambientale (§2.2.2 Acqua — Acquedotto) gives the supply as two springs plus a compensation well, all groundwater, and names no surface intake; elaborato 'VAS rapporto ambientale' in PGTWEB (piano 157243).")

D["017033"] = dict(
    cat="Groundwater", idfile=23441, idpiano=7526, year=2010, water_body="",
    quote="Sotto il profilo dell’approvvigionamento idrico ad uso idropotabile, il comprensorio del comune di Calvagese della Riviera è servito con sistema acquedottistico comunale, dal pozzo S.Antonio, dal Pozzo S.Pietro e dal pozzo delle Basse",
    en="For drinking-water supply the comune of Calvagese della Riviera is served by the municipal aqueduct from the S. Antonio well, the S. Pietro well and the Basse well.",
    src="", notes="comune-level: the PGT relazione geologica gives the municipal aqueduct as three wells and names no spring or lake intake, although the comune reaches Lake Garda; elaborato 'Calvagese_pgt_finale' in PGTWEB (piano 7526).")

D["017055"] = dict(
    cat="Groundwater", idfile=488844, idpiano=159623, year=2026, water_body="",
    quote="Dalle sorgenti, attraverso pozzetti ripartitori, la rete dell’acquedotto confluisce a due serbatoi di accumulo: la vasca in località Crotte e la vasca in località Clevi posta in prossimità dell’abitato.",
    en="From the springs, through splitting chambers, the aqueduct network flows into two storage reservoirs: the Crotte tank and the Clevi tank near the built-up area.",
    src="", notes="comune-level: the Piano dei Servizi relazione describes the municipal aqueduct as fed by springs (with a capture works at Crotte and the Valverde spring now disused) and names no surface intake; elaborato 'PS a relazione' in PGTWEB (piano 159623).")

D["017099"] = dict(
    cat="Groundwater", idfile=2626, idpiano=20129, year=2011, water_body="",
    quote="L'acquedotto comunale è alimentato da un pozzo (M1 in TAV.2) situato lungo la strada comunale che collega Brandico a Mairano, pozzo che alimenta anche gli acquedotti di Brandico e di Longhena.",
    en="The municipal aqueduct is fed by one well (M1 on Tav. 2) on the road between Brandico and Mairano, which also feeds the aqueducts of Brandico and Longhena.",
    src="", notes="comune-level: §7.5 \"Fonti di approvvigionamento idrico pubblico\" of the geological component names a single well, shared with Brandico and Longhena, and no spring or surface intake; elaborato 'Relazione_Geologica_PGT_2010' in PGTWEB (piano 20129).")

D["017142"] = dict(
    cat="Groundwater", idfile=352206, idpiano=98540, year=2021, water_body="",
    quote="La cartografia della Fattibilità, alla scala 1:2.000 e 1:10.000, comprende pertanto le Zona di Rispetto del pozzo e delle sorgenti che alimentano l’acquedotto comunale di Pian Camuno.",
    en="The feasibility maps therefore include the respect zones of the well and of the springs that feed the municipal aqueduct of Pian Camuno.",
    src="", notes="comune-level: the geological norms of the 2018/2021 PGT update describe the municipal aqueduct as fed by a well and by springs, all groundwater, with no surface intake; elaborato 'Pcm PGT agg2018 nov20 norme geologiche' in PGTWEB (piano 98540).")

D["017201"] = dict(
    cat="Groundwater", idfile=178772, idpiano=64444, year=2015, water_body="",
    quote="Il primo è caratterizzato dalla presenza di un acquifero di buona potenzialità, rappresentato da calcari carsificati, sovrapposto in buona parte del territorio ai litotipi poco permeabili che determinano l’emergenza di diverse sorgenti che alimentano l’acquedotto comunale (Fegatone, Polotti, Ziliani, Galleria, Trivella e Mezzane).",
    en="The first is characterised by a good aquifer in karstified limestones, overlain on poorly permeable rocks that give rise to several springs feeding the municipal aqueduct (Fegatone, Polotti, Ziliani, Galleria, Trivella and Mezzane).",
    src="", notes="comune-level: the Documento di Piano relazione names six springs feeding the municipal aqueduct and no surface intake; elaborato 'U506_A01DP_r01' in PGTWEB (piano 64444).")

D["017204"] = dict(
    cat="Groundwater", idfile=454444, idpiano=120980, year=2025, water_body="",
    quote="sono state captate sei sorgenti in totale ma non si esclude che potrebbero essercene altre",
    en="six springs have been captured in total, and it cannot be excluded that there are others.",
    src="", notes="comune-level: the PGT relazione generale lists the captured springs one by one (Sigole, Caresigno, Buco del Tedesco, Rango, Pietramoll…) as the sources serving the abitati, all groundwater, with no surface intake; elaborato 'relazione generale' in PGTWEB (piano 120980).")
