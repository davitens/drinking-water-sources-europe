#!/usr/bin/env python3
"""Build the Kanton Thurgau municipality list for the drinking-water source search.

    python data/search/CH_TG/build_municipalities.py

Swiss LAU IDs (`CH0001`...) do not encode the canton, so the canton has to be found by geometry:

1. fetch the official canton boundaries from the swisstopo/geo.admin.ch layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` and keep the Thurgau polygon
   (abbreviation `TG`, FSO canton number 20);
2. take every Swiss LAU 2021 polygon from `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (read-only,
   main checkout), reproject to LV95 (EPSG:2056, the CRS of the canton polygon) and keep the units
   whose representative point falls inside the Thurgau polygon;
3. write `data/search/CH_TG/municipalities.csv` (lau_id, lau_name, population, area_km2, source).

Nothing is downloaded into the repository: the canton GeoJSON is parsed in memory.
"""
import geopandas as gpd
import requests
from pathlib import Path
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "municipalities.csv"
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
CANTON_LAYER = "ch.swisstopo.swissboundaries3d-kanton-flaeche.fill"
CANTON_URL = ("https://api3.geo.admin.ch/rest/services/api/MapServer/find"
              f"?layer={CANTON_LAYER}&searchText={{ak}}&searchField=ak&lang=en&returnGeometry=true"
              "&geometryFormat=geojson")


def canton_geometry(ak):
    """Official swisstopo canton polygon in EPSG:2056 (LV95)."""
    r = requests.get(CANTON_URL.format(ak=ak), timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    res = r.json()["results"]
    if not res:
        raise RuntimeError(f"no canton record for {ak}")
    g = shape(res[0]["geometry"])
    # the same service answers in LV95 for some layers and in LV03 for others; the easting tells them apart
    crs = 2056 if g.bounds[0] > 1_000_000 else 21781
    g = gpd.GeoSeries([g], crs=crs).to_crs(2056).iloc[0]
    return g, res[0].get("id")


def main():
    print("fetching canton boundaries from swisstopo (geo.admin.ch) ...")
    tg, fid = canton_geometry("TG")
    print(f"  Thurgau: featureId {fid}, {tg.area / 1e6:.0f} km2")

    lau = gpd.read_file(LAU)
    lau = lau[lau["CNTR_CODE"] == "CH"].to_crs(2056)
    rep = lau.geometry.representative_point()
    inside = rep.within(tg)
    tg_lau = lau[inside].copy()
    print(f"  LAU 2021 CH units: {len(lau)} | representative point in Thurgau: {len(tg_lau)}")

    # area overlap as a border check (no unit should be ambiguous)
    share = (tg_lau.geometry.intersection(tg).area / tg_lau.geometry.area).round(3)
    print("  area share inside TG, lowest five:")
    print(share.sort_values().head(5).to_string())

    out = tg_lau[["LAU_ID", "LAU_NAME", "POP_2021", "AREA_KM2"]].rename(
        columns={"LAU_ID": "lau_id", "LAU_NAME": "lau_name", "POP_2021": "population",
                 "AREA_KM2": "area_km2"})
    out = out.sort_values("population", ascending=False)
    out["source"] = (f"GISCO LAU 2021 (CNTR_CODE=CH) representative point within the official Thurgau "
                     f"canton polygon, {CANTON_LAYER}")
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(out)} units, population {out['population'].sum():,.0f}")


if __name__ == "__main__":
    main()
