#!/usr/bin/env python3
"""Build the municipality list for Romania Nord-Vest (NUTS 2 RO11).

Romanian LAU_ID values in data/search/lau_2021_list.csv are SIRUTA-based and their
leading digits do not encode the county, so the region has to be cut spatially.

    python data/search/RO_RO11/build_municipalities.py

Inputs (not in the worktree / not committed):
  * GISCO LAU 2021 polygons
    https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/local-administrative-units
    LAU_RG_01M_2021_4326.shp (kept in the main checkout's data/raw/gisco_lau/)
  * GISCO NUTS 2021 level 2 and level 3 polygons
    https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/NUTS_RG_01M_2021_4326_LEVL_2.geojson
    https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/NUTS_RG_01M_2021_4326_LEVL_3.geojson

A LAU unit belongs to the region when the representative point of its polygon falls
inside the region polygon. The county (NUTS 3) is derived the same way and kept only as
a helper column in a separate file, not in municipalities.csv.

Output: data/search/RO_RO11/municipalities.csv
(CNTR_CODE, LAU_ID, LAU_NAME, POP_2021), the same columns as lau_2021_list.csv, plus
data/search/RO_RO11/counties.csv (LAU_ID, county) used by the search notes.
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

BASE = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = HERE / "municipalities.csv"
OUT_COUNTY = HERE / "counties.csv"
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
NUTS2 = Path("/tmp/opencode/nuts2_2021.geojson")
NUTS3 = Path("/tmp/opencode/nuts3_2021.geojson")

NUTS_CODE = "RO11"          # Nord-Vest: Bihor, Bistrita-Nasaud, Cluj, Maramures, Satu Mare, Salaj

lau = pd.read_csv(BASE / "data/search/lau_2021_list.csv", dtype={"LAU_ID": str})
lau["CNTR_CODE"] = lau["CNTR_CODE"].replace({"EL": "GR"})

g = gpd.read_file(LAU, columns=["LAU_ID", "LAU_NAME", "CNTR_CODE"], engine="pyogrio")
g = g[g["CNTR_CODE"] == "RO"].to_crs(3035)
g["LAU_ID"] = g["LAU_ID"].astype(str)
print(f"RO LAU polygons in shapefile: {len(g)}")

n = gpd.read_file(NUTS2, engine="pyogrio")
n = n[n["NUTS_ID"] == NUTS_CODE].to_crs(3035)
print(f"{NUTS_CODE} NUTS-2:", n["NUTS_NAME"].tolist())

pts = g.copy()
pts["geometry"] = g.representative_point()
sel = gpd.sjoin(pts, n[["NUTS_ID", "geometry"]], predicate="within", how="inner")
sel = sel.drop_duplicates("LAU_ID")[["CNTR_CODE", "LAU_ID"]]
print(f"LAU units whose centre falls in {NUTS_CODE}: {len(sel)}")

out = sel.merge(lau[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021"]],
                on=["CNTR_CODE", "LAU_ID"], how="left", validate="one_to_one")
out = out[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021"]].sort_values(
    ["POP_2021", "LAU_NAME"], ascending=[False, True])

missing = out[out["POP_2021"].isna()]
if len(missing):
    print("WARNING: not in lau_2021_list.csv:", missing["LAU_ID"].tolist())
out.to_csv(OUT, index=False)
print(f"wrote {OUT} ({len(out)} rows, population {out['POP_2021'].sum():,.0f})")

# county helper (NUTS 3), for name disambiguation and the report
n3 = gpd.read_file(NUTS3, engine="pyogrio")
n3 = n3[n3["NUTS_ID"].str.startswith("RO")].to_crs(3035)
j = gpd.sjoin(pts[["LAU_ID", "geometry"]], n3[["NUTS_ID", "NUTS_NAME", "geometry"]],
              predicate="within", how="left").drop_duplicates("LAU_ID")
j["county"] = j["NUTS_NAME"].str.replace(r"^RO\d+\s*", "", regex=True)
j[["LAU_ID", "NUTS_ID", "county"]].sort_values("LAU_ID").to_csv(OUT_COUNTY, index=False)
print(j["county"].value_counts().to_string())
print(out.head(15).to_string(index=False))
