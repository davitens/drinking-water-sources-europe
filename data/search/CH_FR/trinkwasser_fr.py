#!/usr/bin/env python3
"""Region-wide pass: place every trinkwasser.ch supply area on the Fribourg communes.

    python data/search/CH_FR/trinkwasser_fr.py

`build_ch.py` (main checkout) already turns trinkwasser.ch into `data/places_ch_communes.csv` for the whole
country, but it drops an area when 50% or more of its water is bought in from another supplier, and it
collapses a commune with several areas to `Mixed`. For Fribourg this script keeps every area whose location
point falls in the canton, so each commune's own areas (and the supplier's own wording in the `area` field)
can be read together with the shares.

It writes `data/search/CH_FR/trinkwasser_areas.csv` (one row per area in Fribourg, with shares, wording and URL).
The reading rules of BRIEF.md are applied later, in build_csv.py.

Source page: https://trinkwasser.ch/karte (SVGW/GWS platform; suppliers publish origin and quality yearly).
Raw file: data/raw/ch_trinkwasser/karte.html (main checkout, not in this worktree; downloaded by build_ch.py).
"""
import json
import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
RAW = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/ch_trinkwasser/karte.html")
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
OUT = HERE / "trinkwasser_areas.csv"


def regions():
    t = RAW.read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(t[t.find("var regions = ") + len("var regions = "):])[0]


def clean(html):
    if not html:
        return ""
    txt = re.sub(r"<[^>]+>", " ", html)
    txt = txt.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"').replace("&#039;", "'")
    return re.sub(r"\s+", " ", txt).strip()


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[’'\".,()/]", " ", s).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def verify(url, area):
    """Open the zone page and check that it is the one for this area (never cite an unopened URL)."""
    try:
        r = requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0"})
    except requests.RequestException:
        return 0
    if r.status_code != 200:
        return r.status_code
    return 200 if slug(area)[:25] in slug(clean(r.text)) else 0


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    lau = gpd.read_file(LAU)
    lau = lau[lau["LAU_ID"].isin(m["lau_id"])][["LAU_ID", "geometry"]]
    rows = []
    for reg in regions():
        if reg.get("long") is None or not reg.get("readings"):
            continue
        r = max(reg["readings"], key=lambda x: x["year"])
        rows.append({
            "area": reg["name"], "supplier": (reg.get("supplier") or {}).get("name", ""),
            "supplier_id": reg.get("supplier_id"), "year": r["year"],
            "spring": r["spring_water"] or 0, "ground": r["ground_water"] or 0,
            "lake": r["lake_water"] or 0, "bought": r["bought_in"] or 0,
            "notes_spring": clean(r.get("spring_water_notes")), "notes_ground": clean(r.get("ground_water_notes")),
            "notes_lake": clean(r.get("lake_water_notes")), "notes_bought": clean(r.get("bought_in_notes")),
            "area_text": clean(reg.get("area"))[:1500],
            "url": (f"https://www.eaupotable.ch/fr/distributeur/{reg.get('supplier_id')}/"
                    f"{(reg.get('supplier') or {}).get('slug')}/{r['id']}/{slug(reg['name'])}"),
            "lon": reg["long"], "lat": reg["lat"],
        })
    a = pd.DataFrame(rows)
    pts = gpd.GeoDataFrame(a, geometry=gpd.points_from_xy(a["lon"], a["lat"]), crs=4326)
    j = gpd.sjoin(pts, lau, predicate="within", how="inner").drop(columns="index_right")
    j = j.rename(columns={"LAU_ID": "lau_id"}).drop(columns="geometry")
    print("verifying every zone URL ...")
    j["url_status"] = [verify(u, a) for u, a in zip(j["url"], j["area"])]
    if (j["url_status"] != 200).any():
        print(j.loc[j["url_status"] != 200, ["area", "url", "url_status"]].to_string(index=False))
        j.loc[j["url_status"] != 200, "url"] = (
            "https://www.eaupotable.ch/fr/distributeur/"
            + j.loc[j["url_status"] != 200, "supplier_id"].astype(str) + "/"
            + j.loc[j["url_status"] != 200, "supplier"].map(lambda s: slug(s)) + "/")
    j.to_csv(OUT, index=False)
    print(f"areas with a reading: {len(a)} | in a Fribourg commune: {len(j)} | communes: "
          f"{j['lau_id'].nunique()} of {len(m)}")
    print(j.groupby("lau_id").size().value_counts().to_string())


if __name__ == "__main__":
    main()
