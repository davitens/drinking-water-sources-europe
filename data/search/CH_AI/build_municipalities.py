#!/usr/bin/env python3
"""Build the Kanton Appenzell Innerrhoden municipality list (CH-AI).

Swiss LAU ids (CH0001...) do not encode the canton, so the list is made with a spatial join:

1. Cantonal boundary of Appenzell Innerrhoden from the official swisstopo layer
   ch.swisstopo.swissboundaries3d-kanton-flaeche.fill, fetched as GeoJSON from the geo.admin.ch
   MapServer "find" endpoint (EPSG:4326), searchField=ak, searchText=AI.
   The downloaded file is not committed; re-run this script to fetch it again.
2. GISCO LAU 2021 1:1M polygons for CNTR_CODE=CH
   (data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp in the main checkout;
   https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/local-administrative-units).
3. A LAU unit is in Appenzell Innerrhoden when more than half of its area overlaps the canton
   polygon, measured in EPSG:2056 (LV95). The 1:1M LAU polygons are generalised, so a single
   representative point is not used.

Output: data/search/CH_AI/municipalities.csv with LAU_ID, LAU_NAME, POP_2021.
"""
import json
import subprocess
from pathlib import Path

import geopandas as gpd

HERE = Path(__file__).resolve().parent
CACHE = Path("/tmp/opencode")
CACHE.mkdir(parents=True, exist_ok=True)
AI_JSON = CACHE / "ch_ai_canton.json"
LAU_SHP = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
URL = ("https://api3.geo.admin.ch/rest/services/api/MapServer/find"
       "?layer=ch.swisstopo.swissboundaries3d-kanton-flaeche.fill"
       "&searchField=ak&searchText=AI&lang=en&sr=4326&geometryFormat=geojson")


def main():
    if not AI_JSON.exists():
        subprocess.run(["curl", "-sS", "--max-time", "60", URL, "-o", str(AI_JSON)], check=True)
    canton = gpd.GeoDataFrame.from_features(
        [{"type": "Feature", "properties": r["properties"], "geometry": r["geometry"]}
         for r in json.loads(AI_JSON.read_text())["results"]],
        crs="EPSG:4326",
    )
    print(canton[["ak", "name"]].to_string(index=False))

    lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='CH'")
    cproj = canton.to_crs("EPSG:2056").geometry.union_all()
    lproj = lau.to_crs("EPSG:2056")
    frac = lproj.geometry.intersection(cproj).area / lproj.geometry.area
    print("overlap fractions near the cut:",
          ", ".join(f"{v:.2f}" for v in frac[(frac > 0.2) & (frac < 0.9)].sort_values().tolist()))

    ai = lau[frac > 0.5].copy().sort_values("POP_2021", ascending=False)
    # Lake LAU units carry no population and are not municipalities.
    ai = ai[ai["POP_2021"].fillna(0) > 0]
    print(f"CH LAU units: {len(lau)} | inside Appenzell Innerrhoden: {len(ai)} | "
          f"population {ai['POP_2021'].sum():.0f}")

    out = ai[["LAU_ID", "LAU_NAME", "POP_2021"]].reset_index(drop=True)
    out.to_csv(HERE / "municipalities.csv", index=False)
    print(out.to_string(index=False))
    print(f"\nwrote {HERE / 'municipalities.csv'} ({len(out)} rows)")


if __name__ == "__main__":
    main()
