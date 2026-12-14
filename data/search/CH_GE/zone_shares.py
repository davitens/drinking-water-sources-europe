#!/usr/bin/env python3
"""Canton de Genève: assign each commune to its SIG distribution zone(s) and type it.

Region-wide pass (CONTRIBUTING.md, "Region-wide pass").

Inputs (not committed):
  - SITG layer SIG_EAU_POTABLE_DURETE (polygons of the four SIG drinking-water
    distribution zones; the origin is written in the DURETE attribute, e.g.
    "13.1° à 13.9°f (Eau du lac)"):
    https://vector.sitg.ge.ch/arcgis/rest/services/SIG_EAU_POTABLE_DURETE/MapServer/0/query
    Catalogue: https://sitg.ge.ch/donnees/sig-eau-potable-durete
  - GISCO LAU 2021 (CNTR_CODE == 'CH'), read from the main checkout
  - GHS-POP 2020 1 km grid, data/inputs/ghs_pop_2020_europe.tif

Method
  1. The four zone polygons carry their origin in the DURETE text:
       "Eau du lac"                        -> Surface water (Lake Léman)
       "Nappe du Genevois"                 -> Groundwater
       "Eau du lac et nappe de l'Allondon" -> Mixed (lake + Allondon water table)
       "Eau du lac et nappe du Genevois"   -> Mixed (lake + Genevois water table)
  2. Each commune is intersected with the zones; the share of its GHS-POP 2020
     population in each zone is computed, and the share of its area as a check.
  3. A kind above 50 % of the population wins; otherwise Mixed. Where the area
     weighting would give a different kind, the row is flagged "check".

Output: zone_shares.csv (one row per commune and zone, with the shares).
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent.parent
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
POP = ROOT / "data" / "inputs" / "ghs_pop_2020_europe.tif"
ZONES = Path("/tmp/opencode/sig_zones.geojson")
ZONE_QUERY = ("https://vector.sitg.ge.ch/arcgis/rest/services/SIG_EAU_POTABLE_DURETE/MapServer/0/query"
              "?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=geojson")

ZONE_ORIGIN = {
    "Eau du lac": "S",
    "Nappe du Genevois": "G",
    "Eau du lac et nappe de l'Allondon": "M",
    "Eau du lac et nappe du Genevois": "M",
}


def pop_of(geom, src, nodata):
    try:
        out, _ = mask(src, [geom], crop=True, filled=True, nodata=0)
    except ValueError:
        return 0.0
    a = out[0].astype("float64")
    a[a == nodata] = 0
    return float(np.nansum(a))


def main():
    if not ZONES.exists():   # not committed: the layer is downloaded again each run
        import urllib.request
        ZONES.parent.mkdir(parents=True, exist_ok=True)
        ZONES.write_bytes(urllib.request.urlopen(ZONE_QUERY).read())
    m = pd.read_csv(BASE / "municipalities.csv", dtype={"lau_id": str})
    m = m[m["is_lake_area"] == 0]
    lau = gpd.read_file(LAU)
    lau = lau[(lau["CNTR_CODE"] == "CH") & lau["LAU_ID"].isin(m["lau_id"])]
    lau = lau[["LAU_ID", "LAU_NAME", "geometry"]].to_crs(2056)

    z = gpd.read_file(ZONES).to_crs(2056)
    z["origin"] = z["DURETE"].str.extract(r"\((.*)\)")[0]
    assert set(z["origin"]) == set(ZONE_ORIGIN), z["origin"].tolist()

    rows = []
    with rasterio.open(POP) as src:
        nodata = src.nodata
        z4 = z.to_crs(4326)
        for _, r in lau.iterrows():
            cut = gpd.clip(z, r.geometry)
            cut = cut[~cut.is_empty]
            if cut.empty:
                rows.append({"lau_id": r.LAU_ID, "name": r.LAU_NAME, "zone": "(no zone)", "area_share": np.nan,
                             "pop_share": np.nan, "pop": 0.0})
                continue
            cut = cut.assign(ia=cut.area)
            tot_a = cut["ia"].sum()
            pops = {}
            for o, g in zip(cut["origin"], cut.geometry):
                gg = gpd.GeoSeries([g], crs=2056).to_crs(4326).iloc[0]
                pops[o] = pop_of(gg, src, nodata)
            tot_p = sum(pops.values())
            for o in cut["origin"]:
                rows.append({
                    "lau_id": r.LAU_ID, "name": r.LAU_NAME, "zone": o,
                    "area_share": round(float(cut.loc[cut["origin"] == o, "ia"].sum() / tot_a), 4),
                    "pop_share": round(pops[o] / tot_p, 4) if tot_p else np.nan,
                    "pop": round(pops[o]),
                })
    d = pd.DataFrame(rows)
    d.to_csv(BASE / "zone_shares.csv", index=False)
    print(d.pivot_table(index="name", columns="zone", values="pop_share", aggfunc="sum").round(3).to_string())
    print()
    print("total GHS-POP in the canton:", int(d["pop"].sum()))


if __name__ == "__main__":
    main()
