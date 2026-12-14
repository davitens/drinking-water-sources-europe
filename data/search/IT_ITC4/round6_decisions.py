#!/usr/bin/env python3
"""Round 6 decisions: per-comune statements read from the PGT elaborati served by
Regione Lombardia's PGTWEB portal, for the comuni left `needs check` after round 5.

`cat` is given only where the elaborato states what feeds the municipal aqueduct
(a supply verb or a list of the sources of the aqueduct) and names no surface
intake of a different kind. Where the elaborato names both kinds without a share,
`cat` is None and the row keeps `needs check` (only its evidence is enriched).

The apply script (apply_round6.py) locates `match` in the cached text of
`idfile`, uses the sentence that contains it as the quote, and refuses to write
the row if the sentence is not found.
"""

PGT = ("Regione Lombardia, PGTWEB - archivio dei PGT comunali "
       "(elaborati del PGT: componente geologica, documento di piano, piano dei servizi)")

D = {}

D["017004"] = dict(
    cat="Groundwater", idfile=2888, idpgt=97, year=2007,
    match="è garantito da 2 pozzi comunali che alimentano la rete",
    en="The water supply of the comune of Alfianello is guaranteed by 2 municipal "
       "wells that feed the municipal aqueduct network.",
    notes="comune-level: the geological relation's chapter \"Pozzi\" gives the municipal "
          "aqueduct as two wells and describes them one by one (Pozzo n. 1 and the "
          "others), with no spring or surface intake named; elaborato 'DPa-Relazione' in "
          "PGTWEB (piano 20436).")

D["017001"] = dict(
    cat="Groundwater", idfile=167116, idpgt=404, year=2014,
    match="Le acque di questo acquifero sono captate da un pozzo che alimenta l’acquedotto comunale",
    en="The water of this aquifer is captured by a well that feeds the municipal aqueduct.",
    notes="comune-level: the geological relation of the PGT gives the municipal aqueduct "
          "as one well in the shallow aquifer and no spring or surface intake; the same "
          "report maps the respect zone of that single well; elaborato "
          "'DP.C_RELAZIONE_GEOLOGICA' in PGTWEB (piano 32268).")

D["017003"] = dict(
    cat="Groundwater", idfile=130529, idpgt=2221, year=2013,
    match="le tre sorgenti captate ad utilizzo idropotabile dall’acquedotto comunale di Agnosine",
    en="… the three springs captured for drinking use by the municipal aqueduct of Agnosine.",
    notes="comune-level: the geological relation delimits the respect areas of the three "
          "springs captured for drinking water by the municipal aqueduct (the Moie Basse "
          "spring in the Bondaglio valley and another one beside the tunnel of the provincial "
          "road) and names no surface intake; elaborato 'RELAZIONE GEOLOGICA GENERALE' in PGTWEB (piano 50460).")

D["017006"] = dict(
    cat="Groundwater", idfile=309023, idpgt=3814, year=2019,
    match="Le 5 sorgenti che servono l’acquedotto comunale di Angolo",
    en="The 5 springs that serve the municipal aqueduct of Angolo are linked to karst "
       "phenomena in the carbonate bedrock.",
    notes="comune-level: §\"Sorgenti captate\" of the updated geological component lists the "
          "five karst springs that serve the municipal aqueduct (Val di Sè, Val Bassile and "
          "the two Flaminia springs) and no surface intake; the Lanzoni spring in the same "
          "comune feeds the aqueduct of Darfo Boario Terme, not this one; elaborato "
          "'elaborato A Relazione' in PGTWEB (piano 84920).")

D["017007"] = dict(
    cat="Groundwater", idfile=360347, idpgt=5719, year=2021,
    match="Il sistema di adduzione dell’acqua potabile del Comune di Artogne vede la sua origine da più sorgenti e pozzi",
    en="The drinking-water adduction system of the comune of Artogne originates from "
       "several springs and wells.",
    notes="comune-level: the Piano dei Servizi names the springs and the wells one by one "
          "(\"Sorgenti: Abat, Acque Fresche, Pidarino, Fontanì, Marochello, Moie, Plagne, "
          "Fupili, Bolamina, Frigola, S.Carlo — Pozzi: Lorenzoni, Albere, S.Maurizio, Abat, "
          "Baite, Secondino\"); both kinds are groundwater and no surface intake is named; "
          "elaborato 'psa_relazione' in PGTWEB (piano 117221).")

D["017035"] = dict(
    cat="Groundwater", idfile=312214, idpgt=4923, year=2019,
    match="Sorgente San Carlo: ubicata in sinistra idrografica del Fiume Oglio",
    en="Spring San Carlo, on the left bank of the Fiume Oglio in the comune of Paspardo, "
       "supplies most of the drinking water of Capo di Ponte, carried by a first aqueduct.",
    notes="comune-level: the VAS rapporto preliminare of the 2019 variant describes the "
          "comune's aqueducts as fed by high-altitude springs (San Carlo, Calonega, Valzel "
          "dell'Erba, San Rocco for Pescarzo), the San Carlo spring supplying \"la maggior "
          "parte delle acque potabili\"; the Piano delle Regole also marks the respect zones "
          "of the municipal wells, so wells and springs are both present — both groundwater, "
          "no surface intake; elaborato 'VAS_ASSOGGETTABILITA_Rapporto Preliminare' in PGTWEB "
          "(piano 106881).")

D["017044"] = dict(
    cat="Groundwater", idfile=464109, idpgt=8329, year=2025,
    match="riferite alle sorgenti e ai pozzi utilizzati per l’approvvigionamento di acque idropotabili",
    en="… referring to the springs and the wells used for the supply of drinking water, "
       "located on the basis of the data supplied by the network operator (A2A Acque Bresciane).",
    notes="comune-level: the eighth variant's geological relation delimits the safeguard "
          "areas of the springs and wells used for drinking water on data supplied by the "
          "operator A2A Acque Bresciane; both kinds are groundwater and no surface intake "
          "appears; elaborato 'R1_GEO_RIL_Casto_Rev. 02' in PGTWEB (piano 145901).")

D["017045"] = dict(
    cat="Groundwater", idfile=482238, idpgt=9293, year=2026,
    match="Captazioni: 2 pozzi ubicati nel centro abitato",
    en="Captures: 2 wells located in the built-up area (data supplied by AOB2 for 2009).",
    notes="comune-level: the environmental report of the PGT republishes the operator "
          "AOB2's 2009 aqueduct sheet for Castrezzato, whose \"Captazioni\" line is two "
          "wells in the centre of the comune, with no spring or surface intake; elaborato "
          "'DP_23_RAPPORTO_AMBIENTALE' in PGTWEB (piano 163880).")

D["017050"] = dict(
    cat="Groundwater", idfile=438810, idpgt=7196, year=2024,
    match="L’approvvigionamento d’acqua ad uso potabile del Comune avviene mediante sorgenti",
    en="The drinking-water supply of the comune comes from springs with a limited storage "
       "of infiltration water, which makes it very sensitive to rainfall.",
    notes="comune-level: the environmental report states the supply is from springs and "
          "lists them by name with their yield (Valpaghera 6 l/s, Valli 16.5, Valli di Barec, "
          "Figna, Vasca del pret 2 each); \"sorgenti superficiali\" here means spring "
          "emergences with a small storage, not a lake or river intake; elaborato "
          "'RA Ceto_04042014_rev' in PGTWEB (piano 127700).")

D["017053"] = dict(
    cat="Groundwater", idfile=199529, idpgt=381, year=2013,
    match="da ben tre pozzi a servizio dell’acquedotto",
    en="… with three wells serving the aqueduct, alongside the municipal treatment plant.",
    notes="comune-level: the Piano dei Servizi describes the technological plants of the "
          "comune as the treatment plant, three wells serving the aqueduct and the waste "
          "collection centre, and names no spring or surface intake; elaborato 'PS_2' in "
          "PGTWEB (piano 32107).")

D["017065"] = dict(
    cat="Groundwater", idfile=250478, idpgt=4315, year=2017,
    match="In particolare si tratta di 2 pozzi (pozzo in località Isola",
    en="In particular these are 2 wells (the well in località Isola and the well in corso "
       "Lepetit behind the former primary school) and 3 springs (Cervera, via Fontanelli and "
       "the \"Fontanì delle Moneghe\" spring) intended to feed the municipal aqueduct.",
    notes="comune-level: the Documento di Piano relazione distinguishes the public captures "
          "(2 wells + 3 springs feeding the municipal aqueduct) from the 8 Ferrarelle mineral-"
          "water wells, which are not drinking-water works; all public sources are "
          "groundwater; elaborato 'DDP_REL 01_RELAZIONE ILLUSTRATIVA' in PGTWEB (piano 82063).")

D["017072"] = dict(
    cat="Groundwater", idfile=315018, idpgt=5343, year=2019,
    match="L’acquedotto di Flero dispone di 3 pozzi per acqua",
    en="The aqueduct of Flero has 3 water wells, all inside the comune, which meet the "
       "water demand of the comune.",
    notes="comune-level: the geological relation's chapter \"L'approvvigionamento idrico\" "
          "gives the municipal aqueduct as three wells inside the comune and names no spring "
          "or surface intake; elaborato 'F41-RG03' in PGTWEB (piano 112621).")

D["017100"] = dict(
    cat="Groundwater", idfile=210963, idpgt=3138, year=2015,
    match="Sorgenti di approvvigionamento: sorgente Santa Cristina",
    en="Springs of supply: the Santa Cristina spring (comune of Lozio).",
    notes="comune-level: the VAS quadro conoscitivo gives the municipal aqueduct (operator "
          "Vallecamonica Servizi) as fed by the Santa Cristina spring in the neighbouring "
          "comune of Lozio, with the Creone reservoir, and the same document states "
          "\"l'approvvigionamento idrico è garantito da sorgente in altro comune (Lozio)\"; "
          "springs only, no surface intake; elaborato 'VAS PARTE IV sintesi non tecnica' in PGTWEB "
          "(piano 70660).")

D["017101"] = dict(
    cat="Groundwater", idfile=215954, idpgt=984, year=2015,
    match="la rete si approvvigiona da 7 sorgenti",
    en="The comune of Malonno is served by an aqueduct network reaching almost all the "
       "hamlets, and the network is supplied by 7 springs inside the comune.",
    notes="comune-level: the Documento di Piano (§10.7 Impianti tecnologici) and the Piano "
          "dei Servizi both state the supply is 7 springs in the comune, and the geological "
          "component maps the captured springs and their respect zones; springs only, no "
          "surface intake; elaborato '1 DdP Relazione NTA' in PGTWEB (piano 20465).")

D["017111"] = dict(
    cat="Surface water", idfile=161027, idpgt=566, year=2014, water_body="Lake Iseo",
    match="L’approvvigionamento idrico dell’intero territorio comunale è affidato alla captazione",
    en="The water supply of the whole territory of the comune is entrusted to the capture "
       "of the water of Lake Iseo, suitably treated.",
    notes="comune-level: the geological relation states the supply of the whole comune comes "
          "from the lake intake on the road from Peschiera Maraglio to Carzano and that \"non "
          "sono segnalati pozzi di approvvigionamento idrico all'interno del comune di Monte "
          "Isola\"; this is the lake intake the ATO Brescia census (Tabella 2.D) lists for "
          "Monte Isola; elaborato 'Relazione-IntegrazioniPGT_1160 rev2_luglio 13' in PGTWEB "
          "(piano 31838).")

D["017123"] = dict(
    cat="Groundwater", idfile=387791, idpgt=6568, year=2022,
    match="l’acquedotto di Ome è approvvigionato da tre pozzi",
    en="The aqueduct of Ome is supplied by three wells (Gabetto, Cerezzata and Martignago, "
       "the last drilled in 2018) and by a spring (Fus, which also feeds the aqueduct of Brione).",
    notes="comune-level: §5.3 \"Fonti di approvvigionamento idrico\" gives the municipal "
          "aqueduct as three wells plus the Fus spring, adding that the spring has not been "
          "used by Ome since 2017 because of its vulnerability; wells and springs are both "
          "groundwater and no surface intake is named (operator A2A Ciclo Idrico); elaborato "
          "'Relazione_GEO_OME_PGT_2021' in PGTWEB (piano 123462).")

D["017128"] = dict(
    cat="Groundwater", idfile=334237, idpgt=4803, year=2020,
    match="quella di Proline, che attualmente alimenta sia la rete civile di Ossimo",
    en="The drinking-water adduction system of the comune of Ossimo was then integrated by "
       "another spring, that of Proline, which today feeds both the civil network of Ossimo "
       "and that of Lozio and is the main source of supply.",
    notes="comune-level: the Piano dei Servizi describes the municipal supply as springs — "
          "the four rural aqueducts fed by Ballegge, Pradenar, Tufo and Carnino, and the "
          "civil network fed by the Onder spring and then by the Proline spring, the main "
          "source today; springs only, no surface intake; elaborato 'S.7_relazione PdS' in "
          "PGTWEB (piano 104940).")

D["017134"] = dict(
    cat="Groundwater", idfile=18356, idpgt=705, year=2009,
    match="L’approvvigionamento idropotabile del Comune di Paratico è assicurato dall’emungimento di un solo pozzo",
    en="The drinking-water supply of the comune of Paratico is ensured by drawing from a "
       "single well (in località Tengattini).",
    notes="comune-level: the geological relation's chapter on well stratigraphies states the "
          "supply is a single well in località Tengattini; the same report describes the "
          "drilling of the new well serving the municipal aqueduct and names no spring or "
          "lake intake; elaborato 'RELAZIONE_GEOLOGICA_int2' in PGTWEB (piano 7930).")

D["017176"] = dict(
    cat="Groundwater", idfile=357178, idpgt=5466, year=2020,
    match="Il sistema di adduzione dell’acqua potabile del Comune di Sellero vede la sua origine da due sorgenti",
    en="The drinking-water adduction system of the comune of Sellero originates from two "
       "perennial springs: the Viasola spring, at about 1400 m, and the Val Mala spring, at 1700 m.",
    notes="comune-level: the Piano dei Servizi gives the municipal aqueduct as fed by the two "
          "springs Viasola and Val Mala and no surface intake; the geological component maps "
          "the respect zones of the springs captured by the municipal aqueduct; elaborato "
          "'Ba relazione' in PGTWEB (piano 114200).")

D["017181"] = dict(
    cat="Groundwater", idfile=268196, idpgt=4058, year=2017,
    match="Il gestore indica come unica fonte di approvvigionamento dell’acquedotto le 8 captazioni",
    en="The operator indicates as the only source of supply of the aqueduct the 8 captures "
       "described below; the table types each of them as \"Affioramento puntuale\" (a point "
       "emergence, i.e. a spring) and the network figure labels them \"Sorgente\".",
    notes="comune-level: the environmental report of the first Documento di Piano variant "
          "reports the operator's (Comune di Sonico) own list of the 8 captures that are the "
          "only source of the aqueduct, each typed \"Affioramento puntuale\" in the table "
          "(Rampino, Gnecco, Cuchenda, Olda, rio Palada …) and marked \"Sorgente\" in the "
          "network figure; springs only, no surface intake; "
          "elaborato 'DP_29_Rapporto ambientale' in PGTWEB (piano 88721).")

D["012049"] = dict(
    cat="Groundwater", idfile=43088, idpgt=904, year=2010,
    match="Essendo il Comune di Cazzago Brabbia privo nel suo territorio di pozzi o sorgenti ad uso idropotabile",
    en="As the comune of Cazzago Brabbia has no drinking-water wells or springs on its "
       "territory and is connected to the provincial \"Barza\" aqueduct, with the municipal "
       "works managed by ASPEM S.p.A., no hydrogeological analysis can be made.",
    notes="comune-level + scheme: the PGT relazione states the comune is fed by the provincial "
          "Barza aqueduct, and the ATO Varese Piano d'Ambito (Tabella 49) records "
          "\"ACQUEDOTTO PROVINCIALE BARZA\" as 6 wells, no spring and no surface intake "
          "(https://www.atovarese.it/wp-content/uploads/2021/03/R01-RELAZIONE-GENERALE_rev01-BIS-al-26-marzo.pdf); "
          "identical to the statement used for Bodio Lomnago and Ranco in round 5; elaborato "
          "'Relazione geologica' in PGTWEB (piano 6225).")

D["012071"] = dict(
    cat="Groundwater", idfile=161989, idpgt=1250, year=2013,
    match="Essendo il Comune di Galliate Lombardo privo nel suo territorio di pozzi o sorgenti ad uso idropotabile",
    en="As the comune of Galliate Lombardo has no drinking-water wells or springs on its "
       "territory and is connected to the provincial \"Barza\" aqueduct, with the municipal "
       "works managed by ASPEM S.p.A., no hydrogeological analysis can be made.",
    notes="comune-level + scheme: the PGT relazione states the comune is fed by the provincial "
          "Barza aqueduct, and the ATO Varese Piano d'Ambito (Tabella 49) records "
          "\"ACQUEDOTTO PROVINCIALE BARZA\" as 6 wells, no spring and no surface intake "
          "(https://www.atovarese.it/wp-content/uploads/2021/03/R01-RELAZIONE-GENERALE_rev01-BIS-al-26-marzo.pdf); "
          "the same PGT adds \"Il Comune non ha sul suo territorio pozzi o sorgenti ad uso "
          "idropotabile\"; elaborato 'Rel PGTGalliate' in PGTWEB (piano 32162).")

# --- documented only: both kinds, no share -> the row stays needs check ---------------

D["017058"] = dict(
    cat=None, idfile=205396, idpgt=1049, year=2015,
    match="l’acquedotto è alimentato sia da alcune sorgenti che da un punto di presa di acqua superficiale",
    en="According to information supplied by the comune of Collio, the aqueduct is fed both "
       "by some springs and by a surface-water intake.",
    notes="needs check: the comune's own PGT states the aqueduct is fed both by springs "
          "(localities Pozze and Valle Pisseri, in the Bavorgo catchment) and by a "
          "surface-water intake, with no share; this matches the ATO Brescia census of "
          "surface intakes (Torrente Gambidolo, Pisseri, Torgola) already recorded.")

D["017102"] = dict(
    cat=None, idfile=282750, idpgt=4912, year=2018,
    match="La rete dell’acquedotto civico di Manerba è costituita da",
    en="The municipal aqueduct network of Manerba consists of two supply points — the "
       "\"Pisenze\" lake intake and the \"Pieve\" spring — two treatment plants and three reservoirs.",
    notes="needs check: the comune's own Piano dei Servizi gives the network as a lake intake "
          "and a spring with no share; this matches the ATO Brescia surface-intake census "
          "(Lake Garda intakes SUP1710201/SUP1710202) already recorded.")

D["017109"] = dict(
    cat=None, idfile=365238, idpgt=4023, year=2021,
    match="La rete idrica dell’acquedotto comunale risulta essere alimentata dalle seguenti fonti",
    en="The water network of the municipal aqueduct is fed by the following sources: deep "
       "wells; Lake Garda.",
    notes="needs check: the comune's own geological relation gives the supply as deep wells "
          "(three municipal wells, only the one in località Balosse in use) integrated by a "
          "Lake Garda derivation \"che integra in questo modo la portata del pozzo\", with no "
          "share; this sums up more precisely the ATO census entry (SUP1710901) already recorded.")

D["017148"] = dict(
    cat=None, idfile=277279, idpgt=4787, year=2017,
    match="L’acquedotto comunale è alimentato da 9 zone di sorgente",
    en="The municipal aqueduct is fed by 9 spring zones made up of 29 capture points in "
       "total, by 2 wells (one in Val Sozzine and one at the Tonale) and by 1 intake from a "
       "surface watercourse at località Cà de Poi.",
    notes="needs check: the comune's own geological relation gives a three-kind composition "
          "(springs, wells, one surface intake on the Ogliolo at Cà de Poi) with no share; "
          "this is more precise than the operator-level note previously recorded.")

D["017189"] = dict(
    cat=None, idfile=105603, idpgt=783, year=2013,
    match="captazione di numerose sorgenti e derivazione di acque superficiali immesse nella rete dell’acquedotto",
    en="The Valle di Bondo is exploited at several points by the capture of numerous springs "
       "and by the diversion of surface water, fed into the aqueduct network after filtration "
       "and treatment.",
    notes="needs check: the comune's own Piano dei Servizi lists the supply sources with their "
          "type — springs Nota, Le Acque, Nalbò … and \"Derivazione superficiale\" Caviccia "
          "Alta and Val di Piles/Caviccia Bassa — with no share; the ATO census entry "
          "(Torrente Pilès intakes) already recorded points the same way.")
