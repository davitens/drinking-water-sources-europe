#!/usr/bin/env python3
"""Build the Észak-Alföld (NUTS HU32) municipality list, one row per GISCO LAU 2021 unit.

Hungarian LAU_ID (5 digits) does not encode the NUTS region in its leading digits, so the
region is built by spatial join:

  1. NUTS 2021 level 3 boundaries (GISCO):
     https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip
     entry NUTS_RG_01M_2021_4326_LEVL_3.shp -> NUTS_ID in {HU321 Hajdú-Bihar,
     HU322 Jász-Nagykun-Szolnok, HU323 Szabolcs-Szatmár-Bereg} = NUTS HU32 Észak-Alföld.
  2. GISCO LAU 2021 polygons, CNTR_CODE == 'HU'
     (data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp).
  3. A LAU unit belongs to the region when its representative point falls inside one of the
     three county polygons; the area-weighted overlap is printed as a cross-check.

Run:  python data/search/HU_HU32/build_municipalities.py <nuts3_shp> <lau_shp>
Writes data/search/HU_HU32/municipalities.csv (CNTR_CODE, LAU_ID, LAU_NAME, POP_2021, NUTS_ID).
"""
import sys

import geopandas as gpd

NUTS_SHP = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/nuts3/NUTS_RG_01M_2021_4326_LEVL_3.shp"
LAU_SHP = sys.argv[2] if len(sys.argv) > 2 else (
    "/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
)
OUT = "data/search/HU_HU32/municipalities.csv"

COUNTIES = ["HU321", "HU322", "HU323"]

nuts = gpd.read_file(NUTS_SHP)
region = nuts.loc[nuts["NUTS_ID"].isin(COUNTIES), ["NUTS_ID", "NAME_LATN", "geometry"]]
assert len(region) == 3, region

lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='HU'")

pts = lau.copy()
pts["geometry"] = lau.representative_point()
joined = gpd.sjoin(pts[["LAU_ID", "geometry"]], region[["NUTS_ID", "geometry"]],
                   predicate="within")
county_of = joined.drop_duplicates("LAU_ID").set_index("LAU_ID")["NUTS_ID"]

out = lau.loc[lau["LAU_ID"].isin(county_of.index)].copy()
out["NUTS_ID"] = out["LAU_ID"].map(county_of)
out = out[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021", "NUTS_ID"]].sort_values(
    ["NUTS_ID", "LAU_NAME"])
out.to_csv(OUT, index=False)

# cross-check: area overlap of every Hungarian LAU with the three county polygons
lau_m = lau.to_crs(3035)
reg_m = region.to_crs(3035)
inter = gpd.overlay(lau_m, reg_m[["NUTS_ID", "geometry"]], how="intersection",
                    keep_geom_type=False)
inter["a"] = inter.area
share = (inter.groupby("LAU_ID")["a"].sum() / lau_m.set_index("LAU_ID").area).dropna()
print(f"municipalities in HU32: {len(out)}")
for c in COUNTIES:
    sub = out[out["NUTS_ID"] == c]
    print(f"  {c}: {len(sub)} units, {int(sub['POP_2021'].sum()):,} people")
print(f"population 2021: {int(out['POP_2021'].sum())}")
print(f"LAU units with any HU32 overlap: {len(share)}")
print("units with 5-95% HU32 overlap (split):",
      share[(share > 0.05) & (share < 0.95)].round(3).to_dict())
print("largest 10:", out.nlargest(10, "POP_2021")[["LAU_ID", "LAU_NAME", "POP_2021"]]
      .to_dict("records"))
