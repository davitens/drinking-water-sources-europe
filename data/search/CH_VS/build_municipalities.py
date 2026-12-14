#!/usr/bin/env python3
"""Build the Canton du Valais / Kanton Wallis (CH-VS) municipality list.

Swiss LAU ids (CH0001...) do not encode the canton, so the list is made with a spatial join, the
same way as CH_AG/build_municipalities.py:

1. Cantonal boundary of Valais from the official swisstopo layer
   ch.swisstopo.swissboundaries3d-kanton-flaeche.fill, fetched as GeoJSON from the geo.admin.ch
   MapServer "find" endpoint (EPSG:4326, searchField=ak, searchText=VS):
   https://api3.geo.admin.ch/rest/services/api/MapServer/find?layer=ch.swisstopo.swissboundaries3d-kanton-flaeche.fill&searchField=ak&searchText=VS&lang=en&sr=4326&geometryFormat=geojson
   The downloaded file is not committed; re-run this script to fetch it again.
2. GISCO LAU 2021 1:1M polygons for CNTR_CODE=CH
   (data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp in the main checkout;
   https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/local-administrative-units).
3. A LAU unit is in Valais when more than half of its area overlaps the canton polygon, measured in
   EPSG:2056 (LV95) so the areas are not distorted. The LAU polygons are generalised to 1:1M, so a
   single representative point test pulls in neighbouring cantons' units.

Output: data/search/CH_VS/municipalities.csv with LAU_ID, LAU_NAME, POP_2021.
"""
import json
import subprocess
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = Path("/tmp/opencode")
CACHE.mkdir(parents=True, exist_ok=True)
VS_JSON = CACHE / "ch_vs_canton.json"
LAU_SHP = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
URL = ("https://api3.geo.admin.ch/rest/services/api/MapServer/find"
       "?layer=ch.swisstopo.swissboundaries3d-kanton-flaeche.fill"
       "&searchField=ak&searchText=VS&lang=en&sr=4326&geometryFormat=geojson")


def main():
    if not VS_JSON.exists():
        subprocess.run(["curl", "-sS", "--max-time", "60", URL, "-o", str(VS_JSON)], check=True)
    canton = gpd.GeoDataFrame.from_features(
        [{"type": "Feature", "properties": r["properties"], "geometry": r["geometry"]}
         for r in json.loads(VS_JSON.read_text())["results"]],
        crs="EPSG:4326",
    )
    print(canton[["ak", "name"]].to_string(index=False))

    lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='CH'")
    cproj = canton.to_crs("EPSG:2056").geometry.union_all()
    lproj = lau.to_crs("EPSG:2056")
    frac = lproj.geometry.intersection(cproj).area / lproj.geometry.area
    print("overlap fractions of the units nearest the cut:",
          ", ".join(f"{v:.2f}" for v in frac[(frac > 0.2) & (frac < 0.9)].sort_values().tolist()))

    vs = lau[frac > 0.5].copy().sort_values("POP_2021", ascending=False)
    # Lake units (CH9xxx, e.g. "Genfersee (VD/VS)" or "Lac de Neuchâtel") have no municipality and no
    # population; dropping POP_2021 <= 0 keeps Einwohnergemeinden/communes only.
    lake = vs[vs["POP_2021"].fillna(0) <= 0]
    if len(lake):
        print("dropped units without a population (lake shares):",
              ", ".join(f"{r.LAU_ID} {r.LAU_NAME}" for r in lake.itertuples()))
    vs = vs[vs["POP_2021"].fillna(0) > 0]
    print(f"CH LAU units: {len(lau)} | inside Valais: {len(vs)} | population {vs['POP_2021'].sum():.0f}")

    out = vs[["LAU_ID", "LAU_NAME", "POP_2021"]].reset_index(drop=True)
    out.to_csv(HERE / "municipalities.csv", index=False)
    print(out.head(20).to_string(index=False))
    print(f"\nwrote {HERE / 'municipalities.csv'} ({len(out)} rows)")


if __name__ == "__main__":
    main()
