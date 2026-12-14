#!/usr/bin/env python3
"""Build data/search/IT_ITF2.csv (Molise) from the evidence groups collected by hand.

    python data/search/IT_ITF2/build_it_itf2.py

Every group below is a statement taken from a page opened during the search; the
per-comune lists were transcribed from those pages. The URL of each group is the
page or PDF that carries the list.

Sources
  BROCHURE  Molise Acque, H2O vol. 2 (2010) - scheme-by-scheme description, with the
            lists "I comuni molisani serviti sono" / "I comuni serviti sono".
  STRUTTURE https://www.moliseacque.com/le-strutture - 2025 list of abstraction works:
            each spring or well field and the aqueduct it feeds.
  BULLETIN  Autorita di Bacino Distrettuale dell'Appennino Meridionale, Osservatorio
            permanente sugli utilizzi idrici, 6 October 2026 - one table per Molise
            scheme with a "COMUNI IMPATTATI" list.
  GAZZETTA  La Gazzetta del Mezzogiorno, 30 September 2024 - reproduces Molise Acque's
            urgent notice to the 41 comuni of the province of Campobasso supplied from
            the Matese springs.
  ISNEWS    isNews, 4 December 2026 - Molise Acque notice naming 12 comuni fed by the
            Molisano Sinistro.
  EGAM      EGAM, Piano d'Ambito, Relazione aggiornamento 2021 - who supplies Conca Casale.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "IT_ITF2.csv"

BROCHURE = "https://www.moliseacque.com/wp-content/uploads/2021/02/Molise-Acque-2.pdf"
STRUTTURE = "https://www.moliseacque.com/le-strutture"
BULLETIN = ("https://www.distrettoappenninomeridionale.it/wp-content/uploads/2026//10/OP/"
            "Osservatorio_2026_10_06_rev_2PC.pdf")
GAZZETTA = ("https://lagazzettadelmezzogiorno.it/news/foggia/1546415/molise-crisi-idrica-si-"
            "aggrava-verso-razionamento-acqua-in-10-comuni-del-foggiano.html")
ISNEWS = ("https://www.isnews.it/2026/12/04/lavori-sullacquedotto-molisano-sinistro-lunedi-"
          "acqua-a-singhiozzo-in-dodici-comuni")
EGAM = ("https://www.egam.it/wp-content/uploads/2023/10/"
        "0_PIANO-D-AMBITO-RELAZIONE-AGGIORNAMENTO-2021_compressed.pdf")
PRIMONUMERO = ("https://www.primonumero.it/2019/10/lacqua-delle-sorgenti-di-rio-freddo-arriva-a-"
               "termoli-giornata-storica-il-molisano-centrale-e-in-funzione/1530580752")
GRIM = "https://grimolise.it/qualita-dellacqua/"
EGAM_ALL4 = ("https://www.egam.it/wp-content/uploads/2023/10/"
             "Allegato_4_-Il-Segmento-Idrico-e-Fognario-Depurativo_.pdf")

UTIL = "utility-level: "

# --------------------------------------------------------------------------- groups
# name -> (category, confidence, evidence, source_name, url, year, status, notes)

ROWS = {}

# 1. Campate-Forme aqueduct: "I comuni molisani serviti sono" (10 names)
for n in ["Castel San Vincenzo", "Colli a Volturno", "Filignano", "Montaquila", "Pizzone",
          "Pozzilli", "Rocchetta a Volturno", "Scapoli", "Sesto Campano", "Venafro"]:
    ROWS[n] = (
        "Groundwater", "medium",
        "Molise Acque's brochure lists this comune among the ten Molise comuni served by the "
        "Campate-Forme aqueduct, which \"utilizza le sorgenti Campate e Forme e l'acqua emunta "
        "dai pozzi di Venafro\" (it uses the Campate and Forme springs and water pumped from the "
        "Venafro wells) - springs and a well field only, no surface intake. The utility's 2025 "
        "list of abstraction works again gives \"Campate, Le Forme, Pozzi Venafro (Acquedotto "
        "Campate Forme)\".",
        "ASR Molise Acque, H2O vol. 2 (2010)", BROCHURE, "2010", "found",
        UTIL + "the comune appears in the brochure's list \"I comuni molisani serviti sono\" for "
        "the Campate-Forme aqueduct; the category comes from the aqueduct's sources (springs and "
        "the Venafro well field), not from a measurement for the comune.",
    )

# 2. Alto Molise aqueduct: comuni supplied in 2000
for n in ["Agnone", "Belmonte del Sannio", "Castelverrino", "Pietrabbondante",
          "Poggio Sannita", "Vastogirardi"]:
    ROWS[n] = (
        "Groundwater", "medium",
        "The Molise Acque brochure names this comune among those supplied in 2000 by the Alto "
        "Molise aqueduct, which \"utilizza le sorgenti di Capo d'Acqua, Sant'Angelo di "
        "Vastogirardi, Fonte del Trocco di Belmonte del Sannio, Pezzella di Agnone e di "
        "Sant'Erasmo\" - springs only. The utility's 2025 page lists the same spring groups as "
        "the sources of the \"Acquedotto Alto Molise\".",
        "ASR Molise Acque, H2O vol. 2 (2010)", BROCHURE, "2010", "found",
        UTIL + "the comune is named in the brochure as a user of the Alto Molise aqueduct (2000 "
        "consumption table); the category comes from the aqueduct's springs, not from a "
        "measurement for the comune.",
    )

# 3. Bojano: its own aqueduct on the Biferno springs
ROWS["Bojano"] = (
    "Groundwater", "medium",
    "The brochure says Bojano's aqueduct \"si serve delle acque di Santa Maria dei Rivoli - "
    "Maiella, sorgenti del fiume Biferno\", the water being taken from drainage galleries at the "
    "springs (Rio Freddo, Santa Maria dei Rivoli, Pietrecadute) in the comune of Bojano. Spring "
    "water, not river water downstream.",
    "ASR Molise Acque, H2O vol. 2 (2010)", BROCHURE, "2010", "found",
    UTIL + "the brochure describes the comune's own aqueduct and its intake; it is a spring "
    "capture in the comune itself.",
)

# 4. Iseretta aqueduct: three comuni "attualmente serviti"
for n in ["Guardiaregia", "Campochiaro", "San Polo Matese"]:
    ROWS[n] = (
        "Groundwater", "medium",
        "The brochure names this comune among the three \"attualmente serviti\" by the Iseretta "
        "aqueduct, which \"utilizza le acque del gruppo sorgentizio Iseretta nel versante "
        "settentrionale di Monte Mutria, in territorio di Guardiaregia\" - a spring group, which "
        "counts as groundwater. The same comuni also appear in the list of those served by the "
        "Biferno-spring Molisano Destro.",
        "ASR Molise Acque, H2O vol. 2 (2010)", BROCHURE, "2010", "found",
        UTIL + "the comune is named as one of the three served by the Iseretta aqueduct; both "
        "the Iseretta and the Molisano Destro schemes named for it are spring-fed.",
    )

# 5. Molisano Destro: the 41 comuni of the province of Campobasso in Molise Acque's notice
DESTRO_41 = [
    "Casacalenda", "Provvidenti", "Bonefro", "Santa Croce di Magliano", "San Giuliano di Puglia",
    "Colletorto", "Montorio nei Frentani", "Montelongo", "Rotello", "Larino", "Baranello",
    "Bojano", "Busso", "Campodipietra", "Campolieto", "Castellino del Biferno", "Cercemaggiore",
    "Cercepiccola", "Ferrazzano", "Gildone", "Jelsi", "Macchia Valfortore", "Matrice",
    "Mirabello Sannitico", "Monacilioni", "Montagano", "Morrone del Sannio", "Oratino",
    "Petrella Tifernina", "Pietracatella", "Riccia", "Ripabottoni", "Ripalimosani",
    "Sant'Elia a Pianisi", "San Giovanni in Galdo", "San Giuliano del Sannio", "Sepino", "Toro",
    "Vinchiaturo", "Gambatesa", "Tufara",
]
DESTRO_41_TEXT = (
    "Molise Acque's urgent notice of 30 September 2024 to the mayors of the 41 comuni of the "
    "province of Campobasso, reported by the press, lists this comune among those it supplies "
    "from the Matese springs (\"sorgenti del Matese\"); those springs feed the Acquedotto "
    "Molisano Destro, whose intakes the utility lists as \"Gruppo Biferno (Acquedotto Molisano "
    "Destro ...)\" and \"Tammaro\", i.e. springs and well fields."
)
for n in DESTRO_41:
    ROWS[n] = (
        "Groundwater", "medium", DESTRO_41_TEXT,
        "La Gazzetta del Mezzogiorno, reporting Molise Acque's notice of 30 September 2024",
        GAZZETTA, "2024", "found",
        UTIL + "the comune is named in Molise Acque's own list of the 41 comuni it supplies from "
        "the Matese/Biferno springs; the category comes from the aqueduct's sources, not from a "
        "measurement for the comune.",
    )

# 6. Biferno spring in the October 2026 district bulletin (comuni not in the 2024 notice)
BULLETIN_BIFERNO = ["Guardialfiera", "Petacciato", "Montenero di Bisaccia",
                    "San Giacomo degli Schiavoni"]
for n in BULLETIN_BIFERNO:
    ROWS[n] = (
        "Groundwater", "medium",
        "The district water observatory's bulletin of 6 October 2026, from Molise Acque's data, "
        "lists this comune among the \"COMUNI IMPATTATI\" by \"SORGENTE BIFERNO (acquedotto "
        "molisano destro ed acquedotto molisano centrale)\"; every source the bulletin gives for "
        "the scheme is a spring or a well field (Biferno springs, Sepino springs, Pietrecadute "
        "well field).",
        "Autorita di Bacino Distrettuale dell'Appennino Meridionale, Osservatorio sulle utilizzazioni "
        "idriche (6 October 2026)", BULLETIN, "2026", "found",
        UTIL + "the comune appears in the bulletin's list of comuni affected by the Biferno "
        "spring, which feeds the Molisano Destro and Molisano Centrale schemes.",
    )

# 7. Molisano Sinistro: 30 comuni in the October 2026 bulletin
SINISTRO = [
    "Carovilli", "Chiauci", "Sessano del Molise", "Pesche", "Carpinone",
    "Pettoranello del Molise", "Castelpetroso", "Santa Maria del Molise", "Macchiagodena",
    "Cantalupo nel Sannio", "Roccamandolfi", "San Massimo", "Spinete", "Colle d'Anchise",
    "Sant'Elena Sannita", "Frosolone", "Molise", "Torella del Sannio", "Castropignano",
    "Casalciprano", "Bagnoli del Trigno", "Duronia", "Pietracupa", "Fossalto", "Salcito",
    "Trivento", "Sant'Angelo Limosano", "Limosano", "San Biase",
]
SINISTRO_TEXT = (
    "The district water observatory's bulletin of 6 October 2026 gives this comune in the "
    "\"COMUNI IMPATTATI\" list of the Acquedotto Molisano Sinistro, whose sources the same table "
    "gives as \"SORGENTE S. ONOFRIO, SORGENTE SAN MAURO, POZZI PINCIO, POZZI SESSANO DEL M., "
    "POZZI SANTA MARIA DEL MOLISE\" - springs and well fields only. Molise Acque's own list of "
    "works classes these intakes as \"fonte sorgivo localizzato\" and \"pozzi\"."
)
for n in SINISTRO:
    ROWS[n] = (
        "Groundwater", "medium", SINISTRO_TEXT,
        "Autorita di Bacino Distrettuale dell'Appennino Meridionale, Osservatorio sulle utilizzazioni "
        "idriche (6 October 2026)", BULLETIN, "2026", "found",
        UTIL + "the comune is named in the bulletin as affected by the Molisano Sinistro, whose "
        "sources are the Trigno-side springs and wells; no per-comune measurement exists.",
    )

# 8. Molisano Sinistro: the 12 comuni in Molise Acque's notice of 4 December 2026
for n in ["Lucito", "Roccavivara", "Civitacampomarano", "Castelmauro", "Acquaviva Collecroce",
          "San Felice del Molise", "Montefalcone nel Sannio", "Palata"]:
    ROWS[n] = (
        "Groundwater", "medium",
        "Molise Acque's notice of 4 December 2026, reported by isNews, names this comune among "
        "the twelve whose supply is cut when a main of the \"schema acquedottistico Molisano "
        "Sinistro\" is repaired; the acqueduct draws on the Trigno-side springs of Sant'Onofrio, "
        "San Mauro and Santa Maria del Molise and on the Pincio, Sessano and Colle dell'Orso well "
        "fields.",
        "isNews, reporting Molise Acque's notice of 4 December 2026", ISNEWS, "2026", "found",
        UTIL + "the comune is named in Molise Acque's list of comuni fed by the Molisano Sinistro; "
        "the category comes from the scheme's springs and well fields.",
    )

# 9. Basso Molise: the Molisano Centrale replaced the Liscione supply, comune by comune
#    The 2010 brochure gives the scheme the Liscione reservoir; the 2021 Piano d'Ambito calls
#    that supply "in via di dismissione"; in October 2019 the spring water reached the coast and
#    the district bulletin of October 2026 states that the Basso Molise is now fed almost
#    completely by the Matese springs.
CENTRALE_100 = (
    "Primonumero, reporting Molise Acque's notice of 19 October 2019", PRIMONUMERO, "2019",
)
CENTRALE_100_TEXT = (
    "The press account of the commissioning of the Acquedotto Molisano Centrale, quoting the "
    "president of Molise Acque, says this comune is now fed by the Biferno springs of Rio Freddo: "
    "\"Da ieri i due comuni costieri sono riforniti al 100% dalle sorgenti di Rio Freddo\", and "
    "that the scheme \"rifornisce il 100% del totale di approvvigionamento idrico. Come dire: "
    "l'acqua della diga non entra nemmeno per una piccola percentuale nelle condotte\" (the dam's "
    "water no longer enters the pipes, not even for a small percentage). The district water "
    "observatory's bulletin of 6 October 2026 lists the same comune among the \"COMUNI IMPATTATI\" "
    "by \"SORGENTE BIFERNO (acquedotto molisano destro ed acquedotto molisano centrale)\"."
)
for n in ["Termoli", "Campomarino"]:
    ROWS[n] = (
        "Groundwater", "medium", CENTRALE_100_TEXT,
        CENTRALE_100[0], CENTRALE_100[1], CENTRALE_100[2], "found",
        UTIL + "the comune is named by Molise Acque's own president as one of the two coastal "
        "comuni supplied 100% from the Rio Freddo springs; corroborated by the October 2026 "
        "bulletin of the district authority (dataset 6 in this README), which lists the same "
        "comune under the Biferno spring scheme.",
    )

CENTRALE_TEXT = (
    "The press account of the commissioning of the Acquedotto Molisano Centrale, quoting the "
    "president of Molise Acque, names this comune among those already reached by the Biferno "
    "spring water: \"Dopo i comuni di Larino, Guardialfiera, Ururi, San Martino in Pensilis e "
    "Portocannone, l'acqua di sorgente arriva anche a Campomarino e Termoli.\" The scheme takes "
    "\"le acque di Santa Maria dei Rivoli - Maiella, sorgenti del fiume Biferno\" through drainage "
    "galleries and wells at the springs. The district water observatory's bulletin of 6 October "
    "2026 lists the same comune among the \"COMUNI IMPATTATI\" by \"SORGENTE BIFERNO (acquedotto "
    "molisano destro ed acquedotto molisano centrale)\"."
)
for n in ["Larino", "Portocannone", "San Martino in Pensilis", "Ururi"]:
    ROWS[n] = (
        "Groundwater", "medium", CENTRALE_TEXT,
        "Primonumero, reporting Molise Acque's notice of 19 October 2019", PRIMONUMERO, "2019",
        "found",
        UTIL + "the comune is named by Molise Acque's president among those already supplied by "
        "the spring-fed Acquedotto Molisano Centrale; the 2010 brochure had placed it on the "
        "Liscione reservoir supply, which the 2021 Piano d'Ambito describes as \"in via di "
        "dismissione a seguito dell'entrata in servizio dell'Acquedotto Molisano Centrale\".",
    )

ROWS["Guglionesi"] = (
    "Groundwater", "low",
    "Guglionesi was the next comune to be switched to the Biferno springs when the Acquedotto "
    "Molisano Centrale reached the coast: \"Dopo Termoli i prossimi Comuni che saranno riforniti "
    "dal Matese dovrebbero essere Guglionesi e San Giacomo degli Schiavoni.\" The district water "
    "observatory's bulletin of 6 October 2026 then states that \"Grazie alla portata attualmente "
    "disponibile alla sorgente, oltre all'Acquedotto Molisano Destro, anche il Basso Molise e "
    "alimentato quasi completamente dalle sorgenti del Matese\", and lists Guglionesi among the "
    "\"COMUNI IMPATTATI\" by the Biferno spring. The 2010 brochure had it on the Liscione scheme "
    "with an integration from the Molisano Sinistro.",
    "Primonumero, reporting Molise Acque's notice of 19 October 2019", PRIMONUMERO, "2019",
    "found",
    "utility-level: no statement names Guglionesi as already switched when the Molisano Centrale "
    "was commissioned in 2019 (it is named as the next comune), so the category rests on the "
    "October 2026 statement that the Basso Molise is now fed \"quasi completamente\" by the Matese "
    "springs; the residual share is not published.",
)

# 10. Local aqueduct fed by a named spring (spring/well field named for the comune's own scheme)
LOCAL_SPRING = {
    "Busso": ("Santa Maria in Valle", "Busso"),
    "Cerro al Volturno": ("Fonte Acquara", "Cerro al Volturno"),
    "Miranda": ("La Noce", "Miranda"),
    "Montenero Val Cocchiara": ("Tasseta", "Montenero Val Cocchiara"),
    "Pescopennataro": ("Fonte degli Angeli", "Pescopennataro"),
    "Rionero Sannitico": ("Sant'Angelo, Fonte Viva", "Rionero Sannitico"),
}
for n, (spring, aq) in LOCAL_SPRING.items():
    ROWS[n] = (
        "Groundwater", "medium",
        "Molise Acque's list of abstraction works gives the intake that feeds this comune's own "
        "aqueduct: \"%s (Acquedotto di %s)\", under the heading that says the region's supply "
        "\"e sostenuta da captazioni di sorgenti e pozzi\" (springs and well fields). The intake "
        "is a spring, which counts as groundwater." % (spring, aq),
        "ASR Molise Acque, Le strutture (list of abstraction works)", STRUTTURE, "undated",
        "found",
        UTIL + "the utility's own list names the spring that feeds the comune's local aqueduct.",
    )

# 11. Local aqueduct listed by name only - type not stated for the single intake
for n in ["Capracotta", "Castel del Giudice", "Castelpizzuto", "Forlì del Sannio", "Fornelli",
          "Isernia", "Longano", "Macchia d'Isernia", "Monteroduni", "Roccasicura",
          "Sant'Agapito", "Sant'Angelo del Pesco", "San Pietro Avellana", "Acquaviva d'Isernia"]:
    ROWS[n] = (
        "Groundwater", "low",
        "Molise Acque's list of the regional \"acquedotti locali\" includes an aqueduct named "
        "after this comune (e.g. \"Acquedotto di Isernia\", \"Acquedotto di Capracotta\"), and the "
        "same page states that the region's supply \"e sostenuta da captazioni di sorgenti e "
        "pozzi\", adding that over 100 further springs and wells feed municipal aqueducts. The "
        "list does not give the type of this comune's intake individually.",
        "ASR Molise Acque, Le strutture (list of abstraction works)", STRUTTURE, "undated",
        "found",
        UTIL + "the comune's local aqueduct is named by the utility but its intake type is not "
        "given for the individual work; the category is the utility's general statement that all "
        "its schemes are fed by springs and wells.",
    )

# 12. Conca Casale - served by a Lazio operator whose own bilancio idrico has no surface water
ROWS["Conca Casale"] = (
    "Groundwater", "low",
    "The Molise Piano d'Ambito states that outside ASR Molise Acque \"Acea ATO 5, che opera "
    "prevalentemente nella provincia di Frosinone e fornisce l'acqua al Comune di Conca Casale\" "
    "- the comune buys its water from the Lazio operator. Acea Ato 5's own bilancio idrico for "
    "2025 gives its abstraction as \"Da pozzi 61.851,44 ML ... Da sorgenti 28.752,88 ML ... "
    "Acqua prelevata da altri sistemi di acquedotto 12.152,53 ML\" with \"Superficiale -\" (no "
    "surface water at all), and describes its works as \"80 fonti di approvvigionamento, di cui "
    "75 attive, distinte tra pozzi, campi pozzi e sorgenti\".",
    "EGAM, Piano d'Ambito del Servizio Idrico Integrato, Relazione (aggiornamento 2021); "
    "Acea Ato 5, Relazione di Sostenibilita 2025", EGAM,
    "2021", "found",
    "utility-level: the supplier is named for the comune, and the supplier's own balance shows "
    "wells and springs only (surface water reported as \"-\"), but no per-comune statement exists "
    "and 12% of its water is bought from other acqueducts. The balance is on "
    "https://www.aceaato5.it/content/dam/acea-ato5/pdf/chi-siamo/2025/"
    "relazione-sostenibilita-acea-ato-5-2025.pdf.",
)

# 13. Comuni supplied by GRIM, whose own statement is springs and wells only
#     GRIM (the in-house operator of the single Molise ambit since 1 July 2022) states on its
#     quality page that it draws the drinking water "direttamente dalle sorgenti naturali e da
#     pozzi"; ARPA Molise's PTA adds that the region's only surface source is the Liscione
#     reservoir, now replaced on the coast by the Molisano Centrale. Each comune below is named
#     in a GRIM notice addressed to its users.
GRIM_TEXT = (
    "GRIM S.c.a.r.l., the in-house operator of the single Molise water ambit since 2022, states "
    "on its water-quality page that \"La Grim scarl preleva la risorsa idropotabile direttamente "
    "dalle sorgenti naturali e da pozzi, appartenenti all'Ambito Territoriale\" (it draws the "
    "drinking water directly from natural springs and from wells of the ambit). ARPA Molise's "
    "water plan adds that \"le acque superficiali attualmente utilizzate a tale scopo sono solo "
    "quelle dell'invaso del Liscione, mentre le altre acque impiegate a scopo potabile vengono "
    "derivate tramite pozzi e sorgenti\" - the Liscione reservoir is the region's only surface "
    "drinking-water source, and it fed the coastal Basso Molise scheme. This comune is named "
    "among the users GRIM serves: \"Si informano i gentili utenti dei Comuni di: ... "
    "CASTELBOTTACCIO ... MONTEMITRO ... PESCOLANCIANO ... TAVENNA ... che a partire da giovedì 8 "
    "ottobre 2026 la GRIM ... procederà con le letture dei contatori\"."
)
GRIM_COMUNI = ["Castelbottaccio", "Montemitro", "Pescolanciano", "Tavenna"]
for n in GRIM_COMUNI:
    ROWS[n] = (
        "Groundwater", "low", GRIM_TEXT,
        "GRIM S.c.a.r.l., Qualita dell'acqua (operator statement); GRIM, notice of 6 October 2026",
        GRIM, "2026", "found",
        "utility-level: the operator states that the water it distributes is drawn only from "
        "springs and wells, and this comune is named among its users in the notice of 6 October "
        "2026 (https://grimolise.it/grim-scarl-660/); no per-comune statement and no share. The "
        "regional PTA sentence quoted in the evidence is from ARPA Molise, PTA R6 (2016), "
        "https://www.arpamolise2.it/pianiacquemolise/pta/pdf/relazioni/R6.pdf.",
    )

GRIM_TEXT_2 = (
    "GRIM S.c.a.r.l., the in-house operator of the single Molise water ambit since 2022, states "
    "on its water-quality page that \"La Grim scarl preleva la risorsa idropotabile direttamente "
    "dalle sorgenti naturali e da pozzi, appartenenti all'Ambito Territoriale\" (it draws the "
    "drinking water directly from natural springs and from wells of the ambit). ARPA Molise's "
    "water plan adds that \"le acque superficiali attualmente utilizzate a tale scopo sono solo "
    "quelle dell'invaso del Liscione, mentre le altre acque impiegate a scopo potabile vengono "
    "derivate tramite pozzi e sorgenti\" - the Liscione reservoir is the region's only surface "
    "drinking-water source, and it fed the coastal Basso Molise scheme. This comune is named in "
    "the billing notice GRIM addressed to its users: \"Avviso fatturazione utenze Comuni di ... "
    "Lucito, Lupara, Macchia di Isernia ... Mafalda ... Montecilfone ...\"."
)
for n in ["Lupara", "Mafalda", "Montecilfone"]:
    ROWS[n] = (
        "Groundwater", "low", GRIM_TEXT_2,
        "GRIM S.c.a.r.l., Qualita dell'acqua (operator statement); GRIM, billing notice of 3 November 2026",
        GRIM, "2026", "found",
        "utility-level: the operator states that the water it distributes is drawn only from "
        "springs and wells, and this comune is named among its users in the billing notice of "
        "3 November 2026 (https://grimolise.it/grim-scarl-712/); no per-comune statement and no "
        "share. The regional PTA sentence quoted in the evidence is from ARPA Molise, PTA R6 "
        "(2016), https://www.arpamolise2.it/pianiacquemolise/pta/pdf/relazioni/R6.pdf.",
    )

# Civitanova del Sannio: the comune's own derivation is a spring derivation only
ROWS["Civitanova del Sannio"] = (
    "Groundwater", "low",
    "The Molise Piano d'Ambito's census of the drinking-water derivations gives this comune, as "
    "operator of its own works, a \"Volume derivabile da sorgenti\" of 597,144 m3/year and a "
    "\"Volume derivabile Totale\" of the same 597,144 m3/year, i.e. its derivations are all "
    "springs and it declares no well field. The same plan's spring census records no ASR Molise "
    "Acque spring here, while its well-field list places the \"Pozzi del Pincio\" of the "
    "Acquedotto Molisano Sinistro in this comune.",
    "EGAM, Piano d'Ambito del Servizio Idrico Integrato, Allegato 4 (Tabella 2) e Allegato 6",
    EGAM_ALL4, "2021", "found",
    "derivation-level: the table describes the type of the works the comune itself holds "
    "(springs only, 597,144 m3/year), not a measured share at the tap; the Pincio well field that "
    "feeds the Molisano Sinistro also stands in the comune.",
)

# 14. Comuni with no statement found inside the time box
UNTAGGED = []
for n in UNTAGGED:
    ROWS[n] = ("", "", "", "", "", "", "no source found", "not searched (time box)")

# ------------------------------------------------------------------------- overrides
# Comuni that appear both in the Molisano Destro list and in a scheme of their own:
# keep the more specific statement, naming the other one in the notes.
def override(name, cat, conf, ev, sname, url, year, status, notes):
    ROWS[name] = (cat, conf, ev, sname, url, year, status, notes)

override(
    "Campobasso", "Groundwater", "medium",
    "The Molise Acque brochure says the Acquedotto Molisano Destro, fed from the Biferno springs "
    "at Rio Freddo and Santa Maria dei Rivoli and from the Tammaro springs at Sepino, is the "
    "regional capital's supply: \"Circa il 60% delle risorse idriche dell'acquedotto alimenta il "
    "comune di Campobasso, che pertanto condiziona l'alimentazione degli altri comuni del "
    "sistema\" (about 60% of the aqueduct's water goes to Campobasso).",
    "ASR Molise Acque, H2O vol. 2 (2010)", BROCHURE, "2010", "found",
    UTIL + "the brochure names the comune as the main user of the spring-fed Molisano Destro.",
)
override(
    "Bojano", "Groundwater", "medium",
    "The brochure says Bojano's aqueduct \"si serve delle acque di Santa Maria dei Rivoli - "
    "Maiella, sorgenti del fiume Biferno\", the water being taken from drainage galleries at the "
    "springs (Rio Freddo, Santa Maria dei Rivoli, Pietrecadute) in the comune of Bojano. Spring "
    "water, not river water downstream.",
    "ASR Molise Acque, H2O vol. 2 (2010)", BROCHURE, "2010", "found",
    UTIL + "the brochure describes the comune's own aqueduct and its spring intake; Bojano is "
    "also in Molise Acque's list of the 41 comuni supplied from the Matese springs, so both "
    "statements point to groundwater.",
)
for n in ["Guardiaregia", "Campochiaro", "San Polo Matese"]:
    override(
        n, "Groundwater", "medium",
        "The brochure names this comune among the three \"attualmente serviti\" by the Iseretta "
        "aqueduct, which \"utilizza le acque del gruppo sorgentizio Iseretta nel versante "
        "settentrionale di Monte Mutria, in territorio di Guardiaregia\" - a spring group, which "
        "counts as groundwater. The same comune also appears in Molise Acque's list of the 41 "
        "comuni supplied from the Matese/Biferno springs.",
        "ASR Molise Acque, H2O vol. 2 (2010)", BROCHURE, "2010", "found",
        UTIL + "the comune is named as served by the Iseretta spring aqueduct; both that scheme "
        "and the Molisano Destro are spring-fed.",
    )
override(
    "Busso", "Groundwater", "medium",
    "Molise Acque's list of abstraction works gives the intakes that feed this comune's local "
    "aqueduct: \"Santa Maria in Valle, Acqua Alta (Acquedotto di Busso)\", under the heading that "
    "says the region's supply \"e sostenuta da captazioni di sorgenti e pozzi\". The comune is "
    "also in the list of the 41 supplied from the Matese springs.",
    "ASR Molise Acque, Le strutture (list of abstraction works)", STRUTTURE, "undated", "found",
    UTIL + "the utility's own list names the two springs that feed the comune's local aqueduct.",
)
override(
    "Rotello", "Groundwater", "medium",
    "Molise Acque's urgent notice of 30 September 2024, reported by the press, lists this comune "
    "among the 41 of the province of Campobasso supplied from the Matese springs, which feed the "
    "Acquedotto Molisano Destro. The utility's list of works gives \"Fontanile (Acquedotto di "
    "Rotello)\" as the spring of the comune's local aqueduct as well.",
    "La Gazzetta del Mezzogiorno, reporting Molise Acque's notice of 30 September 2024",
    GAZZETTA, "2024", "found",
    UTIL + "the comune is named in Molise Acque's list of comuni supplied from the Matese "
    "springs; its own local aqueduct is spring-fed too.",
)



def main():
    muns = list(csv.DictReader(open(BASE / "municipalities.csv", encoding="utf-8")))
    muns.sort(key=lambda r: -float(r["POP_2021"] or 0))
    written = set()
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["country", "lau_id", "municipality", "population", "current_category",
                    "current_value_type", "found_category", "confidence", "evidence",
                    "source_name", "source_url", "year", "status", "notes",
                    "water_body", "water_body_lat", "water_body_lon"])
        for r in muns:
            name = r["LAU_NAME"]
            if name not in ROWS:
                ROWS[name] = ("", "", "", "", "", "", "no source found",
                              "not searched (time box)")
                print("unassigned ->", name)
            cat, conf, ev, sname, url, year, status, notes = ROWS[name]
            written.add(name)
            w.writerow(["IT", r["LAU_ID"], name, int(float(r["POP_2021"])), "", "", cat, conf,
                        ev, sname, url, year, status, notes, "", "", ""])
    print("rows", len(written), "of", len(muns))
    extra = set(ROWS) - {r["LAU_NAME"] for r in muns}
    if extra:
        print("WARNING names not in the LAU list:", sorted(extra))


if __name__ == "__main__":
    main()
