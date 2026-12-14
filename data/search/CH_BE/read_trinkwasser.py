#!/usr/bin/env python3
"""Fetch the trinkwasser.ch page of every supply area whose point falls in Kanton Bern and read the
"Herkunft und Aufbereitung des Wassers" block: the supplier's own shares of Quellwasser (spring),
Grundwasser (groundwater), Seewasser (lake) and zugekauftes Wasser (bought in).

The map page (https://trinkwasser.ch/de/karte) only carries name + point + a link; the shares are on the
area page, one GET per area, e.g.
  https://trinkwasser.ch/de/versorger/612/wasserversorgung-weiningen/3282/niederzone-weiningen-inkl-fahrweid
Pages are cached in /tmp/opencode/tw/ (not committed).

Output: trinkwasser_areas_be.csv — one row per area: area, supplier, shares, category, served PLZ, URL.
"""
import json
import re
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
CACHE = Path("/tmp/opencode/tw")
CACHE.mkdir(parents=True, exist_ok=True)
MAP = Path("/tmp/opencode/karte.html")
CANTON = HERE / "be_canton.geojson"
LAU_SHP = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")

if not CANTON.exists():
    CANTON.write_text(requests.get(
        "https://api3.geo.admin.ch/rest/services/api/MapServer/"
        "ch.swisstopo.swissboundaries3d-kanton-flaeche.fill/2?returnGeometry=true&sr=4326", timeout=120).text,
        encoding="utf-8")

regions = json.JSONDecoder().raw_decode(
    (t := MAP.read_text(encoding="utf-8"))[t.find("var regions = ") + len("var regions = "):])[0]

be = gpd.GeoDataFrame.from_features([json.loads(CANTON.read_text())["feature"]], crs=4326).geometry.iloc[0]
pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy([r["long"] for r in regions],
                                                   [r["lat"] for r in regions]), crs=4326)
in_be = list(pts.within(be))

lau = gpd.read_file(LAU_SHP)
lau = lau[lau["CNTR_CODE"] == "CH"][["LAU_ID", "LAU_NAME", "geometry"]]
j = gpd.sjoin(pts[in_be], lau, predicate="within")
municipality = dict(zip(j.index, j["LAU_NAME"]))

rows = []
for i, reg in enumerate(regions):
    if not in_be[i]:
        continue
    href = re.search(r'href="(/de/versorger/[^"]+)"', reg["tooltip"]["de"]).group(1)
    url = "https://trinkwasser.ch" + href
    f = CACHE / (href.strip("/").replace("/", "_") + ".html")
    if not f.exists():
        f.write_text(requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0"}).text, encoding="utf-8")
        time.sleep(0.4)
    h = f.read_text(encoding="utf-8")
    tabs = re.findall(r'<button class="tablinks[^"]*">([^<]+)</button>', h)
    shares = {}
    for t in tabs:
        m = re.match(r"\s*(Quellwasser|Grundwasser|Seewasser|Zugekauftes Wasser)\s*\((\d+)%\)", t)
        if m:
            shares[m.group(1)] = int(m.group(2))
    plz = re.search(r"PLZ:\s*([\d,\s]+)", h)
    supplier = re.search(r'Wasserversorger\s*"([^"]+)"\s*versorgt', h) or re.search(
        r"<h1[^>]*>\s*([^:<]+?)\s*:", h)
    rows.append({
        "area": reg["name"], "supplier": supplier.group(1).strip() if supplier else "",
        "lau_id_point": j.loc[i, "LAU_ID"], "municipality_point": municipality.get(i, ""),
        "plz": plz.group(1).strip() if plz else "",
        "spring": shares.get("Quellwasser"), "ground": shares.get("Grundwasser"),
        "lake": shares.get("Seewasser"), "bought_in": shares.get("Zugekauftes Wasser"),
        "url": url,
    })

a = pd.DataFrame(rows)


def v(x):
    return 0 if pd.isna(x) else int(x)


def classify(r):
    g = v(r["spring"]) + v(r["ground"])
    s = v(r["lake"])
    b = v(r["bought_in"])
    if g + s + b == 0:
        return ""
    if b >= 50:
        return "bought-in >=50%"
    return "Groundwater" if g > 50 else "Surface water" if s > 50 else "Mixed"


a["category"] = a.apply(classify, axis=1)
a.to_csv(HERE / "trinkwasser_areas_be.csv", index=False)
print(len(a), "area pages;", a["category"].value_counts().to_dict())
print(a[["municipality_point", "area", "spring", "ground", "lake", "bought_in", "category"]].head(20).to_string())
