#!/usr/bin/env python3
"""Build the Western Transdanubia (NUTS HU22) municipality list, one row per GISCO LAU 2021 unit.

Hungarian LAU_ID (5 digits) does not encode the NUTS region in its leading digits, so the
region is built by spatial join:

  1. NUTS 2021 level 3 boundaries (GISCO):
     https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip
     entry NUTS_RG_01M_2021_4326_LEVL_3.shp -> NUTS_ID in HU221 (Gyor-Moson-Sopron),
     HU222 (Vas), HU223 (Zala).  Their union is NUTS 2 HU22.
  2. GISCO LAU 2021 polygons, CNTR_CODE == 'HU'
     (data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp).
  3. A LAU unit belongs to the region when its representative point falls inside one of the
     three county polygons; the area-weighted overlap is printed as a cross-check.

Run:  python data/search/HU_HU22/build_municipalities.py <nuts3_shp> <lau_shp>
Writes data/search/HU_HU22/municipalities.csv (CNTR_CODE, LAU_ID, LAU_NAME, POP_2021, NUTS3).
"""
import sys

import geopandas as gpd
import pandas as pd

NUTS_SHP = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/hu22/nuts3/NUTS_RG_01M_2021_4326_LEVL_3.shp"
LAU_SHP = sys.argv[2] if len(sys.argv) > 2 else (
    "/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
)
OUT = "data/search/HU_HU22/municipalities.csv"

nuts = gpd.read_file(NUTS_SHP)
counties = nuts.loc[nuts["NUTS_ID"].isin(["HU221", "HU222", "HU223"]),
                    ["NUTS_ID", "NAME_LATN", "geometry"]].copy()
assert len(counties) == 3, counties

lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='HU'")

pts = lau.copy()
pts["geometry"] = lau.representative_point()
joined = gpd.sjoin(pts, counties[["NUTS_ID", "geometry"]], predicate="within")
out = lau.loc[joined.index].copy()
out["NUTS3"] = joined["NUTS_ID"]
out = out[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021", "NUTS3"]].sort_values("LAU_NAME")
out.to_csv(OUT, index=False)

# cross-check: area overlap of every Hungarian LAU with the HU22 counties
lau_m = lau.to_crs(3035)
c_m = counties.to_crs(3035)
inter = gpd.overlay(lau_m, c_m[["NUTS_ID", "geometry"]], how="intersection", keep_geom_type=False)
inter["a"] = inter.area
share = (inter.groupby("LAU_ID")["a"].sum() / lau_m.set_index("LAU_ID").area).dropna()
print(f"municipalities in HU22: {len(out)}")
print(f"population 2021: {int(out['POP_2021'].sum())}")
print(out.groupby("NUTS3").agg(n=("LAU_ID", "count"), pop=("POP_2021", "sum")).to_string())
print(f"LAU units with any HU22 overlap: {len(share)}")
print("units with 5-95% HU22 overlap (split):",
      share[(share > 0.05) & (share < 0.95)].round(3).to_dict())
print("largest 12:", out.nlargest(12, "POP_2021")[["LAU_ID", "LAU_NAME", "POP_2021", "NUTS3"]].to_dict("records"))
