"""Poland, gmina by gmina, from Statistics Poland's Local Data Bank (GUS BDL), subject P3928.

    python scripts/build_pl.py

For each gmina BDL gives the water drawn in the year for the operation of the public water-supply network, from
surface water and from groundwater (variables 1610596 and 1610597, dam3). This is where the water is taken, not where
it is delivered: a gmina with no intake of its own (0 drawn) is left out, and one that supplies its neighbours is
typed by its own intakes. A gmina takes the kind above 50% of the water drawn. Urban and rural parts of a mixed gmina
(BDL unit types 4 and 5) are left out; the gmina as a whole (type 3) is used, as in GISCO LAU 2021.

Output: data/places_pl_withdrawal_communes.csv
"""
import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "pl_bdl"
API = "https://bdl.stat.gov.pl/api/v1/data/by-variable/{}?unit-level=6&year={}&page-size=100&format=json&lang=pl&page={}"
URL = "https://bdl.stat.gov.pl/bdl/dane/podgrup/temat/9/220/3928"
VARS = {1610596: "surface", 1610597: "ground"}
YEAR = 2023


def download(var):
    f = RAW / f"{var}_{YEAR}.json"
    if f.exists():
        return json.loads(f.read_text())
    rows, page = [], 0
    while True:
        d = requests.get(API.format(var, YEAR, page), timeout=120).json()
        if "results" not in d:
            raise RuntimeError(d)
        rows += d["results"]
        if "next" not in d["links"]:
            break
        page += 1
        time.sleep(1)
    RAW.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(rows))
    return rows


def main():
    parts = []
    for var, name in VARS.items():
        d = pd.DataFrame([{"id": r["id"], "name": r["name"], name: r["values"][0]["val"] if r["values"] else None}
                          for r in download(var)]).set_index(["id", "name"])
        parts.append(d)
    w = pd.concat(parts, axis=1).reset_index().fillna(0)
    w = w[~w["id"].str[-1].isin(["4", "5"])]
    w = w[w["surface"] + w["ground"] > 0]
    rows = []
    for r in w.itertuples():
        total = r.surface + r.ground
        cat = "Groundwater" if r.ground / total > 0.5 else "Surface water" if r.surface / total > 0.5 else "Mixed"
        rows.append({"country": "PL", "lau_id": "10" + r.id[:11], "name": r.name, "category": cat,
                     "evidence": f"Water drawn for the public supply network {YEAR}: groundwater {r.ground:g} dam3, "
                                 f"surface water {r.surface:g} dam3",
                     "year": YEAR, "basis": "GUS BDL P3928, withdrawal by intakes located in the gmina",
                     "source_url": URL})
    out = pd.DataFrame(rows).drop_duplicates("lau_id")
    out.to_csv(ROOT / "data" / "places_pl_withdrawal_communes.csv", index=False)
    print("gminas:", len(out))
    print(out["category"].value_counts().to_string())


if __name__ == "__main__":
    main()
