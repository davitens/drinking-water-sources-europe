#!/usr/bin/env python3
"""Build data/search/IT_ITF5.csv (Basilicata, NUTS 2 ITF5) from the group assignments below.

Sources (all opened 2026-12-10):
  R2019a = Acquedotto Lucano press release 22/12/2019, turbidity of the Frida and San Giovanni springs
  R2019b = Acquedotto Lucano press release 23/12/2019, "comuni serviti dal Frida" (adds Calciano, Montescaglioso)
  REPORT = Regione Basilicata, "Crisi idrica - relazione del Presidente Bardi", July 2025 (PDF)
  EGRIB  = EGRIB, "Gestore" page: the comuni of each Acquedotto Lucano operational centre
  ALPOT  = Acquedotto Lucano, "La potabilizzazione": Camastra and Montalbano Ionico treat reservoir water
  DAM26  = Autorita di Bacino Distrettuale dell'Appennino Meridionale, Bollettino Osservatorio 3/02/2026
  PDA13  = EGRIB, Piano d'Ambito ATO Basilicata 2013 (zip): "01 - PIANO 2013-2032.pdf" (scheme
           descriptions and per-comune bilancio idropotabile tables, pp. 49-58) and
           "02 - SORGENTI.pdf" (census of the springs and wells managed by Acquedotto Lucano)
  MALTA  = Acquedotto Lucano press release 31/07/2020, Malta well for Muro Lucano and Bella

No value is a measurement for a single comune. Category only where a source gives a majority.
"""
import pandas as pd

BASE = "data/search"
STEM = "IT_ITF5"

R2019A = "https://www.acquedottolucano.it/problemi-nellerogazione-idrica-per-intorbidimento-sorgenti-frida-e-san-giovanni"
R2019B = "https://www.acquedottolucano.it/nuovo-aggiornamento-erogazione-idrica-comuni-serviti-dal-frida"
REPORT = "https://agr.regione.basilicata.it/wp-content/uploads/2025/07/CRISI-IDRICA-LUGLIO.pdf"
EGRIB = "https://www.egrib.it/gestore/"
ALPOT = "https://www.acquedottolucano.it/la-potabilizzazione-cose-come-avviene"
DAM26 = ("https://www.distrettoappenninomeridionale.it/wp-content/uploads/2026/02/OP/"
         "BOLLETTINO%20OSSERVATORIO%203%20febbraio%202026.pdf")
PDA13 = "https://www.egrib.it/PianoAmbito/PianoAmbito2013.zip"
MALTA = "https://www.acquedottolucano.it/con-il-pozzo-malta-migliora-il-servizio-a-muro-lucano-e-bella"

REPORT_NAME = "Regione Basilicata, relazione del Presidente sulla crisi idrica (luglio 2025)"
DAM26_NAME = ("Autorita di Bacino Distrettuale dell'Appennino Meridionale, bollettino "
              "dell'Osservatorio permanente sugli utilizzi idrici, 3 febbraio 2026")
PDA13_NAME = "EGRIB, Piano d'Ambito dell'ATO Basilicata 2013 (bilancio idropotabile per schema)"

# --- comuni served by the Frida spring (2019 press releases), springs are the majority ---------
# Collina Materana scheme = 73% Frida spring + 27% low springs (REPORT). All spring water.
FRIDA_GROUNDWATER = {
    "Francavilla in Sinni": R2019B,
    "Chiaromonte": R2019B,
    "San Costantino Albanese": R2019B,
    "San Paolo Albanese": R2019B,
    "Cersosimo": R2019B,
    "Noepoli": R2019B,
    "San Mauro Forte": R2019B,
    "Accettura": R2019B,
    "Cirigliano": R2019B,
    "Gorgoglione": R2019B,
    "Oliveto Lucano": R2019B,
    "Garaguso": R2019B,
    "Stigliano": R2019B,
    "Salandra": R2019B,
    "Calciano": R2019B,
    "Grassano": R2019B,
    "Grottole": R2019B,
    "Pomarico": R2019B,
    "Miglionico": R2019B,
    "Ferrandina": R2019B,
}

# ionic / Sinni-side comuni: the Frida springs reach them, but the 2025 report and the 2026
# bulletin document the Montalbano Ionico (Monte Cotugno) and Missanello (Pertusillo) surface
# plants for the same area, and the two sources do not agree on the balance.
FRIDA_PLUS_SURFACE = [
    "Senise",
    "Pisticci",
    "Craco",
    "Montalbano Jonico",
    "Tursi",
    "Rotondella",
    "Nova Siri",
    "Colobraro",
    "Valsinni",
    "San Giorgio Lucano",
]

MATERA_REPORT = ["Matera", "Montescaglioso"]

# --- Vulture-Melfese scheme: 13 comuni (DAM26 says 13 comuni / ~74,000 inhabitants; these are the
# 13 the ATO's 2013 Vulture table gives a delivery to, combined 2021 population 75,984) ---------
VULTURE_13 = [
    "Rionero in Vulture", "Atella", "Barile", "Filiano", "San Fele", "Ginestra",
    "Ripacandida", "Lavello", "Melfi", "Montemilone", "Palazzo San Gervasio",
    "Pescopagano", "Venosa",
]

# --- Basento-Camastra-Agri scheme: delivered l/s per comune in the ATO's 2013 bilancio --------
BASENTO = {
    "Potenza": "309,34 (centro), 42,16 (zone rurali) and 5,91 (zona industriale)",
    "Anzi": "8,66", "Abriola": "0,95 (zone rurali)", "Avigliano": "29,69",
    "Brienza": "14,72", "Laurenzana": "8,38", "Picerno": "13,69", "Pignola": "24,54",
    "Ruoti": "0,95", "Satriano di Lucania": "2,69", "Sasso di Castalda": "3,38",
    "Baragiano": "4,37", "Tito": "21,83",
    "Acerenza": "8,16", "Banzi": "4,20", "Cancellara": "4,48", "Forenza": "8,98",
    "Genzano di Lucania": "20,40", "Maschito": "9,66", "Oppido Lucano": "10,57",
    "Pietragalla": "17,14", "Vaglio Basilicata": "10,13",
    "Albano di Lucania": "6,98", "Brindisi Montagna": "3,97", "Campomaggiore": "3,37",
    "Castelmezzano": "3,90", "Pietrapertosa": "4,13", "San Chirico Nuovo": "4,21",
    "Tolve": "9,40", "Tricarico": "22,36", "Trivigno": "3,76", "Irsina": "18,42",
    "Aliano": "4,52", "Armento": "7,89", "Castronuovo di Sant'Andrea": "5,16",
    "Corleto Perticara": "16,15", "Gallicchio": "4,29", "Guardia Perticara": "3,60",
    "Marsico Nuovo": "11,84", "Marsicovetere": "3,65", "Missanello": "3,39",
    "Montemurro": "9,45", "Roccanova": "3,57", "San Martino d'Agri": "8,93",
    "Spinoso": "10,30", "Viggiano": "10,79", "Sant'Arcangelo": "20,60",
}

# --- Torbido-Maratea scheme: springs plus two wells, no surface intake ------------------------
TORBIDO = {
    "Maratea": "41,57", "Trecchina": "12,85", "Lagonegro": "29,34",
    "Lauria": "34,75", "Nemoli": "6,23", "Rivello": "17,72",
}

# --- Sinni / Pertusillo reservoirs (surface) -------------------------------------------------
SINNI = {
    "Policoro": ("The scheme table 'POTABILIZZATORE MONTALBANO - SCHEMA SINNI' delivers 54,72 l/s to "
                 "Policoro and gives it no other supply"),
    "Scanzano Jonico": ("The scheme table delivers 36,00 l/s for the town from the Montalbano Ionico plant and "
                        "4,25 l/s at Terzo Cavone, all from the Sinni reservoir"),
    "Bernalda": ("The tables deliver 33,38 l/s to Bernalda from the Pertusillo plant, 5,99 l/s at Metaponto Borgo "
                 "and 9,00 l/s at Metaponto lido from the Sinni plant, against 13,35 l/s from the Frida springs, "
                 "so about 78% is reservoir water"),
}

# wells (Malta well, 2020) ---------------------------------------------------------------------
MURO_BELLA = ["Muro Lucano", "Bella"]

# comuni whose only documented sources are the local springs/wells of the ATO census, and which
# appear in none of the ATO's surface-scheme balances (Camastra, Sinni, Pertusillo, Sele)
# name -> (spring/well list, the row that feeds the town, flow, served place)
CENSUS = {
    "Moliterno": ("Fisciolo, Giordano, Sorgituro, Curcio, Manca La Capra",
                  "Giordano and Sorgituro", "40 l/s each", "Moliterno"),
    "Paterno": ("Oscuriello, Vattiniera, S. Miele, Aggia, and the Tempe and Peschiera wells",
                "Oscuriello Chiasciumara", "41 l/s", "Paterno"),
    "Tramutola": ("Capodacqua and Capodiavolo", "Capodacqua", "90 l/s", "Tramutola"),
    "Fardella": ("Spilia, Manca, Capitano, Piscicolo", "Spilia", "5 l/s", "Fardella"),
    "Teana": ("Vallone, Pantoni, Celemiti", "Vallone", "12 l/s", "Teana"),
    "Episcopia": ("Tarantola Nuova, Tarantola Vecchia, Miretta, Curcio, Misole, Colle del Faggio",
                  "Tarantola Nuova", "10 l/s", "Episcopia"),
    "Latronico": ("Bellarosa, Pomagreste, Bomprei, Fosse, Carpati, Graffia and others",
                  "Bellarosa di Sopra", "8 l/s", "Latronico"),
    "Castelluccio Inferiore": ("S. Giovanni, Mangosa, Pantanella, Vescoviti, Acquarossa and others",
                               "S. Giovanni", "6 capture points", "Castelluccio Inferiore"),
    "Castelluccio Superiore": ("Petillo, Cruppo, Fiumarelle, Torna, Magliasole",
                               "Petillo with Cruppo and Fiumarelle", "1 point", "Castelluccio Superiore"),
    "Rotonda": ("Capo d'Acqua Superiore and Capo d'Acqua Inferiore", "Capo d'Acqua", "3 l/s each",
                "Rotonda"),
    "San Severino Lucano": ("Frida, Caramola, Costa Cirasa, Timpa della Gatta and others",
                            "Frida", "3 capture points", "San Severino Lucano"),
    "Viggianello": ("Mercure, Vena S. Nicola, Torno, Fontanacquaro and others",
                    "Mercure with Vena S. Nicola Bassa", "1 point", "Viggianello"),
    "Castelsaraceno": ("S. Giovanni, Cugno di Viggiano, Cugno dell'Uccello, Murgia del Duca",
                       "S. Giovanni", "16 l/s", "Castelsaraceno"),
    "San Chirico Raparo": ("Salinara, Reale, Cerreto", "Salinara", "2 l/s", "San Chirico Raparo"),
    "Terranova di Pollino": ("Sorg. Pittacurio, Lagofornace, Spinazzeta, Acquafetente and others",
                             "Sorg. Pittacurio and Lagofornace", "1 point each", "Terranova di Pollino"),
}

FRIDA_EVID = (
    "Acquedotto Lucano, announcing the return of supply after the Frida spring became turbid, writes of the "
    "\u00abcomuni served by the Frida spring\u00bb (\u00abcomuni serviti dalla sorgente del Frida\u00bb) and names "
    "{name} among them. The Region's July 2025 water-crisis report says the Collina Materana scheme is fed "
    "\u00ab73% by the Frida spring and the remaining 27% by low springs\u00bb (\u00abper il 73% dalla sorgente Frida "
    "e per il restante 27% da sorgenti basse\u00bb); springs are therefore the majority of that supply."
)

FRIDA_NOTES = (
    "Utility-level: the press release names the comune as served by the Frida spring scheme; there is no per-comune "
    "share. Majority basis is the scheme-level 73% spring figure in the 2025 regional report ({report}). "
    "The first notice of the same outage (22/12/2019): {r2019a}. Population GISCO POP_2021."
)

MATERA_EVID = (
    "The Region's July 2025 water-crisis report states that \u00abMatera and Montescaglioso, with 69,000 inhabitants, "
    "depend entirely on external supplies: from the Monte Cotugno reservoir (treated at Parco del Marchese), from the "
    "Pertusillo (treated at Missanello) and from the Sele aqueduct via Altamura\u00bb (\u00abdipendono interamente da "
    "forniture esterne\u00bb), with deliveries of \u00ab300 l/s from the Sinni/Pertusillo system and 50 l/s from the "
    "Murgia\u00bb. Two of the three named sources are reservoirs, about 86% of the stated flow."
)

MATERA_NOTES = (
    "Regional (scheme-level) statement that names the comune, not a per-comune measurement. The 2025 report puts the "
    "reservoir share at about 300 of the 350 l/s. Montescaglioso's rural zones were also affected by the 2019 Frida "
    "spring outage ({r2019a}), so a spring component reaches part of the comune. Report itself: {report}."
)

IONIC_EVID = (
    "The July 2025 regional report describes the Fascia Jonica supply as coming from \u00abthe Montalbano Ionico "
    "potabilizzatore, fed by the Monte Cotugno reservoir, and the Missanello potabilizzatore, which treats Pertusillo "
    "water\u00bb (\u00abil potabilizzatore di Montalbano Ionico, alimentato dall\u2019invaso di Monte Cotugno; "
    "e il potabilizzatore di Missanello, che tratta le acque del Pertusillo\u00bb), both surface water, and Acquedotto "
    "Lucano lists {name} among the comuni whose supply stopped when "
    "the Frida and San Giovanni springs became turbid in 2019. The ATO's 2013 balance gives the opposite emphasis "
    "({pda_share}), and the February 2026 bulletin now gives the Fascia Jonica scheme \u00ab72%\u00bb Monte Cotugno and "
    "\u00ab18%\u00bb Missanello without naming its comuni, so no current kind can be claimed."
)

IONIC_NOTES = (
    "needs check because the sources disagree and neither gives a current per-comune share (not because the source is "
    "missing). Sources: {report}, {dam26}, {pda13}, {r2019a}. Senise hosts the Monte Cotugno dam and its water is "
    "treated at Montalbano Ionico (Acquedotto Lucano, {alpot})."
)

VULTURE_EVID = (
    "The district authority's water observatory (bulletin of 3 February 2026) describes the Vulture-Melfese scheme, "
    "\u00abComuni serviti n. 13\u00bb and about 74,000 inhabitants, as fed by \u00abapporti del Canale Principale del "
    "Sele gestito da AQP (circa l\u201986%) e solo in minima parte da sorgenti locali\u00bb. The same bulletin says "
    "\u00abLe fonti di alimentazione dello schema potabile Sele-Calore sono le sorgenti di Cassano Irpino e la sorgente "
    "Sanit\u00e0 di Caposele\u00bb and its allocation table caps the Conza reservoir integration at 70 l/s of 480-550 l/s, "
    "so spring water is the large majority. The ATO's 2013 Vulture balance gives 238,31 of 281,52 l/s from the Sele "
    "canal and 43,21 l/s from the Pierno and La Francesca springs."
)

VULTURE_NOTES = (
    "region-wide: ATO Basilicata Piano d'Ambito 2013 scheme balances + district observatory bulletin 3/02/2026. "
    "utility-level: the 86/14 split is scheme-level; there is no per-comune share. The bulletin gives 13 comuni in the "
    "scheme box (\u00abComuni serviti n. 13\u00bb, ~74,000 inhabitants) but \u00abn. 11 comuni della provincia di "
    "Potenza\u00bb on p. 9, and names none of them; the 13 taken here are the comuni the ATO's Vulture table gives a "
    "delivery to, whose combined 2021 population (75,984) matches the stated ~74,000. The bulletin also calls the "
    "Sele-Calore scheme the \u00abprevalente fonte di approvvigionamento\u00bb of these comuni. Conza reservoir water "
    "reaches the scheme only as the small integration shown in the bulletin. Sources: {dam26}, {pda13}, {report}."
)

BASENTO_EVID = (
    "The district authority's water observatory (bulletin of 3 February 2026) gives the feeding percentages of the "
    "Basento-Camastra drinking-water scheme: \u00abgruppi sorgentizi (circa il 61%)\u00bb, \u00abfonti superficiali "
    "(invaso del Camastra, circa il 36%) potabilizzate presso l\u2019impianto di Masseria Romaniello\u00bb and, "
    "\u00abin minima parte, da sorgenti locali (circa il 3%)\u00bb, so about 64% of the scheme's water is spring water. "
    "The ATO's bilancio idropotabile lists {name} among the comuni of the same scheme, with {q} l/s delivered."
)

BASENTO_NOTES = (
    "region-wide: ATO Basilicata Piano d'Ambito 2013 scheme balances + district observatory bulletin 3/02/2026. "
    "utility-level: the 61/36/3 split is scheme-level, not measured per comune, and the 2012 balance was the other "
    "way round (Camastra 493,74 l/s against 456,22 l/s from springs and wells), so the category rests on the 2026 "
    "figures. Comune membership from the 'ACQUEDOTTO BASENTO - CAMASTRA - AGRI' table in {pda13} (file "
    "'01 - PIANO 2013-2032.pdf', pp. 52-54). Potenza is also named as a Camastra user by the bulletin: the reservoir "
    "serves \u00abaree lucane, tra le quali la citt\u00e0 di Potenza\u00bb."
)

TORBIDO_EVID = (
    "The ATO's Piano d'Ambito describes the Torbido-Maratea scheme, which serves {name}: \u00abprevede "
    "l\u2019adduzione delle acque sorgive delle sorgenti principali: S. Basilio ... Ondavo ... Niella, Arientata e "
    "Cosentina ... Torbido ... Parrutta ... Torno\u00bb, and \u00abLe portate addotte dallo schema sorgentizio sono "
    "integrate da quelle rivenienti dai pozzi: Sorgimpiano ... Monaca\u00bb. Every one of the scheme's 152,47 l/s comes "
    "from springs or wells; the bilancio table delivers {q} l/s to {name}."
)

TORBIDO_NOTES = (
    "region-wide: ATO Basilicata Piano d'Ambito 2013 scheme balances. utility-level: the scheme has no surface intake, "
    "but this is a scheme statement, not a per-comune measurement. The scheme's six comuni are exactly the six the "
    "July 2025 regional report calls the Pollino-Lagonegrese scheme (\u00abComuni serviti n. 6 ... Fonti: Sorgenti "
    "locali in quota\u00bb). Source: {pda13} ('01 - PIANO 2013-2032.pdf', pp. 57-58); {report}."
)

SINNI_EVID = (
    "The ATO's bilancio idropotabile puts {name} on the reservoir works of the Metapontino coast. The Sinni scheme "
    "\u00abprevede l\u2019adduzione dei volumi idrici provenienti dall\u2019invaso del Sinni, potabilizzati presso "
    "l\u2019impianto di potabilizzazione di Montalbano Jonico gestito da Acquedotto Lucano\u00bb, and the Pertusillo "
    "scheme treats the water of the other reservoir at Missanello. {q}; neither works has a spring or well intake."
)

SINNI_NOTES = (
    "region-wide: ATO Basilicata Piano d'Ambito 2013 scheme balances. utility-level: reservoir water only, scheme-level. "
    "The February 2026 bulletin gives the same picture for the Fascia Jonica scheme (\u00abpotabilizzatore di Montalbano "
    "Ionico ... invaso di Monte Cotugno (72%)\u00bb and \u00abMissanello ... 18%\u00bb). Sources: {pda13} "
    "('01 - PIANO 2013-2032.pdf', pp. 55-57), {dam26}."
)

MURO_EVID = (
    "Acquedotto Lucano, presenting the new Malta well, says it brings \u00abun importante miglioramento per la "
    "continuit\u00e0 dell\u2019erogazione idrica nei Comuni di Muro Lucano e Bella, grazie all\u2019adeguamento dello "
    "schema del Marmo\u00bb: \u00abDal nuovo pozzo, scavato fino ad una profondit\u00e0 di 250 metri, vengono attinti 30 "
    "litri di acqua al secondo (quasi un milione di metri cubi l\u2019anno) ... il quale si collega ... alle reti di "
    "adduzione di Muro Lucano e Bella\u00bb. The same note says the area had suffered \u00abtanto a causa dell\u2019assenza "
    "di sorgenti\u00bb, so the Marmo scheme has no spring water."
)

MURO_NOTES = (
    "utility-level: one well feeding both comuni, no per-comune share; the 30 l/s of the well are described as a "
    "supply for \u00abun\u2019area che comprende circa 10 mila abitanti\u00bb. The two comuni are in Acquedotto Lucano's "
    "Potentino operational area (EGRIB, {egrib}). Source: {malta}."
)

CENSUS_EVID = (
    "The ATO's census of the springs and wells managed by Acquedotto Lucano lists for {name} the sources {springs}, and "
    "gives {main} ({q}) as feeding {served} itself. The comune appears in none of the ATO's surface-water scheme "
    "balances (Camastra, Sinni, Pertusillo, Sele), whose 247,28 l/s of remaining supply is booked as \u00absorgenti e "
    "pozzi locali\u00bb."
)

CENSUS_NOTES = (
    "region-wide: ATO Basilicata Piano d'Ambito 2013, census of springs and wells. utility-level: the census lists the "
    "springs/wells that feed the town but is not a per-comune balance; the inference that no surface water is used "
    "rests on the comune's absence from every surface scheme of the same Piano d'Ambito. Source: {pda13} (file "
    "'02 - SORGENTI.pdf')."
)

NOT_SEARCHED_EVID = (
    "No comune-level source was opened for this comune: the three-hour box ended after the dataset and scheme pass. "
    "The region-wide sources used in this file (Acquedotto Lucano plants and press releases, the EGRIB service-area "
    "list, the July 2025 regional water-crisis report) do not name this comune."
)

NOT_SEARCHED_NOTES = "not searched (time box)"

# searched in the follow-up pass and still without a source
SEARCHED_EVID = (
    "Searched in the 2026-12-10 follow-up pass: the comune appears in none of the sources that document the region's "
    "supplies (Acquedotto Lucano pages and press releases, the EGRIB list of comuni per operational centre, the ATO's "
    "2013 scheme balances and spring/well census, the July 2025 regional report and the February 2026 district "
    "bulletin) - {reason}"
)

SEARCHED_REASON = {
    "Balvano": "the ATO's 2011 balance delivers 4,63 l/s to the comune, none of it from a surface scheme "
               "(Camastra, Sinni, Pertusillo, Sele), so the ATO books it under \u00absorgenti e pozzi locali\u00bb, "
               "but no source names the spring or well",
    "Calvello": "the ATO's 2011 balance delivers 4,61 l/s to the comune, none of it from a surface scheme, so it is "
                "booked under \u00absorgenti e pozzi locali\u00bb, but no source names the spring or well and the "
                "comune is absent from the ATO spring census",
    "Calvera": "the ATO spring census lists only springs that serve hamlets of the comune (Polisena, S. Nicola, "
               "Vallina), never the town; the 2011 balance delivers 11,16 l/s to the comune, none of it from a "
               "surface scheme, but no source names the town's own intake",
    "Carbone": "the ATO spring census lists only springs that serve hamlets of the comune (Mazzarella, Laccata, "
               "Iorio), never the town; the 2011 balance delivers 1,57 l/s to the comune, none of it from a surface "
               "scheme, but no source names the town's own intake",
    "Castelgrande": "the ATO's 2011 balance delivers 2,15 l/s to the comune, none of it from a surface scheme, so it "
                    "is booked under \u00absorgenti e pozzi locali\u00bb, but no source names the spring or well; the "
                    "ATO only notes that the Marmo and Melandro schemes of this area are old and have no springs",
    "Grumento Nova": "the ATO's 2011 balance delivers 3,88 l/s to the comune, none of it from a surface scheme, so it "
                     "is booked under \u00absorgenti e pozzi locali\u00bb, but no source names the spring or well and "
                     "the comune is absent from the ATO spring census",
    "Sant'Angelo Le Fratte": "the ATO's 2011 balance delivers 3,80 l/s to the comune, none of it from a surface "
                             "scheme, so it is booked under \u00absorgenti e pozzi locali\u00bb, but no source names "
                             "the spring or well",
    "Sarconi": "the ATO's 2011 balance delivers 2,71 l/s to the comune, none of it from a surface scheme; the spring "
               "census has a single row for the comune (Fabbricata) with no capture point, serving place or flow",
    "Savoia di Lucania": "the ATO's 2011 balance delivers 3,99 l/s to the comune, none of it from a surface scheme, "
                         "so it is booked under \u00absorgenti e pozzi locali\u00bb, but no source names the spring or "
                         "well",
    "Vietri di Potenza": "the ATO's 2011 balance delivers 8,43 l/s to the comune, none of it from a surface scheme, "
                         "so it is booked under \u00absorgenti e pozzi locali\u00bb, but no source names the spring or "
                         "well",
    "Rapolla": "the 2011 balance delivers 10,63 l/s to the comune, of which only part comes from the Vulture scheme "
               "(which the ATO says was interconnected with Rapolla's local scheme); the rest is booked under "
               "\u00absorgenti e pozzi locali\u00bb and no source names it",
    "Rapone": "the ATO's 2011 balance delivers 2,98 l/s to the comune, none of it from a surface scheme, so it is "
              "booked under \u00absorgenti e pozzi locali\u00bb, but no source names the spring or well; the comune "
              "is not one of the 13 Vulture scheme comuni, so the 86/14 share does not apply",
    "Ruvo del Monte": "the ATO's 2011 balance delivers 2,08 l/s to the comune, none of it from a surface scheme, so it "
                      "is booked under \u00absorgenti e pozzi locali\u00bb, but no source names the spring or well; "
                      "the comune is not one of the 13 Vulture scheme comuni",
}

# 2013 per-comune Frida vs surface volumes, for the ten ionic comuni (l/s)
IONIC_PDA = {
    "Senise": "48,39 l/s from the Frida springs against no surface delivery",
    "Pisticci": ("68,61 l/s from the Frida springs against 46,68 l/s from the Pertusillo and Sinni plants at "
                 "Marconia, Tinchi, Casinello and San Basilio"),
    "Craco": "4,96 l/s from the Frida springs against no surface delivery",
    "Montalbano Jonico": "36,04 l/s from the Frida springs against no surface delivery",
    "Tursi": "16,54 l/s from the Frida springs against 1,17 l/s from the Pertusillo",
    "Rotondella": "18,05 l/s from the Frida springs against 2,50 l/s from the Sinni at Rotondella lido",
    "Nova Siri": "32,04 l/s from the Frida springs against 17,25 l/s from the Sinni at Nova Siri scalo",
    "Colobraro": "8,13 l/s from the Frida springs against no surface delivery",
    "Valsinni": "10,26 l/s from the Frida springs against no surface delivery",
    "San Giorgio Lucano": "8,18 l/s from the Frida springs against no surface delivery",
}


def main():
    m = pd.read_csv(f"{BASE}/{STEM}/municipalities.csv", dtype={"LAU_ID": str})
    m = m.sort_values("POP_2021", ascending=False)
    rows = []
    for _, r in m.iterrows():
        name, lid, pop = r["LAU_NAME"], r["LAU_ID"], int(r["POP_2021"])
        row = dict(country="IT", lau_id=lid, municipality=name, population=pop,
                   current_category="", current_value_type="", found_category="",
                   confidence="", evidence="", source_name="", source_url="", year="",
                   status="no source found", notes="")
        if name in FRIDA_GROUNDWATER:
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=FRIDA_EVID.format(name=name),
                source_name="Acquedotto Lucano (press release 2019) and " + REPORT_NAME,
                source_url=FRIDA_GROUNDWATER[name], year="2025",
                notes=FRIDA_NOTES.format(report=REPORT, r2019a=R2019A),
            )
        elif name in MATERA_REPORT:
            row.update(
                found_category="Surface water", confidence="low", status="found",
                evidence=MATERA_EVID,
                source_name=REPORT_NAME,
                source_url=REPORT, year="2025",
                notes=MATERA_NOTES.format(r2019a=R2019A, report=REPORT),
            )
        elif name in VULTURE_13:
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=VULTURE_EVID,
                source_name=DAM26_NAME + "; " + PDA13_NAME,
                source_url=DAM26, year="2026",
                notes=VULTURE_NOTES.format(dam26=DAM26, pda13=PDA13, report=REPORT),
            )
        elif name in BASENTO:
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=BASENTO_EVID.format(name=name, q=BASENTO[name]),
                source_name=DAM26_NAME + "; " + PDA13_NAME,
                source_url=DAM26, year="2026",
                notes=BASENTO_NOTES.format(pda13=PDA13),
            )
        elif name in TORBIDO:
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=TORBIDO_EVID.format(name=name, q=TORBIDO[name]),
                source_name=PDA13_NAME,
                source_url=PDA13, year="2013",
                notes=TORBIDO_NOTES.format(pda13=PDA13, report=REPORT),
            )
        elif name in SINNI:
            row.update(
                found_category="Surface water", confidence="low", status="found",
                evidence=SINNI_EVID.format(name=name, q=SINNI[name]),
                source_name=PDA13_NAME,
                source_url=PDA13, year="2013",
                notes=SINNI_NOTES.format(pda13=PDA13, dam26=DAM26),
            )
        elif name in MURO_BELLA:
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=MURO_EVID,
                source_name="Acquedotto Lucano (press release 31/07/2020)",
                source_url=MALTA, year="2020",
                notes=MURO_NOTES.format(egrib=EGRIB, malta=MALTA),
            )
        elif name in CENSUS:
            springs, main, q, served = CENSUS[name]
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=CENSUS_EVID.format(name=name, springs=springs, main=main, q=q, served=served),
                source_name="EGRIB, Piano d'Ambito dell'ATO Basilicata 2013 (censimento delle sorgenti e dei pozzi)",
                source_url=PDA13, year="2013",
                notes=CENSUS_NOTES.format(pda13=PDA13),
            )
        elif name in FRIDA_PLUS_SURFACE:
            row.update(
                status="needs check",
                evidence=IONIC_EVID.format(name=name, pda_share=IONIC_PDA[name]),
                source_name=REPORT_NAME + "; " + DAM26_NAME + "; Acquedotto Lucano",
                source_url=REPORT, year="2025",
                notes=IONIC_NOTES.format(report=REPORT, dam26=DAM26, pda13=PDA13, r2019a=R2019A, alpot=ALPOT),
            )
        else:
            if name in SEARCHED_REASON:
                row.update(evidence=SEARCHED_EVID.format(reason=SEARCHED_REASON[name]),
                           notes=("searched (2026-12-10 follow-up); no source found. Not a time-box gap. "
                                  "Sources checked: {pda13}, {dam26}, {report}, {egrib}.").format(
                                      pda13=PDA13, dam26=DAM26, report=REPORT, egrib=EGRIB),
                           source_name="", source_url="", year="")
            else:
                row.update(evidence=NOT_SEARCHED_EVID, notes=NOT_SEARCHED_NOTES,
                           source_name="", source_url="", year="")
        rows.append(row)

    cols = ["country", "lau_id", "municipality", "population", "current_category",
            "current_value_type", "found_category", "confidence", "evidence",
            "source_name", "source_url", "year", "status", "notes"]
    out = pd.DataFrame(rows)[cols].sort_values("lau_id")
    out.to_csv(f"{BASE}/{STEM}.csv", index=False)
    print(f"wrote {BASE}/{STEM}.csv: {len(out)} rows")
    print(out["status"].value_counts().to_string())
    print(out.groupby("status")["population"].sum().to_string())


if __name__ == "__main__":
    main()
