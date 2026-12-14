#!/usr/bin/env python3
"""Build the Kanton Basel-Landschaft (CH-BL) municipality list.

Swiss LAU ids (CH0001...) do not encode the canton, so the list is made with a spatial join:

1. Cantonal boundary of Basel-Landschaft from the official swisstopo layer
   ch.swisstopo.swissboundaries3d-kanton-flaeche.fill, fetched as GeoJSON from the geo.admin.ch
   MapServer "find" endpoint (EPSG:4326):
   https://api3.geo.admin.ch/rest/services/api/MapServer/find?layer=ch.swisstopo.swissboundaries3d-kanton-flaeche.fill&searchField=ak&searchText=BL&lang=en&sr=4326&geometryFormat=geojson
   The downloaded boundary is cached in /tmp/opencode and not committed.
2. GISCO LAU 2021 1:1M polygons for CNTR_CODE=CH
   (data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp in the main checkout, read-only).

A LAU unit is in Basel-Landschaft when more than half of its area overlaps the canton polygon,
measured in EPSG:2056 (LV95). A single representative point is not used because the Swiss LAU
polygons are generalised to 1:1M (the Aargau agent's note: a point test put Dietikon and Olten
in the wrong canton).

Output: data/search/CH_BL/municipalities.csv with LAU_ID, LAU_NAME, POP_2021.
"""
import json
import subprocess
from pathlib import Path

import geopandas as gpd

HERE = Path(__file__).resolve().parent
CACHE = Path("/tmp/opencode")
CACHE.mkdir(parents=True, exist_ok=True)
BL_JSON = CACHE / "ch_bl_canton.json"
LAU_SHP = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
URL = ("https://api3.geo.admin.ch/rest/services/api/MapServer/find"
       "?layer=ch.swisstopo.swissboundaries3d-kanton-flaeche.fill"
       "&searchField=ak&searchText=BL&lang=en&sr=4326&geometryFormat=geojson")


def main():
    if not BL_JSON.exists():
        subprocess.run(["curl", "-sS", "--max-time", "60", URL, "-o", str(BL_JSON)], check=True)
    canton = gpd.GeoDataFrame.from_features(
        [{"type": "Feature", "properties": r["properties"], "geometry": r["geometry"]}
         for r in json.loads(BL_JSON.read_text())["results"]],
        crs="EPSG:4326",
    )
    print(canton[["ak", "name"]].to_string(index=False))

    lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='CH'")
    cproj = canton.to_crs("EPSG:2056").geometry.union_all()
    lproj = lau.to_crs("EPSG:2056")
    frac = lproj.geometry.intersection(cproj).area / lproj.geometry.area
    near = frac[(frac > 0.05) & (frac < 0.95)].sort_values()
    print("overlap fractions of the units nearest the cut:",
          ", ".join(f"{lau.loc[i, 'LAU_NAME']}={v:.2f}" for i, v in near.items()))

    bl = lau[frac > 0.5].copy().sort_values("POP_2021", ascending=False)
    # The LAU layer also carries lake units; keep municipalities only.
    lakes = bl[bl["POP_2021"].fillna(0) == 0]
    if len(lakes):
        print("dropped units without population:", lakes[["LAU_ID", "LAU_NAME"]].to_string(index=False))
    bl = bl[bl["POP_2021"].fillna(0) > 0]
    print(f"CH LAU units: {len(lau)} | inside Basel-Landschaft: {len(bl)} | "
          f"population {bl['POP_2021'].sum():.0f}")

    out = bl[["LAU_ID", "LAU_NAME", "POP_2021"]].reset_index(drop=True)
    out.to_csv(HERE / "municipalities.csv", index=False)
    print(out.to_string(index=False))
    print(f"\nwrote {HERE / 'municipalities.csv'} ({len(out)} rows)")


if __name__ == "__main__":
    main()
