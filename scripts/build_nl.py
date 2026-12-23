"""Netherlands: areas painted by the source of their drinking water, from RIVM.

    python scripts/build_nl.py

Source: RIVM Atlas Leefomgeving, WFS layer alo:rivm_20260430_drinkwaterbronnen_2026 ("Drinkwaterbronnen 2026"), four
polygons covering the country, each the area supplied by one kind of source. Saved in data/raw/nl_rivm.
Output: data/places_nl_zones.gpkg.
"""
from pathlib import Path

import geopandas as gpd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "nl_rivm" / "drinkwaterbronnen_2026.json"
URL = ("https://data.rivm.nl/geo/alo/wfs?service=WFS&version=2.0.0&request=GetFeature"
       "&typeNames=alo:rivm_20260430_drinkwaterbronnen_2026")
# the layer's metadata, which gives the Public Domain Mark ("geen beperkingen")
META = "https://data.rivm.nl/meta/srv/dut/catalog.search#/metadata/16d58e14-447e-405f-9771-dea908fc2aaf"
CATEGORY = {"Grondwater": "Groundwater",
            "Oevergrondwater": "Bank filtration",
            "Rivierwater": "Surface water",
            "Rivierwater gefilterd in de duinen": "Surface water"}   # river water infiltrated in the dunes


def main():
    g = gpd.read_file(RAW)
    g["category"] = g["type"].map(CATEGORY)
    g["evidence"] = g["type"] + ": " + g["hydrooms"]
    g["basis"] = "RIVM Drinkwaterbronnen 2026: area supplied by each kind of source"
    g["source_url"] = URL
    g["country"] = "NL"
    g["boundary_source"] = "RIVM Atlas Leefomgeving, Bron van het drinkwater (metadata record " + META + ")"
    g["boundary_licence"] = "Public Domain Mark 1.0"
    out = g[["type", "category", "evidence", "basis", "source_url", "country", "boundary_source", "boundary_licence",
             "geometry"]]
    out.to_file(ROOT / "data" / "places_nl_zones.gpkg", layer="zones", driver="GPKG")
    print(out.drop(columns="geometry").to_string())


if __name__ == "__main__":
    main()
