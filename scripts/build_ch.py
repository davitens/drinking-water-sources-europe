"""Switzerland, municipality by municipality, from trinkwasser.ch (SVGW platform where water suppliers publish the
information on origin and quality they owe their customers each year).

    python scripts/build_ch.py

The map page of trinkwasser.ch embeds every published supply area with a location point and the supplier's yearly
readings, which give the shares of spring water, groundwater, lake water and water bought in from another supplier.
The latest reading of each area is used. Spring water and groundwater count as groundwater, lake water as surface
water. An area takes the kind above 50%; if bought-in water is 50% or more its origin is unknown and the area is left
out; otherwise "Mixed". An area is placed in the municipality (GISCO LAU 2021) that contains its point; a municipality
whose areas disagree is "Mixed". Areas cover the supplier's network, which may be only part of the municipality.

Output: data/places_ch_communes.csv
"""
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "ch_trinkwasser" / "karte.html"
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
PAGE = "https://trinkwasser.ch/karte"


def regions():
    if not RAW.exists():
        RAW.parent.mkdir(parents=True, exist_ok=True)
        RAW.write_text(requests.get(PAGE, timeout=120, headers={"User-Agent": "Mozilla/5.0"}).text, encoding="utf-8")
    t = RAW.read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(t[t.find("var regions = ") + len("var regions = "):])[0]


def classify(r):
    g = (r["spring_water"] or 0) + (r["ground_water"] or 0)
    s, b = r["lake_water"] or 0, r["bought_in"] or 0
    if g + s + b == 0 or b >= 50:
        return None
    return "Groundwater" if g > 50 else "Surface water" if s > 50 else "Mixed"


def main():
    rows = []
    for reg in regions():
        if not reg["readings"]:
            continue
        r = max(reg["readings"], key=lambda x: x["year"])
        sup = reg["supplier"] or {}
        rows.append({"area": reg["name"], "supplier": sup.get("name", ""), "year": r["year"], "category": classify(r),
                     "shares": f"spring {r['spring_water']}%, ground {r['ground_water']}%, lake {r['lake_water']}%, "
                               f"bought in {r['bought_in']}%",
                     "url": f"https://trinkwasser.ch/de/versorger/{sup.get('id')}/{sup.get('slug')}/{r['id']}",
                     "lon": reg["long"], "lat": reg["lat"]})
    a = pd.DataFrame(rows)
    a = a[a["category"].notna()]
    pts = gpd.GeoDataFrame(a, geometry=gpd.points_from_xy(a["lon"], a["lat"]), crs=4326)
    lau = gpd.read_file(LAU)
    lau = lau[lau["CNTR_CODE"] == "CH"][["LAU_ID", "LAU_NAME", "geometry"]]
    j = gpd.sjoin(pts, lau, predicate="within")
    out = []
    for lau_id, d in j.groupby("LAU_ID"):
        cats = set(d["category"])
        out.append({"country": "CH", "lau_id": lau_id, "name": d["LAU_NAME"].iloc[0],
                    "category": cats.pop() if len(cats) == 1 else "Mixed",
                    "evidence": " | ".join(f"{x.area} ({x.supplier}, {x.year}): {x.shares}" for x in d.itertuples())[:600],
                    "year": int(d["year"].max()),
                    "basis": "trinkwasser.ch supplier reading; area placed in the municipality containing its point",
                    "source_url": d["url"].iloc[0]})
    out = pd.DataFrame(out)
    out.to_csv(ROOT / "data" / "places_ch_communes.csv", index=False)
    print("areas with a reading:", len(rows), "| typed:", len(a), "| in a municipality:", len(j),
          "| municipalities:", len(out))
    print(out["category"].value_counts().to_string())


if __name__ == "__main__":
    main()
