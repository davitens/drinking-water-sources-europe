#!/usr/bin/env python3
"""Sixth pass, Botosani: the Prut-Barlad basin authority's water-quality synthesis
for 2024 describes the 16 surface potabilisation sections of the basin and, for
each, the localities it supplies. The Stanca-Costesti intake on the Prut serves
"comuna Hlipiceni" with its villages Dragalina and Victoria, which settles the
conflict left open in the fifth pass (the master plan has a borehole, the county
report puts the commune in the Stefănești surface zone).

    python data/search/RO_RO21/apply_followup6b_botosani.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)
URL = ("https://prut-barlad.rowater.ro/wp-content/uploads/2025/07/"
       "Sinteza-calitatii-apelor-integrala-2024.pdf")
NAME = ("Administrația Bazinală de Apă Prut-Bârlad, „Sinteza calității apelor în spațiul "
        "hidrografic Prut-Bârlad 2024”, cap. G „Monitorizarea și caracterizarea secțiunilor "
        "de potabilizare”")


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        if r["lau_id"] != "37734":
            continue
        if r["status"] == "found":
            raise SystemExit("refusing to overwrite Hlipiceni (found)")
        r["found_category"] = "Surface water"
        r["confidence"] = "medium"
        r["evidence"] = (
            "The basin authority's 2024 synthesis describes the Stânca-Costești intake on the "
            "Prut, which supplies 23,167 people, and lists its served localities as „… Călăraşi, "
            "Libertatea, Pleşani (comuna Calaraşi), Hlipiceni, Dragalina, Victoria (comuna "
            "Hlipiceni), Santa Mare …” — that is, the whole Hlipiceni commune is fed from the "
            "reservoir on the Prut.")
        r["source_name"] = NAME
        r["source_url"] = URL
        r["year"] = "2024"
        r["status"] = "found"
        r["notes"] = (
            "commune-level: the intake's served-locality list names Hlipiceni and its villages "
            "Dragalina and Victoria. This agrees with the DSP 2024 report, which puts the commune "
            "in the Ștefănești (Stânca-Costești) surface zone, and settles the earlier conflict "
            "with the 2016 master plan's borehole.")
        r["water_body"] = "Acumularea Stânca-Costești (Prut)"
        r["water_body_lat"] = r["water_body_lon"] = ""
        n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", n)


if __name__ == "__main__":
    main()
