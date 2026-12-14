#!/usr/bin/env python3
"""Build the Canton de Vaud municipality list for the drinking-water source search.

    python data/search/CH_VD/build_municipalities.py

Swiss LAU IDs (`CH0001`...) do not encode the canton, so the canton has to be found by geometry:

1. fetch the official canton boundaries from the swisstopo/geo.admin.ch layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (via the `find` endpoint, one record per canton
   abbreviation) and keep the Canton de Vaud polygon (abbreviation `VD`, FSO canton number 22);
2. take every Swiss LAU 2021 polygon from `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (read-only, main
   checkout), reproject to LV95 (EPSG:2056, the CRS of the canton polygon) and keep the units whose
   representative point falls inside the Vaud polygon;
3. write `data/search/CH_VD/municipalities.csv` (lau_id, lau_name, population, area_km2, source).

Nothing is downloaded into the repository: the canton GeoJSON is parsed in memory.
"""
import json
from pathlib import Path

import geopandas as gpd
import requests
from shapely.geometry import shape
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "municipalities.csv"
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
CANTON_LAYER = "ch.swisstopo.swissboundaries3d-kanton-flaeche.fill"
CANTON_URL = ("https://api3.geo.admin.ch/rest/services/api/MapServer/find"
              f"?layer={CANTON_LAYER}&searchText={{ak}}&searchField=ak&lang=en&returnGeometry=true")

# FSO canton abbreviations (26)
CANTONS = ["AG", "AI", "AR", "BE", "BL", "BS", "FR", "GE", "GL", "GR", "JU", "LU", "NE", "NW", "OW",
           "SG", "SH", "SO", "SZ", "TG", "TI", "UR", "VD", "VS", "ZG", "ZH"]


def canton_geometry(ak):
    """Official swisstopo canton polygon in EPSG:2056 (LV95)."""
    r = requests.get(CANTON_URL.format(ak=ak), timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    res = r.json()["results"]
    if not res:
        raise RuntimeError(f"no canton record for {ak}")
    geom = res[0]["geometry"]
    wkid = geom["spatialReference"]["wkid"]          # 21781 = CH1903/LV03
    # the endpoint returns the canton as a list of rings; Vaud comes back as two disjoint parts
    # (main territory + a second part north-east of Lake Neuchâtel), so they are united, not nested
    g = gpd.GeoSeries([unary_union([shape({"type": "Polygon", "coordinates": [ring]})
                                    for ring in geom["rings"]])], crs=wkid).to_crs(2056).iloc[0]
    return g, res[0].get("id")


def main():
    print("fetching canton boundaries from swisstopo (geo.admin.ch) ...")
    vd, fid = canton_geometry("VD")
    print(f"  Vaud: featureId {fid}, {vd.area / 1e6:.0f} km2")

    lau = gpd.read_file(LAU)
    lau = lau[lau["CNTR_CODE"] == "CH"].to_crs(2056)
    rep = lau.geometry.representative_point()
    inside = rep.within(vd)
    vd_lau = lau[inside].copy()
    print(f"  LAU 2021 CH units: {len(lau)} | representative point in Vaud: {len(vd_lau)}")

    out = vd_lau[["LAU_ID", "LAU_NAME", "POP_2021", "AREA_KM2"]].rename(
        columns={"LAU_ID": "lau_id", "LAU_NAME": "lau_name", "POP_2021": "population",
                 "AREA_KM2": "area_km2"})
    out = out.sort_values("population", ascending=False)
    out["source"] = (f"GISCO LAU 2021 (CNTR_CODE=CH) representative point within the official Vaud canton "
                     f"polygon, {CANTON_LAYER}")
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(out)} communes, population {out['population'].sum():,.0f}")


if __name__ == "__main__":
    main()
