#!/usr/bin/env python3
"""Overlay Covasna county rows on data/search/RO_RO12.csv from the ADI AQUACOV water and sewerage strategy
2023-2030 (annex to Sfântu Gheorghe local council decision HCL 348/2023), chapter on existing water systems.

    python data/search/RO_RO12/apply_covasna_strategy.py [path/to/hcl-348-anexa.pdf]

With the PDF path given, every quote is checked against the PDF text before writing.
"""
import sys
from pathlib import Path

import pandas as pd

CSV = Path(__file__).resolve().parents[1] / "RO_RO12.csv"
URL = "https://sfantugheorgheinfo.ro/uploads/hcl-348-anexa-1697006460.pdf"
SRC = "ADI AQUACOV, Strategia privind serviciul de alimentare cu apă și de canalizare 2023-2030 (anexa HCL 348/2023 Sfântu Gheorghe)"
YEAR = "2023"
G, S = "Groundwater", "Surface water"
ROWS = {
    "65113": (G, "high", ["Alimentarea cu apa potabila a satului Arcus (singura localitate din care este alcatuita comuna) "
                          "se face centralizat, volumul de apa fiind asigurat din rezerva de apa a municipiului Sfantu Gheorghe",
                          "Captarea apei se face exclusiv din sursa subterana."],
              "Connected to the Sfântu Gheorghe system, whose intake is 57 wells (groundwater only)."),
    "63553": (G, "high", ["Sursa de apa pentru localitate este reprezentata de 10 izvoare mici si 2 foraje de mica adancime."],
              "Springs and shallow boreholes."),
    "64041": (G, "medium", ["au ca sursa de apa comuna frontul de captare Cormos, acest front de captare are in componenta "
                            "7 drenuri si un put colector, amplasate in vecinatatea paraului Cormos."],
              "Drains and a collector well beside the Cormoș stream (shallow groundwater, possibly stream-fed)."),
    "65147": (G, "medium", ["Sursa de apa a localitatii Dalnic consta in 3 drenuri prevazute cu bazin de acumulare si un foraj."],
              "Drains and a borehole."),
    "64602": (G, "medium", ["Captarea apei se face din 7 izvoare captate ce au fluctuatii importante ale debitelor."],
              "Seven springs serve Ojdula village; Hilib has no system."),
    "65121": (G, "medium", ["In prezent apa potabila pentru localitatea Bixad se asigura din mai multe sisteme de izvoare"],
              "Several spring systems (Rakottyás, Bugyogó and others)."),
    "64194": (S, "medium", ["Apa potabila furnizata localitatii Cernat provine din sursa de suprafata, mai exact dintr-o "
                            "captare de mal aflata pe paraul Marcusa."],
              "Bank intake on the Mărcușa stream for Cernat village; Albiș and Icafalău have no source."),
    "63802": (S, "low", ["Sursa de apa pentru alimentarea cu apa a localitatii Aita Seaca o reprezinta captarea paraielor "
                         "Satului si Borfas.", "Sursa de apa pentru localitatea Herculian o reprezinta captarea paraului Negru."],
              "Stream intakes, but only for Herculian and Aita Seacă; Bățanii Mari and Bățanii Mici have no public system, hence low."),
    "64568": (G, "low", ["In zona Padureni langa lac exista un foraj numit F10"],
              "Only Pădureni village is partly supplied, from borehole F10; Moacșa village relies on private wells, hence low."),
}


def norm(s):
    return " ".join(s.split())


def check(pdf):
    import pypdf
    text = norm(" ".join((p.extract_text() or "") for p in pypdf.PdfReader(pdf).pages))
    bad = [q for v in ROWS.values() for q in v[2] if norm(q) not in text]
    assert not bad, f"quotes not found: {bad}"
    print("all quotes found in", pdf)


if len(sys.argv) > 1:
    check(sys.argv[1])

d = pd.read_csv(CSV, dtype=str, keep_default_na=False)
assert not set(ROWS) - set(d.lau_id)
for lau, (cat, conf, quotes, note) in ROWS.items():
    i = d.index[d.lau_id == lau][0]
    d.loc[i, ["found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
              "notes"]] = [cat, conf, "The AQUACOV strategy states: " + " … ".join(f'"{q}"' for q in quotes),
                           SRC, URL, YEAR, "found", note + " Situation as described in 2023."]
d.to_csv(CSV, index=False)
print(f"updated {len(ROWS)} rows; found now {(d.status == 'found').sum()} of {len(d)}")
