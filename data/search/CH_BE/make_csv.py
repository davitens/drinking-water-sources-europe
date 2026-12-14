#!/usr/bin/env python3
"""Build data/search/CH_BE.csv (one row per Bern municipality) from the four pieces of evidence:

  1. data/places_ch_communes.csv  — the 514 trinkwasser.ch originals already in the map. A Bern municipality that
     already has a value there keeps it: current_category/current_value_type are copied and the row is marked
     "carried over", not re-researched.
  2. trinkwasser_areas_be.csv     — trinkwasser.ch supply-area pages whose point falls in Kanton Bern and that
     build_ch.py did not use (read by read_trinkwasser.py).
  3. findings.csv                 — the municipality and utility statements opened by hand (findings.py).
  4. findings2.csv                — the second pass (2026-12-14): the same trinkwasser.ch pages attributed through
     their catchment area ("Einzugsgebiet") plus the WGB member sheets and 22 further pages read by hand
     (build_findings2.py, read_wgb.py).  Only municipalities that are still empty get a value from here, so
     every row of the first pass is preserved unchanged.
  5. everything else              — status "no source found", notes "not searched (time box)".

Run: python3 make_csv.py
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]

m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
m = m[m.POP_2021 > 0].sort_values("POP_2021", ascending=False)      # the four LAU lake units (population 0) are dropped
ch = pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype={"lau_id": str}).set_index("lau_id")
carried = pd.read_csv(HERE / "carried_bern.csv", dtype=str).fillna("").set_index("lau_id")
tw = pd.read_csv(HERE / "trinkwasser_areas_be.csv")
fi = pd.read_csv(HERE / "findings.csv").set_index("municipality")
fi2_path = HERE / "findings2.csv"
fi2 = pd.read_csv(fi2_path).set_index("municipality") if fi2_path.exists() else None

rows = []
for r in m.itertuples():
    row = dict.fromkeys(COLS, "")
    row.update(country="CH", lau_id=r.LAU_ID, municipality=r.LAU_NAME, population=int(r.POP_2021))
    if r.LAU_ID in ch.index and r.LAU_ID in carried.index and carried.loc[r.LAU_ID, "url"] and (
            r.LAU_NAME not in fi.index):
        c, k = ch.loc[r.LAU_ID], carried.loc[r.LAU_ID]
        row.update(current_category=c["category"], current_value_type=c["value_type"],
                   found_category=k["category"], confidence="high", evidence=c["evidence"],
                   source_name="trinkwasser.ch (SVGW) — supply-area page of " + k["area"], source_url=k["url"],
                   year=str(c["year"]), status="found",
                   notes="already in data/places_ch_communes.csv with this value (trinkwasser.ch original): carried "
                         "over unchanged, not re-researched; the URL was replaced by the supply area's current page, "
                         "which shows the same shares.")
    elif r.LAU_NAME in fi.index:
        f = fi.loc[r.LAU_NAME]
        row.update(found_category=f["found_category"], confidence=f["confidence"], evidence=f["evidence"],
                   source_name=f["source_name"], source_url=f["source_url"], year=str(f["year"]),
                   status="found", notes=f["notes"] if isinstance(f["notes"], str) else "")
    elif r.LAU_ID in set(tw.loc[tw.category.notna(), "lau_id_point"]):
        areas = tw[(tw.lau_id_point == r.LAU_ID) & tw.category.notna()]
        cats = set(areas.category) - {"bought-in >=50%"}
        ev = "; ".join(
            f"{a.area}: spring {a.spring if pd.notna(a.spring) else 0}%, ground {a.ground if pd.notna(a.ground) else 0}%"
            f", lake {a.lake if pd.notna(a.lake) else 0}%, bought in {a.bought_in if pd.notna(a.bought_in) else 0}%"
            for a in areas.itertuples())
        if not cats:
            row.update(status="needs check", found_category="",
                       evidence="The supply area's page gives no origin: the water is bought in (or no shares are "
                                "published), so the source kind of the municipality is not stated.",
                       source_name="trinkwasser.ch (SVGW) — supply-area page", source_url=areas.url.iloc[0],
                       year="undated", notes="bought-in water >= 50% or no shares published; the origin is unknown.")
            rows.append(row)
            continue
        reservoir = bool(areas.area.str.contains("Wasserverbund Region").any())
        row.update(found_category=cats.pop() if len(cats) == 1 else "Mixed",
                   confidence="low" if reservoir else "high",
                   evidence="The supplier publishes the origin of the water of this supply area on trinkwasser.ch "
                            "('Herkunft und Aufbereitung des Wassers'): " + ev + ".",
                   source_name="trinkwasser.ch (SVGW) — supply-area page"
                               + (", " + ", ".join(sorted({str(x) for x in areas.supplier.unique()
                                                           if str(x) not in ("nan", "")}))
                                  if any(str(x) not in ("nan", "") for x in areas.supplier.unique()) else ""),
                   source_url=areas.url.iloc[0], year="undated",
                   status="found",
                   notes="trinkwasser.ch supply area placed in the municipality that contains its point"
                         + ("; utility-level: the area is a reservoir of the regional supplier and is placed in the "
                            "municipality that contains the reservoir, not in every municipality it serves."
                            if reservoir else "") + ".")
    elif fi2 is not None and r.LAU_NAME in fi2.index:
        f = fi2.loc[r.LAU_NAME]
        row.update(found_category=f["found_category"], confidence=f["confidence"], evidence=f["evidence"],
                   source_name=f["source_name"], source_url=f["source_url"], year=str(f["year"]),
                   status="found", notes=f["notes"] if isinstance(f["notes"], str) else "")
    else:
        row.update(status="no source found", notes="not searched (time box)")
    rows.append(row)

out = pd.DataFrame(rows, columns=COLS)
out.to_csv(ROOT / "data" / "search" / "CH_BE.csv", index=False)
print(len(out), "rows |", out.status.value_counts().to_dict())
print(out.groupby("status").population.sum().to_string())
print("sourced population: %.0f%%" % (100 * out.loc[out.status == "found", "population"].sum() / out.population.sum()))
