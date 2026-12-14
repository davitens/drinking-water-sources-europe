#!/usr/bin/env python3
"""Build data/search/IT_ITF1.csv (Abruzzo, NUTS 2 ITF1) — drinking-water source per comune.

Inputs
  data/search/IT_ITF1/municipalities.csv   GISCO LAU 2021 comuni (province prefixes 066-069)
  data/search/IT_ITF1/gestori.json         comuni per water utility, transcribed from
                                           ERSI, Relazione sullo stato del SII 2025, Tabella 2

Evidence documents (all opened and read):
  AUBAC  Regione Abruzzo, Dipartimento Territorio-Ambiente, "Rapporto sulla situazione idrica
         (Aggiornamento 28 maggio 2026)", Osservatorio permanente sugli utilizzi delle risorse
         idriche del Distretto dell'Appennino Centrale.
         https://cms.aubac.it/sites/default/files/2026-05/Contributo_Abruzzo_28_05_2026.pdf
  ERSI   Relazione sullo stato del Servizio Idrico Integrato - Anno 2025, Tabella 2
         https://www.ersi-abruzzo.it/ERSI/wp-content/uploads/2025/12/4583-2025-Relazione_SII_2025.pdf
  ACA    "ACA Spa: elenco impianti e fonti di approvvigionamento" (Allegato A, tender attachment)
         https://acapescara.traspare.com/fs_public_action?do=download_anac_tender_attachment&id=13220
  RUZZO  https://www.ruzzo.it/servizi/fonti-di-approvvigionamento/26-26.html
  SASI   https://sasispa.it/acquedotto/

Only springs, well fields and (for Ruzzo) a river-water potabilisation plant appear as supplied
sources; see IT_ITF1_README.md for the derivation and the caveats.
"""
import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "IT_ITF1.csv"

AUBAC = ("https://cms.aubac.it/sites/default/files/2026-05/"
         "Contributo_Abruzzo_28_05_2026.pdf")
ERSI = ("https://www.ersi-abruzzo.it/ERSI/wp-content/uploads/2025/12/"
        "4583-2025-Relazione_SII_2025.pdf")
ACA = ("https://acapescara.traspare.com/fs_public_action"
       "?do=download_anac_tender_attachment&id=13220")
RUZZO = "https://www.ruzzo.it/servizi/fonti-di-approvvigionamento/26-26.html"
SASI = "https://sasispa.it/acquedotto/"

AUBAC_NAME = ("Regione Abruzzo, Rapporto sulla situazione idrica, "
              "Osservatorio Distretto Appennino Centrale (28 May 2026)")
ERSI_NAME = "ERSI Abruzzo, Relazione sullo stato del Servizio Idrico Integrato 2025"

COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes"]

# ---------------------------------------------------------------- utility defaults
# One row per utility: the statement that types the water it distributes.
UTIL = {
    "GSA": dict(
        name="Regione Abruzzo (water report) + Gran Sasso Acqua S.p.A.",
        url=AUBAC, year="2026",
        ev=("Gran Sasso Acqua S.p.A. manages the water service of this comune (ERSI lists it in "
            "the ex ATO 1 Aquilano). The regional water report gives the sub-ambito's main "
            "sources: 'LE SORGENTI PRINCIPALI DI APPROVVIGIONAMENTO sono: Sorgente del Gran Sasso; "
            "Sorgente di Chiarino; Pozzi di Acqua Oria' - two springs and a well field, no river or "
            "reservoir intake."),
        note=("utility-level: the comune is in Gran Sasso Acqua's perimeter (ERSI, Relazione SII "
              "2025, Tabella 2); the category comes from the sub-ambito's list of sources, not "
              "from a measurement for the comune.")),
    "CAM": dict(
        name="Regione Abruzzo (water report) + Consorzio Acquedottistico Marsicano",
        url=AUBAC, year="2026",
        ev=("The Consorzio Acquedottistico Marsicano (CAM) supplies this comune (ERSI lists it in "
            "the ex ATO 2 Marsicano). The regional water report lists every source of the "
            "sub-ambito as a spring (Liri, Verrecchie, Rio Sonno, Pantaneccia, Tassi, Pulciara, "
            "Ferriera, SS. Martiri, S. Eugenia-Formarotta) or a well field (Rio Pago, Trasacco, "
            "Balzone, Monte Cervaro); no surface-water intake appears."),
        note=("utility-level: the comune is in CAM's perimeter (ERSI, Relazione SII 2025, "
              "Tabella 2); the category comes from the sub-ambito's list of sources.")),
    "SACA": dict(
        name="Regione Abruzzo (water report) + Servizi Ambientali Centro Abruzzo S.p.A.",
        url=AUBAC, year="2026",
        ev=("Servizi Ambientali Centro Abruzzo S.p.A. (SACA) supplies this comune (ERSI lists it in "
            "the ex ATO 3 Peligno Alto Sangro). The regional water report lists the sub-ambito's "
            "sources: the Gizio, Capodacqua-Le Prata, Lami, Fonte Maiure and Rio Torto springs, the "
            "Gizio, Prati Cardillo-Santa Liberata and Gessaro-Colli Bassi well fields - springs and "
            "wells only."),
        note=("utility-level: the comune is in SACA's perimeter (ERSI, Relazione SII 2025, "
              "Tabella 2); the category comes from the sub-ambito's list of sources.")),
    "ACA": dict(
        name="ACA S.p.A., Elenco impianti e fonti di approvvigionamento",
        url=ACA, year="undated",
        ev=("ACA's own register of its abstraction works ('Elenco impianti e fonti di "
            "approvvigionamento') classifies every intake as 'Sorgente' (spring) or 'Pozzi' "
            "(wells): the Giardino spring at Popoli (1,155 l/s), the S. Rocco well field at Bussi "
            "sul Tirino (558 l/s), the Val di Foro spring at Pretoro (548 l/s). No river, lake or "
            "reservoir intake appears in the register."),
        note=("utility-level: the comune is in ACA's perimeter (ERSI, Relazione SII 2025, "
              "Tabella 2); the register lists the sources and their volume, not the share "
              "delivered to each comune.")),
    "Ruzzo Reti": dict(
        name="Ruzzo Reti S.p.A., Fonti di approvvigionamento",
        url=RUZZO, year="2026",
        ev=("Ruzzo Reti supplies this comune (it is one of the 39 comuni listed by the utility and "
            "by ERSI for the ex ATO 5 Teramano). The utility says 'la quasi totalità dei volumi in "
            "distribuzione nella rete viene derivata dall'acquifero carbonatico del Massiccio del "
            "Gran Sasso (sorgente Traforo del Gran Sasso, gruppo sorgentizio storico del Ruzzo "
            "Fossaceca-Mescatore e sorgenti delle Vacelliere), mentre la restante parte è "
            "costituita da sorgenti minori' - almost all of the volume is spring water."),
        note=("utility-level: the comune is in Ruzzo Reti's perimeter "
              "(https://www.ruzzo.it/i-comuni/33.html and ERSI, Relazione SII 2025, Tabella 2: "
              "https://www.ersi-abruzzo.it/ERSI/wp-content/uploads/2025/12/"
              "4583-2025-Relazione_SII_2025.pdf); spring water is the bulk of the volume, but no "
              "per-comune share is published.")),
    "SASI": dict(
        name="SASI S.p.A., Acquedotto",
        url=SASI, year="undated",
        ev=("SASI supplies this comune (ERSI lists it in the ex ATO 6 Chietino). The utility says it "
            "draws the water 'direttamente dalle sorgenti naturali e da pozzi' and that 'le "
            "principali fonti di approvvigionamento sono opere di captazione di sorgenti in galleria "
            "e, in misura molto ridotta, pozzi e impianti che utilizzano acque superficiali' - "
            "springs, with surface water only to a very limited extent."),
        note=("utility-level: the comune is in SASI's perimeter (ERSI, Relazione SII 2025, "
              "Tabella 2, and the utility's comuni list); the split is qualitative only. The "
              "sentence on springs and wells is on https://sasispa.it/qualita-dellacqua/ .")),
}

# ---------------------------------------------------------------- per-comune overrides
# (status, category, confidence, evidence, source_name, source_url, year, notes)
O = {}

AQ_DISTRICT = ["L'Aquila", "Ocre", "Poggio Picenze", "Barisciano",
               "San Demetrio ne' Vestini", "Sant'Eusanio Forconese", "Fossa",
               "Villa Sant'Angelo", "Prata d'Ansidonia", "San Pio delle Camere",
               "Santo Stefano di Sessanio", "Caporciano", "Navelli", "Collepietro",
               "San Benedetto in Perillis", "Carapelle Calvisio",
               "Castelvecchio Calvisio", "Ofena", "Fagnano Alto", "Fontecchio",
               "Tione degli Abruzzi", "Acciano"]
for c in AQ_DISTRICT:
    O[c] = dict(
        cat="Groundwater", conf="medium", url=AUBAC, year="2026",
        name="Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)",
        ev=("The regional water report lists this comune among those of the L'Aquila district, "
            "which 'è alimentato principalmente dalla Sorgente del Gran Sasso e acquedotto "
            "omonimo', integrated for L'Aquila by local springs (Pile, S. Giuliano, Filetto, Fonte "
            "Bernardo) and the Acqua Oria well field. Every source it names is a spring or a well "
            "field."),
        note=("supply-system level: the comune appears in the report's table of comuni and "
              "population served by the L'Aquila district (ex ATO 1 Aquilano, GSA); the category "
              "comes from the district's sources, not from a measurement for the comune."))

O["Villa Santa Lucia degli Abruzzi"] = dict(
    cat="Groundwater", conf="medium", url=AUBAC, year="2026",
    name="Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)",
    ev=("'Il Comune di VILLA S.LUCIA e le frazioni di S. Panfilo e S. Martino del Comune di Ocre, "
        "sono alimentati esclusivamente da piccole Sorgenti Locali' - supplied only by small local "
        "springs."),
    note="supply-system level: per-comune statement in the regional water report.")

CHIARINO = {
    "Scoppito": "the report lists the comune among the centres fed by the Chiarino aqueduct, "
                "'Integrazione dal campo pozzi di Acqua Oria'",
    "Tornimparte": "the report lists the comune among the centres fed by the Chiarino aqueduct, "
                   "'Integrazione dal campo pozzi di Acqua Oria'",
    "Lucoli": "the report says 'Il Comune di Lucoli è alimentato dalla sorgente di Chiarino "
              "integrata da sorgenti locali' (Fonte Fischetti, Fonte Maggiore, Terra Ratino)",
}
for c, s in CHIARINO.items():
    O[c] = dict(
        cat="Groundwater", conf="medium", url=AUBAC, year="2026",
        name="Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)",
        ev=("Under 'Sorgente di Chiarino - centri alimentati', " + s +
            ". The Chiarino spring and the Acqua Oria wells are both groundwater."),
        note="supply-system level: per-comune statement in the regional water report.")

O["Pizzoli"] = dict(
    cat="Groundwater", conf="medium", url=AUBAC, year="2026",
    name="Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)",
    ev=("'Il Comune di Pizzoli è alimentato da sorgenti locali e pozzi', with integration from the "
        "Chiarino aqueduct - local springs and wells."),
    note="supply-system level: per-comune statement in the regional water report.")

O["Rocca di Cambio"] = dict(
    cat="Groundwater", conf="medium", url=AUBAC, year="2026",
    name="Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)",
    ev=("'Il Comune di Rocca di Cambio alimentato soltanto da sorgenti Locali' - local springs "
        "only (Altopiano delle Rocche district)."),
    note="supply-system level: per-comune statement in the regional water report.")

O["Rocca di Mezzo"] = dict(
    cat="Groundwater", conf="medium", url=AUBAC, year="2026",
    name="Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)",
    ev=("'Il Comune di Rocca di Mezzo alimentato da: Acqua acquistata dal CAM; Sorgenti locali.' "
        "The purchased CAM water comes from springs and well fields (Liri, Verrecchie, Rio Sonno, "
        "Rio Pago), so all named sources are groundwater."),
    note="supply-system level: per-comune statement in the regional water report.")

for c, who in [("Montereale", "Montereale"), ("Cagnano Amiterno", "Cagnano Amiterno")]:
    O[c] = dict(
        cat="", conf="low", url=AUBAC, year="2026", status="needs check",
        name="Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)",
        ev=("'Il Comune di %s è alimentato dall'acqua acquistata dalla Regione Lazio Ex CITT "
            "integrata da sorgenti e pozzi locali' - the bulk water bought from Lazio is "
            "integrated by local springs and wells, but the report does not say what the purchased "
            "water is (surface or groundwater)." % who),
        note=("the comune is in GSA's perimeter (ERSI, Tabella 2) but no category is claimed: the "
              "main component of its supply is water bought from outside the region, of unstated "
              "type."))

# --- Marsicano: comuni named in the report, with the aqueduct that serves them
MARS = {
    "Castellafiume": "the Liri and Verrecchie aqueducts (also the lower part of the comune on the Rio Sonno aqueduct)",
    "Cappadocia": "the Liri aqueduct",
    "Tagliacozzo": "the Liri aqueduct",
    "Sante Marie": "the Liri aqueduct",
    "Carsoli": "the Liri aqueduct",
    "Oricola": "the Liri aqueduct",
    "Pereto": "the Liri aqueduct",
    "Rocca di Botte": "the Liri aqueduct",
    "Scurcola Marsicana": "the Rio Sonno aqueduct",
    "Magliano de' Marsi": "the Rio Sonno aqueduct (and, for the Rosciolo frazione, the S. Eugenia-Formarotta aqueduct)",
    "Trasacco": "the Trasacco well-field aqueduct",
    "Collelongo": "the Trasacco well-field aqueduct",
    "Luco dei Marsi": "the Trasacco well-field aqueduct",
    "Morino": "the Pantaneccia spring aqueduct",
    "Civita d'Antino": "the Pantaneccia spring aqueduct",
    "San Vincenzo Valle Roveto": "the Pantaneccia spring aqueduct",
    "Balsorano": "the Pantaneccia spring aqueduct",
    "Bisegna": "the Pulciara and Ferriera spring aqueducts",
    "Ortona dei Marsi": "the Pulciara and Ferriera spring aqueducts",
    "Pescina": "the Pulciara and Ferriera spring aqueducts",
    "San Benedetto dei Marsi": "the Pulciara and Ferriera spring aqueducts",
    "Gioia dei Marsi": "the Pulciara and Ferriera spring aqueducts",
    "Collarmele": "the Pulciara and Ferriera spring aqueducts",
    "Aielli": "the Pulciara and Ferriera spring aqueducts",
    "Cerchio": "the Pulciara and Ferriera spring aqueducts",
    "Celano": "the S.S. Martiri spring aqueduct (and the Rio Pago well field for the Casal Martino frazione)",
    "Massa d'Albe": "the S. Eugenia-Formarotta spring aqueduct (with integration from the Rio Pago well field)",
    "Ovindoli": "the Rio Pago well-field aqueduct (and the S. Eugenia spring for the Santa Iona frazione)",
    "Avezzano": "the Rio Sonno spring aqueduct, the Trasacco and Balzone well fields, the Tassi spring and the Rio Pago well field",
    "Capistrello": "the Rio Sonno spring aqueduct and the Tassi spring",
}
for c, s in MARS.items():
    O[c] = dict(
        cat="Groundwater", conf="medium", url=AUBAC, year="2026",
        name="Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)",
        ev=("The regional water report lists this comune among those served by %s, and states that "
            "the aqueduct is fed by the like-named spring or well field ('COMUNI SERVITI'). Springs "
            "and well fields only; no surface-water intake appears in the Marsicano sub-ambito." % s),
        note=("supply-system level: the comune appears in the report's 'Comuni serviti' list of "
              "the Marsicano aqueducts (ex ATO 2, CAM); the category comes from the aqueduct's "
              "sources, not from a measurement for the comune."))

# --- Peligno Alto Sangro
SACA_SYS = {
    "Sulmona": ("the Gizio aqueduct, fed by the Gizio spring (about 400 l/s) and, in dry periods, "
                "by the adjacent Gizio well field"),
    "Pratola Peligna": ("the Gizio aqueduct, fed by the Gizio spring (about 400 l/s) and the Gizio "
                        "well field"),
    "Pettorano sul Gizio": ("the Gizio aqueduct, fed by the Gizio spring and the Gizio well field"),
    "Raiano": ("the Gizio aqueduct (and, in April 2026, the 'Campo Pozzi in via Tratturo' well "
               "point in Raiano)"),
    "Corfinio": ("the Gizio aqueduct (and the 'Campo Pozzi in via Tratturo' well point in Raiano)"),
    "Vittorito": "the Gizio aqueduct, fed by the Gizio spring",
    "Roccacasale": "the Gizio aqueduct, fed by the Gizio spring",
    "Castel di Sangro": ("the Surriente aqueduct, fed by the Cardillo and Santa Liberata well "
                         "fields in Castel di Sangro (about 135 l/s in total) and the Fonte Maiure "
                         "spring"),
    "Roccaraso": ("the Surriente aqueduct, fed by the Cardillo and Santa Liberata well fields (and "
                  "the Lami spring for the Pietransieri frazione)"),
    "Rivisondoli": "the Surriente aqueduct and the Lami spring",
    "Pescocostanzo": "the Surriente aqueduct, fed by the Cardillo and Santa Liberata well fields",
    "Scanno": "the Scanno-Villalago aqueduct, fed by the Capodacqua / Le Prata spring",
    "Villalago": "the Scanno-Villalago aqueduct, fed by the Capodacqua / Le Prata spring",
    "Campo di Giove": "the Campo di Giove-Cansano aqueduct, fed by the Fossa del Lago lifting works",
    "Cansano": "the Campo di Giove-Cansano aqueduct, fed by the Fossa del Lago lifting works",
    "Pescasseroli": "the Pescasseroli aqueduct, fed by the Gessaro and Colli Bassi well fields",
    "Opi": "the Pescasseroli aqueduct, fed by the Gessaro and Colli Bassi well fields",
    "Goriano Sicoli": "the Pulciara and Ferriera springs of the Marsicano system, which cede about 28.9 l/s to SACA for this comune",
    "Gagliano Aterno": "the Pulciara and Ferriera springs of the Marsicano system, which cede about 28.9 l/s to SACA for this comune",
    "Secinaro": "the Pulciara and Ferriera springs of the Marsicano system, which cede about 28.9 l/s to SACA for this comune",
    "Cocullo": "the Pulciara and Ferriera springs of the Marsicano system, which cede about 28.9 l/s to SACA for this comune",
    "Alfedena": "the Rio Torto aqueduct, fed by the Rio Torto spring (about 10 l/s), which also feeds Scontrone",
}
for c, s in SACA_SYS.items():
    O[c] = dict(
        cat="Groundwater", conf="medium", url=AUBAC, year="2026",
        name="Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)",
        ev=("The regional water report lists this comune among those served by %s. Every source "
            "named in the Peligno Alto Sangro sub-ambito is a spring or a well field." % s),
        note=("supply-system level: the comune appears in the report's 'Comuni serviti' list of "
              "the Peligno Alto Sangro aqueducts (ex ATO 3, SACA); the category comes from the "
              "aqueduct's sources, not from a measurement for the comune."))

O["Alfedena"]["note"] = ("supply-system level: the report's Rio Torto aqueduct feeds Alfedena and "
                         "Scontrone; ERSI lists Alfedena among the comuni still managed in "
                         "economia, so the operator of the scheme is the comune itself.")

# --- Ruzzo Reti: the coastal strip is also fed by the Vomano potabilisation plant
COAST = ["Alba Adriatica", "Martinsicuro", "Tortoreto", "Giulianova",
         "Roseto degli Abruzzi", "Pineto"]
for c in COAST:
    O[c] = dict(
        cat="", conf="low", url=RUZZO, year="2026", status="needs check",
        name="Ruzzo Reti S.p.A., Fonti di approvvigionamento",
        ev=("Ruzzo Reti supplies this coastal comune. The utility derives 'la quasi totalità dei "
            "volumi' from Gran Sasso springs, but since 2001 also runs the Colle di Croce "
            "potabilisation plant at Montorio al Vomano, 'alimentato con acque provenienti dallo "
            "schema idraulico dell'asta idroelettrica Enel del Vomano' (river water), and the "
            "regional report says that plant 'alimenta prevalentemente la parte dello schema idrico "
            "Ruzzo relativo ai comuni litoranei'."),
        note=("no category claimed: the coastal strip is the part of the Ruzzo scheme mainly fed by "
              "the Vomano river plant and the part mainly fed by springs cannot be separated from "
              "the published data. utility-level."))

# ---------------------------------------------------------------- ACA per-comune table
# "Comuni" page: Comune | Prov. | Dotazione | Acq. principale | Acq. secondario | Utenti
ACA_TABLE = {
    "Abbateggio": ("La Morgia", "Orfento"),
    "Alanno": ("Giardino", "Nora"),
    "Arsita": ("Sorg proprie", "Tavo"),
    "Atri": ("Tavo", ""),
    "Bisenti": ("Sorg proprie", "Tavo"),
    "Bolognano": ("Sorg proprie", "Giardino"),
    "Brittoli": ("Nora", ""),
    "Bucchianico": ("Val di Foro", "Rocca di Ferro"),
    "Bussi sul Tirino": ("Sorg proprie", ""),
    "Cappelle sul Tavo": ("Giardino", ""),
    "Caramanico Terme": ("Orfento", ""),
    "Carpineto della Nora": ("Nora", ""),
    "Casalincontrada": ("Rocca di Ferro", ""),
    "Castiglione a Casauria": ("Giardino", ""),
    "Castiglione Messer Raimondo": ("Tavo", ""),
    "Castilenti": ("Tavo", ""),
    "Catignano": ("Nora", ""),
    "Cepagatti": ("Giardino", ""),
    "Chieti": ("Giardino", ""),
    "Città Sant'Angelo": ("Tavo", "Giardino, Vomano"),
    "Civitaquana": ("Nora", ""),
    "Civitella Casanova": ("Sorg proprie", ""),
    "Collecorvino": ("Tavo", ""),
    "Corvara": ("Nora", ""),
    "Cugnoli": ("Nora", ""),
    "Elice": ("Tavo", ""),
    "Fara Filiorum Petri": ("Val di Foro", ""),
    "Farindola": ("Tavo", ""),
    "Francavilla al Mare": ("Val di Foro", ""),
    "Lettomanoppello": ("Sorg proprie", "La Morgia"),
    "Loreto Aprutino": ("Tavo", ""),
    "Manoppello": ("Sorg proprie", "La Morgia, Giardino"),
    "Miglianico": ("Val di Foro", ""),
    "Montebello di Bertona": ("Tavo", "Sorg proprie"),
    "Montefino": ("Tavo", ""),
    "Montesilvano": ("Giardino", "Tavo, Vomano"),
    "Moscufo": ("Tavo", ""),
    "Nocciano": ("Nora", ""),
    "Penne": ("Tavo", ""),
    "Pescara": ("Giardino", ""),
    "Pescosansonesco": ("Nora", ""),
    "Pianella": ("Giardino", "Tavo"),
    "Picciano": ("Tavo", ""),
    "Pietranico": ("Nora", ""),
    "Popoli": ("Sorg proprie", ""),
    "Pretoro": ("Rocca di Ferro", "Sorg proprie"),
    "Rapino": ("Val di Foro", "Sorg proprie"),
    "Ripa Teatina": ("Val di Foro", "Verde (Lanciano)"),
    "Roccamontepiano": ("Sorg proprie", "Rocca di Ferro"),
    "Roccamorice": ("La Morgia", ""),
    "Rosciano": ("Giardino", ""),
    "Salle": ("Orfento", "La Morgia"),
    "San Giovanni Teatino": ("Giardino", ""),
    "San Valentino in Abruzzo Citeriore": ("Orfento", "La Morgia"),
    "Sant'Eufemia a Maiella": ("Sorg proprie", "Orfento"),
    "Scafa": ("Giardino", ""),
    "Serramonacesca": ("La Morgia", "Sorg proprie"),
    "Silvi": ("Tavo", "Vomano"),
    "Spoltore": ("Giardino", ""),
    "Tocco da Casauria": ("Giardino", ""),
    "Torre de' Passeri": ("Sorg proprie", "Giardino"),
    "Torrevecchia Teatina": ("Giardino", ""),
    "Turrivalignani": ("Giardino", ""),
    "Vicoli": ("Nora", ""),
    "Villa Celiera": ("Sorg proprie", "Tavo"),
}

# what the ACA intake register says each named source is
ACA_SRC = {
    "La Morgia": "the La Morgia spring at Abbateggio (145 l/s)",
    "Giardino": "the Giardino spring at Popoli (1,155 l/s)",
    "Nora": "the Pietra Rossa-Nora spring at Carpineto della Nora (30 l/s)",
    "Val di Foro": "the Val di Foro spring at Pretoro (548 l/s)",
    "Rocca di Ferro": "the Rocca di Ferro spring at Pretoro (35 l/s)",
    "Tavo": ("the Tavo aqueduct, fed by the Mortaio d'Angri and Vitella d'Oro springs at "
             "Farindola (249 and 334 l/s)"),
    "Sorg proprie": "'Sorg proprie', the comune's own springs",
}

ACA_URL = "https://www.aca.pescara.it/azienda/comuni.html"
ACA_TABLE_NAME = "ACA S.p.A., Comuni (per-comune acquisition table)"
for c, (main, sec) in ACA_TABLE.items():
    if main in ACA_SRC:
        O[c] = dict(
            cat="Groundwater", conf="medium", url=ACA_URL, year="undated",
            name=ACA_TABLE_NAME,
            ev=("ACA's per-comune table gives this comune's main supply as %s%s. ACA's register of "
                "abstraction works classifies that intake as a spring; no river, lake or reservoir "
                "intake appears among the works ACA operates."
                % (ACA_SRC[main],
                   ("; secondary source: " + sec) if sec else "")),
            note=("utility-level: per-comune entry in ACA's own 'Comuni' table (main and secondary "
                  "acquisition per comune, with the number of users); the type of each source comes "
                  "from ACA's intake register (https://acapescara.traspare.com/fs_public_action"
                  "?do=download_anac_tender_attachment&id=13220). No share per comune is "
                  "published."
                  + (" Part of the supply comes from the Vomano river (Ruzzo potabilisation plant)."
                     if "Vomano" in sec else "")))
    else:  # Orfento: an aqueduct whose intake the register does not classify
        O[c] = dict(
            cat="", conf="low", url=ACA_URL, year="undated", status="needs check",
            name=ACA_TABLE_NAME,
            ev=("ACA's per-comune table gives this comune's main supply as the Orfento aqueduct "
                "(secondary: %s). ACA's register of abstraction works does not classify the "
                "Orfento intake: it appears only as 'ORFENTO, Scafa, Altro Acquedotto, 0.58 l/s', "
                "so it cannot be said whether the water is spring or surface water." % sec),
            note=("no category claimed: the main source is named but its type is not documented."))

O["Bussi sul Tirino"]["conf"] = "low"
O["Bussi sul Tirino"]["note"] = (
    "utility-level: ACA's per-comune table lists 'Sorg proprie' (own springs) for this comune but "
    "leaves its 'Gestione' field blank; ERSI lists Bussi sul Tirino among the comuni managed in "
    "economia. ACA's S. Rocco well field (558 l/s) is located in the comune but feeds the ACA "
    "network, not necessarily the comune itself.")

# comuni SASI manages but does not feed from its main spring aqueducts
SASI_LOCAL = ["Bomba", "Borrello", "Castelguidone", "Castiglione Messer Marino",
              "Civitaluparella", "Colledimacine", "Colledimezzo", "Fallo", "Fraine",
              "Gamberale", "Montazzoli", "Monteferrante", "Pietraferrazzana",
              "Pizzoferrato", "Quadri", "Roio del Sangro", "Rosello",
              "Schiavi di Abruzzo", "Torrebruna"]
for c in SASI_LOCAL:
    O[c] = dict(
        cat="", conf="low", url=SASI, year="undated", status="needs check",
        name="SASI S.p.A., Acquedotto",
        ev=("SASI's site lists this comune among its customers but states that these comuni 'non "
            "sono alimentati dall'ex Consorzio Acquedottistico, ma da acquedotti locali' - they are "
            "fed by local aqueducts, not by the consortium's spring aqueducts, and the type of "
            "those local sources is not stated. ERSI lists the comune among those still managed in "
            "economia."),
        note="no category claimed: the local aqueduct's source type is not documented.")

O["Canistro"] = dict(
    cat="", conf="low", url="https://www.cam-spa.com/pagina134595_i-comuni-serviti.html",
    year="2022", status="no source found",
    name="Consorzio Acquedottistico Marsicano, I Comuni Serviti",
    ev=("CAM says the ATO 2 Marsicano 'comprende complessivamente 35 Comuni' but that 'Ad oggi i "
        "Comuni di Canistro e Civitella Roveto non hanno trasferito la gestione del Servizio Idrico "
        "Integrato al CAM SpA', so the comune is not supplied by CAM."),
    note=("the comune runs its own water service (ERSI, Tabella 3, gestioni in economia) and no "
          "statement on its sources was found."))
O["Civitella Roveto"] = dict(O["Canistro"])

# ---------------------------------------------------------------- build
m = pd.read_csv(BASE / "municipalities.csv", dtype={"LAU_ID": str})
g = json.loads((BASE / "gestori.json").read_text())
g.pop("_note")
owner = {}
for k, names in g.items():
    for n in names:
        owner[n] = k
owner["Città Sant'Angelo"] = "ACA"

rows = []
for _, r in m.iterrows():
    name = r.LAU_NAME
    base = dict(country="IT", lau_id=r.LAU_ID, municipality=name,
                population=int(r.POP_2021), current_category="",
                current_value_type="", found_category="", confidence="",
                evidence="", source_name="", source_url="", year="",
                status="no source found", notes="not searched (time box)")

    if name in O:
        o = O[name]
        base.update(found_category=o["cat"], confidence=o["conf"], evidence=o["ev"],
                    source_name=o["name"], source_url=o["url"], year=o["year"],
                    status=o.get("status", "found"), notes=o["note"])
    elif owner.get(name) == "in economia":
        base["notes"] = ("water service managed directly by the comune (ERSI, Relazione SII 2025, "
                         "Tabella 3, gestioni in economia); not searched (time box)")
    elif name in owner:
        u = UTIL[owner[name]]
        base.update(found_category="Groundwater", confidence="low",
                    evidence=u["ev"], source_name=u["name"], source_url=u["url"],
                    year=u["year"], status="found", notes=u["note"])
    elif name in ("Campotosto", "Pennadomo"):
        base["notes"] = ("in no utility perimeter of ERSI, Relazione SII 2025, Tabella 2; "
                         "not searched (time box)")
    rows.append(base)

d = pd.DataFrame(rows)[COLS]
d.to_csv(OUT, index=False)
print(f"wrote {OUT}: {len(d)} rows")
print(d.status.value_counts().to_string())
print(d.found_category.value_counts().to_string())
print(d.confidence.value_counts().to_string())
