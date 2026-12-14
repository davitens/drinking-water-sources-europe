#!/usr/bin/env python3
"""Build the Kanton Aargau municipality list (CH-AG).

Swiss LAU ids (CH0001...) do not encode the canton, so the list is made with a spatial join:

1. Cantonal boundary of Aargau from the official swisstopo layer
   ch.swisstopo.swissboundaries3d-kanton-flaeche.fill, fetched as GeoJSON from the geo.admin.ch
   MapServer "find" endpoint (EPSG:4326):
   https://api3.geo.admin.ch/rest/services/api/MapServer/find?layer=ch.swisstopo.swissboundaries3d-kanton-flaeche.fill&searchField=ak&searchText=AG&lang=en&sr=4326&geometryFormat=geojson
   The downloaded file is not committed (see below); re-run this script to fetch it again.
2. GISCO LAU 2021 1:1M polygons for CNTR_CODE=CH
   (data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp in the main checkout;
   https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/local-administrative-units).
3. A LAU unit is in Aargau when more than half of its area overlaps the canton polygon, measured
   in EPSG:2056 (LV95) so the areas are not distorted. A single representative point is not used
   because the Swiss LAU polygons are generalised to 1:1M and a point test put Zurich's Dietikon
   and Solothurn's Olten inside Aargau. With the area test every selected unit is above 90% inside
   the canton and every excluded neighbour below 50%, so the cut is not sensitive to the threshold.

Output: data/search/CH_AG/municipalities.csv with LAU_ID, LAU_NAME, POP_2021.
"""
import json
import subprocess
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = Path("/tmp/opencode")
CACHE.mkdir(parents=True, exist_ok=True)
AG_JSON = CACHE / "ch_ag_canton.json"
LAU_SHP = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
URL = ("https://api3.geo.admin.ch/rest/services/api/MapServer/find"
       "?layer=ch.swisstopo.swissboundaries3d-kanton-flaeche.fill"
       "&searchField=ak&searchText=AG&lang=en&sr=4326&geometryFormat=geojson")


def main():
    if not AG_JSON.exists():
        subprocess.run(["curl", "-sS", "--max-time", "60", URL, "-o", str(AG_JSON)], check=True)
    canton = gpd.GeoDataFrame.from_features(
        [{"type": "Feature", "properties": r["properties"], "geometry": r["geometry"]}
         for r in json.loads(AG_JSON.read_text())["results"]],
        crs="EPSG:4326",
    )
    print(canton[["ak", "name"]].to_string(index=False))

    lau = gpd.read_file(LAU_SHP, where="CNTR_CODE='CH'")
    # Area overlap in LV95; the 1:1M polygons are generalised, so a point-in-polygon test on a
    # single representative point wrongly pulled in neighbouring cantons' units.
    cproj = canton.to_crs("EPSG:2056").geometry.union_all()
    lproj = lau.to_crs("EPSG:2056")
    frac = lproj.geometry.intersection(cproj).area / lproj.geometry.area
    print("overlap fractions of the units nearest the cut:",
          ", ".join(f"{v:.2f}" for v in frac[(frac > 0.2) & (frac < 0.9)].sort_values().tolist()))

    # A unit whose polygon only touches the canton is a neighbour: Eppenberg-Wöschnau (CH2574) sits 0.7 m outside the
    # Aargau boundary but is a Solothurn municipality (swisstopo gemeinde-flaeche.fill: gemname Eppenberg-Wöschnau,
    # gde_nr 2574, kanton SO), supplied with Aargau water by Eniwa. It is therefore not part of this file.
    ag = lau[frac > 0.5].copy().sort_values("POP_2021", ascending=False)
    # CH9174 "Hallwilersee (AG)" is the Aargau part of the lake, a LAU unit with no municipality and no
    # population; it is dropped so that the file holds Einwohnergemeinden only.
    ag = ag[ag["POP_2021"].fillna(0) > 0]
    print(f"CH LAU units: {len(lau)} | inside Aargau: {len(ag)} | population {ag['POP_2021'].sum():.0f}")

    out = ag[["LAU_ID", "LAU_NAME", "POP_2021"]].reset_index(drop=True)
    out.to_csv(HERE / "municipalities.csv", index=False)
    print(out.head(20).to_string(index=False))
    print(f"\nwrote {HERE / 'municipalities.csv'} ({len(out)} rows)")


if __name__ == "__main__":
    main()
