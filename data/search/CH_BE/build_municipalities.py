#!/usr/bin/env python3
"""Build the list of Bern (CH-BE) municipalities from GISCO LAU 2021 + the canton polygon.

Swiss LAU ids (CH0001...) do not encode the canton, so the canton is found by a spatial join:

  input 1: /home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/
           LAU_RG_01M_2021_4326.shp  (CNTR_CODE == "CH")
  input 2: swisstopo cantonal boundary, layer ch.swisstopo.swissboundaries3d-kanton-flaeche.fill,
           feature id 2 (ak = "BE", name = "Bern"), fetched from
           https://api3.geo.admin.ch/rest/services/api/MapServer/
             ch.swisstopo.swissboundaries3d-kanton-flaeche.fill/2?returnGeometry=true&sr=4326
           saved locally as be_canton.geojson (not committed, only its URL goes in the README).

A LAU unit belongs to Bern when its representative point (point on surface) lies inside the
canton polygon, or, for units cut by the boundary, when more than half of its area is inside.

Output: data/search/CH_BE/municipalities.csv  (lau_id, LAU_NAME, POP_2021, area_share_in_be)
"""
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
SHP = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
CANTON = HERE / "be_canton.geojson"     # downloaded, not committed
CANTON_URL = ("https://api3.geo.admin.ch/rest/services/api/MapServer/"
              "ch.swisstopo.swissboundaries3d-kanton-flaeche.fill/2?returnGeometry=true&sr=4326")

if not CANTON.exists():
    import requests
    CANTON.write_text(requests.get(CANTON_URL, timeout=120).text, encoding="utf-8")

canton_json = json.loads(CANTON.read_text())
feat = canton_json.get("feature", canton_json)
be = gpd.GeoDataFrame.from_features([feat], crs="EPSG:4326")

lau = gpd.read_file(SHP)
lau = lau[lau["CNTR_CODE"] == "CH"].to_crs("EPSG:4326")
lau["geometry"] = lau.geometry.buffer(0)

# representative point (guaranteed inside the polygon)
pts = lau.geometry.representative_point()
inside = pts.within(be.geometry.iloc[0])

inter = gpd.overlay(lau[["LAU_ID", "LAU_NAME", "POP_2021", "geometry"]],
                    be[["geometry"]], how="intersection", keep_geom_type=True)
inter["a"] = inter.geometry.area
share = (inter.groupby("LAU_ID")["a"].sum() / lau.set_index("LAU_ID").geometry.area).rename("area_share_in_be")

lau = lau.set_index("LAU_ID")
lau["rep_in_be"] = inside.values
lau = lau.join(share)
lau["area_share_in_be"] = lau["area_share_in_be"].fillna(0.0)

sel = lau[lau["rep_in_be"] | (lau["area_share_in_be"] > 0.5)].copy()
sel = sel.sort_values("POP_2021", ascending=False)
out = sel.reset_index()[["LAU_ID", "LAU_NAME", "POP_2021", "area_share_in_be"]]
# The LAU layer also has the parts of the cantonal lakes that belong to Bern (Brienzersee, Thunersee, Bielersee,
# Lac de Neuchâtel) as separate units with no population and no commune. They are not municipalities: dropped.
LAKES = {"CH9073", "CH9089", "CH9149", "CH9152"}
out = out[~out.LAU_ID.isin(LAKES)]
out.to_csv(HERE / "municipalities.csv", index=False)
print(f"{len(out)} municipalities, population {out.POP_2021.sum():.0f}")
print("edge cases (0 < share < 1):")
print(out[(out.area_share_in_be > 0) & (out.area_share_in_be < 1)].to_string(index=False))
