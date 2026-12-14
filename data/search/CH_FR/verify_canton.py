#!/usr/bin/env python3
"""Check every LAU unit found inside the Fribourg polygon against the official swisstopo municipality layer.

    python data/search/CH_FR/verify_canton.py

The LAU selection (build_municipalities.py) fills the holes of the canton polygon, so Bernese enclaves
(Münchenwiler) and lake/forest units get in. The swisstopo layer `ch.swisstopo.swissboundaries3d-gemeinde-flaeche.fill`
is asked, at each unit's representative point, which current municipality and canton it belongs to.
Writes `data/search/CH_FR/canton_check.csv`.
"""
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
LAYER = "ch.swisstopo.swissboundaries3d-gemeinde-flaeche.fill"
URL = ("https://api3.geo.admin.ch/rest/services/api/MapServer/identify"
       "?geometry={x},{y}&geometryType=esriGeometryPoint&sr=2056"
       f"&layers=all:{LAYER}&tolerance=0"
       "&mapExtent={x0},{y0},{x1},{y1}&imageDisplay=500,500,96&returnGeometry=false&lang=en")


def identify(x, y):
    r = requests.get(URL.format(x=x, y=y, x0=x - 100, y0=y - 100, x1=x + 100, y1=y + 100),
                     timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    res = r.json().get("results") or []
    if not res:
        return None
    best = max(res, key=lambda f: f["attributes"]["jahr"])
    a = best["attributes"]
    return {"official_name": a["gemname"], "official_canton": a["kanton"],
            "official_bfs_nr": a["gde_nr"], "official_objektart": a["objektart_lookup"],
            "official_jahr": a["jahr"], "official_is_current": a["is_current_jahr"]}


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    lau = gpd.read_file(LAU)
    lau = lau[lau["LAU_ID"].isin(m["lau_id"])].to_crs(2056)
    pts = lau.geometry.representative_point()
    rows = []
    for (_, row), pt in zip(lau.iterrows(), pts):
        rec = {"lau_id": row["LAU_ID"], "lau_name": row["LAU_NAME"]}
        rec.update(identify(pt.x, pt.y) or {})
        rows.append(rec)
        print(rec["lau_id"], rec["lau_name"], "->", rec.get("official_name"), rec.get("official_canton"))
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "canton_check.csv", index=False)
    bad = out[out["official_canton"] != "FR"]
    print(f"\n{len(out)} units; not in Fribourg: {len(bad)}")
    print(bad.to_string(index=False))


if __name__ == "__main__":
    main()
