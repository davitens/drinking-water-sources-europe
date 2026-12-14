#!/usr/bin/env python3
"""Region-wide pass: place every trinkwasser.ch supply area on the Vaud communes.

    python data/search/CH_VD/trinkwasser_vaud.py

`build_ch.py` (main checkout) already turns trinkwasser.ch into `data/places_ch_communes.csv` for the whole
country, but it drops an area when 50% or more of its water is bought in from another supplier, and it
collapses a commune with several areas to `Mixed`. For Vaud this script keeps every area whose location
point falls in the canton, so each commune's own areas (and the supplier's own wording in the `area` field)
can be read together with the shares.

It writes `data/search/CH_VD/trinkwasser_areas.csv` (one row per area in Vaud, with shares, wording and URL).
The reading rules of BRIEF.md are applied later, in build_csv.py.

Source page: https://trinkwasser.ch/karte (SVGW/GWS platform; suppliers publish origin and quality yearly).
Raw file: data/raw/ch_trinkwasser/karte.html (main checkout, not in this worktree; downloaded by build_ch.py).
"""
import json
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
RAW = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/ch_trinkwasser/karte.html")
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
OUT = HERE / "trinkwasser_areas.csv"


def regions():
    t = RAW.read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(t[t.find("var regions = ") + len("var regions = "):])[0]


def clean(html):
    if not html:
        return ""
    txt = re.sub(r"<[^>]+>", " ", html)
    txt = txt.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"').replace("&#039;", "'")
    return re.sub(r"\s+", " ", txt).strip()


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    lau = gpd.read_file(LAU)
    lau = lau[lau["LAU_ID"].isin(m["lau_id"])][["LAU_ID", "geometry"]]
    rows = []
    for reg in regions():
        if reg.get("long") is None or not reg.get("readings"):
            continue
        r = max(reg["readings"], key=lambda x: x["year"])
        rows.append({
            "area": reg["name"], "supplier": (reg.get("supplier") or {}).get("name", ""),
            "supplier_id": reg.get("supplier_id"), "year": r["year"],
            "spring": r["spring_water"] or 0, "ground": r["ground_water"] or 0,
            "lake": r["lake_water"] or 0, "bought": r["bought_in"] or 0,
            "notes_spring": clean(r.get("spring_water_notes")), "notes_ground": clean(r.get("ground_water_notes")),
            "notes_lake": clean(r.get("lake_water_notes")), "notes_bought": clean(r.get("bought_in_notes")),
            "area_text": clean(reg.get("area"))[:1500],
            "url": (f"https://trinkwasser.ch/de/versorger/{reg.get('supplier_id')}/"
                    f"{(reg.get('supplier') or {}).get('slug')}/{r['id']}"),
            "lon": reg["long"], "lat": reg["lat"],
        })
    a = pd.DataFrame(rows)
    pts = gpd.GeoDataFrame(a, geometry=gpd.points_from_xy(a["lon"], a["lat"]), crs=4326)
    j = gpd.sjoin(pts, lau, predicate="within", how="inner").drop(columns="index_right")
    j = j.rename(columns={"LAU_ID": "lau_id"}).drop(columns="geometry")
    j.to_csv(OUT, index=False)
    print(f"areas with a reading: {len(a)} | in a Vaud commune: {len(j)} | communes: {j['lau_id'].nunique()} "
          f"of {len(m)}")
    c = j.groupby("lau_id").size()
    print(c.value_counts().to_string())


if __name__ == "__main__":
    main()
