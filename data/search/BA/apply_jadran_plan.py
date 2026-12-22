#!/usr/bin/env python3
"""Overlay FBiH Neretva-basin rows on data/search/BA.csv from the Plan upravljanja vodama za vodno područje Jadranskog
mora u FBiH (2016-2021), Tablica 5.2 "Pregled zaštitnih zona po izvorištima koja se koriste za javnu vodoopskrbu"
(AVP Jadran, May 2013). Source type codes: 1 vrelo-izvor (spring), 2 P.V. (groundwater), 3 P.V.-aluvij, 4 vodotok,
5 akumulacija.

    python data/search/BA/apply_jadran_plan.py [path/to/plan.pdf [path/to/esia_ch7.pdf]]

With the PDF given, every quote is checked against its text before writing. Idempotent.
"""
import csv
import re
import sys
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "BA.csv"
URL = "https://fmpvs.gov.ba/wp-content/uploads/2017/Vodoprivreda/Vode-ostalo/Plan-upravljanja-vodama-za-vodno-podrucje-Jadranskog-mora-u-FBiH.pdf"
SRC = "Plan upravljanja vodama za vodno područje Jadranskog mora u FBiH (2016-2021), Tablica 5.2"
LEGEND = "Tip izvorišta 1. vrelo-izvor 2. P.V. 3. P.V.-alivij 4. Vodotok Akumulacija"
ROWS = {
    "BA-FBIH-CAPLJINA": ("Čapljin a Bjelave 2 150 da 2006.g.", "Bjelave groundwater source (type 2), 150 l/s."),
    "BA-FBIH-JABLANICA": ("Jablanica Komadinovo vrelo 1 140 da 1 1983 Šanica 1 ne ne Vonjevac 1 ne ne",
                          "Komadinovo vrelo spring (140 l/s) and a dozen smaller springs, all type 1."),
    "BA-FBIH-KONJIC": ("Konjic Crno vrelo 1 110 ne ne Ljuta 920",
                       "Crno vrelo, Resnik and other springs (type 1), plus Ljuta (920 l/s, no type code in the table). The ESIA of the "
                       "Mostar-Konjic motorway (JP Autoceste FBiH, ch. 7) describes Ljuta: \"Izvor je kontaktni, pukotinski izvor - teče iz "
                       "pećine uzlaznim mehanizmom isticanja\", a karst spring "
                       "(https://www.jpautoceste.ba/wp-content/uploads/2024/02/ESIA-Poglavlje-7-Geologija-i-podzemne-vode.pdf)."),
    "BA-FBIH-STOLAC": ("Stolac Bregava, mjesto Do 1 90 ne ne Rotimlja 2 2 ne ne",
                       "Bregava spring at Do (type 1, 90 l/s) and Rotimlja groundwater (type 2, 2 l/s)."),
}


def norm(s):
    return " ".join(s.split())


if len(sys.argv) > 1:
    import pypdf
    text = norm(" ".join((p.extract_text() or "") for p in pypdf.PdfReader(sys.argv[1]).pages))
    bad = [q for q in [LEGEND] + [v[0] for v in ROWS.values()] if norm(q) not in text]
    if len(sys.argv) > 2:  # the motorway ESIA, for the Ljuta spring in the Konjic note
        esia = norm(" ".join((p.extract_text() or "") for p in pypdf.PdfReader(sys.argv[2]).pages))
        bad += [q for q in ["Izvor je kontaktni, pukotinski izvor - teče iz pećine uzlaznim mehanizmom isticanja"] if q not in esia]
    assert not bad, f"quotes not found: {bad}"
    print("all quotes found")

with open(CSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f))
h = {c: i for i, c in enumerate(rows[0])}
seen = set()
for r in rows[1:]:
    if r[h["lau_id"]] in ROWS:
        quote, note = ROWS[r[h["lau_id"]]]
        r[h["found_category"]], r[h["confidence"]] = "Groundwater", "medium"
        r[h["evidence"]] = f'Tablica 5.2 (data supplied by the municipalities): "{LEGEND}" … "{quote}"'
        r[h["source_name"]], r[h["source_url"]], r[h["year"]], r[h["status"]] = SRC, URL, "2013", "found"
        old = re.search(r"List source:.*? canton\.", r[h["notes"]])  # keep the list source, drop the earlier search note
        r[h["notes"]] = note + (" " + old.group(0) if old else "")
        seen.add(r[h["lau_id"]])
assert seen == set(ROWS), set(ROWS) - seen
with open(CSV, "w", encoding="utf-8", newline="") as f:
    csv.writer(f, lineterminator="\r\n").writerows(rows)
print(f"updated {len(seen)} rows")
