#!/usr/bin/env python3
"""Build the Central Transdanubia (NUTS HU21) municipality list, one row per GISCO LAU 2021 unit.

Hungarian LAU_ID (5 digits) does not encode the NUTS region in its leading digits, so the
region is built by spatial join:

  1. NUTS 2021 level-2 boundaries (GISCO):
     https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip
     entry NUTS_RG_01M_2021_4326_LEVL_2.shp -> NUTS_ID == 'HU21' (Közép-Dunántúl =
     Fejér HU211, Komárom-Esztergom HU212, Veszprém HU213).
  2. GISCO LAU 2021 polygons, CNTR_CODE == 'HU'
     (data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp; only in the main checkout).
  3. A LAU unit belongs to HU21 when its representative point falls inside the HU21 polygon;
     the area-weighted overlap is printed as a cross-check (no unit should be split).

Run:  python data/search/HU_HU21/build_municipalities.py <nuts2_shp> <lau_shp>
Writes data/search/HU_HU21/municipalities.csv (CNTR_CODE, LAU_ID, LAU_NAME, POP_2021).
"""
import sys

import geopandas as gpd
import pandas as pd

NUTS_SHP = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/hu21/nuts/l2/NUTS_RG_01M_2021_4326_LEVL_2.shp"
LAU_SHP = sys.argv[2] if len(sys.argv) > 2 else (
    "/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
)
OUT = "data/search/HU_HU21/municipalities.csv"

nuts = gpd.read_file(NUTS_SHP)
region = nuts.loc[nuts["NUTS_ID"] == "HU21", ["NUTS_ID", "NAME_LATN", "geometry"]]
assert len(region) == 1, region

# per-county cross-check (NUTS 3 within HU21)
n3 = gpd.read_file("/tmp/opencode/hu21/nuts/l3/NUTS_RG_01M_2021_4326_LEVL_3.shp")
counties = n3[n3["NUTS_ID"].isin(["HU211", "HU212", "HU213"])]

lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='HU'")

pts = lau.copy()
pts["geometry"] = lau.representative_point()
joined = gpd.sjoin(pts, region[["NUTS_ID", "geometry"]], predicate="within")
out = lau.loc[joined.index].copy()
out = out[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021"]].sort_values("LAU_NAME")
out.to_csv(OUT, index=False)

# cross-check: area overlap of every Hungarian LAU with the HU21 polygon
lau_m = lau.to_crs(3035)
reg_m = region.to_crs(3035)
inter = gpd.overlay(lau_m, reg_m[["NUTS_ID", "geometry"]], how="intersection", keep_geom_type=False)
inter["a"] = inter.area
share = (inter.groupby("LAU_ID")["a"].sum() / lau_m.set_index("LAU_ID").area).dropna()
print(f"region: HU21 {region['NAME_LATN'].iloc[0]}")
print(f"municipalities in HU21: {len(out)}")
print(f"population 2021: {int(out['POP_2021'].sum())}")
print(f"LAU units with any HU21 overlap: {len(share)}")
print("units with 5-95% HU21 overlap (split):",
      share[(share > 0.05) & (share < 0.95)].round(3).to_dict())

# per county
for _, c in counties.iterrows():
    j = gpd.sjoin(pts, counties.loc[[c.name], ["NUTS_ID", "geometry"]], predicate="within")
    sub = lau.loc[j.index]
    print(f"  {c['NUTS_ID']} {c['NAME_LATN']}: {len(sub)} LAU, {int(sub['POP_2021'].sum())} people")

print("largest 10:", out.nlargest(10, "POP_2021")[["LAU_ID", "LAU_NAME", "POP_2021"]].to_dict("records"))
