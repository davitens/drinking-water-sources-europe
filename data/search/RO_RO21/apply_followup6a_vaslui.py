#!/usr/bin/env python3
"""Sixth pass, Vaslui: the county drinking-water report for 2025, found on the
Directorate's new site (dspvs.ro; the old dspvaslui.ro no longer resolves).

The report describes 50 of the county's 121 supply zones, each with
"Sursa de apa: profunzime (foraje X)" or the surface source of the four large
zones. Six of the communes still empty in the file have a zone named after them,
and Vulturesti is named in the large zone fed from the Cazanesti reservoir.

    python data/search/RO_RO21/apply_followup6a_vaslui.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)
URL = ("https://dspvs.ro/wp-content/uploads/2026/06/"
       "Raport-privind-calitatea-apei-potabile-din-judetul-Vaslui-AN-2025.pdf")
NAME = ("Direcția de Sănătate Publică Vaslui, „Raport județean calitatea apei potabile 2025”")
YEAR = "2025"
BIG_ZONE = ("ZAP Negrești-Vulturești din Lacul de acumulare Căzănești")

ROWS = {
    # lau_id: (zone as printed, source cell as printed, consumers in the zone)
    "163486": ("Dragomirești – Poiana Petrei", "profunzime (foraje Dragomirești)", "829"),
    "167320": ("Pușcași", "profunzime (foraje Pușcași)", "2160"),
    "165336": ("Poienești", "profunzime (foraj Poienești)", "840"),
    "163057": ("Mireni (comuna Coroiești)", "profunzime (foraje Mireni)", "315"),
    "162871": ("Boțești", "profunzime (foraje Boțești)", "889"),
    "162559": ("Blăgești", "profunzime (foraje Blăgești)", "840"),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        if r["lau_id"] in ROWS:
            if r["status"] == "found":
                raise SystemExit(f"refusing to overwrite {r['municipality']} (found)")
            zone, src, cons = ROWS[r["lau_id"]]
            r["found_category"] = "Groundwater"
            r["confidence"] = "medium"
            r["evidence"] = (
                f"The 2025 county drinking-water report describes the supply zone „{zone}” and "
                f"gives its source as „Sursa de apă: profunzime (nume): {src}” (\"source: deep "
                f"groundwater – {src.split('(')[1].rstrip(')')}\"), i.e. a local deep well field "
                f"with no surface component.")
            r["source_name"] = NAME
            r["source_url"] = URL
            r["year"] = YEAR
            r["status"] = "found"
            r["notes"] = (
                f"commune-level: the zone is named after the commune and its own boreholes; the "
                f"report gives {cons} consumers in the zone (the commune has {r['population']} "
                f"residents), so the zone covers part of it. The village-level zone confirms the "
                f"source kind, not the whole commune's share.")
            r["water_body"] = r["water_body_lat"] = r["water_body_lon"] = ""
            n += 1
        elif r["lau_id"] == "166985":
            if r["status"] == "found":
                raise SystemExit(f"refusing to overwrite {r['municipality']} (found)")
            r["found_category"] = "Surface water"
            r["confidence"] = "low"
            r["evidence"] = (
                "The 2025 county drinking-water report lists the four large supply zones with "
                "their sources and gives the Negrești-Vulturești zone as „ZAP Negrești-Vulturești "
                f"din Lacul de acumulare Căzănești” (\"from the Căzănești reservoir\"), i.e. a "
                "surface-water reservoir.")
            r["source_name"] = NAME
            r["source_url"] = URL
            r["year"] = YEAR
            r["status"] = "found"
            r["notes"] = (
                "zone-level (utility-level): the Vulturești commune is named in the large zone "
                "that the operator supplies from the Căzănești reservoir; the report does not say "
                "how many of the zone's consumers are in Vulturești, and part of the commune may "
                "still draw on its own wells.")
            r["water_body"] = "Lacul de acumulare Căzănești (Căzănești reservoir)"
            r["water_body_lat"] = r["water_body_lon"] = ""
            n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", n)


if __name__ == "__main__":
    main()
