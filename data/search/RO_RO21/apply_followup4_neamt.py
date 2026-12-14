#!/usr/bin/env python3
"""Fifth pass, Neamt: the two communes of the 2014 county water master plan whose
"Surse de apa" sheet names a concrete intake (Bargauani, Ghindaoani) and the one it
records as fed from the Timisesti capture front (Doljesti, the Iași blend).

    python data/search/RO_RO21/apply_followup4_neamt.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)
URL = ("https://www.adiaquaneamt.ro/wp-content/uploads/2014/07/"
       "REV.-Cap-2-Analiza-situatiei-existente.pdf")
NAME = "Master Plan județul Neamț, cap. 2 (analiza situației existente)"

ROWS = {
    # 2.10.48 Bargauani
    "121466": dict(
        found_category="Groundwater", confidence="medium",
        evidence=("The county master plan's Bârgăuani sheet gives one deep well as the commune's "
                  "source (source text: \"Sursa este reprezentata de un put de adancime, in "
                  "localitaea Breaza. Putul are o adancime de 165 m si un debit de 4,1 l/s\")."),
        source_name=NAME, source_url=URL, year="2014", status="found",
        notes=("commune-level: a 165 m borehole at Breaza, the only intake the sheet names. Data year "
               "of the plan 2014.")),
    # 2.10.16 Ghindaoani
    "125114": dict(
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Ghindăoani sheet records that the commune is supplied from the "
                  "village of Bălătești (source text: \"In Comuna Ghindaoani este in derulare un proiect "
                  "de alimentare cu apa alimentarea cu apa facandu-se din satul Baltatesti\"), and the "
                  "Bălătești sheet says that commune is on the Târgu Neamț system, whose main source is "
                  "the Lunca underground front (\"frontul de captare apă subterană Lunca (sursa "
                  "principală)\") with the Preutești drains as secondary."),
        source_name=NAME, source_url=URL, year="2014", status="found",
        notes=("utility-level: the commune buys from the Bălătești/Târgu Neamț system, which the two "
               "sheets describe as underground wells and drains; no commune-level intake. Data year "
               "2014.")),
    # 2.10.70 Doljesti
    "122347": dict(
        found_category="", confidence="",
        evidence=("The master plan's Doljești sheet records that the commune is supplied from the "
                  "Timișești capture front of the Iași operator (source text: \"Comuna Doljesti detine "
                  "un sistemul de alimentare cu apa in satul Doljesti (frontul de captare Timisesti "
                  "Operator, Apavital Iasi), care alimenteaza si satele Buhonca, Buruinesti si "
                  "Rotunda\")."),
        source_name=NAME, source_url=URL, year="2014", status="needs check",
        notes=("the zone is the Iași one that blends the Timișești drains with the Moldova river; no "
               "share is published, so it is the same unresolved blend as the 15 Iași rows. Utility-"
               "level. Data year 2014.")),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        new = ROWS.get(r["lau_id"])
        if not new:
            continue
        if r["status"] == "found":
            raise SystemExit(f"refusing to overwrite {r['municipality']} ({r['status']})")
        for k, v in new.items():
            r[k] = v
        r["water_body"] = r["water_body_lat"] = r["water_body_lon"] = ""
        n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", n)


if __name__ == "__main__":
    main()
