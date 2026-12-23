"""Municipalities from the place-by-place searches: data/municipality_source_search.csv and the country files
data/search/<CC>.csv (one row per municipality, schema and rules in data/search/BRIEF.md, method in <CC>_README.md).

    python scripts/build_search.py

What the searches cover: all 61 Albanian bashki and the largest Spanish cities (master file); Austria, Belgium, Bulgaria
and Montenegro (country files). Sources are utility and regulator reports, supply-area tables (VMM Flanders, SPW
distribution zones Wallonia), the Bulgarian ViK holding report, the Montenegrin long-term water-supply study, municipal
pages and local news. A row is kept only if its status is "found" with a category and a URL; "needs check" and "no
source found" rows are left out. The released tables leave `evidence` empty: the search files' evidence may hold
excerpts from the cited documents, which stay under their sources' terms (data/LICENSE); source_name and source_url
point to the statement, and confidence and notes stay in the search files (many rows are utility-level, see the
country READMEs).

Countries with GISCO LAU units join on LAU_ID. Countries without (Montenegro, Bosnia and Herzegovina, the UK's Scotland
and Northern Ireland council areas) are written as polygons from the
boundary layer the search used (BOUNDS), so build_map.py draws them like the zone layers. Boundary layers under a
share-alike licence (Montenegro ODbL, Kosovo CC BY-SA) cannot be passed on inside the CC BY 4.0 dataset: they are
downloaded from geoBoundaries when missing, kept out of the repository, and their zones are also written as a table
without geometry (data/places_<cc>_search_zones.csv), which scripts/attach_boundaries.py joins back to the polygons.

Outputs: data/places_search_communes.csv (value_type original), data/places_<cc>_search_zones.gpkg (in the repository
only for BA and GB), data/places_<cc>_search_zones.csv (ME, XK)
"""
from pathlib import Path

import json
import urllib.request

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SEARCH = [ROOT / "data" / "municipality_source_search.csv", *sorted((ROOT / "data" / "search").glob("??.csv")),
          *sorted((ROOT / "data" / "search").glob("??_*.csv"))]   # country and region files (CONTRIBUTING.md)
LAU = ROOT / "data" / "search" / "lau_2021_list.csv"   # GISCO LAU 2021 ids and names, exported from the shapefile
# countries without LAU units: boundary file of the search, its ID column, and (if lau_id is not that ID) the
# municipality list that maps lau_id to it
BOUNDS = {
    "ME": (ROOT / "data" / "search" / "ME" / "gb_mne_adm1.geojson", "shapeISO", None),  # geoBoundaries MNE ADM1 2017
    "BA": (ROOT / "data" / "search" / "BA" / "bih_adm3.geojson", "shapeID",               # geoBoundaries BIH ADM3
           ROOT / "data" / "search" / "BA" / "municipalities.csv"),
    # ONS Local Authority Districts Dec 2025, ultra generalised (BUC), Scotland and Northern Ireland only (OGL v3)
    "GB": (ROOT / "data" / "search" / "GB" / "ons_lad_dec2025_buc_sct_ni.geojson", "LAD25CD", None),
    # geoBoundaries gbOpen XKX ADM2 (XKX-ADM2-46174442), simplified, 38 municipalities (CC BY-SA 2.0)
    "XK": (ROOT / "data" / "search" / "XK" / "gb_xkx_adm2_simplified.geojson", "shapeID", None),
}
# where each boundary file comes from and under which licence (checked December 2026, from the geoBoundaries API
# metadata and the ONS Open Geography Portal); `share` is True when the polygons may be passed on in the CC BY 4.0
# dataset. The others are downloaded (geoBoundaries API URL and the file it points to) and stay local.
BOUNDS_TERMS = {
    "ME": {"source": "geoBoundaries gbOpen MNE ADM1 (MNE-ADM1-59799669), from OpenStreetMap (Wambacher); "
                     "© OpenStreetMap contributors", "licence": "ODbL 1.0", "share": False,
           "terms": "https://www.openstreetmap.org/copyright",
           "api": "https://www.geoboundaries.org/api/current/gbOpen/MNE/ADM1/", "file": "gjDownloadURL"},
    "BA": {"source": "geoBoundaries gbOpen BIH ADM3 (BIH-ADM3-43093233), from Wikimedia Commons",
           "licence": "Public domain", "share": True},
    "GB": {"source": "Office for National Statistics, Local Authority Districts (December 2025) Boundaries UK BUC. "
                     "Source: Office for National Statistics licensed under the Open Government Licence v.3.0. "
                     "Contains OS data © Crown copyright and database right 2025",
           "licence": "Open Government Licence v3.0", "share": True},
    "XK": {"source": "geoBoundaries gbOpen XKX ADM2 (XKX-ADM2-46174442), simplified, from OpenStreetMap (Wambacher); "
                     "© OpenStreetMap contributors", "licence": "CC BY-SA 2.0", "share": False,
           "terms": "https://www.openstreetmap.org/copyright",
           "api": "https://www.geoboundaries.org/api/current/gbOpen/XKX/ADM2/", "file": "simplifiedGeometryGeoJSON"},
}


def fetch_bounds(cc):
    """Download a boundary file that is not kept in the repository (BOUNDS_TERMS share False) when it is missing."""
    path, terms = BOUNDS[cc][0], BOUNDS_TERMS[cc]
    get = lambda url: urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}))
    if not path.exists():   # geoBoundaries refuses Python's default user agent
        with get(terms["api"]) as r:
            url = json.load(r)[terms["file"]]
        print(f"{cc}: downloading {url}")
        with get(url) as r:
            path.write_bytes(r.read())
    return path


def rows(t):
    return pd.DataFrame({
        "country": t["country"], "lau_id": t["lau_id"], "name": t["municipality"], "category": t["found_category"],
        "evidence": "",   # excerpts from the source stay in data/search (docstring)
        "year": t["year"].where(t["year"] != "undated", ""), "basis": t["source_name"],
        "source_url": t["source_url"], "value_type": "original", "averaging": "",
        "water_body": t["water_body"], "water_body_lat": t["water_body_lat"], "water_body_lon": t["water_body_lon"],
    })


def main():
    t = pd.concat([pd.read_csv(f, dtype=str) for f in SEARCH], ignore_index=True)
    for c in ("water_body", "water_body_lat", "water_body_lon"):   # older files do not have them
        if c not in t.columns:
            t[c] = None
    t["country"] = t["country"].replace({"EL": "GR"})   # Greek files may use the Eurostat code
    t = t[(t["status"] == "found") & t["found_category"].notna() & t["source_url"].notna()]
    dup = t.duplicated(["country", "lau_id"], keep=False)
    if dup.any():
        raise SystemExit(f"duplicate municipalities across search files: {t.loc[dup, ['country', 'lau_id']].values}")
    lau = pd.read_csv(LAU, dtype=str)[["CNTR_CODE", "LAU_ID", "LAU_NAME"]]
    lau["country"] = lau["CNTR_CODE"].replace({"EL": "GR"})

    for cc, (path, key, idmap) in BOUNDS.items():
        z = t[t["country"] == cc]
        terms = BOUNDS_TERMS[cc]
        b = gpd.read_file(path if terms["share"] else fetch_bounds(cc))[[key, "geometry"]]
        if idmap:
            m = pd.read_csv(idmap, dtype=str)[["lau_id", f"geo_{key}"]].dropna()
            b = b.merge(m, left_on=key, right_on=f"geo_{key}")[["lau_id", "geometry"]]
        else:
            b = b.rename(columns={key: "lau_id"})
        z = b.merge(rows(z), on="lau_id", how="inner")
        print(f"{cc}: {len(z)} polygons written; rows without a polygon:",
              sorted(set(t.loc[t["country"] == cc, "municipality"]) - set(z["name"])))
        z = z.assign(boundary_source=terms["source"], boundary_licence=terms["licence"])
        z.to_file(ROOT / "data" / f"places_{cc.lower()}_search_zones.gpkg", driver="GPKG")
        if not terms["share"]:   # the table that goes in the repository, keyed by the boundary layer's ID
            z.drop(columns="geometry").to_csv(ROOT / "data" / f"places_{cc.lower()}_search_zones.csv", index=False)

    t = t[~t["country"].isin(BOUNDS)]
    t = t.merge(lau, left_on=["country", "lau_id"], right_on=["country", "LAU_ID"], how="left")
    print("not matched to a GISCO unit:", t.loc[t["LAU_ID"].isna(), ["country", "municipality"]].values.tolist())
    t = t[t["LAU_ID"].notna()].assign(municipality=lambda d: d["LAU_NAME"])
    out = rows(t)
    out.to_csv(ROOT / "data" / "places_search_communes.csv", index=False)
    print(out.groupby(["country", "category"]).size().unstack(fill_value=0).to_string())


if __name__ == "__main__":
    main()
