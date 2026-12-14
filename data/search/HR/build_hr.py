#!/usr/bin/env python3
"""Build data/search/HR.csv from the municipality list plus per-county assignment files.

Assignment files live in data/search/HR/assign/<county>.json and map LAU_ID ->
{cat, conf, ev, src, url, year, status, note}. Municipalities without an entry are
written as 'no source found'.
"""
import json
import glob
import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(BASE))
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]

SCANNED = ("Documented search: HZJZ national reports (2025, 2016) give only a national split (82% of supply zones groundwater) and no per-municipality or per-county source type; "
           "the Hrvatske vode water-supply plan for this county exists only as a scanned PDF without a text layer and could not be read in this pass; "
           "no municipal utility statement naming the intake was found.")
PARTIAL = ("Documented search: this municipality is not covered by the utility page used for the rest of the county (its own municipal waterworks was not researched in this pass), "
           "and no county statement naming its intake was found.")
GAP_NOTE = {
    "_default": SCANNED,
    "Bjelovarsko-bilogorska": SCANNED,
    "Brodsko-posavska": SCANNED,
    "Dubrovačko-neretvanska": SCANNED,
    "Požeško-slavonska": SCANNED,
    "Sisačko-moslavačka": SCANNED,
    "Virovitičko-podravska": SCANNED,
    "Splitsko-dalmatinska": PARTIAL,
    "Zadarska": PARTIAL,
    "Primorsko-goranska": PARTIAL,
    "Vukovarsko-srijemska": PARTIAL,
}


def main():
    m = pd.read_csv(os.path.join(BASE, "municipalities.csv"), dtype={"lau_id": str})
    assign = {}
    for p in sorted(glob.glob(os.path.join(BASE, "assign", "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        for k, v in d.items():
            k = str(k).zfill(5)
            if k in assign:
                raise SystemExit(f"duplicate assignment for {k} in {p}")
            assign[k] = v
    rows = []
    for _, r in m.iterrows():
        lid = r.lau_id
        a = assign.get(lid)
        if a:
            rows.append({
                "country": "HR", "lau_id": lid, "municipality": r.municipality,
                "population": int(r.population) if pd.notna(r.population) else "",
                "current_category": "", "current_value_type": "",
                "found_category": a["cat"], "confidence": a["conf"], "evidence": a["ev"],
                "source_name": a["src"], "source_url": a["url"], "year": a.get("year", "undated"),
                "status": a.get("status", "found"), "notes": a.get("note", ""),
            })
        else:
            rows.append({
                "country": "HR", "lau_id": lid, "municipality": r.municipality,
                "population": int(r.population) if pd.notna(r.population) else "",
                "current_category": "", "current_value_type": "",
                "found_category": "", "confidence": "", "evidence": "",
                "source_name": "", "source_url": "", "year": "", "status": "no source found",
                "notes": GAP_NOTE.get(r.county, GAP_NOTE["_default"]),
            })
    out = pd.DataFrame(rows, columns=COLS)
    out.to_csv(os.path.join(BASE, "..", "HR.csv"), index=False, encoding="utf-8")
    print(len(out), out.status.value_counts().to_dict())


if __name__ == "__main__":
    main()
