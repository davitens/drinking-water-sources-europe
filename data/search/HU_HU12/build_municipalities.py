#!/usr/bin/env python3
"""Build the Pest county (NUTS HU12) municipality list, one row per GISCO LAU 2021 unit.

Hungarian LAU_ID (5 digits) does not encode the NUTS region in its leading digits, so the
region is built by spatial join:

  1. NUTS 2021 level 3 boundaries (GISCO):
     https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip
     entry NUTS_RG_01M_2021_4326_LEVL_3.shp -> NUTS_ID == 'HU120' (Pest).
     NUTS 2021 splits the old Közép-Magyarország: Budapest is HU110, Pest is HU12 -> HU120.
  2. GISCO LAU 2021 polygons, CNTR_CODE == 'HU'
     (data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp).
  3. A LAU unit belongs to Pest when its representative point falls inside the Pest polygon;
     the area-weighted overlap is printed as a cross-check (no unit is split).

Run:  python data/search/HU_HU12/build_municipalities.py <nuts3_shp> <lau_shp>
Writes data/search/HU_HU12/municipalities.csv (CNTR_CODE, LAU_ID, LAU_NAME, POP_2021).
"""
import sys

import geopandas as gpd
import pandas as pd

NUTS_SHP = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/nuts3/NUTS_RG_01M_2021_4326_LEVL_3.shp"
LAU_SHP = sys.argv[2] if len(sys.argv) > 2 else (
    "/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
)
OUT = "data/search/HU_HU12/municipalities.csv"

nuts = gpd.read_file(NUTS_SHP)
pest = nuts.loc[nuts["NUTS_ID"] == "HU120", ["NUTS_ID", "NAME_LATN", "geometry"]]
assert len(pest) == 1, pest

lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='HU'")

pts = lau.copy()
pts["geometry"] = lau.representative_point()
joined = gpd.sjoin(pts, pest[["NUTS_ID", "geometry"]], predicate="within")
out = lau.loc[joined.index].copy()
out = out[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021"]].sort_values("LAU_NAME")
out.to_csv(OUT, index=False)

# cross-check: area overlap of every Hungarian LAU with the Pest polygon
lau_m = lau.to_crs(3035)
pest_m = pest.to_crs(3035)
inter = gpd.overlay(lau_m, pest_m[["NUTS_ID", "geometry"]], how="intersection", keep_geom_type=False)
inter["a"] = inter.area
share = (inter.groupby("LAU_ID")["a"].sum() / lau_m.set_index("LAU_ID").area).dropna()
print(f"municipalities in Pest (HU120): {len(out)}")
print(f"population 2021: {int(out['POP_2021'].sum())}")
print(f"LAU units with any Pest overlap: {len(share)}")
print("units with 5-95% Pest overlap (split):",
      share[(share > 0.05) & (share < 0.95)].round(3).to_dict())
print("largest 10:", out.nlargest(10, "POP_2021")[["LAU_ID", "LAU_NAME", "POP_2021"]].to_dict("records"))
