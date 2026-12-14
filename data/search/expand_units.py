#!/usr/bin/env python3
"""Copy unit-level search results (one row per concelho, municipality or utility area) to the LAU units of a file.

    python data/search/expand_units.py PT_D13

Reads
  data/search/<STEM>/units_result.csv   search results, same columns as the country files (BRIEF.md), but one row per
                                         search unit: lau_id = unit_id (e.g. PT-1312), municipality = unit name
  data/search/<STEM>/municipalities.csv the LAU units of this file (column LAU_ID or lau_id)
  data/search/units/<CC>.csv            which unit each LAU unit belongs to (build_units.py)
Writes
  data/search/<STEM>.csv                one row per LAU unit. A unit's row is copied to each of its LAU units, with
                                        "<level>-level value (<unit name>, <unit_id>), applied to its LAU units" added
                                        to notes. LAU units whose unit has no result get "no source found" /
                                        "not searched (time box)".
"""
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]
WATER = ["water_body", "water_body_lat", "water_body_lon"]


def main(stem):
    cc = stem[:2]
    res = pd.read_csv(BASE / stem / "units_result.csv", dtype=str).fillna("")
    for c in WATER:                      # older results without the water-body columns
        if c not in res.columns:
            res[c] = ""
    if list(res.columns) != COLS + WATER:
        sys.exit(f"units_result.csv header must be exactly: {','.join(COLS + WATER)}")
    if res["lau_id"].duplicated().any():
        sys.exit(f"duplicate unit ids: {res.loc[res['lau_id'].duplicated(), 'lau_id'].tolist()}")
    units = pd.read_csv(BASE / "units" / f"{cc}.csv", dtype=str)
    m = pd.read_csv(BASE / stem / "municipalities.csv", dtype=str)
    ids = m["LAU_ID"] if "LAU_ID" in m.columns else m["lau_id"]
    lau = units[units["lau_id"].isin(set(ids))]
    unknown = set(res["lau_id"]) - set(units["unit_id"])
    if unknown:
        sys.exit(f"unit ids not in units/{cc}.csv: {sorted(unknown)}")

    out = lau.merge(res.drop(columns=["country", "municipality", "population"]).rename(columns={"lau_id": "unit_id"}),
                    on="unit_id", how="left").fillna("")
    hit = out["status"] != ""
    tag = out["unit_level"].str.split(" ").str[0] + "-level value (" + out["unit_name"] + ", " + out["unit_id"] \
        + "), applied to its LAU units"
    out.loc[hit, "notes"] = (tag + ". " + out["notes"]).where(out["notes"] != "", tag)[hit]
    out.loc[~hit, "status"] = "no source found"
    out.loc[~hit, "notes"] = "not searched (time box); unit " + out["unit_name"] + " (" + out["unit_id"] + ")"
    out["country"] = "GR" if cc == "EL" else cc
    out = out.rename(columns={"lau_name": "municipality", "pop_2021": "population"})
    out["population"] = out["population"].str.replace(r"\.0$", "", regex=True)
    out[COLS + WATER].fillna("").to_csv(BASE / f"{stem}.csv", index=False)

    pop = pd.to_numeric(out["population"], errors="coerce").fillna(0)
    found = out["status"] == "found"
    print(f"{stem}: {len(out)} LAU units from {res.shape[0]} unit results; found {found.sum()} "
          f"({pop[found].sum() / max(pop.sum(), 1):.0%} of the file's population)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
