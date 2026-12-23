"""Denmark: drinking-water supply areas (WSA) painted by the water type of the waterworks that supply them.

    python scripts/build_dk.py

Supply areas: Schullehner 2022, "Danish Water Supply Areas and their links to water production facilities", GEUS
Bulletin 49, 8319 (doi:10.34194/geusb.v49.8319); data at doi:10.22008/FK2/I5R1SS, CC BY 4.0. Files in data/raw/dk_wsa.
Link: WSA_PLANT.txt (WSAID -> Jupiter PLANTID, the same key as anlaegid in GEUS Jupiter).
Water type: GEUS Jupiter waterworks (data/external/points_dk_jupiter.parquet, active plants from the GEUS Jupiter WFS), where
water GW/SW is given per plant. A supply area takes Groundwater if all its active plants are GW, Surface water if all
are SW, Mixed when both occur, and stays blank when no plant of it is in Jupiter's active list.

Only supply areas active in 2019 (the last year of the data set) are used.
Output: data/places_dk_zones.gpkg.
"""
import glob
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "dk_wsa"
JUPITER = ROOT / "data" / "external" / "points_dk_jupiter.parquet"
DOI = "https://doi.org/10.22008/FK2/I5R1SS"
JUPITER_URL = "https://data.geus.dk/geusmap/ows/25832.jsp?whoami=data@geus.dk"


def main():
    shp = glob.glob(str(RAW / "wsa_shp" / "**" / "WSA.shp"), recursive=True)[0]
    wsa = gpd.read_file(shp).to_crs(4326)
    wsa = wsa[wsa["end"] == 2019].copy()
    link = pd.read_csv(RAW / "WSA_PLANT.txt", sep="\t")
    link = link[link["end"] == 2019]
    plants = pd.read_parquet(JUPITER)
    plants = plants[plants["country"] == "DK"].copy()
    plants["PLANTID"] = plants["id"].str.replace("DK", "", regex=False).astype(int)
    m = link.merge(plants[["PLANTID", "water"]], on="PLANTID", how="inner")
    kinds = m.groupby("WSAID")["water"].agg(lambda s: set(s))
    cat = kinds.map(lambda k: "Groundwater" if k == {"GW"} else "Surface water" if k == {"SW"} else "Mixed")
    wsa["category"] = wsa["WSAID"].map(cat)
    wsa["evidence"] = wsa["WSAID"].map(
        lambda i: "; ".join(f"{p}" for p in sorted(m.loc[m["WSAID"] == i, "PLANTID"])) if i in kinds.index else "")
    wsa["basis"] = "Schullehner 2022 supply areas; category from the water type of the linked Jupiter waterworks"
    wsa["source_url"] = DOI
    wsa["country"] = "DK"
    wsa["boundary_source"] = "Schullehner (2022), Danish Water Supply Areas, GEUS Dataverse, " + DOI
    wsa["boundary_licence"] = "CC BY 4.0"
    out = wsa[["WSAID", "category", "evidence", "basis", "source_url", "country", "boundary_source", "boundary_licence",
               "geometry"]]
    out.to_file(ROOT / "data" / "places_dk_zones.gpkg", layer="zones", driver="GPKG")
    print("supply areas active 2019:", len(out), "| with category:", out["category"].notna().sum())
    print(out["category"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
