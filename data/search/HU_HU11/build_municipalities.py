#!/usr/bin/env python3
"""Build the Budapest (NUTS HU11 / level-3 HU110) municipality list, one row per GISCO LAU 2021 unit.

Hungarian LAU_ID (5 digits) does not encode the NUTS region in its leading digits, so the region is
built by spatial join:

  1. NUTS 2021 level 3 boundaries (GISCO):
     https://gisco-services.ec.europa.eu/distribution/v2/nuts/download/ref-nuts-2021-01m.shp.zip
     entry NUTS_RG_01M_2021_4326_LEVL_3.shp -> NUTS_ID == 'HU110' (Budapest).
     NUTS 2021 splits the old Közép-Magyarország: Budapest is HU11 -> HU110, Pest is HU12 -> HU120.
  2. GISCO LAU 2021 polygons, CNTR_CODE == 'HU'
     (data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp).
  3. A LAU unit belongs to Budapest when its representative point falls inside the HU110 polygon; the
     area-weighted overlap is printed as a cross-check.

Budapest is a single LAU 2021 unit (13578): the capital's 23 districts are not LAU units in the GISCO
2021 layer. They appear only inside the VGT3 register (as 'Budapest III. ker.' etc.), which is why the
one row of the CSV carries the four district bases in its evidence.

Run:  python data/search/HU_HU11/build_municipalities.py <nuts3_shp> <lau_shp>
Writes data/search/HU_HU11/municipalities.csv (CNTR_CODE, LAU_ID, LAU_NAME, POP_2021).
"""
import sys

import geopandas as gpd

NUTS_SHP = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/gis/NUTS_RG_01M_2021_4326_LEVL_3.shp"
LAU_SHP = sys.argv[2] if len(sys.argv) > 2 else "/tmp/opencode/gis/LAU_RG_01M_2021_4326.shp"
OUT = "data/search/HU_HU11/municipalities.csv"

nuts = gpd.read_file(NUTS_SHP)
bud = nuts.loc[nuts["NUTS_ID"] == "HU110", ["NUTS_ID", "NAME_LATN", "geometry"]]
assert len(bud) == 1, bud

lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='HU'")

pts = lau.copy()
pts["geometry"] = lau.representative_point()
joined = gpd.sjoin(pts, bud[["NUTS_ID", "geometry"]], predicate="within")
out = lau.loc[joined.index].copy()
out = out[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021"]].sort_values("LAU_NAME")
out.to_csv(OUT, index=False)

# cross-check: area overlap of every Hungarian LAU with the Budapest polygon
lau_m = lau.to_crs(3035)
bud_m = bud.to_crs(3035)
inter = gpd.overlay(lau_m, bud_m[["NUTS_ID", "geometry"]], how="intersection", keep_geom_type=False)
inter["a"] = inter.area
share = (inter.groupby("LAU_ID")["a"].sum() / lau_m.set_index("LAU_ID").area).dropna()
print(f"municipalities in Budapest (HU110): {len(out)}")
print(f"population 2021: {int(out['POP_2021'].sum())}")
print(f"LAU units with any Budapest overlap: {len(share)}")
print("units with 5-95% Budapest overlap (split):",
      share[(share > 0.05) & (share < 0.95)].round(3).to_dict())
print("units with >0.1% Budapest overlap:",
      share[share > 0.001].sort_values(ascending=False).round(4).to_dict())
print(out[["LAU_ID", "LAU_NAME", "POP_2021"]].to_string(index=False))
