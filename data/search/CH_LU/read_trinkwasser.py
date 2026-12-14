#!/usr/bin/env python3
"""Read the trinkwasser.ch supply-area pages of every area whose point falls in Kanton
Luzern. Output: /tmp/opencode/lu/lu_area_pages.csv with the shares and remarks.

The area list comes from the map page (https://trinkwasser.ch/karte, `var regions`);
the pages are /de/versorger/<supplier>/<area>. Not committed: only the parsed result.
"""
import json
import re
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

OUT = Path("/tmp/opencode/lu")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120"}
CANTONS = Path("/tmp/opencode/ch_cantons.geojson")


def areas():
    t = (OUT / "karte.html").read_text(encoding="utf-8", errors="replace")
    i = t.find("var regions = ")
    regs = json.JSONDecoder().raw_decode(t[i + len("var regions = "):])[0]
    rows = []
    for r in regs:
        de = (r.get("tooltip") or {}).get("de", "") or ""
        m = re.search(r'href="(/de/[^"]+)"', de)
        rows.append(dict(name=r["name"], lat=r["lat"], lon=r["long"], href=m.group(1) if m else ""))
    a = pd.DataFrame(rows)
    pts = gpd.GeoDataFrame(a, geometry=gpd.points_from_xy(a.lon, a.lat), crs=4326)
    lu = gpd.read_file(CANTONS)
    lu = lu[lu["name"] == "Luzern"]
    j = gpd.sjoin(pts, lu[["name", "geometry"]], predicate="within")
    return a.loc[j.index].copy()


def text(h):
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = (t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&auml;", "ä").replace("&ouml;", "ö")
         .replace("&uuml;", "ü").replace("&Auml;", "Ä").replace("&Ouml;", "Ö").replace("&Uuml;", "Ü")
         .replace("&szlig;", "ss").replace("&#39;", "'").replace("&quot;", '"').replace("&ndash;", "–"))
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t


def parse(t):
    d = {}
    m = re.search(r"Herkunft und Aufbereitung des Wassers(.*?)Bemerkungen zum Quellwasser", t, flags=re.S)
    block = m.group(1) if m else ""
    for kind, label in [("spring", "Quellwasser"), ("ground", "Grundwasser"), ("lake", "Seewasser"),
                        ("bought", "Zugekauft")]:
        mm = re.search(label + r"\s*\((\d+(?:[.,]\d+)?)%\)", block)
        d[kind] = float(mm.group(1).replace(",", ".")) if mm else None
    rem = re.search(r"Bemerkung zum zugekauften Wasser\s*\n?(.*?)(?:\n\s*\n|aquaregio|Der Wasserversorger|$)",
                    t, flags=re.S)
    d["bought_note"] = re.sub(r"\s+", " ", rem.group(1))[:600] if rem else ""
    m2 = re.search(r"Bemerkungen zum (?:Quell|Grund|See)wasser\s*\n?(.*?)(?:Bemerkung zum zugekauften|Der Wasserversorger|$)",
                   t, flags=re.S)
    d["other_notes"] = re.sub(r"\s+", " ", m2.group(1))[:600] if m2 else ""
    return d


def main():
    a = areas()
    rows = []
    for r in a.itertuples():
        if not r.href:
            continue
        url = "https://trinkwasser.ch" + r.href
        try:
            resp = requests.get(url, headers=UA, timeout=30)
            if resp.status_code != 200:
                rows.append(dict(name=r.name, url=url, status=resp.status_code))
                continue
            d = parse(text(resp.text))
            d.update(name=r.name, url=url, status=200)
            rows.append(d)
        except Exception as e:
            rows.append(dict(name=r.name, url=url, status=str(e)[:80]))
        time.sleep(0.4)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "lu_area_pages.csv", index=False)
    print(out.to_string(max_colwidth=60))


if __name__ == "__main__":
    main()
