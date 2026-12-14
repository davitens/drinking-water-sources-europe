#!/usr/bin/env python3
"""List the trinkwasser.ch supply areas that may serve a St. Gallen municipality.

    python data/search/CH_SG/trinkwasser_sg.py

The map page of trinkwasser.ch embeds every published supply area (`var regions = [...]`) with its location point and
a tooltip holding the supplier-page URL, but (since 2026) no longer the yearly readings; the readings are on the
supplier page itself. `build_ch.py` reads the old structure, so an area whose point falls outside the LAU polygon
never reaches its municipality. This script lists the candidate area URLs, limited to points inside the canton, so
each page can be opened and read. Writes a helper CSV (trinkwasser_sg_areas.csv), not a dataset.
"""
import json
import re
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
PAGE = "https://trinkwasser.ch/karte"
OUT = HERE / "trinkwasser_sg_areas.csv"
# rough St. Gallen bounding box, to drop the many same-named areas elsewhere in Switzerland
LAT = (47.00, 47.62)
LON = (8.15, 9.65)


def regions():
    t = requests.get(PAGE, timeout=120, headers={"User-Agent": "Mozilla/5.0"}).text
    return json.JSONDecoder().raw_decode(t[t.find("var regions = ") + len("var regions = "):])[0]


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    regs = regions()
    print(f"trinkwasser.ch supply areas: {len(regs)}")
    rows = []
    for _, r in m.iterrows():
        if r["population"] == 0:
            continue
        name = re.sub(r"\s*\((SG|AR|AI|TG|ZH)\)$", "", r["lau_name"]).strip()
        parts = [p.strip() for p in name.split("/")] + [name]
        for reg in regs:
            lat, lon = reg.get("lat"), reg.get("long")
            if not (lat and lon and LAT[0] <= lat <= LAT[1] and LON[0] <= lon <= LON[1]):
                continue
            area = reg.get("name") or ""
            href = re.search(r'href="(/de/versorger/[^"]+)"', (reg.get("tooltip") or {}).get("de", ""))
            if not href:
                continue
            hit = any(re.search(r"\b" + re.escape(p) + r"\b", area, re.I) for p in parts)
            if not hit:
                continue
            rows.append({"lau_id": r["lau_id"], "municipality": r["lau_name"], "area": area,
                         "lat": lat, "lon": lon, "url": "https://trinkwasser.ch" + href.group(1)})
    a = pd.DataFrame(rows).drop_duplicates(subset=["area", "url"])
    a.to_csv(OUT, index=False)
    print(f"wrote {OUT.name}: {len(a)} area page(s) for {a['municipality'].nunique()} municipalities")
    print(a[["municipality", "area", "url"]].to_string(index=False))


if __name__ == "__main__":
    main()
