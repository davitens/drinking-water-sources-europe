#!/usr/bin/env python3
"""Read the catchment area ("Einzugsgebiet") and PLZ list of every trinkwasser.ch supply-area
page, so that an area can be attributed to the municipalities it actually serves instead of the
municipality that happens to contain its network point.

The map page (https://trinkwasser.ch/de/karte) embeds `var regions = [...]` with one entry per
supply area (name, lat, long, tooltip with the link).  The area page carries, next to the supplier's
own "Herkunft und Aufbereitung des Wassers" block, two fields used here:

  <h5>Einzugsgebiet</h5> <p>Lyss, Busswil, Büetigen, Diessbach</p>
  <h5>PLZ-Gebiet</h5>    <p>3250, 3263, 3264, 3292</p>

so an area named after one village can be shown to supply its neighbours as well.

Usage:
  python3 read_trinkwasser_einzugsgebiet.py --all      # every area of the map (all cantons)
  python3 read_trinkwasser_einzugsgebiet.py            # only the areas whose point is in Bern

Pages are cached in /tmp/opencode/chbe2/tw/ (not committed).
Output: trinkwasser_einzugsgebiete.csv
"""
import argparse
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
CACHE = Path("/tmp/opencode/chbe2/tw")
CACHE.mkdir(parents=True, exist_ok=True)
MAP = Path("/tmp/opencode/chbe2/karte.html")
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research script"}


def regions():
    t = MAP.read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(
        t[t.find("var regions = ") + len("var regions = "):])[0]


def be_polygon():
    """Kanton Bern outline (swisstopo), cached."""
    f = Path("/tmp/opencode/chbe2/be_canton.geojson")
    if not f.exists():
        f.write_text(requests.get(
            "https://api3.geo.admin.ch/rest/services/api/MapServer/"
            "ch.swisstopo.swissboundaries3d-kanton-flaeche.fill/2?returnGeometry=true&sr=4326",
            timeout=120, headers=HEADERS).text, encoding="utf-8")
    return json.loads(f.read_text())["feature"]


_BE = None


def inside_be(lat, lon):
    """The MapServer answer carries Esri-style rings, not GeoJSON."""
    global _BE
    from shapely.geometry import Point, Polygon
    if _BE is None:
        rings = be_polygon()["geometry"]["rings"]
        _BE = Polygon(max(rings, key=len))
    return _BE.contains(Point(lon, lat))


def strip_tags(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def tidy(s):
    """'<p><p>Lyss, Busswil</p></p>' -> 'Lyss, Busswil'."""
    while re.search(r"<p>\s*<p>", s):
        s = re.sub(r"<p>\s*<p>", "<p>", s)
        s = re.sub(r"</p>\s*</p>", "</p>", s)
    return strip_tags(s)


def parse(h):
    out = {}
    m = re.search(r"<h5>Einzugsgebiet</h5>\s*<p>(.*?)</p>", h, re.S)
    out["einzugsgebiet"] = tidy(m.group(1)) if m else ""
    m = re.search(r"<h5>PLZ-Gebiet</h5>\s*<p>(.*?)</p>", h, re.S)
    out["plz"] = tidy(m.group(1)) if m else ""
    shares = {}
    for t in re.findall(r'<button class="tablinks[^"]*">([^<]+)</button>', h):
        m = re.match(r"\s*(Quellwasser|Grundwasser|Seewasser|Zugekauftes Wasser)\s*\((\d+)%\)", t)
        if m:
            shares[m.group(1)] = int(m.group(2))
    for k, col in [("Quellwasser", "spring"), ("Grundwasser", "ground"),
                   ("Seewasser", "lake"), ("Zugekauftes Wasser", "bought_in")]:
        out[col] = shares.get(k, "")
    m = re.search(r'Der Wasserversorger\s*"([^"]+)"\s*versorgt', h)
    out["supplier"] = m.group(1) if m else ""
    m = re.search(r"Messwerte (\d{4}) für", h)
    out["year"] = m.group(1) if m else ""
    return out


def fetch(href):
    f = CACHE / (href.strip("/").replace("/", "_") + ".html")
    if f.exists() and f.stat().st_size > 2000:
        return href, f.read_text(encoding="utf-8")
    for attempt in range(3):
        try:
            r = requests.get("https://trinkwasser.ch" + href, timeout=15, headers=HEADERS)
            if r.status_code != 200:
                return href, None
            f.write_text(r.text, encoding="utf-8")
            return href, r.text
        except requests.RequestException:
            time.sleep(1)
    return href, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="every map area, not only the Bern ones")
    args = ap.parse_args()

    regs = regions()
    todo = []
    for reg in regs:
        m = re.search(r'href="(/de/versorger/[^"]+)"', reg["tooltip"]["de"])
        if not m:
            continue
        if not args.all and not inside_be(reg["lat"], reg["long"]):
            continue
        todo.append((reg, m.group(1)))

    rows = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for (reg, href), (_, h) in zip(todo, pool.map(fetch, [h for _, h in todo])):
            row = {"area": reg["name"], "lat": reg["lat"], "long": reg["long"],
                   "url": "https://trinkwasser.ch" + href}
            row.update(parse(h) if h else {})
            rows.append(row)

    import pandas as pd
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "trinkwasser_einzugsgebiete.csv", index=False)
    print(len(df), "area pages;", int(df.einzugsgebiet.ne("").sum()), "with a catchment area")
    print(df[["area", "supplier", "einzugsgebiet", "plz"]].head(15).to_string())


if __name__ == "__main__":
    main()
