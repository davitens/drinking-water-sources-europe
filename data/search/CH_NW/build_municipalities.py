"""Build the Nidwalden (CH-NW) municipality list.

Swiss LAU IDs (`CH0001`...) do not encode the canton, so the list is made with a
spatial join: the canton polygon of Nidwalden is taken from the swisstopo
"Kantonsgrenzen" layer served by map.geo.admin.ch, and every GISCO LAU 2021
commune whose representative point falls inside it is kept.

Sources
- Canton polygon: https://api3.geo.admin.ch/rest/services/api/MapServer/find
  layer ch.swisstopo.swissboundaries3d-kanton-flaeche.fill, name = Nidwalden,
  sr=4326, geometryFormat=geojson (swisstopo, open data).
- Communes: data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp (Eurostat GISCO LAU 2021),
  read from the main checkout. LAU_ID for Switzerland is "CH" + BFS commune number.

Writes data/search/CH_NW/municipalities.csv. The downloaded/derived GeoJSON is
cached in /tmp and not committed.
"""
import json
import os
import urllib.parse
import urllib.request

import geopandas as gpd
import pandas as pd
from shapely.geometry import shape

LAU_SHP = "/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
CACHE = "/tmp/ch_nw_canton.geojson"
API = "https://api3.geo.admin.ch/rest/services/api/MapServer/find"


def canton_polygon():
    if os.path.exists(CACHE):
        gj = json.load(open(CACHE))
    else:
        q = urllib.parse.urlencode(
            {
                "layer": "ch.swisstopo.swissboundaries3d-kanton-flaeche.fill",
                "searchField": "name",
                "searchText": "Nidwalden",
                "returnGeometry": "true",
                "sr": "4326",
                "geometryFormat": "geojson",
                "lang": "de",
            }
        )
        with urllib.request.urlopen(API + "?" + q, timeout=60) as r:
            data = json.load(r)
        gj = data["results"][0]
        json.dump(gj, open(CACHE, "w"))
    return shape(gj["geometry"])


def main():
    poly = canton_polygon()

    lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='CH'")
    lau = lau.to_crs(4326)
    # representative point: centroid if it falls inside, else a guaranteed
    # interior point (centroid can fall outside concave communes)
    pts = lau.geometry.representative_point()
    inside = pts.within(poly)
    nw = lau[inside].copy()
    nw["canton"] = "NW"
    nw = nw.sort_values("LAU_ID")
    out = nw[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021"]].reset_index(drop=True)
    out.to_csv(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "municipalities.csv"),
        index=False,
    )
    print(f"{len(out)} communes of Nidwalden: {out['POP_2021'].sum():.0f} inhabitants (2021)")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
