#!/usr/bin/env python3
"""Fifth pass, Bacau part: the two communes the earlier passes left, read in the
county master plan's system sheets (2.10.1.2 Darmanesti and 2.10.1.20 Gioseni).

    python data/search/RO_RO21/apply_followup4d_bacau.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)
URL = "https://adibacau.ro/wp-content/uploads/bsk-pdf-manager/2022/03/Cap_2_Rev1.pdf"
NAME = "Actualizare Master Plan apa-apa uzata judetul Bacau, cap. 2 (analiza situatiei existente)"

ROWS = {
    # Gura Vaii: one of the 50 localities the Darmanesti system serves; that system
    # takes its raw water from Lake Poiana Uzului.
    "20607": dict(
        found_category="Surface water", confidence="low",
        evidence=("The county master plan lists Gura Vaii among the localities served by the Darmanesti "
                  "water system, whose raw water is the Poiana Uzului reservoir (source text: \"Sistemul "
                  "de alimentare cu apa Darmanesti deserveste localitatile ... Gura Vaii ...\"; \"Apa "
                  "bruta este captata din lacul Poiana Uzului\")."),
        source_name=NAME, source_url=URL, year="2017", status="found",
        water_body="Lake Poiana Uzului (Darmanesti system)",
        notes=("utility-level: the commune is a customer of the Darmanesti system, whose own intake is the "
               "Poiana Uzului reservoir; the plan also records that the village systems of Gura Vaii were "
               "being taken over by the operator.")),
    # Tamasi: served by the Gioseni system, whose three intakes are not typed.
    "25692": dict(
        found_category="", confidence="",
        evidence=("The county master plan records that the Gioseni system, built in 2006, serves Gioseni "
                  "and Tamasi, and that its source is three intakes whose type it does not give (source "
                  "text: \"Sistemul de alimentare Gioseni ... deserveseste comuna Gioseni si comuna "
                  "Tamasi\"; \"Sursa este reprezentata de catre 3 captari (Q1=0.5l/s, Q2=0.3l/s, "
                  "Q3=0.5l/s)\")."),
        source_name=NAME, source_url=URL, year="2017", status="needs check",
        notes=("the plan gives the three intakes' yields but not their kind, and notes very high nitrate "
               "concentrations in the raw water. Tamasi has three booster stations on the network.")),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        if r["lau_id"] not in ROWS:
            continue
        if r["status"] == "found":
            raise SystemExit(f"refusing to overwrite {r['municipality']} (found)")
        for k, v in ROWS[r["lau_id"]].items():
            r[k] = v
        r.setdefault("water_body", "")
        n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", n)


if __name__ == "__main__":
    main()
