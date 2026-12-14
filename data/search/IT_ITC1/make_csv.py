#!/usr/bin/env python3
"""Build data/search/IT_ITC1.csv (Piemonte, NUTS 2 ITC1) from municipalities.csv.

One row per GISCO LAU 2021 comune. The evidence is
  (a) the operator-level statement of the water utility that serves the comune,
      with the operator read from the per-comune table of the Regione Piemonte
      Osservatorio regionale dei servizi idrici integrati (OrSII), Allegato 1-6,
      Anno 2025 (data updated December 2025); or
  (b) `needs check` where the operator is known but publishes no source split;
  (c) `no source found` for comuni that run their own acquedotto in economia.

Run from the repository root:
    python data/search/IT_ITC1/make_csv.py

Inputs (produced by ../helpers in this folder, not committed):
    municipalities.csv   LAU 2021 list filtered to the eight Piemonte provinces
    gestori_final.json   {istat_code: {ato, name, gestore}} from the OrSII annexes
"""
import csv
import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "IT_ITC1.csv"
HEADER = [
    "country", "lau_id", "municipality", "population", "current_category",
    "current_value_type", "found_category", "confidence", "evidence",
    "source_name", "source_url", "year", "status", "notes",
]
OR_SII = "https://www.regione.piemonte.it/web/sites/default/files/media/documenti/2026-02/02-allegato_ato_{}.pdf"

# --- operator statements ------------------------------------------------------
# key: canonical operator name as produced by parse_gestori.py
OP = {}


def op(name, url, year, cat, conf, evidence, notes):
    OP[name] = dict(url=url, year=year, cat=cat, conf=conf, evidence=evidence, notes=notes)


op("SMAT S.p.A.",
   "https://www.smatorino.it/servizi-idrici-integrati", "undated", "Groundwater", "low",
   "SMAT, the in-house operator of the whole ATO 3 Torinese, states that of the water it "
   "abstracts \"64% of the volume of the water distributed comes from wells, 17% from springs "
   "and 19% from surface sources\" [\"il 64% del volume dell'acqua distribuita proviene da "
   "pozzi, il 17% da sorgenti ed il 19% da fonti di origine superficiale\"], over 293 comuni.",
   "utility-level: ATO-wide statement of the operator, not a measurement for this comune. "
   "Springs and wells are both groundwater, so 81% of the volume is groundwater (majority "
   "rule). SMAT's 2024 report gives 64% wells / 17% springs / 19% surface for 2024; the ATO 3 "
   "annex (OrSII) gives 53.1 Mm3 springs + 202.0 Mm3 wells against 61.7 Mm3 surface in 2024. "
   "Como-style lake intakes do not exist here; the surface intakes are the Po at Moncalieri/"
   "La Loggia and torrents (Malone, Messa, Chisone).")

op("Acqua Novara.VCO S.p.A.",
   "https://www.acquanovaravco.eu/gestione-acquedotti",
   "undated", "Groundwater", "low",
   "Acqua Novara.VCO, operator of 138 comuni in ATO 1, lists its supply sources as \"442 "
   "natural springs\", mostly in mountain woodland, \"275 wells\" drawing from the aquifers of "
   "the plain down to 200 m, and \"39 intake points (derivations) from torrents and lakes\".",
   "utility-level: company-wide count of sources, not a measurement for this comune (717 of "
   "the 756 works are groundwater). A new lake intake at Verbania (Lago Maggiore) was under "
   "construction in 2026 and is not yet in service, so the surface share is still small.")

op("ACDA S.p.A. (Co.Ge.S.I.)",
   "https://www.acda.it/acda122/wp-content/hidden/uploads/2025/09/ACDA-Bilancio-di-Sostenibilita-2024.pdf",
   "2024", "Groundwater", "low",
   "ACDA, the operational company of the Co.Ge.S.I. gestore unico for the Cuneese, reports "
   "that of 41,573,868 m3 abstracted in 2024, 34,512,314 m3 came from springs and 7,061,554 "
   "m3 from wells, and that \"in 2024 there was no abstraction from watercourses, lakes or "
   "artificial reservoirs\" [\"non vi è stato alcun prelievo da corsi d'acqua, laghi o bacini "
   "artificiali\"], over 740 sources and 109 comuni.",
   "utility-level: company-wide statement, not a measurement for this comune. Springs and "
   "wells are both groundwater, 100% of the volume. Co.Ge.S.I. Scrl is the gestore unico of "
   "ATO 4 and ACDA one of its operating companies, so the statement is applied only to the "
   "comuni the OrSII table assigns to ACDA.")

op("Consorzio Comuni Acquedotto Monferrato",
   "https://ccam.it/wp-content/uploads/2026/03/fascicolo-bilancio-2024.pdf",
   "2024", "Groundwater", "low",
   "The Consorzio dei Comuni per l'Acquedotto del Monferrato (CCAM) states that \"the "
   "Consortium's aqueduct system is fed by the well field of Cascina Giarrea, in the "
   "municipality of Saluggia (VC)\" [\"Il sistema acquedottistico del Consorzio è alimentato "
   "dal campo pozzi di Cascina Giarrea, localizzato nel Comune di Saluggia (VC)\"], for its 99 "
   "consortium comuni in Asti, Alessandria and Torino.",
   "utility-level: single well field said to feed the whole consortium network, not a "
   "measurement for this comune. The ATO 5 annex reports 25.81 Mm3 abstracted in 2024 with "
   "0 from springs and 0 from surface water (ATO-wide, README only).")

op("Amag S.p.A.",
   "https://www.gruppoamag.it/wp-content/uploads/Report-Gruppo-Amag-2024.pdf", "2024",
   "Groundwater", "low",
   "AMAG Reti Idriche (from 2025 SoGeRI), operator of ATO 6 Alessandrino, lists its supply "
   "sources as \"83 wells, 30 springs, 5 intakes from surface watercourses, 1 artificial lake\" "
   "for the 60 comuni it serves, and states that the catchment basin is the river Bormida "
   "and, at the end, the Tanaro.",
   "utility-level: operator-wide count of sources, not a measurement for this comune; no "
   "volumes published. 113 of the 119 works are groundwater (wells and springs). The "
   "surface intakes and the artificial lake at Ponzone Bric Berton serve part of the network, "
   "so individual comuni may differ.")

op("ASP S.p.A. (Asti)",
   "https://asp.asti.it/idrico-integrato/acquedotto", "undated", "Groundwater", "medium",
   "ASP, which manages the aqueduct of the city of Asti only, states that its aqueduct "
   "\"originates from the Cantarana well field, at Bonoma, where there are thirteen wells and "
   "the water treatment plant\" [\"ha origine dal campo pozzi di Cantarana, in località "
   "Bonoma, dove si trovano tredici pozzi e l'impianto per il trattamento dell'acqua\"].",
   "city-level: the utility serves exactly this one comune, so the statement covers the whole "
   "supply of Asti. Groundwater = wells only.")

op("Acquedotto Valtiglione S.p.A.",
   "https://ato5astigiano.it/registropubblicazione/delibere/2022/del_2022_10_28_22.pdf", "2022",
   "Groundwater", "low",
   "The ATO 5 plan states that for the Acquedotto Valtiglione \"the supply sources are three\" "
   "and that its water \"is taken from the well field at località Daghina in the municipality "
   "of Ferrere\" [\"L'acqua è prelevata dal campo pozzi situato in località Daghina nel Comune "
   "di Ferrere\"], nine wells in the Valle Maggiore, plus water bought from ASP and CCAM.",
   "utility-level: statement about the consortium's own well field plus imports from two "
   "other groundwater systems (ASP at Cantarana, CCAM at Cascina Giarrea), not a measurement "
   "for this comune. All three sources are wells.")

op("Acquedotto della Piana S.p.A.",
   "https://ato5astigiano.it/registropubblicazione/delibere/2022/del_2022_10_28_22.pdf", "2022",
   "Groundwater", "low",
   "The ATO 5 plan states that \"Acquedotto della Piana S.p.A. manages several water "
   "extraction sites for the 18 comuni in which it holds the water service\" and lists eleven "
   "well fields (San Paolo Solbrito, Buttigliera d'Asti, Antignano, Cellarengo, Cisterna "
   "d'Asti, Ferrere, Monale, San Damiano, Tigliole, Villafranca d'Asti, Valfenera).",
   "utility-level: the operator's own list of eleven well fields, no spring or surface "
   "intake, not a measurement for this comune.")

# other operators: the OrSII table names them but no source split was found
NEEDS = {
    "SII S.p.A.": ("https://www.siispa.it/", "2026",
        "SII describes its aqueduct as \"a complex water scheme that interconnects springs, "
        "surface water, reservoirs and deep aquifers\" [\"un complesso schema idrico che "
        "interconnette sorgenti, acque superficiali, invasi e falde profonde\"], without "
        "publishing a share for any of them, so no kind can be shown to be above 50%.",
        "needs check: mixed scheme named by the operator but no share. From 1 May 2026 the "
        "ATO 2 service passed to BCV Acque S.p.A."),
    "Gestione Acqua S.p.A.": ("https://www.acosspa.it/wp-content/uploads/2026/03/Bochure_Definitiva-2025_compressed.pdf", "2025",
        "Gestione Acqua (Gruppo ACOS) reports \"98 capture points and 131 wells\" for the 73 "
        "comuni of the Novese-Tortonese-Ovadese, and states that the water of Novi Ligure is "
        "taken from wells along the Scrivia whose water \"must be considered surface water in "
        "all respects\" [\"va considerata come se fosse di natura superficiale a tutti gli "
        "effetti\"], so the scheme mixes true groundwater and riverbank wells.",
        "needs check: no volume or share by kind; riverbank wells at Bettole di Novi are "
        "classified as surface water by the operator itself."),
    "Idrablu S.p.A.": ("https://www.regione.piemonte.it/web/sites/default/files/media/documenti/2026-02/02-allegato_ato_1.pdf", "2025",
        "The OrSII ATO 1 annex names Idrablu S.p.A. as the operator of 18 comuni in the Val "
        "d'Ossola, but no statement on the kind of source it distributes was found.",
        "needs check: operator known, source type not published on the pages opened here."),
}
for k, (url, year, ev, note) in NEEDS.items():
    OP[k] = dict(url=url, year=year, cat="", conf="", evidence=ev, notes=note)

# operators named in the table but with no split found: same treatment
for k in ("Co.Ge.S.I. Scrl", "Egea Acque S.p.A. (AETA)", "Cordar Biella Servizi S.p.A.",
          "Cordar Valsesia S.p.A.", "AM+ S.p.A.", "ASM Vercelli S.p.A.",
          "Comuni Riuniti Belforte Monferrato S.r.l.", "CALSO S.p.A. (Co.Ge.S.I.)",
          "Alpi Acque S.p.A. (Co.Ge.S.I.)", "ALSE S.p.A. (Co.Ge.S.I.)",
          "Mondo Acqua S.p.A. (Co.Ge.S.I.)", "SISI S.r.l. (Co.Ge.S.I.)",
          "Infernotto Acqua S.r.l. (Co.Ge.S.I.)",
          "Società Cooperativa Acqua Potabile di Chiaverano e Bienca"):
    OP.setdefault(k, dict(url="", year="", cat="", conf="", evidence="", notes=""))

# --- build rows ---------------------------------------------------------------
lau = pd.read_csv(BASE / "municipalities.csv", dtype={"LAU_ID": str})
gest = json.load(open(BASE / "gestori_final.json"))
avg = pd.read_csv(BASE.parent.parent / "places_it_average_communes.csv", dtype={"lau_id": str})
avg = avg.set_index("lau_id")["category"].to_dict()

rows = []
for _, m in lau.iterrows():
    code = m.LAU_ID
    g = gest.get(code, {}).get("gestore", "")
    ato = gest.get(code, {}).get("ato", "")
    info = OP.get(g)
    rec = dict(country="IT", lau_id=code, municipality=m.LAU_NAME,
               population=int(m.POP_2021),
               current_category=avg.get(code, ""), current_value_type="average",
               found_category="", confidence="", evidence="", source_name="",
               source_url="", year="", status="", notes="")
    if info and info["cat"]:
        rec.update(found_category=info["cat"], confidence=info["conf"],
                   evidence=info["evidence"], source_name=g, source_url=info["url"],
                   year=info["year"], status="found",
                   notes=info["notes"] + f" Operator per comune from OrSII 2025, ATO {ato}.")
    elif info and info["evidence"]:
        rec.update(evidence=info["evidence"], source_name=g, source_url=info["url"],
                   year=info["year"], status="needs check",
                   notes=info["notes"] + f" Operator per comune from OrSII 2025, ATO {ato}.")
    elif g == "Comune in economia":
        rec.update(status="no source found",
                   notes=f"The comune runs its own acquedotto (\"gestione in economia\", "
                         f"OrSII 2025, ATO {ato}); no published statement on the kind of "
                         f"source was found for it: not searched (time box).")
    else:
        rec.update(status="needs check", source_name=g or "unknown",
                   source_url=OR_SII.format(ato) if ato else "", year="2025",
                   evidence="The OrSII 2025 per-comune table names the operator of this "
                            "comune but no statement on the kind of source it distributes was "
                            "found.",
                   notes=f"needs check: operator '{g or 'not legible'}' (OrSII 2025, ATO {ato}); "
                         f"no source-type statement found.")
    rows.append(rec)

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=HEADER, quoting=csv.QUOTE_MINIMAL)
    w.writeheader()
    w.writerows(rows)
print(len(rows), "rows written to", OUT)
import collections
print(collections.Counter(r["status"] for r in rows))
print(collections.Counter(r["found_category"] for r in rows))
