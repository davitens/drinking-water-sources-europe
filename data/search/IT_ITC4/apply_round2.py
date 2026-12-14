#!/usr/bin/env python3
"""Fill the remaining IT_ITC4 blanks from three sources opened on 2026-12-14.

1. ATO Mantova, Piano d'Ambito (Revisione 2018), Capitolo D: the whole ATO's drinking water
   comes from wells, spring capture is absent, and the only import is a well field.
2. ATO Varese, Piano d'Ambito (2014), Tabella 49: inventory of every aqueduct scheme with the
   comuni it serves and the number of wells / springs / surface intakes of the scheme.
3. Acque Bresciane, Piani di Sicurezza dell'Acqua (PSA): one leaflet per supply system naming the
   comuni and their wells, springs or lake intakes.
4. ATO Brescia, Piano d'Ambito (2016-2045), Tabella 2.D: the census of the ATO's surface-water
   intakes with the comune each one serves (used only to mark needs check, not to fill).

The script is idempotent: it only touches rows whose status is not 'found' (except the
needs-check notes it owns, recognised by the 'ATO Brescia' / 'PSA Desenzano' markers).

Usage: python data/search/IT_ITC4/apply_round2.py
"""
import csv
import json
import re
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
CSV = BASE / "IT_ITC4.csv"
SCHEMES = Path(__file__).with_name("varese_ato_schemes.csv")
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

# --- Acque Bresciane PSA -------------------------------------------------------------------------
# file: (year, comuni, category, English gloss of the Italian sentence, Italian quote)
PSA_URL = "https://www.acquebresciane.it/sites/default/files/psa/{}"
PSA = {
    "PSA_Berlingo.pdf": (2022, ["Berlingo", "Travagliato"], "Groundwater",
        "the system of Berlingo-Travagliato is made up of two municipal aqueducts and four wells, one at Berlingo and three at Travagliato, which draw water from underground aquifers",
        "Il sistema idropotabile di Berlingo-Travagliato è costituito da due acquedotti comunali… Quattro pozzi (uno a Berlingo e tre a Travagliato) prelevano acqua da falde sotterranee."),
    "PSA_Cazzago_San_Martino.pdf": (2020, ["Cazzago San Martino"], "Groundwater",
        "the system of Cazzago S.M., Erbusco and Rovato is made up of three municipal aqueducts and 13 wells, 5 at Cazzago S.M., 4 at Erbusco and 4 at Rovato, which draw water from underground aquifers",
        "Il sistema idropotabile di Cazzago S.M., Erbusco e Rovato, è costituito da 3 acquedotti comunali… È costituito da 13 pozzi (5 a Cazzago S.M., 4 a Erbusco e 4 a Rovato), che prelevano acqua da falde sotterranee."),
    "PSA_Erbusco.pdf": (2020, ["Erbusco"], "Groundwater",
        "the system of Erbusco, Cazzago S.M. and Rovato is made up of three municipal aqueducts and 13 wells, which draw water from underground aquifers",
        "Il sistema idropotabile di Erbusco, Cazzago S.M. e Rovato, è costituito da 3 acquedotti comunali… È costituito da 13 pozzi (5 a Cazzago S.M., 4 a Erbusco e 4 a Rovato), che prelevano acqua da falde sotterranee."),
    "PSA_Rovato.pdf": (2020, ["Rovato"], "Groundwater",
        "the system of Rovato, Cazzago S.M. and Erbusco is made up of three municipal aqueducts and 13 wells, 4 of them at Rovato, which draw water from underground aquifers",
        "Il sistema idropotabile di Rovato, Cazzago S.M., Erbusco, è costituito da 3 acquedotti comunali… È costituito da 13 pozzi (5 a Cazzago S.M., 4 a Erbusco e 4 a Rovato), che prelevano acqua da falde sotterranee."),
    "PSA_Corte_Franca.pdf": (2019, ["Corte Franca"], "Groundwater",
        "the aqueduct of Corte Franca is made up of four wells in the municipal territory that draw water from underground aquifers",
        "L’acquedotto di Corte Franca è costituito da 4 pozzi situati nel territorio comunale che prelevano acqua da falde sotterranee."),
    "PSA_LENO.pdf": (2023, ["Leno"], "Groundwater",
        "the system of Leno is made up of four wells in the municipal territory that draw water from underground aquifers, plus two storage tanks",
        "Il sistema idropotabile di Leno è costituito da quattro pozzi situati nel territorio comunale che prelevano acqua da falde sotterranee e due serbatoi con funzione di riserva idrica."),
    "PSA_Lograto.pdf": (2021, ["Lograto"], "Groundwater",
        "the system of Lograto-Maclodio is made up of two municipal aqueducts and three wells, two at Lograto and one at Maclodio, which draw water from underground aquifers",
        "Il sistema idropotabile di Lograto-Maclodio è costituito da due acquedotti comunali… Tre pozzi (due a Lograto e uno a Maclodio), prelevano acqua da falde sotterranee."),
    "PSA_Maclodio.pdf": (2021, ["Maclodio"], "Groundwater",
        "the system of Lograto-Maclodio is made up of two municipal aqueducts and three wells, two at Lograto and one at Maclodio, which draw water from underground aquifers",
        "Il sistema idropotabile di Lograto-Maclodio è costituito da due acquedotti comunali… Tre pozzi (due a Lograto e uno a Maclodio), prelevano acqua da falde sotterranee."),
    "PSA_Palazzolo.pdf": (2022, ["Palazzolo sull'Oglio"], "Groundwater",
        "the system of Palazzolo sull'Oglio is made up of four wells in the municipal territory that draw water from underground aquifers, plus a storage tank",
        "Il sistema idropotabile di Palazzolo sull’Oglio è costituito da 4 pozzi situati nel territorio comunale che prelevano acqua da falde sotterranee e da un serbatoio."),
    "PSA_Pisogne.pdf": (2021, ["Pisogne"], "Groundwater",
        "the system of Pisogne is made up of eight municipal aqueducts; in the municipal territory there are 43 springs and 2 wells drawing from springs and underground aquifers",
        "Il sistema idropotabile di Pisogne è costituito da 8 acquedotti comunali. Nel territorio di Pisogne sono presenti 43 sorgenti e 2 pozzi che prelevano acqua da scaturigini e falde sotterranee."),
    "PSA_Zone.pdf": (2022, ["Zone"], "Groundwater",
        "the system of Zone is made up of four municipal aqueducts; in the municipal territory there are 33 springs and 2 wells drawing from springs and underground aquifers",
        "Il sistema idropotabile di Zone è costituito da 4 acquedotti comunali. Nel territorio di Zone sono presenti 33 sorgenti e 2 pozzi che prelevano acqua da scaturigini e falde sotterranee."),
    "PSA_Verolavecchia.pdf": (2019, ["Verolavecchia"], "Groundwater",
        "the aqueduct of Verolavecchia is mainly fed by a municipal well drawing from underground aquifers, integrated by a consortium main from a well field at Manerbio (also groundwater)",
        "L’acquedotto di Verolavecchia è principalmente alimentato da un pozzo comunale che preleva acqua da falde sotterranee… L’acqua distribuita proviene in parte anche da una tubazione consortile che riceve acqua da un “campo pozzi” a Manerbio."),
    "PSA_chiari.pdf": (2021, ["Chiari"], "Groundwater",
        "the system of Chiari is made up of six wells in the municipal territory that draw water from underground aquifers",
        "Il sistema idropotabile di Chiari è costituito da 6 pozzi situati nel territorio comunale che prelevano acqua da falde sotterranee."),
    "Piano_Sicurezza_Acqua_Castegnato.pdf": (2024, ["Castegnato"], "Groundwater",
        "the system of Castegnato is made up of five wells in the municipal territory that draw water from underground aquifers",
        "Il sistema idropotabile di Castegnato è costituito da cinque pozzi situati nel territorio comunale che prelevano acqua da falde sotterranee."),
    "Piano_Sicurezza_Acqua_Monticelli.pdf": (2025, ["Monticelli Brusati"], "Groundwater",
        "the system of Monticelli Brusati, Paderno F.C., Passirano and Provaglio d'Iseo is made up of nine wells, in all four comuni, and five springs at Monticelli Brusati, drawing from underground aquifers and springs",
        "Il sistema idropotabile Monticelli Brusati, Paderno F.C., Passirano, Provaglio d’Iseo… Sono presenti 9 pozzi (localizzati in tutti e quattro i comuni del sistema) e 5 sorgenti (a Monticelli Brusati) che prelevano acqua da falde sotterranee e da scaturigini."),
    "Piano_Sicurezza_Acqua_Paderno.pdf": (2025, ["Paderno Franciacorta"], "Groundwater",
        "the system of Monticelli Brusati, Paderno F.C., Passirano and Provaglio d'Iseo is made up of nine wells, in all four comuni, and five springs, drawing from underground aquifers and springs",
        "Il sistema idropotabile Monticelli Brusati, Paderno F.C., Passirano, Provaglio d’Iseo… Sono presenti 9 pozzi (localizzati in tutti e quattro i comuni del sistema) e 5 sorgenti (a Monticelli Brusati) che prelevano acqua da falde sotterranee e da scaturigini."),
    "Piano_Sicurezza_Acqua_Passirano.pdf": (2025, ["Passirano"], "Groundwater",
        "the system of Monticelli Brusati, Paderno F.C., Passirano and Provaglio d'Iseo is made up of nine wells, in all four comuni, and five springs, drawing from underground aquifers and springs",
        "Il sistema idropotabile Monticelli Brusati, Paderno F.C., Passirano, Provaglio d’Iseo… Sono presenti 9 pozzi (localizzati in tutti e quattro i comuni del sistema) e 5 sorgenti (a Monticelli Brusati) che prelevano acqua da falde sotterranee e da scaturigini."),
    "Piano_Sicurezza_Acqua_Provaglio.pdf": (2025, ["Provaglio d'Iseo"], "Groundwater",
        "the system of Monticelli Brusati, Paderno F.C., Passirano and Provaglio d'Iseo is made up of nine wells, in all four comuni, and five springs, drawing from underground aquifers and springs",
        "Il sistema idropotabile Monticelli Brusati, Paderno F.C., Passirano, Provaglio d’Iseo… Sono presenti 9 pozzi (localizzati in tutti e quattro i comuni del sistema) e 5 sorgenti (a Monticelli Brusati) che prelevano acqua da falde sotterranee e da scaturigini."),
    "sicurezza_acqua_Caino.pdf": (2025, ["Caino"], "Groundwater",
        "the system of Caino is made up of one well and seven springs drawing from underground aquifers and springs",
        "Il sistema idropotabile di Caino è costituito da un pozzo e da sette sorgenti che prelevano acqua da falde sotterranee e da scaturigini."),
    "sicurezza_acqua_Calcinato.pdf": (2024, ["Calcinato"], "Groundwater",
        "the system of Calcinato is made up of five wells in the municipal territory that draw water from underground aquifers",
        "Il sistema idropotabile di Calcinato è costituito da cinque pozzi situati nel territorio comunale che prelevano acqua da falde sotterranee."),
    "sicurezza_acqua_Capriolo.pdf": (2025, ["Capriolo"], "Groundwater",
        "the system of Capriolo is made up of three wells in the municipal territory that draw water from underground aquifers",
        "Il sistema idropotabile di Capriolo è costituito da tre pozzi situati nel territorio comunale che prelevano acqua da falde sotterranee."),
    "PSA_San_Felice.pdf": (2022, ["San Felice del Benaco"], "Surface water",
        "the system of San Felice del Benaco is supplied from an intake that draws water from Lake Garda, treated at a potabilisation plant and distributed to the municipal network",
        "Il sistema idropotabile di San Felice del Benaco si approvvigiona da un’opera di presa che capta acqua dal lago di Garda."),
}

# the Desenzano-Sirmione system has both kinds and no share: documented needs check
PSA_MIXED = {
    "Piano_Sicurezza_Acqua_Desenzano.pdf": (2023, "Desenzano del Garda"),
    "Piano_Sicurezza_Acqua_Sirmione.pdf": (2023, "Sirmione"),
}
PSA_MIXED_IT = ("Il sistema idropotabile di Desenzano del Garda-Sirmione è costituito da due acquedotti comunali… "
                "Cinque pozzi (a Desenzano d/G) prelevano acqua da falde sotterranee e tre prese a lago "
                "(due a Desenzano d/G e una a Sirmione) prelevano acqua superficiale.")

# --- ATO Brescia, Tabella 2.D (prese superficiali 2015) -------------------------------------------
BS_PDA = "https://aato.brescia.it/wp-content/uploads/2024/07/2_consistenza_delle_infrastrutture_del_servizio_idrico_integrato_nellato_di_brescia.pdf"
# comune -> (intake codes, water body, intake site)
BS_SURFACE = {
    "Manerba del Garda": ("SUP1710201 and SUP1710202 (emergency)", "Lake Garda", "Manerba del Garda"),
    "Moniga del Garda": ("SUP1710901", "Lake Garda", "Moniga del Garda"),
    "Desenzano del Garda": ("SUP1706701 and SUP1706702", "Lake Garda", "Desenzano del Garda"),
    "Gargnano": ("SUP1707601 and SUP1707603", "Torrente Valle del Rilo; Lake Valvestino", "Toscolano Maderno - via Selva Scura; via Muslone"),
    "Limone sul Garda": ("SUP1708901", "Torrente San Giovanni", "Limone sul Garda - loc. Singol"),
    "Sirmione": ("SUP1717901", "Lake Garda", "Sirmione"),
    "Tremosine sul Garda": ("SUP1718901 and SUP1718902", "Torrente Pilès", "Tremosine - loc. Le Acque"),
    "Monte Isola": ("SUP1711101", "Lake Iseo", "Monte Isola"),
    "Collio": ("Botticini alta, Botticini bassa, Pisseri, Torgola", "Torrente Gambidolo; Torrente Pisseri; Torrente Torgola", "Collio"),
}

# --- ATO Mantova ----------------------------------------------------------------------------------
MN_URL = "https://www.atomantova.it/wp-content/uploads/2025/12/capitolo_D_rev01.pdf"
MN_EVIDENCE = ('The ATO Mantova Piano d\'Ambito states that "the groundwater abstracted for drinking use comes '
               'exclusively from wells" ["Le acque sotterranee prelevate per uso potabile derivano esclusivamente da '
               'pozzi"] and that "the use of spring capture for drinking-water supply is absent in the territory of '
               'the ATO of Mantova" ["Il ricorso alla captazione per sfruttamento idropotabile di deflussi sorgivi è '
               'assente nel territorio dell\'ATO di Mantova"]; the plan\'s source chapters list wells, no spring and '
               'no surface-water intake for drinking water.')
MN_IMPORT = {"Moglia", "Poggio Rusco", "Quistello", "San Giacomo delle Segnate", "San Giovanni del Dosso"}


COMUNI_VA = []


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    s = re.sub(r"[^A-Z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


ALIAS = {
    "TRAVEDONA MONATE": ["TRAVEDONATE MONATE"],
    "CADREZZATE CON OSMATE": ["CADREZZATE", "OSMATE"],
    "MACCAGNO CON PINO E VEDDASCA": ["MACCAGNO", "PINO SULLA SPONDA DEL LAGO MAGGIORE", "VEDDASCA"],
}


def int0(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    by_name = {r["municipality"]: r for r in rows}
    global COMUNI_VA
    COMUNI_VA = [norm(r["municipality"]) for r in rows if r["lau_id"].startswith("012")]
    touched = []

    # 1. ATO Mantova: every comune of the province (LAU prefix 020)
    for r in rows:
        if r["lau_id"].startswith("020") and r["status"] != "found":
            note = ("ATO-level (utility-level): the Piano d'Ambito covers all 64 comuni of the province; the comuni are "
                    "run by Tea/AqA in most of the province and by AIMAG in the Oltrepò, and the plan names no surface "
                    "or spring intake for drinking water. The plan's Table D.2 'Prelievi da pozzi per uso idropotabile' "
                    "lists the drinking-water wells of the province.")
            if r["municipality"] in MN_IMPORT:
                note += (" This comune is fed from the Cognento di Modena well field (10 wells) per D.2.3.")
            r.update(found_category="Groundwater", confidence="low", evidence=MN_EVIDENCE,
                     source_name="A.T.O. della Provincia di Mantova, Piano d'Ambito, Revisione 2018 — Capitolo D, "
                                 "Lo stato di fatto dei servizi idrici",
                     source_url=MN_URL, year="2018", status="found", notes=note)
            touched.append(r["municipality"])

    # 2. ATO Varese: scheme inventory of Tabella 49
    schemes = []
    for s in csv.DictReader(open(SCHEMES, encoding="utf-8")):
        s["n"] = norm(s["scheme"])
        schemes.append(s)
    for r in rows:
        if not r["lau_id"].startswith("012") or r["status"] == "found":
            continue
        n = norm(r["municipality"])
        keys = [n] + ALIAS.get(n, [])
        hits = []
        for s in schemes:
            name = s["n"]
            # a longer comune name that ends with this one (Ferrera di Varese -> Varese) would
            # match as a false positive: blank it out before matching
            for other in COMUNI_VA:
                if other != n and other.endswith(" " + n):
                    name = name.replace(other, " ")
            if any(f" {k} " in f" {name} " for k in keys):
                hits.append(s)
        if not hits:
            continue
        pozzi = sum(int0(s["pozzi"]) for s in hits)
        sorg = sum(int0(s["sorgenti"]) for s in hits)
        capt = sum(int0(s["captazioni_superficiali"]) for s in hits)
        names = "; ".join(s["scheme"] for s in hits)
        if capt > 0:
            r.update(status="needs check", found_category="", confidence="",
                     evidence=("The ATO Varese Piano d'Ambito inventory of the province's aqueduct works (Tabella 49) "
                               f"lists the scheme(s) {names} serving this comune, with {pozzi} wells, {sorg} springs "
                               f"and {capt} surface intake(s)."),
                     source_name="Ufficio d'Ambito della Provincia di Varese, Piano d'Ambito, R01 Relazione Generale "
                                 "(Tabella 49, Opere di acquedotto: consistenza attuale)",
                     source_url="https://www.atovarese.it/wp-content/uploads/2021/03/R01-RELAZIONE-GENERALE_rev01-BIS-al-26-marzo.pdf",
                     year="2014",
                     notes="needs check: the scheme has both groundwater intakes (wells/springs) and a surface intake "
                           "(Lake Maggiore at Leggiuno or Lake Lugano at Ponte Tresa) and the plan publishes no "
                           "comune-level share.")
            touched.append(r["municipality"])
            continue
        if pozzi + sorg == 0:
            continue
        parts = []
        if pozzi:
            parts.append(f"{pozzi} well{'s' if pozzi != 1 else ''}")
        if sorg:
            parts.append(f"{sorg} spring{'s' if sorg != 1 else ''}")
        r.update(found_category="Groundwater", confidence="medium",
                 evidence=("The ATO Varese Piano d'Ambito inventory of the province's aqueduct works (Tabella 49) "
                           f"lists the scheme(s) {names} serving this comune with {' and '.join(parts)} and no surface "
                           "intake: the table's columns are 'Pozzi (n.)', 'Sorgenti (n.)' and 'Capt. Superf. (n.)'."),
                 source_name="Ufficio d'Ambito della Provincia di Varese, Piano d'Ambito, R01 Relazione Generale "
                             "(Tabella 49, Opere di acquedotto: consistenza attuale)",
                 source_url="https://www.atovarese.it/wp-content/uploads/2021/03/R01-RELAZIONE-GENERALE_rev01-BIS-al-26-marzo.pdf",
                 year="2014", status="found",
                 notes="scheme-level: the ATO inventory (ricognizione 2012-2014) names the comuni of each aqueduct "
                       "scheme and its intakes; the scheme(s) serving this comune have wells and/or springs only. "
                       "Alfa is the gestore unico of the ATO.")
        touched.append(r["municipality"])

    # 3. Acque Bresciane PSA
    for f, (year, comuni, cat, gloss, quote) in PSA.items():
        body = "; ".join(comuni)
        for c in comuni:
            r = by_name.get(c)
            if r is None or r["status"] == "found":
                continue
            if cat == "Surface water":
                r["water_body"] = "Lake Garda"
            r.update(found_category=cat, confidence="medium",
                     evidence=f"The Acque Bresciane water-safety plan (PSA) for {c} states that {gloss}: \"{quote}\"",
                     source_name="Acque Bresciane, Piani di Sicurezza dell'Acqua (un fascicolo per sistema idropotabile)",
                     source_url=PSA_URL.format(f), year=str(year), status="found",
                     notes=("system-level: the leaflet describes the supply system of " + body +
                            " and its intakes; no surface intake is named for this comune."
                            if cat == "Groundwater" else
                            "system-level: the leaflet describes the municipal system of " + body +
                            "; the Lake Garda intake is the only source it names."))
            touched.append(c)

    # 3b. Desenzano/Sirmione: both kinds, no share
    for f, (year, c) in PSA_MIXED.items():
        r = by_name.get(c)
        if r is None or r["status"] == "found":
            continue
        r.update(status="needs check", found_category="", confidence="",
                 evidence=("The Acque Bresciane PSA for the Desenzano del Garda-Sirmione system states that \"five "
                           "wells (at Desenzano d/G) draw water from underground aquifers and three lake intakes (two "
                           "at Desenzano d/G and one at Sirmione) draw surface water\" [\"" + PSA_MIXED_IT + "\"]."),
                 source_name="Acque Bresciane, Piani di Sicurezza dell'Acqua (un fascicolo per sistema idropotabile)",
                 source_url=PSA_URL.format(f), year=str(year),
                 notes="needs check: the system has both wells (groundwater) and lake intakes (surface water) and the "
                       "plan publishes no share, so neither kind can be called the main one for this comune.")
        touched.append(c)

    # 4. ATO Brescia surface intakes: mark the other lakeside comuni as needs check
    for c, (codes, body, site) in BS_SURFACE.items():
        r = by_name.get(c)
        if r is None or r["status"] == "found":
            continue
        r.update(status="needs check", found_category="", confidence="",
                 evidence=("The ATO Brescia Piano d'Ambito's census of the ATO's surface-water intakes for drinking "
                           f"water (Tabella 2.D, 2015) lists the intake(s) {codes} serving this comune, taking water "
                           f"from {body} (intake at {site}); the same plan counts 398 wells and 452 springs in the ATO."),
                 source_name="Ufficio d'Ambito di Brescia, Piano d'Ambito 2016-2045 — Capitolo 2, Tabella 2.D "
                             "(prese superficiali dell'ATO di Brescia)",
                 source_url=BS_PDA, year="2015",
                 notes="needs check: this comune is served by at least one surface-water intake and the ATO also "
                       "abstracts groundwater in the province; no comune-level share is published, and the plan's "
                       "census lists 17 of the ATO's 21 surface intakes.")
        touched.append(c)

    with open(CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLS})
    print(f"touched {len(touched)} rows: {len(set(touched))} distinct comuni")


if __name__ == "__main__":
    main()
