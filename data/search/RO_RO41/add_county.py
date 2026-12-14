#!/usr/bin/env python3
"""Add the county (NUTS 3) to the RO41 municipality list.

RO41 = Dolj (RO411), Gorj (RO412), Mehedinti (RO413), Olt (RO414), Valcea (RO415).
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

BASE = Path(__file__).resolve().parent
LAU_SHP = "/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
NUTS3 = "/tmp/opencode/nuts/NUTS_RG_01M_2021_4326_LEVL_3.geojson"

lau = gpd.read_file(LAU_SHP)
lau = lau[lau["CNTR_CODE"] == "RO"].to_crs(3035)
lau["geometry"] = lau.representative_point()
nuts = gpd.read_file(NUTS3)
nuts = nuts[nuts["NUTS_ID"].str.startswith("RO41")].to_crs(3035)
sel = gpd.sjoin(lau, nuts[["NUTS_ID", "geometry"]], how="inner", predicate="within")
county = sel.set_index("LAU_ID")["NUTS_ID"]

m = pd.read_csv(BASE / "municipalities.csv", dtype={"LAU_ID": str})
m["county"] = m["LAU_ID"].map(county)
missing = m["county"].isna().sum()
print("municipalities:", len(m), "without county:", missing)
print(m.groupby("county").agg(units=("LAU_ID", "size"), pop=("POP_2021", "sum")))
m.to_csv(BASE / "municipalities.csv", index=False)
