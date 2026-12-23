"""Join the dataset's tables to the boundaries that cannot be distributed with it, for your own use.

    python scripts/attach_boundaries.py

The dataset (CC BY 4.0) holds its municipality values without geometry, because the boundaries they belong to are
under terms that do not allow passing them on in a CC BY 4.0 dataset:

- data/places_communes.csv.gz, keyed by GISCO_ID (country code + LAU code, LAU 2021), is joined to the Eurostat GISCO
  LAU 2021 polygons (with their LAU_NAME and POP_2021), downloaded from GISCO when missing. Written to
  data/places_communes.gpkg, layer "communes".
- data/places_me_search_zones.csv and data/places_xk_search_zones.csv (Montenegro, Kosovo) are joined to the
  geoBoundaries layers they were made on (OpenStreetMap-derived, share-alike), downloaded when missing. Written to
  data/places_<cc>_search_zones.gpkg.

The other zone layers (data/places_*_zones.gpkg) already carry their polygons, which are openly licensed (see their
boundary_source and boundary_licence fields). The script prints the terms and the attribution of each boundary layer;
the GeoPackages it writes are for your own use under those terms and are not part of the dataset.
"""
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_map    # noqa: E402  (LAU path and download)
import build_search  # noqa: E402  (geoBoundaries layers and download)

ROOT = build_map.ROOT
GISCO_TERMS = "https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units"
GISCO_SOURCE = "Eurostat GISCO, Local Administrative Units (LAU) 2021, 1:1 million (LAU_RG_01M_2021_4326)"
GISCO_CREDIT = "© EuroGeographics for the administrative boundaries"


def attach_lau():
    print(f"{GISCO_SOURCE}\n  {GISCO_CREDIT}\n  Terms: {GISCO_TERMS}\n"
          "  The GISCO terms grant a non-exclusive and non-transferable right to use and process the boundaries for\n"
          "  non-commercial purposes, with the credit above. They grant no right to pass the boundaries on, so keep\n"
          "  the GeoPackage written here for your own use and do not redistribute it.")
    build_map.fetch_lau()
    lau = gpd.read_file(build_map.LAU)[["GISCO_ID", "LAU_NAME", "POP_2021", "geometry"]]
    t = pd.read_csv(ROOT / "data" / "places_communes.csv.gz", dtype={"lau_id": str, "year": str}, low_memory=False)
    g = lau.merge(t, on="GISCO_ID", how="inner")
    missing = sorted(set(t["GISCO_ID"]) - set(g["GISCO_ID"]))
    print(f"  {len(t)} table rows, {len(g)} joined to a polygon" + (f"; no polygon: {missing[:20]}" if missing else ""))
    g = g.assign(boundary_source=GISCO_SOURCE + "; " + GISCO_CREDIT,
                 boundary_licence="GISCO terms: non-commercial use, no redistribution (" + GISCO_TERMS + ")")
    g = g[[c for c in t.columns] + ["LAU_NAME", "POP_2021", "boundary_source", "boundary_licence", "geometry"]]
    out = ROOT / "data" / "places_communes.gpkg"
    g.to_file(out, layer="communes", driver="GPKG")
    print("  written:", out)


def attach_zones(cc):
    path, key, _ = build_search.BOUNDS[cc]
    terms = build_search.BOUNDS_TERMS[cc]
    print(f"{terms['source']}\n  Licence: {terms['licence']} (terms: {terms['terms']}; layer: {terms['api']})\n"
          "  Share-alike: a layer made from these polygons may be passed on only under the same licence, with the\n"
          "  attribution above.")
    b = gpd.read_file(build_search.fetch_bounds(cc))[[key, "geometry"]].rename(columns={key: "lau_id"})
    t = pd.read_csv(ROOT / "data" / f"places_{cc.lower()}_search_zones.csv", dtype={"lau_id": str})
    z = b.merge(t, on="lau_id", how="inner")
    print(f"  {len(t)} table rows, {len(z)} joined to a polygon")
    out = ROOT / "data" / f"places_{cc.lower()}_search_zones.gpkg"
    z[list(t.columns) + ["geometry"]].to_file(out, driver="GPKG")
    print("  written:", out)


def main():
    attach_lau()
    for cc, terms in build_search.BOUNDS_TERMS.items():
        if not terms["share"]:
            attach_zones(cc)


if __name__ == "__main__":
    main()
