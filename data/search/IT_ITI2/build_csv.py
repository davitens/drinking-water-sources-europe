#!/usr/bin/env python3
"""Build data/search/IT_ITI2.csv (Umbria, NUTS 2 ITI2) from the operator statements.

Inputs (read from the web by hand on 2026-12-10, quoted in the script):
  * Umbra Acque S.p.A. — Bilancio di Sostenibilità 2025 (ATO 1 and 2, 38 comuni)
  * S.I.I. S.c.p.A. — "I nostri acquedotti" and "Il nostro territorio" (ATO 2, 32 comuni)
  * Valle Umbra Servizi S.p.A. — Bilancio di Sostenibilità 2023 (Sub-ambito 3, 22 comuni)

Nothing is downloaded here; the script only writes the table.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "IT_ITI2.csv"

COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes"]

UA_URL = ("https://www.umbraacque.com/public/umbraacque/Sostenibilita/"
          "Umbra-Acque-SpA_Bilancio-di-Sostenibilita-2025.pdf")
UA = "Umbra Acque S.p.A., Bilancio di Sostenibilità 2025"
SII_URL = "https://www.siiato2.it/territorio-e-sostenibilita/qualita-dellacqua/i-nostri-acquedotti"
SII = "S.I.I. S.c.p.A. (ATO 2 Umbria), I nostri acquedotti"
VUS_URL = ("https://www.valleumbraservizi.it/public/vus/Trasparenza/Bilanci/"
           "bilancio-di-sostenibilita-2023.pdf")
VUS = "Valle Umbra Servizi S.p.A., Bilancio di Sostenibilità 2023"
VUS_TERR = "https://www.valleumbraservizi.it/il-gruppo/chi-siamo"

# ---------------------------------------------------------------- Umbra Acque
UA_QUOTE_GW = (
    "Umbra Acque's 2025 sustainability report: 'the Perugino-Trasimeno scheme integrates spring water "
    "from the Monte Cucco springs (Scirca spring) and from Bagnara di Nocera Umbra (Bagnara spring and "
    "the San Giovenale and Le Cese wells) [and] groundwater from the Petrignano d'Assisi and "
    "Bettona-Cannara well fields'; company-wide abstraction in 2025 was 76.8% wells and 16.0% springs, "
    "with 7.2% bought from EAUT as surface water."
)
UA_QUOTE_MVT = (
    "Umbra Acque's 2025 sustainability report: 'the MVT scheme supplies all the municipalities of the "
    "Media Valle del Tevere, starting from the municipalities of Bettona, Torgiano and Deruta up to Todi "
    "and Massa Martana. The scheme is supplied through a well field built in the Pasquarella nature park "
    "(municipality of Baschi), dug into the limestone massifs of the Monti Martani'."
)
UA_QUOTE_AVT = (
    "Umbra Acque's 2025 sustainability report: 'the AVT scheme uses surface water from the artificial "
    "Montedoglio dam through the rural aqueduct managed by Ente Acque Umbro Toscane (EAUT), with an "
    "intake at Paradiso in the municipality of Citerna, where a treatment plant of up to 400 l/s was "
    "built. Along the adduction main there are off-takes supplying all the municipalities of the Alta "
    "Valle del Tevere, from San Giustino to Umbertide'."
)
UA_QUOTE_APENNINE = (
    "Umbra Acque's 2025 sustainability report: 'the Apennine belt is characterised by a high "
    "availability of drinking water, mostly of spring origin and of very high quality'; the supply map "
    "marks the Scirca spring for Gubbio and the report cites 'the spring system of Santo Marzio (in the "
    "municipality of Gualdo Tadino)'. Company-wide 2025 abstraction: 76.8% wells, 16.0% springs."
)
UA_QUOTE_TRASIMENO_NC = (
    "Umbra Acque's 2025 sustainability report: 'the Lake Trasimeno area is characterised by the absence "
    "of water resources usable for drinking water, with the exception of the waters of Lake Trasimeno "
    "itself following specific regulatory derogations'; the same report says the Perugino-Trasimeno "
    "scheme reaches 'the municipalities of Trasimeno through two derivations serving the north-east and "
    "south-west of the lake'. No per-comune share is published."
)
UA_QUOTE_TUORO = (
    "Umbra Acque's 2025 sustainability report: a treatment plant 'between the reservoirs of Tuoro and "
    "Passignano sul Trasimeno ... treats water taken from the EAUT aqueduct and coming from the "
    "Montedoglio reservoir, with a capacity of 50 l/s and able to meet on its own the supply needs of "
    "the two lake municipalities'; the 2025 chapter adds that it is 'sufficient to guarantee the water "
    "supply of the municipalities of Tuoro and Passignano sul Trasimeno'."
)

# macro-aree from "Dettaglio dei Comuni per macro-aree" (p. 80) of the same report
UA_GROUPS = {
    "Perugino-Assisano": ["Assisi", "Bastia Umbra", "Bettona", "Cannara", "Corciano",
                          "Perugia", "Torgiano", "Valfabbrica"],
    "Medio Tevere": ["Collazzone", "Deruta", "Fratta Todina", "Marsciano", "Massa Martana",
                     "Monte Castello di Vibio", "Todi", "San Venanzo"],
    "Lago Trasimeno": ["Castiglione del Lago", "Città della Pieve", "Magione", "Paciano",
                       "Panicale", "Passignano sul Trasimeno", "Piegaro", "Tuoro sul Trasimeno"],
    "Alto Tevere": ["Citerna", "Città di Castello", "Lisciano Niccone", "Monte Santa Maria Tiberina",
                    "Montone", "Pietralunga", "San Giustino", "Umbertide"],
    "Alto Chiascio": ["Costacciaro", "Fossato di Vico", "Gualdo Tadino", "Gubbio",
                      "Scheggia e Pascelupo", "Sigillo"],
}
AVT_COMUNI = {"San Giustino", "Citerna", "Città di Castello", "Monte Santa Maria Tiberina",
              "Montone", "Umbertide"}
SURFACE_TWO = {"Tuoro sul Trasimeno", "Passignano sul Trasimeno"}
NEEDS_CHECK_UA = {"Castiglione del Lago", "Città della Pieve", "Magione", "Paciano", "Panicale",
                  "Piegaro"}
NEEDS_CHECK_AVT = {"Pietralunga", "Lisciano Niccone"}

# ----------------------------------------------------------------------- SII
SII_AMERINO = (
    "SII: 'a well field called Cerasola, able to produce up to 130 l/s ... which guarantees, through an "
    "inter-municipal aqueduct, the supply of all the municipalities of the Amerino district (Amelia, "
    "Lugnano in Teverina, Alviano, Guardea, Montecchio, Giove, Penna in Teverina and Attigliano)'."
)
SII_CASTEL = (
    "SII: 'two aqueducts fed by the new wells OV1 and OV4 which, besides integrating the needs of the "
    "city of Orvieto (OV1), guarantee the supply of the municipalities of Castel Giorgio and Castel "
    "Viscardo (OV4)'."
)
SII_COPPO = (
    "SII: 'the municipalities served by this aqueduct system are historically those of Montecastrilli "
    "and Avigliano Umbro, to which the municipality of Acquasparta was recently added, for which a "
    "connecting aqueduct was built from the Coppo well field (average output 50 l/s) to the main "
    "Vermigliola reservoir'."
)
SII_MINORI = (
    "SII: 'the minor systems include those that guarantee supply to the municipalities of "
    "Montegabbione, Monteleone di Orvieto, Allerona, Ficulle, Parrano, Fabro, Baschi, Montefranco, "
    "Polino, Otricoli and Calvi dell'Umbria. They are characterised by wells and/or springs of modest "
    "size (less than 10 l/s)'."
)
SII_ROWS = {
    "Terni": ("high",
        "SII: 'the most important system for size and number of users, fed by the Lupa springs, with a "
        "maximum recorded flow above 220 l/s, Peschiera and Pacce, and by the Peschiera, Pacce, Fontana "
        "di Polo and the recently built Terria well fields, characterised by deep wells with a maximum "
        "output above 300 l/s, as well as various other wells in the Terni basin'."),
    "Stroncone": ("medium",
        "SII: 'the main water centres are that of Pentima with a storage capacity of 4000 mc, which "
        "supplies the city of Terni and the connection with the Stroncone aqueduct' — the Ternano-Narnese "
        "system, fed by the Lupa, Peschiera and Pacce springs and by well fields."),
    "San Gemini": ("medium",
        "SII: 'Fontana di Polo which supplies the northern part of the city and some important "
        "neighbouring districts such as that of San Gemini' — a well field of the Ternano-Narnese system, "
        "which is fed by springs and wells only."),
    "Narni": ("high",
        "SII: 'the city of Narni and its hamlets are supplied through the Argentello well field from "
        "which, by means of a pumping system, the Portecchia reservoir, serving the historic centre, and "
        "Porta della fiera, serving the Scalo, are fed'."),
    "Arrone": ("high",
        "SII: 'the adductions of the Valnerina also guarantee supply to the municipality of Arrone "
        "through the Lupa spring'."),
    "Ferentillo": ("high",
        "SII: 'and to that of Ferentillo through the Pizzofalcone spring'; the same page cites the "
        "recently built well field in the municipality of Ferentillo, 'whose wells draw water at great "
        "depth from the aquifer of the massive limestones'."),
    "Amelia": ("high", SII_AMERINO),
    "Lugnano in Teverina": ("high", SII_AMERINO),
    "Alviano": ("high", SII_AMERINO),
    "Guardea": ("high", SII_AMERINO),
    "Montecchio": ("high", SII_AMERINO),
    "Giove": ("high", SII_AMERINO),
    "Penna in Teverina": ("high", SII_AMERINO),
    "Attigliano": ("high", SII_AMERINO),
    "Orvieto": ("medium",
        "SII: 'the main system supplying the city of Orvieto and the hamlets on the slopes of the cliff "
        "is mainly fed by the Sugano spring and marginally by some local resources' ('prevalentemente ... "
        "e marginalmente')."),
    "Castel Giorgio": ("high", SII_CASTEL),
    "Castel Viscardo": ("high", SII_CASTEL),
    "Porano": ("high",
        "SII: 'in the Vulsino territory there are also the plants serving the municipality of Porano, fed "
        "by a spring and a well'."),
    "Montecastrilli": ("high", SII_COPPO),
    "Avigliano Umbro": ("high", SII_COPPO),
    "Acquasparta": ("high", SII_COPPO),
    "Montegabbione": ("high", SII_MINORI),
    "Monteleone d'Orvieto": ("high", SII_MINORI),
    "Allerona": ("high", SII_MINORI),
    "Ficulle": ("high", SII_MINORI),
    "Parrano": ("high", SII_MINORI),
    "Fabro": ("high", SII_MINORI),
    "Baschi": ("high", SII_MINORI),
    "Montefranco": ("high", SII_MINORI),
    "Polino": ("high", SII_MINORI),
    "Otricoli": ("high", SII_MINORI),
    "Calvi dell'Umbria": ("high",
        SII_MINORI + " The same page adds that the Peschiera aqueduct (not managed by SII) 'currently "
        "supports the production of the Tarocco well field'."),
}
SII_NOTE = ("statement of the SII aqueduct system that serves this comune on the operator's page "
            "'I nostri acquedotti'; system-level, but the page names the comune and its intakes")

VUS_COMUNI = ["Bevagna", "Campello sul Clitunno", "Cascia", "Castel Ritaldi", "Cerreto di Spoleto",
              "Foligno", "Giano dell'Umbria", "Gualdo Cattaneo", "Montefalco",
              "Monteleone di Spoleto", "Nocera Umbra", "Norcia", "Poggiodomo", "Preci",
              "Sant'Anatolia di Narco", "Scheggino", "Sellano", "Spello", "Spoleto", "Trevi",
              "Vallo di Nera", "Valtopina"]
VUS_QUOTE = (
    "Valle Umbra Servizi's 2023 sustainability report: 'the Group's water supply comes from abstraction "
    "from springs, from extraction from underground aquifers and, to a minimal extent (about 2%), "
    "purchased from other parties (Umbra Acque S.p.A.)'; 'the water distributed by VUS ... comes from 288 "
    "springs and 39 wells'."
)
VUS_NOTE = ("utility-level: VUS supplies all 22 comuni of Sub-ambito 3 from springs and wells, with "
            "about 2% bought from Umbra Acque; no per-comune split published. Comune list: "
            + VUS_TERR)


def row(lau, name, pop, cat, conf, ev, sname, url, year, status, notes):
    return dict(country="IT", lau_id=lau, municipality=name, population=pop,
                current_category="", current_value_type="", found_category=cat,
                confidence=conf, evidence=ev, source_name=sname, source_url=url,
                year=year, status=status, notes=notes)


def main():
    import pandas as pd
    m = pd.read_csv(BASE / "municipalities.csv", dtype={"LAU_ID": str})
    by_name = {r.LAU_NAME: (r.LAU_ID, int(r.POP_2021)) for r in m.itertuples()}
    rows = []
    for name, (lau, pop) in by_name.items():
        if name in UA_GROUPS["Perugino-Assisano"]:
            rows.append(row(lau, name, pop, "Groundwater", "low", UA_QUOTE_GW, UA, UA_URL, "2025",
                            "found", "utility-level: Perugino-Assisano macro-area of Umbra Acque, fed by "
                            "the Perugino-Trasimeno scheme (springs and well fields); company-wide 92.8% "
                            "of abstraction is groundwater"))
        elif name in UA_GROUPS["Medio Tevere"]:
            rows.append(row(lau, name, pop, "Groundwater", "low", UA_QUOTE_MVT, UA, UA_URL, "2025",
                            "found", "utility-level: Medio Tevere macro-area of Umbra Acque, fed by the "
                            "Pasquarella well field (Media Valle del Tevere scheme)"))
        elif name in UA_GROUPS["Alto Chiascio"]:
            rows.append(row(lau, name, pop, "Groundwater", "low", UA_QUOTE_APENNINE, UA, UA_URL, "2025",
                            "found", "utility-level: Alto Chiascio macro-area of Umbra Acque; local "
                            "springs and wells (Scirca, Santo Marzio), no surface intake named"))
        elif name in SURFACE_TWO:
            rows.append(row(lau, name, pop, "Surface water", "medium", UA_QUOTE_TUORO, UA, UA_URL, "2025",
                            "found", "the Tuoro sul Trasimeno plant treats Montedoglio (Tevere) water "
                            "delivered by EAUT and covers the needs of this comune on its own"))
        elif name in AVT_COMUNI:
            rows.append(row(lau, name, pop, "Surface water", "medium", UA_QUOTE_AVT, UA, UA_URL, "2025",
                            "found", "group statement: AVT scheme (Montedoglio surface water, treated at "
                            "Citerna) serves the Alta Valle del Tevere from San Giustino to Umbertide; "
                            "61,000 of the macro-area's 73,770 inhabitants are on it"))
        elif name in NEEDS_CHECK_UA:
            rows.append(row(lau, name, pop, "", "", UA_QUOTE_TRASIMENO_NC, UA, UA_URL, "2025",
                            "needs check", "Umbra Acque: the Trasimeno comuni receive the "
                            "Perugino-Trasimeno scheme (springs and wells), but the report also says lake "
                            "water is used for drinking water under derogations; no per-comune share or "
                            "intake list found"))
        elif name in NEEDS_CHECK_AVT:
            rows.append(row(lau, name, pop, "", "", UA_QUOTE_AVT, UA, UA_URL, "2025", "needs check",
                            "Umbra Acque places this comune in the Alto Tevere macro-area, supplied by "
                            "the surface-water AVT scheme; the report does not name an off-take for it "
                            "and local springs/wells are likely, so the share is unknown"))
        elif name in SII_ROWS:
            conf, ev = SII_ROWS[name]
            rows.append(row(lau, name, pop, "Groundwater", conf, ev, SII, SII_URL, "2026", "found",
                            SII_NOTE))
        elif name in VUS_COMUNI:
            rows.append(row(lau, name, pop, "Groundwater", "low", VUS_QUOTE, VUS, VUS_URL, "2023",
                            "found", VUS_NOTE))
        else:
            raise SystemExit(f"unassigned comune: {name}")
    rows.sort(key=lambda r: r["lau_id"])
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
