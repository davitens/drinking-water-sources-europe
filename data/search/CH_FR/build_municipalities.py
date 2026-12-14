#!/usr/bin/env python3
"""Build the Canton de Fribourg / Kanton Freiburg (CH-FR) municipality list.

    python data/search/CH_FR/build_municipalities.py

Swiss LAU IDs (`CH0001`...) do not encode the canton, so the canton is found by geometry:

1. fetch the official canton boundaries from the swisstopo/geo.admin.ch layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (via the `find` endpoint, one record per canton
   abbreviation) and keep the Canton de Fribourg polygon (abbreviation `FR`, FSO canton number 10);
2. take every Swiss LAU 2021 polygon from `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (read-only, main
   checkout), reproject to LV95 (EPSG:2056, the CRS of the canton polygon) and keep the units whose
   representative point falls inside the Fribourg polygon;
3. write `data/search/CH_FR/municipalities.csv` (lau_id, lau_name, population, area_km2, source).

Nothing is downloaded into the repository: the canton GeoJSON is parsed in memory.
"""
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


def canton_geometry(ak):
    """Official swisstopo canton polygon in EPSG:2056 (LV95)."""
    r = requests.get(CANTON_URL.format(ak=ak), timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    res = r.json()["results"]
    if not res:
        raise RuntimeError(f"no canton record for {ak}")
    geom = res[0]["geometry"]
    wkid = geom["spatialReference"]["wkid"]          # 21781 = CH1903/LV03
    g = gpd.GeoSeries([unary_union([shape({"type": "Polygon", "coordinates": [ring]})
                                    for ring in geom["rings"]])], crs=wkid).to_crs(2056).iloc[0]
    return g, res[0].get("id")


def main():
    print("fetching canton boundaries from swisstopo (geo.admin.ch) ...")
    fr, fid = canton_geometry("FR")
    print(f"  Fribourg: featureId {fid}, {fr.area / 1e6:.0f} km2")

    lau = gpd.read_file(LAU)
    lau = lau[lau["CNTR_CODE"] == "CH"].to_crs(2056)
    rep = lau.geometry.representative_point()
    inside = rep.within(fr)
    fr_lau = lau[inside].copy()
    print(f"  LAU 2021 CH units: {len(lau)} | representative point in Fribourg: {len(fr_lau)}")

    out = fr_lau[["LAU_ID", "LAU_NAME", "POP_2021", "AREA_KM2"]].rename(
        columns={"LAU_ID": "lau_id", "LAU_NAME": "lau_name", "POP_2021": "population",
                 "AREA_KM2": "area_km2"})
    # drop the units that are not political communes:
    #   the three lake units (Lac de Neuchâtel (FR), Lac de la Gruyère, Murtensee/Lac de Morat (FR)),
    #   Staatswald Galm (a state forest with no commune, objektart "kantonsgebiet"),
    #   Münchenwiler, a Bernese enclave whose representative point lies inside the Fribourg polygon.
    not_communes = {"CH9153", "CH9276", "CH9295", "CH2391", "CH0669"}
    out = out[~out["lau_id"].isin(not_communes)]
    out = out.sort_values("population", ascending=False)
    out["source"] = (f"GISCO LAU 2021 (CNTR_CODE=CH) representative point within the official Fribourg canton "
                     f"polygon, {CANTON_LAYER}")
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(out)} communes, population {out['population'].sum():,.0f}")
    print(out.head(30).to_string(index=False))


if __name__ == "__main__":
    main()
