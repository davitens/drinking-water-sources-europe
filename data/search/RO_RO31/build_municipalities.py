#!/usr/bin/env python3
"""Build the Sud-Muntenia municipality list.

SIRUTA/LAU ids in Romania do not encode the county, so the region is built with a
spatial join: LAU 2021 representative points against the GISCO NUTS 2021 level-2
polygon Sud-Muntenia. Inputs:
  data/search/lau_2021_list.csv (GISCO LAU 2021 attributes)
  /home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp
  GISCO NUTS 2021 1:1M geojson (ref-nuts-2021-01m.geojson.zip), NUTS_RG_01M_2021_4326_LEVL_2.geojson
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

BASE = Path(__file__).resolve().parent
LAU_SHP = "/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
NUTS2 = "/tmp/opencode/nuts/NUTS_RG_01M_2021_4326_LEVL_2.geojson"

lau = gpd.read_file(LAU_SHP)
lau = lau[lau["CNTR_CODE"] == "RO"]
nuts = gpd.read_file(NUTS2)
ro21 = nuts[nuts["NUTS_ID"] == "RO31"]
assert len(ro21) == 1, len(ro21)
ro21 = ro21.to_crs(3035)
lau = lau.to_crs(3035)
pts = lau.copy()
pts["geometry"] = lau.representative_point()
sel = gpd.sjoin(pts, ro21[["geometry"]], how="inner", predicate="within")
ids = set(sel["LAU_ID"])
print("spatial join:", len(ids))

lst = pd.read_csv(BASE.parent / "lau_2021_list.csv", dtype={"LAU_ID": str})
lst = lst[(lst["CNTR_CODE"] == "RO") & (lst["LAU_ID"].isin(ids))].copy()
# keep name from the official LAU attribute table where possible (same source anyway)
names = lau.set_index("LAU_ID")["LAU_NAME"]
lst["LAU_NAME"] = lst["LAU_ID"].map(names).fillna(lst["LAU_NAME"])
lst = lst.sort_values("POP_2021", ascending=False)
lst.to_csv(BASE / "municipalities.csv", index=False)
print("municipalities:", len(lst), "population:", int(lst["POP_2021"].sum()))
print(lst.head(10).to_string(index=False))
