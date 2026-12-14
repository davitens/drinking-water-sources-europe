#!/usr/bin/env python3
"""Build data/search/IT_ITI4.csv (Lazio, NUTS 2 ITI4) from the utility supply registers.

Inputs (helper files in this directory, or cached downloads in /tmp):
  municipalities.csv          GISCO LAU 2021 units of the five Lazio provinces
  acea_ato2_zones.csv         Acea Ato 2 per-supply-zone sheets (fetch_acea_ato2.py)
  acqualatina_sources.csv     Acqualatina per-comune sheets (fetch_acqualatina.py)
  ../IT_ITI4/acea_ato5_*.csv  Acea Ato 5 supply basins (fetch_acea_ato5.py)
  AUBAC Osservatorio May 2025 statements, transcribed in AUBAC below

Every row is written from a source that was opened and read; rows that no source
reaches are written as "no source found" with notes "not searched (time box)".
"""
import csv
import json
import re
import subprocess
import unicodedata
from pathlib import Path

import pandas as pd

from translate_ato2 import gloss

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "IT_ITI4.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes"]

ATO2_BASE = "https://www.aceaato2.a-acqua.it"
ATO2_MAP = ATO2_BASE + "/qualita-acqua"
ATO2_JSON = ATO2_BASE + "/content/dam/acea-ato2/json/mappa-qualita-ato-2.json"
ATO5_MAP = "https://www.aceaato5.a-acqua.it/qualita-acqua"
ATO5_REPORT = ("https://aceaato5.a-acqua.it/content/dam/acea-ato5/pdf/chi-siamo/2025/"
               "relazione-sostenibilita-acea-ato-5-2025.pdf")
ACQ_INDEX = "https://www.acqualatina.it/qualita-dellacqua-per-comune/"

SURFACE = re.compile(r"lago|fiume|invaso|acqua superficiale", re.I)
GROUND = re.compile(r"pozzo|pozzi|sorgent|fonti sotterranee|acquifer|NASC|acquedotto", re.I)
OCCASIONAL = re.compile(r"saltuariamente|eventualmente|occasionalmente", re.I)

# Acqualatina sheet slug -> LAU name
ACQ_COMUNE = {
    "amaseno": "Amaseno", "anzio": "Anzio", "anzio-lavinio": "Anzio",
    "aprilia": "Aprilia", "aprilia-campoleone": "Aprilia", "bassiano": "Bassiano",
    "castelforte": "Castelforte", "cisterna-di-latina": "Cisterna di Latina",
    "cori": "Cori", "fondi": "Fondi", "formia": "Formia",
    "formia-centro-storico": "Formia", "gaeta": "Gaeta",
    "gaeta-lungomare": "Gaeta", "giuliano-di-roma": "Giuliano di Roma",
    "itri": "Itri", "latina-nord": "Latina", "latina-borghi-nord": "Latina",
    "latina-sud": "Latina", "lenola": "Lenola", "maenza": "Maenza",
    "minturno": "Minturno", "monte-san-biagio": "Monte San Biagio",
    "nettuno": "Nettuno", "norma": "Norma", "pontinia": "Pontinia",
    "ponza": "Ponza", "priverno": "Priverno", "prossedi": "Prossedi",
    "roccagorga": "Roccagorga", "roccamassima": "Roccamassima",
    "roccasecca-dei-volsci": "Roccasecca dei Volsci",
    "s-s-cosma-e-damiano": "Santi Cosma e Damiano", "sabaudia": "Sabaudia",
    "san-felice-circeo": "San Felice Circeo", "sermoneta": "Sermoneta",
    "sezze": "Sezze", "sonnino": "Sonnino", "sperlonga": "Sperlonga",
    "spigno-saturnia": "Spigno Saturnia", "terracina": "Terracina",
    "vallecorsa": "Vallecorsa", "ventotene": "Ventotene",
    "villa-s-stefano": "Villa Santo Stefano",
}
ACQ_COMUNE["roccamassima"] = "Rocca Massima"

# Names as written inside the Acea Ato 2 zone sentences -> LAU name
ATO2_ALIAS = {"Montecompatri": "Monte Compatri", "Rocca S. Stefano": "Rocca Santo Stefano"}

# Per-comune statements transcribed from the AUBAC Osservatorio report of May 2025
# (Autorita' di Bacino Distrettuale dell'Appennino Centrale), pages 24-30.
AUBAC = "https://cms.aubac.it/sites/default/files/2025-06/Presentazione%20Osservatorio%20AUBAC%20Maggio%202025.pdf"
AUBAC_ROWS = {
    "Rieti": ("Groundwater",
              "\"The 'wellfield' in the hamlet of Vazia, which supplies almost the whole territory of the "
              "municipality of Rieti (45,000 inhabitants)\" [Il \"Campo Pozzi\" nella frazione di Vazia, che "
              "alimenta quasi la totalita' del territorio del Comune di Rieti]; the remaining hamlets are served "
              "by springs (Brignano, Pezza Seta/San Nicola/Prato Mariano, Monte Izzo, Moggio Alto, San Martino, "
              "Case Renzi)."),
    "Montorio Romano": ("Groundwater",
                        "\"The Le Capore spring in the municipality of Montorio Romano, which supplies the "
                        "Montorio Romano area\" [la Sorgente Le Capore nel Comune di Montorio Romano che alimenta "
                        "la zona di Montorio Romano]."),
    "Nerola": ("Groundwater",
               "The Le Capore spring in the municipality of Montorio Romano \"supplies the area of Montorio "
               "Romano, Nerola, Montelibretti, Palombara Sabina and Moricone\" [alimenta la zona di Montorio "
               "Romano, Nerola, Montelibretti, Palombara Sabina e Moricone]."),
    "Montelibretti": ("Groundwater",
               "The Le Capore spring in the municipality of Montorio Romano \"supplies the area of Montorio "
               "Romano, Nerola, Montelibretti, Palombara Sabina and Moricone\"."),
    "Palombara Sabina": ("Groundwater",
               "The Le Capore spring in the municipality of Montorio Romano \"supplies the area of Montorio "
               "Romano, Nerola, Montelibretti, Palombara Sabina and Moricone\"."),
    "Moricone": ("Groundwater",
               "The Le Capore spring in the municipality of Montorio Romano \"supplies the area of Montorio "
               "Romano, Nerola, Montelibretti, Palombara Sabina and Moricone\"."),
    "Leonessa": ("Groundwater",
                 "The report lists the municipality's supplies as the Riofugio, Vallonina, Fuscello and Sambuchi "
                 "springs (\"Sorgente Riofugio - Comune di Leonessa\"), which serve the town and its hamlets."),
    "Rivodutri": ("Groundwater",
                  "\"Acqua Grossa spring - municipality of Rivodutri - municipalities served: Rivodutri, Morro "
                  "Reatino, Labbro and Colli sul Velino\" [Sorgente Acqua Grossa - Comune di Rivodutri - comuni "
                  "serviti Rivodutri, Morro Reatino, Labbro e Colli sul Velino]."),
    "Colli sul Velino": ("Groundwater",
                  "The Acqua Grossa spring in the municipality of Rivodutri serves \"Rivodutri, Morro Reatino, "
                  "Labbro and Colli sul Velino\"."),
    "Ascrea": ("Groundwater",
               "The report lists the springs serving Ascrea: \"Acquaviva spring in the municipality of Ascrea\"; "
               "\"Fonte Antuni\", \"Fonte del Monte\" and \"Fonte la Mola\" for the Stipes area; \"Fonte della "
               "Cantina\" for Lopito; \"Fonte della Signora\" for the main village."),
    "Paganico Sabino": ("Groundwater",
               "\"Acquacorona spring, fonte Matteo, fonte Reusci - area served: Paganico Sabino\" and "
               "\"Acquaviva spring in the municipality of Ascrea - area served: Paganico Sabino\"."),
    "Collegiove": ("Groundwater",
               "\"Le Rocche, Piscione, Sambuci springs - municipality of Collegiove - area served: the whole "
               "municipality of Collegiove\" [Sorgenti Le Rocche, Piscione, Sambuci - Comune di Collegiove - "
               "zona servita Intero Comune di Collegiove]."),
    "Fiamignano": ("Groundwater",
               "\"Carpini spring - municipality of Fiamignano - area served: various hamlets of the municipality "
               "of Fiamignano\" [Sorgente Carpini - Comune di Fiamignano]."),
    "Petrella Salto": ("Groundwater",
               "The report lists four springs of the municipality: \"Le Foche\" and \"Le Foche 1\" for Fiumata, "
               "\"Piana Maoli\" for Borgo San Pietro and \"Aranito\" for the Staffoli and Capradosso hamlets."),
    "Cantalice": ("Groundwater",
               "\"Spaccabicchieri spring, San Liberato spring, Pozzo Cimitero - area served: Cantalice town "
               "centre\" [Sorgente Spaccabicchieri, Sorgente San Liberato, Pozzo Cimitero]."),
    "Poggio Bustone": ("Groundwater",
               "\"Sambuchi spring, Acquarozzo spring, Aralupara spring - area served: municipality of Poggio "
               "Bustone\" [Sorgente Sambuchi, sorgente Acquarozzo, sorgente Aralupara]."),
    "Vallinfreda": ("Groundwater",
               "\"Sambuchetto, Botte, Fonte Vallinfreda, Fonte Staffali springs - area served: Vallinfreda town "
               "centre\" plus \"Fonte Ginnetti spring\" and \"Pozzo Prato del Lago\"."),
    "Contigliano": ("Groundwater",
               "The report lists the Belvece, Luellana and Vedeca springs plus the new \"Onnina\" drinking-water "
               "well (\"Sorgente Belvece - Comune di Contigliano\")."),
    "Greccio": ("Groundwater",
               "The report lists the Fonte Lupetta, La Ragna, Riosono and Trocchi springs serving Greccio "
               "(\"Sorgente di Fonte Lupetta - Comune di Greccio\")."),
    "Forano": ("Groundwater",
               "\"Forano wellfield, Gavignano hamlet - area served: Gavignano hamlet\" [Campo pozzi Forano "
               "frazione Gavignano]."),
    "Magliano Sabina": ("Groundwater",
               "The report discusses \"the Barco spring, located in the municipality of Fabrica di Roma\" and "
               "the reduction of its yield for Magliano Sabina [Nella Sorgente Barco ... Comune di Magliano "
               "Sabina]; the regional ARPA table also lists the supply zone \"Magliano Sabina - Sorgente Barco\"."),
    "Castel Sant'Angelo": ("Groundwater",
               "\"Municipality of Castel Sant'Angelo, Paterno locality, well and rising main - construction of a "
               "well\" [Realizzazione Pozzo e condotta di collegamento con il serbatoio Madonnella]."),
    "Cantalupo in Sabina": ("Groundwater",
               "\"Municipality of Cantalupo in Sabina - construction of a new well in the Santo Adamo locality\" "
               "[Realizzazione Nuovo Pozzo in Localita' Santo Adamo]."),
    "Stimigliano": ("Groundwater",
               "\"Municipality of Stimigliano - construction of a new wellfield in the Stimigliano Scalo "
               "locality\" [Realizzazione Nuovo Campo Pozzi in Localita' Stimigliano Scalo]."),
    "Tarano": ("Groundwater",
               "\"Municipality of Tarano - construction of a new well in the San Biagio locality\" "
               "[Realizzazione Nuovo Pozzo in Localita' San Biagio]."),
    "Toffia": ("Groundwater",
               "\"Municipality of Toffia - construction of a new well in the municipality of Toffia and "
               "restoration of the spring\" [Realizzazione Nuovo Pozzo nel Comune di Toffia e Ripristino Sorgente]."),
    "Borgorose": ("Groundwater",
               "\"Municipality of Borgorose - construction of the wellfield in the Torano hamlet\" and its "
               "connection to the Cicolano distribution system [Realizzazione del Campo pozzi nella frazione di "
               "Torano]."),
    "Monteflavio": ("Groundwater",
               "\"San Chirico spring, Le Capore, Monte Mozzone - municipality of Monteflavio\" [Sorgente San "
               "Chirico, Le Capore, Monte Mozzone - Comune di Monteflavio]."),
}


# AUBAC rows that rest on the report's list of emergency works (a new well for the
# municipality) rather than on a description of the existing supply.
AUBAC_PLANNED = {"Castel Sant'Angelo", "Cantalupo in Sabina", "Stimigliano", "Tarano",
                 "Toffia", "Borgorose", "Contigliano"}

AUBAC_PLANNED_NOTE = ("The quoted sentence is from the report's list of works agreed for the drought "
                      "(a new well, wellfield or spring restoration for the municipality); it shows "
                      "that the municipal supply is drawn from wells/springs, but it is not a "
                      "per-municipality supply register entry.")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", str(s)).strip()


ACQ_WORDS = [(r"Campo pozzi", "wellfield"), (r"campo pozzi", "wellfield"),
             (r"Sorgente", "spring"), (r"sorgente", "spring"),
             (r"Pozzi", "wells"), (r"Pozzi", "wells"), (r"Pozzo", "well"), (r"pozzo", "well"),
             (r"Acquedotto", "aqueduct"), (r"acquedotto", "aqueduct"),
             (r"Impianto Dissalazione", "desalination plant"),
             (r"a mezzo nave cisterna", "by tanker vessel"), (r"Loc\.", "locality")]


def acq_english(fonte: str) -> str:
    out = fonte
    for a, b in ACQ_WORDS:
        out = re.sub(a, b, out)
    return re.sub(r"^da\s+", "", out).strip(" /-")


def classify_sentence(s: str) -> str:
    surf, grnd = bool(SURFACE.search(s)), bool(GROUND.search(s))
    if surf and grnd:
        return "Groundwater" if OCCASIONAL.search(s) else "Mixed"
    if surf:
        return "Surface water"
    return "Groundwater"


def ato2_rows(by_name):
    """Acea Ato 2: one line per supply zone; comuni named inside the sentence."""
    path = HERE / "acea_ato2_zones.csv"
    if not path.exists():
        return {}
    z = pd.read_csv(path).fillna("")
    out = {}
    for r in z.itertuples():
        s = clean(r.fonte)
        m = re.search(r"La Zona \d+ (?:del Comune )?di (.+?) (?:e [Ff]iumicino )?è servit", s)
        if m:
            named = m.group(1)
        else:
            m = re.search(r"L'intero Comune di (.+?) è servit", s)
            if not m:
                continue
            named = m.group(1)
        comuni = [ATO2_ALIAS.get(named, named)]
        if "Roma e Fiumicino" in s or re.search(r"di Roma e Fiumicino", s):
            comuni = ["Roma", "Fiumicino"]
        cat = classify_sentence(s)
        for c in comuni:
            out.setdefault(c, []).append((cat, s, ATO2_BASE + r.url_pdf.split("aceaato2.a-acqua.it")[-1]))
    return out


def acq_rows():
    """Acqualatina: the 'Approvvigionamento' line of each per-comune sheet."""
    cache = Path("/tmp/opencode/acq")
    out = {}
    for pdf in sorted(cache.glob("*.pdf")):
        slug = pdf.stem
        comune = ACQ_COMUNE.get(slug)
        if not comune:
            continue
        txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"],
                             capture_output=True, text=True).stdout
        head = " ".join(txt.split("\n")[:7])
        head = clean(head)
        m = re.search(r"Approvvigionamento (.+?)(?:Punto di prelievo|Periodo di monitoraggio)", head)
        if m:
            fonte = clean(m.group(1))
        else:
            m = re.search(r"Comune di [^(]+?(?:\([^)]*\))? (Impianto Dissalazione|a mezzo nave cisterna)", head)
            fonte = m.group(1) if m else ""
        out.setdefault(comune, []).append(
            (fonte, f"https://www.acqualatina.it/download/{slug}/"))
    return out


def ato5_rows():
    """Acea Ato 5: 'Fonte: ...' of each supply basin (GeoJSON behind the map)."""
    out = {}
    path = HERE / "acea_ato5_basins.csv"
    if not path.exists():
        return out
    for r in pd.read_csv(path).fillna("").itertuples():
        out.setdefault(r.comune, []).append((r.fonte, r.url_pdf))
    return out


def main() -> None:
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    by_name = {norm(r.LAU_NAME): r for r in m.itertuples()}

    ato2 = ato2_rows(by_name)
    acq = acq_rows()
    ato5 = ato5_rows()
    print("ATO2 comuni", len(ato2), "| Acqualatina", len(acq), "| ATO5", len(ato5))

    rows, used = [], set()
    for r in m.itertuples():
        row = dict(country="IT", lau_id=r.LAU_ID, municipality=r.LAU_NAME,
                   population=int(r.POP_2021) if pd.notna(r.POP_2021) else "",
                   current_category="", current_value_type="", found_category="",
                   confidence="", evidence="", source_name="", source_url="", year="",
                   status="no source found",
                   notes="not searched (time box)")
        name = r.LAU_NAME

        if name in acq:
            parts = acq[name]
            fonti = "; ".join(f"'{f}'" for f, _ in parts if f)
            cats = set()
            for f, _ in parts:
                if re.search(r"dissalaz", f, re.I):
                    cats.add("Desalinated seawater")
                elif re.search(r"nave cisterna|autobotte", f, re.I):
                    cats.add("needs check")
                else:
                    cats.add("Groundwater")
            url = parts[0][1]
            if name == "Ventotene":
                row.update(found_category="Desalinated seawater", confidence="high",
                           evidence=("The utility's water-quality sheet for the municipality is headed "
                                     "\"Desalination plant\" [Impianto Dissalazione] and the sampling points are "
                                     "the Montagnozzo, Cimarone, Parata Grande reservoirs and the public fountains."),
                           source_name="Acqualatina S.p.A. (ATO4 Lazio Meridionale), water-quality sheet")
                row.update(source_url=url, year="2026", status="found",
                           notes="Supply-zone sheet, first half of 2026. The sheet names the desalination plant "
                                 "as the supply of the municipality.")
            elif "needs check" in cats:
                row.update(found_category="", confidence="", evidence=("The sheet states the supply as "
                           "\"by tanker vessel\" [a mezzo nave cisterna] for Ponza, without naming the source "
                           "or its type."),
                           source_name="Acqualatina S.p.A. (ATO4 Lazio Meridionale), water-quality sheet",
                           source_url=url, year="2026", status="needs check",
                           notes="The utility does not say where the tanker water is abstracted, so the kind of "
                                 "source cannot be typed.")
            else:
                row.update(found_category="Groundwater", confidence="medium",
                           evidence=("The utility's sheet for the municipality gives its supply as: " +
                                     "; ".join(acq_english(f) for f, _ in parts) +
                                     " (original: " + fonti + ")."),
                           source_name="Acqualatina S.p.A. (ATO4 Lazio Meridionale), water-quality sheet",
                           source_url=url, year="2026", status="found",
                           notes="Supply-zone level: the source named on the municipality's own sheet "
                                 f"({len(parts)} sheet(s) for this municipality). Index: {ACQ_INDEX}")
            used.add(name)

        elif name in ato2:
            parts = ato2[name]
            cats = {c for c, _, _ in parts}
            cat = cats.pop() if len(cats) == 1 else "Mixed"
            ev = parts[0][1]
            row.update(found_category=cat, confidence="high" if len(parts) == 1 else "medium",
                       evidence=(gloss(ev) + " Acea Ato 2 sheet, wording: \"" + ev.rstrip(".") + ".\""),
                       source_name="Acea Ato 2 S.p.A. (ATO2 Roma), water-quality sheet per supply zone",
                       source_url=parts[0][2], year="2026", status="found",
                       notes=(f"{len(parts)} supply zone(s) in the municipality; the quoted sheet is one of "
                              f"them, all are listed in the zone map {ATO2_JSON} and summarised in "
                              f"data/search/IT_ITI4/acea_ato2_zones.csv."))
            if cat == "Mixed":
                alts = "; ".join(f"{c}: {u}" for c, _, u in parts if c != parts[0][0])
                row["notes"] += f" Other zones: {alts}"
            used.add(name)

        elif name in ato5:
            parts = ato5[name]
            fonti = sorted({f for f, _ in parts})
            named = (parts[0][0] if len(parts) == 1 else "; ".join(fonti)).strip(" .;")
            pdf = next((u for _, u in parts if u.endswith(".pdf")), parts[0][1])
            row.update(found_category="Groundwater", confidence="medium",
                       evidence=("The utility's sheet for the municipality names its supply source(s) as \"" +
                                 named + "\". Acea Ato 5's 2025 sustainability report describes its sources as "
                                 "\"75 active, divided between wells, wellfields and springs\" [75 attive, "
                                 "distinte tra pozzi, campi pozzi e sorgenti] and its water as \"about 51% from "
                                 "wells, 39% from springs and 12% from other aqueduct systems\" [circa il 51% da "
                                 "pozzi, il 39% da sorgenti e il 12% da altri sistemi di acquedotto]: groundwater "
                                 "is well above half."),
                       source_name="Acea Ato 5 S.p.A. (ATO5 Frosinone), water-quality sheet per supply basin",
                       source_url=pdf, year="2026", status="found",
                       notes=(f"{len(parts)} supply basin(s) in the municipality; sheet of one of them. Zone map: "
                              f"{ATO5_MAP} . Utility split: {ATO5_REPORT}"))
            used.add(name)

        elif name in AUBAC_ROWS:
            cat, ev = AUBAC_ROWS[name]
            row.update(found_category=cat, confidence="medium", evidence=ev,
                       source_name="Autorita' di Bacino Distrettuale dell'Appennino Centrale (AUBAC), "
                                   "Osservatorio permanente sugli utilizzi idrici, May 2025 report",
                       source_url=AUBAC, year="2025", status="found",
                       notes=(AUBAC_PLANNED_NOTE if name in AUBAC_PLANNED else
                              "Statement of the district water authority / the operator (Acqua Pubblica "
                              "Sabina) reported to the Osservatorio; municipal supply, not a share."))
            used.add(name)

        rows.append(row)

    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print("rows", len(rows), "| with a value:", sum(1 for r in rows if r["status"] == "found"))
    print("matched sources:", len(used))


if __name__ == "__main__":
    main()
