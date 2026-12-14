#!/usr/bin/env python3
"""Diagnostic: how much of each LAU 2021 polygon lies inside the official Vaud canton polygon."""
import sys
from pathlib import Path

import geopandas as gpd
import requests
from shapely.geometry import shape
from shapely.ops import unary_union

LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
CANTON_URL = ("https://api3.geo.admin.ch/rest/services/api/MapServer/find"
              "?layer=ch.swisstopo.swissboundaries3d-kanton-flaeche.fill&searchText={ak}"
              "&searchField=ak&lang=en&returnGeometry=true")

r = requests.get(CANTON_URL.format(ak="VD"), timeout=120).json()
geom = r["results"][0]["geometry"]
vd = gpd.GeoSeries([unary_union([shape({"type": "Polygon", "coordinates": [ring]}) for ring in geom["rings"]])],
                   crs=geom["spatialReference"]["wkid"]).to_crs(2056).iloc[0]

lau = gpd.read_file(LAU)
lau = lau[lau["CNTR_CODE"] == "CH"].to_crs(2056)
lau["share"] = lau.geometry.apply(lambda g: g.intersection(vd).area / g.area if g.area else 0)
lau["rep_in"] = lau.geometry.representative_point().within(vd)
b = lau[(lau["share"] > 0.02)]
b = b.sort_values("share")
pd = __import__("pandas")
pd.set_option("display.width", 200)
print(b[["LAU_ID", "LAU_NAME", "POP_2021", "share", "rep_in"]].to_string(index=False))
print("share>0.5:", (lau["share"] > 0.5).sum(), "| rep_in:", lau["rep_in"].sum())
