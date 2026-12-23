#!/usr/bin/env python3
"""Overlay six Brașov county rows on data/search/RO_RO12.csv from the Compania Apa Brașov Master Plan 2013,
chapter 2 "Analiza situatiei existente".

    python data/search/RO_RO12/apply_brasov_masterplan.py [path/to/Cap2.pdf]

With the PDF path given, every quote is checked against the PDF text before writing.
"""
import sys
from pathlib import Path

import pandas as pd

CSV = Path(__file__).resolve().parents[1] / "RO_RO12.csv"
URL = "https://www.apabrasov.ro/documente/pdfs/poim/02.Cap%202%20Analiza%20situatiei%20existente%20revi1.pdf"
SRC = "Compania Apa Brașov, Master Plan 2013, cap. 2 Analiza situației existente"
YEAR = "2013"
G, S = "Groundwater", "Surface water"
ROWS = {
    "40633": (G, "low", ["Sistemul se alimentare cu apa include mai multe captari de apa subterane si de suprafata",
                         "Captarea se face din izvoarele din zona Urlatoare Clincea Poarta si din zona Simon."],
              "Captured springs; the plan also mentions surface intakes without shares, hence low.", "found"),
    "41471": (G, "medium", ["Sursele de apa sunt de tipul subteran – izvoare"],
              "Springs (Valea Sbircioara, Valea Coacăzei, Drumul Carului); two streams were under study in 2013.", "found"),
    "40704": (G, "medium", ["Bunesti 1 foraj de adancime H=360 m", "Mesendorf 2 foraje de adancime H=60 m"],
              "Deep boreholes in each village.", "found"),
    "40688": (G, "medium", ["Captarea izvor din Valea Seaca, la altitudine de 850 m, alimenteaza comuna Budila."],
              "Captured spring.", "found"),
    "40303": (S, "medium", ["Debitul captat din cele doua izvoare este de 20 l/s",
                            "Captarea principala Azuga este in amonte de statia de tratare Valea Azuga, care asigura un debit de 100 l/s"],
              "Azuga stream intake (100 l/s) plus the Glăjerie springs (20 l/s), so mostly surface water.", "found"),
    "40768": ("", "", ["Infrastructura alimentare cu apa in comuna Cata Nu exista infrastructura."],
              "Documented negative: no public water-supply infrastructure in 2013 (a borehole system was proposed).",
              "no source found"),
}


def check(pdf):
    import pypdf
    text = " ".join(" ".join((p.extract_text() or "") for p in pypdf.PdfReader(pdf).pages).split())
    bad = [q for v in ROWS.values() for q in v[2] if " ".join(q.split()) not in text]
    assert not bad, f"quotes not found: {bad}"
    print("all quotes found in", pdf)


if len(sys.argv) > 1:
    check(sys.argv[1])

d = pd.read_csv(CSV, dtype=str, keep_default_na=False)
assert not set(ROWS) - set(d.lau_id)
for lau, (cat, conf, quotes, note, status) in ROWS.items():
    i = d.index[d.lau_id == lau][0]
    d.loc[i, ["found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
              "notes"]] = [cat, conf, "The master plan states: " + " … ".join(f'"{q}"' for q in quotes),
                           SRC, URL, YEAR, status, note + " Situation as described in 2013."]
d.to_csv(CSV, index=False)
print(f"updated {len(ROWS)} rows; found now {(d.status == 'found').sum()} of {len(d)}")
