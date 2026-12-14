#!/usr/bin/env python3
"""Build the Kanton Luzern municipality list (CH-LU) from GISCO LAU 2021.

Swiss LAU IDs (CH0001...) do not encode the canton, so the canton is found by a
spatial join: the representative point of every Swiss LAU 2021 polygon is tested
against the Luzern canton polygon. A second test (more than 50% of the LAU area
inside the canton) is used as a cross-check.

Inputs (not committed):
  - GISCO LAU 2021 shapefile, CNTR_CODE == 'CH'
    https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/local-administrative-units
    (read from the main checkout: data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp)
  - Swiss cantons GeoJSON (26 cantons), download to /tmp/opencode:
    https://raw.githubusercontent.com/codeforgermany/click_that_hood/main/public/data/switzerland.geojson
    (click_that_hood / CartoDB, 2013 canton boundaries)

Output: data/search/CH_LU/municipalities.csv (lau_id, name, population, is_lake_area)
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

BASE = Path(__file__).resolve().parent
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
CANTONS = Path("/tmp/opencode/ch_cantons.geojson")


def main():
    lau = gpd.read_file(LAU)
    ch = lau[lau["CNTR_CODE"] == "CH"].copy()
    cantons = gpd.read_file(CANTONS)
    lu = cantons[cantons["name"] == "Luzern"]

    pts = ch.copy()
    pts["geometry"] = pts.representative_point()
    joined = gpd.sjoin(pts, lu[["name", "geometry"]], predicate="within", how="inner")

    # Cross-check with the area share.
    inter = gpd.overlay(ch, lu[["name", "geometry"]], how="intersection")
    ch["_area"] = ch.area
    share = inter.assign(_iarea=inter.area).groupby("LAU_ID")["_iarea"].sum()
    ch["_share"] = ch["LAU_ID"].map(share) / ch["_area"]
    area_set = set(ch.loc[ch["_share"] > 0.5, "LAU_ID"])
    point_set = set(joined["LAU_ID"])
    print("point join:", len(point_set), "| area >50%:", len(area_set),
          "| only point:", sorted(point_set - area_set), "| only area:", sorted(area_set - point_set))

    z = ch[ch["LAU_ID"].isin(point_set | area_set)].copy()
    # Lake LAU units are not political municipalities (none expected in LU, kept for safety).
    # LU lake units: Baldeggersee, Sempachersee, Hallwilersee (LU), Zugersee (LU), Vierwaldstättersee (LU).
    z["is_lake_area"] = z["LAU_ID"].isin(["CH9157", "CH9163", "CH9173", "CH9176", "CH9180"])
    z = z.sort_values(["is_lake_area", "POP_2021"], ascending=[True, False])

    out = pd.DataFrame({
        "lau_id": z["LAU_ID"],
        "name": z["LAU_NAME"],
        "population": z["POP_2021"].astype(int),
        "is_lake_area": z["is_lake_area"].astype(int),
    })
    out.to_csv(BASE / "municipalities.csv", index=False)
    print(f"{len(out)} LAU units in Kanton Luzern "
          f"({int((out.is_lake_area == 0).sum())} political municipalities); population {out.population.sum():,}")


if __name__ == "__main__":
    main()
