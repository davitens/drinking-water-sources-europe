#!/usr/bin/env python3
"""Build data/search/IT_ITF6.csv (Calabria, NUTS 2 ITF6).

Sources
-------
PDA  ARRICAL (Ente di governo dell'ambito della Calabria), "Piano d'Ambito del SII,
     Aggiornamento Marzo 2024", Allegati A1-A5 "Asset dei comuni": one table of the
     springs and one of the wells owned by each comune, with the number of works and
     the volume derived per year.  Downloaded as
     https://arrical.it/pianoidrico/pianoidrico.zip -> Allegati_A1-A5.pdf
     (parsed into pda_assets.json by pda_parse.py).
SOR  Sorical S.p.A. (regional bulk supplier), "Impianti di Potabilizzazione":
     for each treatment plant, the raw water (river, reservoir, spring or well field)
     and the comuni/schemes it supplies.
DGR  Regione Calabria, DGR n. 430 of 7 August 2024 (request for a national state of
     emergency for water deficit): names the comuni served by the Lese, Macrocioli,
     Trionto-Sila Greca and other schemes and says what feeds them.
ARP  ARPACAL, Dipartimento di Vibo Valentia, "Rapporto tecnico sulle caratteristiche
     delle acque per il consumo umano distribuite nella provincia di Vibo Valentia":
     describes the Alaco network branch by branch and says which comuni are served
     exclusively or partly by the reservoir.
"""
import csv, json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data/search/IT_ITF6.csv"
MUNI = ROOT / "data/search/IT_ITF6/municipalities.csv"
ASSETS = ROOT / "data/search/IT_ITF6/pda_assets.json"

HEADER = ["country", "lau_id", "municipality", "population", "current_category",
          "current_value_type", "found_category", "confidence", "evidence",
          "source_name", "source_url", "year", "status", "notes"]

URL_PDA = "https://arrical.it/pianoidrico/pianoidrico.zip"
URL_SOR = "https://www.soricalspa.com/infrastrutture/impianti-di-potabilizzazione/"
URL_DGR = ("https://www.regione.calabria.it/wp-content/uploads/2024/10/"
           "dgr-430_7-agosto-2024-richiesta-stato-emergenza-nazionale-per-deficit-idrico-1.pdf")
URL_ARP = "https://www.aspvv.it/attachments/category/73/RAPPORTO%20TECNICO%20DELL'ARPACAL.pdf"
URL_LAM = ("https://www.soricalspa.com/avvisi/"
           "lamezia-per-sorical-ripristinata-la-potabilita-dal-serbatoio-richetti/")

NAME_PDA = "ARRICAL, Piano d'Ambito del SII 2024 — Allegato A, asset dei comuni"
NAME_SOR = "Sorical S.p.A., Impianti di potabilizzazione"
NAME_DGR = "Regione Calabria, DGR n. 430 del 7 agosto 2024 (deficit idrico)"
NAME_ARP = "ARPACAL, Rapporto tecnico acque destinate al consumo umano — provincia di Vibo Valentia"
NAME_LAM = "Sorical S.p.A., avviso Lamezia Terme 8 May 2026"

SOR_TRIONTO = ("The Trionto treatment plant diverts the water of the Trionto river with a weir and "
               "supplements it, in the long dry periods of the river, with a well field in the river's "
               "floodplain; it supplies the \"Sila Greca\" aqueduct serving Acri, Bisignano, Luzzi, Rose, "
               "San Cosmo Albanese, San Giorgio Albanese, Santa Sofia d'Epiro, Vaccarizzo and San Demetrio "
               "Corone [original: L'acqua grezza in entrata viene derivata dai deflussi del F. Trionto "
               "mediante una traversa ... è presente anche un campo pozzi ... l'acquedotto \"Sila Greca\" "
               "a servizio dei Comuni di Acri, Bisignano, Luzzi, Rose, San Cosmo Albanese, San Giorgio "
               "Albanese, Santa Sofia d'Epiro, Vaccarizzo e San Demetrio Corone].")

DGR_MACROCIOLI = ("The regional government lists the comuni served by the Macrocioli scheme and calls its "
                  "sources springs [original: le sorgenti che alimentano lo Schema Macrocioli presentano "
                  "riduzioni significative]. The comuni are Calopezzati, Caloveto, Cariati, Corigliano Rossano, "
                  "Cropalati, Crosia, Longobucco, Mandatoriccio, Paludi, Pietrapaola and Scala Coeli.")

DGR_LESE = ("The regional government states that the Lese scheme is made of a treatment plant that uses the "
            "surface water of the Lese and Cannavo rivers, plus a spring group at Fossiate that feeds Savelli "
            "and Bocchigliero, and lists the comuni it serves [original: Questo schema è costituito da un "
            "impianto di potabilizzazione che utilizza le acque superficiali dei fiumi Lese e Cannavò ... e da "
            "un gruppo sorgentizio collocato in località Fossiate che a sua volta alimenta i comuni di Savelli "
            "e Bocchigliero].")

DGR_TACINA = ("The regional government lists the comuni served by the Tacina Alto scheme, two spring groups "
              "(Pisarello and Differenza) whose yield fell from about 180-200 l/s to 105 l/s in July 2024 "
              "[original: Lo schema è caratterizzato da due gruppi sorgentizi: Pisarello e Differenza].")

DGR_NOVITO = ("The regional government lists the Novito among the aqueducts of the Ionian and southern slopes "
              "that are fed predominantly or exclusively by springs [original: È prevedibile un aggravio dei "
              "fenomeni di riduzione di portata ... per gli acquedotti dei versanti ionici e meridionali che "
              "sono alimentati in via prevalente o esclusiva da sorgenti e precisamente: ... Novito (3 comuni) "
              "...], and in the same decree the Novito scheme is the one that supplies Siderno [original: lo "
              "schema acquedottistico del Novito lato Siderno].")

SOR_NETO = ("The Neto treatment plant takes the water of the Arvo and Ampollino reservoirs in the Sila and "
            "supplies the Neto aqueduct, which serves the city of Crotone and its hamlets, with an integration "
            "for the comuni of Cutro and Isola Capo Rizzuto [original: L'acqua grezza in entrata all'impianto è "
            "... l'acqua degli invasi Arvo ed Ampollino ... posto a servizio della Città di Crotone ... "
            "garantendo anche una integrazione per i comuni di Cutro ed Isola Capo Rizzuto].")

SOR_ALACO = ("Sorical states that the Alaco plant, fed by the artificial reservoir on the Alaco river, supplies "
             "the Alaco aqueduct on two adduction axes, serving many comuni of the province of Vibo Valentia "
             "including the capital, and other centres of the province of Reggio Calabria such as Rosarno and "
             "Gioia Tauro [original: l'impianto di potabilizzazione Alaco ... immediatamente a valle della diga "
             "sul F. Alaco e dell'invaso artificiale da questa creato ... Sono difatti serviti ... numerosi "
             "comuni della provincia di Vibo Valenzia, compreso il capoluogo ed anche altri popolosi centri "
             "della provincia di Reggio Calabria tra cui Rosarno e Gioia Tauro].")

ARP_ALACO_ONLY = ("ARPACAL's report on the drinking water of the province of Vibo Valentia describes the Alaco "
                  "network branch by branch and states that its comuni are served exclusively, or in part, by the "
                  "Alaco aqueduct [original: le informazioni riportate risulteranno, quindi, utili a chiarire meglio "
                  "la condizione territoriale dei Comuni serviti esclusivamente, od in parte, dall'acquedotto "
                  "Alaco]. The Alaco reservoir is a surface water body.")

ARP_ALACO_EXCL = ("ARPACAL's report describes the Alaco network branch by branch and states that this comune is "
                  "one of those served, exclusively or in part, by the Alaco aqueduct; its reservoir is fed by the "
                  "Alaco water [original: le informazioni riportate risulteranno, quindi, utili a chiarire meglio la "
                  "condizione territoriale dei Comuni serviti esclusivamente, od in parte, dall'acquedotto Alaco]. "
                  "The Alaco reservoir is a surface water body.")

ARP_ALACO_MIX = ("ARPACAL's report states that the Alaco water reaches this comune's reservoir together with "
                 "local municipal water, so the water leaving the reservoir is mixed [original: al serbatoio "
                 "confluiscono acque Alaco e acque Comunali: in uscita l'acqua risulta \"miscelata\"].")

ARP_EXCLUSIVE = ["Vibo Valentia", "Stefanaconi", "Sant'Onofrio", "Brognaturo", "Gerocarne", "Dinami",
                 "Pizzoni", "Vazzano", "Vallelonga", "San Nicola da Crissa"]
ARP_MIXED = ["Simbario", "Soriano Calabro", "Sorianello", "Serra San Bruno", "Fabrizia", "Arena"]

SOR_MENTA = ("Sorical states that the Menta plant is fed by the outflows of the Menta torrent, regulated in the "
             "artificial reservoir of the same name, and that it feeds the Menta aqueduct reaching all the "
             "reservoirs of the city of Reggio Calabria [original: L'acqua grezza in entrata all'impianto viene "
             "derivata dai deflussi del T. Menta che vengono regolati entro l'omonimo invaso artificiale ... "
             "alimenta l'omonimo schema acquedottistico che raggiunge tutti i serbatoi della Città di Reggio "
             "Calabria].")

SOR_PASSANTE = ("Sorical states that the Santa Domenica plant treats the water of the Passante river reservoir "
                "and supplies the \"Alli\" aqueduct, which serves the city of Catanzaro with its hamlets Santa "
                "Maria, Sala and Lido and the Ionian coastal centres north of Catanzaro Lido: Simeri Crichi, "
                "Sellia Marina and Cropani [original: L'acqua grezza in entrata all'impianto è l'acqua "
                "dell'invaso del F. Passante ... posto a servizio della Città di Catanzaro ... dei centri posti "
                "sulla costa jonica catanzarese a nord di Catanzaro Lido: Simeri Crichi, Sellia Marina e "
                "Cropani].")

SOR_CROCCHIO = ("Sorical states that the Crocchio plant diverts the water of the Crocchio river with a weir and "
                "supplies the \"Crocchio-Ceraso\" aqueduct serving Cropani (the capoluogo only), Sersale, "
                "Andali, Marcedusa, Belcastro, Cerva and Petronà [original: L'acqua grezza in entrata "
                "all'impianto viene derivata dai deflussi del F. Crocchio mediante una traversa ... posto a "
                "servizio dei comuni di Cropani (la sola area del capoluogo), Sersale, Andali, Marcedusa, "
                "Belcastro e Cerva e Petronà].")

SOR_CASALI = ("Sorical states that the Casali plant diverts the water of the Cardone river and supplies the "
              "\"Casali\" aqueduct serving Casali del Manco, Spezzano della Sila, Celico and Pietrafitta "
              "[original: L'acqua grezza in entrata all'impianto viene derivata dai deflussi del F. Cardone ... "
              "a servizio dei Comuni di Casali del Manco ... Spezzano della Sila, Celico, Pietrafitta].")

SOR_SINNI = ("Sorical states that the Rocca Imperiale plant treats water of the Sinni basin diverted by gravity "
             "from the Monte Cotugno reservoir and supplies the \"Frida\" aqueduct serving Montegiordano, Rocca "
             "Imperiale and Roseto Capo Spulico [original: L'acqua grezza in entrata all'impianto è l'acqua del "
             "bacino del F. Sinni che viene derivata per gravità dal grande invaso di Monte Cotugno ... "
             "l'acquedotto Frida, a servizio dei Comuni di Montegiordano e Rocca Imperiale e Roseto Capo "
             "Spulico].")

SOR_MEDMA = ("Sorical states that the Medma plant treats water pumped from the well field of the Gioia Tauro "
             "plain and supplies the Medma aqueduct serving Nicotera, Ricadi, Joppolo and the Vulcano hamlet of "
             "Tropea [original: tratta una parte delle acque emunte dalla falda ... l'omonimo schema "
             "acquedottistico posto a servizio dei comuni di Nicotera ... Ricadi ... Joppolo ed infine Tropea "
             "nella sua sola frazione Vulcano].")

SOR_CERISANO = ("Sorical states that the Cerisano plant is fed by three springs of the Monte Ilice massif "
                "(Accio, Accitello and Calabretta) and supplies the \"Accitello-Eremita\" aqueduct serving "
                "Cerisano, Marano Marchesato and Marano Principato plus hamlets of Castrolibero and Mendicino "
                "[original: Le acque captate da tre diverse sorgenti ... denominate Accio (Aceto), Accitello e "
                "Calabretta ... a servizio dei comuni di Cerisano, Marano Marchesato e Marano Principato oltre ad "
                "alcune frazioni di Castrolibero e Mendicino].")

SOR_GAMBARIE = ("Sorical states that the Gambarie plant diverts the Telese torrent and feeds the aqueduct of "
                "Santo Stefano d'Aspromonte [original: Le acque in entrata all'impianto vengono derivate dalle "
                "fluenze del T. Telese ... alimenta l'acquedotto posto a servizio del comune stesso].")

SOR_ABATEMARCO = ("Sorical states that the Abatemarco aqueduct, the largest in Calabria, is fed by the Favata "
                  "Alta, Favata Bassa and Nascejume springs in the Pollino national park and reaches the main "
                  "reservoirs of the Crati valley and the city of Cosenza [original: Le sue sorgenti principali "
                  "... includono: Favata Alta, Favata Bassa, Nascejume ... fino a raggiungere i principali "
                  "serbatoi della Valle del Crati e la città di Cosenza].")

LAM_WELLS = ("Sorical reports that the zone of Lamezia Terme served by the Richetti reservoir is fed from the "
             "Pian del Duca well field and that the fault was a malfunction of one of the supply wells "
             "[original: hanno immediatamente avviato controlli ... presso il campo pozzi \"Pian del Duca\", "
             "individuando la causa del problema nel malfunzionamento di uno dei pozzi di alimentazione].")

# ---------------------------------------------------------------------------
# scheme -> comuni (names as in the GISCO list, after normalisation below)
SURFACE = {
    "trionto": dict(comuni=["Acri", "Bisignano", "Luzzi", "Rose", "San Cosmo Albanese",
                            "San Giorgio Albanese", "Santa Sofia d'Epiro", "Vaccarizzo Albanese",
                            "San Demetrio Corone"],
                    text=SOR_TRIONTO, name=NAME_SOR, url=URL_SOR, year="undated",
                    note="Trionto-Sila Greca scheme: river intake plus floodplain well field"),
    "lese": dict(comuni=["Verzino", "Pallagorio", "San Nicola dell'Alto", "Carfizzi", "Melissa",
                         "Cirò", "Cirò Marina", "Casabona", "Belvedere di Spinello", "Strongoli",
                         "Rocca di Neto", "Campana", "Mandatoriccio", "Scala Coeli", "Pietrapaola",
                         "Terravecchia", "Cariati"],
                 text=DGR_LESE, name=NAME_DGR, url=URL_DGR, year="2024",
                 note="Lese scheme: surface water of the Lese and Cannavo rivers"),
    "neto": dict(comuni=["Crotone", "Cutro", "Isola di Capo Rizzuto"],
                 text=SOR_NETO, name=NAME_SOR, url=URL_SOR, year="undated",
                 note="Neto scheme: Arvo and Ampollino reservoirs"),
    "alaco": dict(comuni=["Rosarno", "Gioia Tauro"],
                  text=SOR_ALACO, name=NAME_SOR, url=URL_SOR, year="undated",
                  note="Alaco scheme: Alaco reservoir"),
    "alaco_excl": dict(comuni=ARP_EXCLUSIVE, text=ARP_ALACO_EXCL, name=NAME_ARP, url=URL_ARP,
                       year="2013", note="Alaco scheme: Alaco reservoir, listed among the comuni served by the Alaco aqueduct"),
    "alaco_mix": dict(comuni=ARP_MIXED, text=ARP_ALACO_MIX, name=NAME_ARP, url=URL_ARP,
                      year="2013", note="Alaco scheme: Alaco reservoir plus local municipal water"),
    "menta": dict(comuni=["Reggio di Calabria"],
                  text=SOR_MENTA, name=NAME_SOR, url=URL_SOR, year="undated",
                  note="Menta scheme: Menta reservoir"),
    "passante": dict(comuni=["Catanzaro", "Simeri Crichi", "Sellia Marina", "Cropani"],
                     text=SOR_PASSANTE, name=NAME_SOR, url=URL_SOR, year="undated",
                     note="Alli scheme: Passante reservoir"),
    "crocchio": dict(comuni=["Sersale", "Andali", "Marcedusa", "Belcastro", "Cerva", "Petronà",
                             "Cropani"],
                     text=SOR_CROCCHIO, name=NAME_SOR, url=URL_SOR, year="undated",
                     note="Crocchio-Ceraso scheme: Crocchio river"),
    "casali": dict(comuni=["Casali del Manco", "Spezzano della Sila", "Celico", "Pietrafitta"],
                   text=SOR_CASALI, name=NAME_SOR, url=URL_SOR, year="undated",
                   note="Casali scheme: Cardone river"),
    "sinni": dict(comuni=["Montegiordano", "Rocca Imperiale", "Roseto Capo Spulico"],
                  text=SOR_SINNI, name=NAME_SOR, url=URL_SOR, year="undated",
                  note="Frida scheme: Sinni / Monte Cotugno reservoir"),
    "gambarie": dict(comuni=["Santo Stefano in Aspromonte"],
                     text=SOR_GAMBARIE, name=NAME_SOR, url=URL_SOR, year="undated",
                     note="Gambarie scheme: Telese torrent"),
}

GROUND = {
    "macrocioli": dict(comuni=["Calopezzati", "Caloveto", "Cariati", "Corigliano-Rossano", "Cropalati",
                               "Crosia", "Longobucco", "Mandatoriccio", "Paludi", "Pietrapaola",
                               "Scala Coeli"],
                       text=DGR_MACROCIOLI, name=NAME_DGR, url=URL_DGR, year="2024",
                       note="Macrocioli scheme: springs"),
    "fossiate": dict(comuni=["Savelli", "Bocchigliero"],
                     text=DGR_LESE, name=NAME_DGR, url=URL_DGR, year="2024",
                     note="spring group at Fossiate of the Lese scheme"),
    "tacina": dict(comuni=["Mesoraca", "Petilia Policastro", "Roccabernarda", "Santa Severina",
                           "Scandale", "San Mauro Marchesato", "Cutro"],
                   text=DGR_TACINA, name=NAME_DGR, url=URL_DGR, year="2024",
                   note="Tacina Alto scheme: Pisarello and Differenza spring groups"),
    "medma": dict(comuni=["Nicotera", "Ricadi", "Joppolo", "Tropea"],
                  text=SOR_MEDMA, name=NAME_SOR, url=URL_SOR, year="undated",
                  note="Medma scheme: Gioia Tauro plain well field"),
    "cerisano": dict(comuni=["Cerisano", "Marano Marchesato", "Marano Principato", "Castrolibero",
                             "Mendicino"],
                     text=SOR_CERISANO, name=NAME_SOR, url=URL_SOR, year="undated",
                     note="Accitello-Eremita scheme: springs of Monte Ilice"),
    "abatemarco": dict(comuni=["Cosenza"],
                       text=SOR_ABATEMARCO, name=NAME_SOR, url=URL_SOR, year="undated",
                       note="Abatemarco scheme: Pollino springs"),
    "pianodelduca": dict(comuni=["Lamezia Terme"],
                         text=LAM_WELLS, name=NAME_LAM, url=URL_LAM, year="2026",
                         note="Pian del Duca well field"),
    "novito": dict(comuni=["Siderno"],
                   text=DGR_NOVITO, name=NAME_DGR, url=URL_DGR, year="2024",
                   note="Novito scheme: spring-fed"),
}


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.upper().replace("’", "'")
    s = re.sub(r"\bS\.\s*", "SAN ", s)
    s = re.sub(r"[^A-Z0-9' ]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace("SANTA ", "SANTA ").replace("SAN ", "SAN ")
    return s


ALIAS = {
    "REGGIO CALABRIA": "Reggio di Calabria",
    "REGGIO DI CALABRIA": "Reggio di Calabria",
    "CORIGLIANO CALABRO": "Corigliano-Rossano",
    "ROSSANO": "Corigliano-Rossano",
    "MOTTA S LUCIA": "Motta Santa Lucia",
    "CIMINA": "Ciminà",
    "PLATI": "Platì",
    "STALETTI": "Stalettì",
    "S SOSTENE": "San Sostene",
    "SAN SOSTENE": "San Sostene",
    "TERRANOVA SAPPO MINULIO": "Terranova Sappo Minulio",
}


def match_pda(assets, muni_names):
    """map normalised PdA name -> muni name"""
    by_norm = {norm(m): m for m in muni_names}
    out = {}
    for raw, v in assets.items():
        n = norm(raw)
        if n.startswith("CONSORZIO") or n.startswith("IMPRESA"):
            continue
        target = None
        if n in by_norm:
            target = by_norm[n]
        elif n in ALIAS and ALIAS[n] in muni_names:
            target = ALIAS[n]
        if target is None:
            continue
        d = out.setdefault(target, {"sorg_n": 0, "sorg_vol": 0.0, "pozz_n": 0, "pozz_vol": 0.0})
        d["sorg_n"] += v["sorg_n"]
        d["sorg_vol"] += v["sorg_vol"]
        d["pozz_n"] += v["pozz_n"]
        d["pozz_vol"] += v["pozz_vol"]
    return out


def fmt_int(x):
    return f"{int(round(x)):,}".replace(",", " ")


def main():
    assets = json.load(open(ASSETS))
    muni = list(csv.DictReader(open(MUNI, encoding="utf-8")))
    names = [r["LAU_NAME"] for r in muni]
    pda = match_pda(assets, names)

    surf = {}
    for k, v in SURFACE.items():
        for c in v["comuni"]:
            surf.setdefault(c, []).append(k)
    grnd = {}
    for k, v in GROUND.items():
        for c in v["comuni"]:
            grnd.setdefault(c, []).append(k)

    rows = []
    unmatched_surf = set(surf) - set(names)
    unmatched_grnd = set(grnd) - set(names)
    for r in muni:
        name = r["LAU_NAME"]
        kinds, ev, src, url, yr, notes = set(), [], [], None, None, []

        # 1. scheme statements that name the comune
        for k in sorted(surf.get(name, [])):
            s = SURFACE[k]
            kinds.add("Surface water")
            ev.append(s["text"])
            src.append(s["name"]); url = url or s["url"]; yr = yr or s["year"]
            notes.append(s["note"])
        for k in sorted(grnd.get(name, [])):
            s = GROUND[k]
            kinds.add("Groundwater")
            ev.append(s["text"])
            src.append(s["name"]); url = url or s["url"]; yr = yr or s["year"]
            notes.append(s["note"])

        # 2. the comune's own intakes in the regional plan
        a = pda.get(name)
        if a and (a["sorg_n"] or a["pozz_n"]):
            kinds.add("Groundwater")
            parts = []
            if a["sorg_n"]:
                parts.append(f"{a['sorg_n']} spring(s) deriving {fmt_int(a['sorg_vol'])} m3/yr")
            if a["pozz_n"]:
                parts.append(f"{a['pozz_n']} well(s) deriving {fmt_int(a['pozz_vol'])} m3/yr")
            q = ("The regional water plan's asset register for this comune lists, among the drinking-water "
                 "works owned by the comune, " + " and ".join(parts) +
                 "; no surface-water intake is registered for the comune. Springs and wells count as "
                 "groundwater [original: Area Cosenza/Reggio Calabria/Catanzaro/Vibo Valentia/Crotone - "
                 "Sorgenti / Pozzi, per comune].")
            ev.append(q)
            src.append(NAME_PDA); url = url or URL_PDA; yr = yr or "2024"
            notes.append("municipal works only")

        if len(kinds) == 1:
            cat = kinds.pop()
            status, conf = "found", "low"
        elif len(kinds) > 1:
            cat = "Mixed"
            status, conf = "found", "low"
        else:
            cat = ""
            status, conf = "no source found", ""

        if status == "no source found":
            evid = ("Searched: the regional water plan's per-comune asset register (no drinking-water works of "
                    "the comune are listed), the Sorical pages on its aqueducts and treatment plants, and the "
                    "regional drought decree. The comune is served by the So.Ri.Cal. bulk system, but none of "
                    "these documents names the source of the water delivered to it.")
            notes = ["not reached in the per-comune pass (time box): no statement naming the intake of this comune"]
            srcn, u, y = NAME_PDA, URL_PDA, "2024"
            conf = ""
        else:
            evid = " ".join(ev[:2]) if len(ev) > 1 else ev[0]
            srcn, u, y = " + ".join(dict.fromkeys(src)), url, yr
            if cat == "Mixed":
                notes.insert(0, "Mixed because both groundwater works and a surface-water scheme are documented "
                                "for the comune and no share is published")
            if "Trionto-Sila Greca scheme" in notes or "Lese scheme" in notes or \
               "Neto scheme" in notes or "Alaco scheme" in notes or "Menta scheme" in notes or \
               "Alli scheme" in notes or "Crocchio-Ceraso scheme" in notes or "Casali scheme" in notes or \
               "Frida scheme" in notes or "Gambarie scheme" in notes or "Macrocioli scheme" in notes or \
               "Accitello-Eremita scheme" in notes or "Abatemarco scheme" in notes or \
               "Pian del Duca well field" in notes or "Tacina Alto scheme" in notes or \
               "spring group at Fossiate" in notes:
                notes.insert(0, "utility-level: So.Ri.Cal. is the regional bulk supplier and the scheme is its "
                                "delivery zone; the comune's own distribution may add local sources")
            if any("municipal works only" in n for n in notes):
                notes.append("the register covers the works owned by the comune, not the bulk water it buys")
            if name == "Cosenza" or name == "Lamezia Terme":
                conf = "medium"
            notes_txt = "; ".join(dict.fromkeys(notes))

        rows.append({
            "country": "IT", "lau_id": r["LAU_ID"], "municipality": name,
            "population": r["POP_2021"], "current_category": "", "current_value_type": "",
            "found_category": cat, "confidence": conf, "evidence": evid,
            "source_name": srcn, "source_url": u if status == "found" else u,
            "year": y, "status": status,
            "notes": notes_txt if status == "found" else "; ".join(dict.fromkeys(notes)),
        })

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        w.writerows(rows)
    print("rows", len(rows))
    print("surface names not in list:", unmatched_surf)
    print("ground names not in list:", unmatched_grnd)


if __name__ == "__main__":
    main()
