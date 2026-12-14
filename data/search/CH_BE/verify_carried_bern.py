#!/usr/bin/env python3
"""Bern rows of data/places_ch_communes.csv: replace the 404 trinkwasser.ch URL with the current one and re-read the
shares printed on the page, so that the value carried into data/search/CH_BE.csv is backed by a page that opens.

The site moved from .../versorger/<id>/<slug>/<reading> to .../<reading>/<area-slug>; the link of the same supply
area is taken from the current map page (https://trinkwasser.ch/de/karte, `var regions` JSON) and the shares in the
"Herkunft und Aufbereitung des Wassers" block are compared with the shares in the evidence of the original file.

Output: carried_bern.csv (lau_id, area, url, shares_on_page, category)
"""
import json
import re
import time
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HEAD = {"User-Agent": "Mozilla/5.0"}
MAP = Path("/tmp/opencode/karte.html")     # https://trinkwasser.ch/de/karte, not committed
if not MAP.exists():
    MAP.write_text(requests.get("https://trinkwasser.ch/de/karte", timeout=120, headers=HEAD).text, encoding="utf-8")
t = MAP.read_text(encoding="utf-8")
regions = json.JSONDecoder().raw_decode(t[t.find("var regions = ") + len("var regions = "):])[0]
links = {}
for r in regions:
    m = re.search(r'href="([^"]+)"', r["tooltip"]["de"])
    if m:
        links.setdefault(r["name"].strip().lower(), []).append("https://trinkwasser.ch" + m.group(1))

CHUNK = re.compile(r"([^|(]+?) \(([^,]+), (\d{4})\): spring (\d+)%, ground (\d+)%, lake (\d+)%, bought in (\d+)%")


def page_shares(url):
    try:
        h = requests.get(url, timeout=45, headers=HEAD).text
    except Exception:
        return None
    d = {}
    for m in re.finditer(r'<button class="tablinks[^"]*">\s*(Quellwasser|Grundwasser|Seewasser|Zugekauftes Wasser)'
                         r'\s*\((\d+)%\)', h):
        d[{"Quellwasser": "spring", "Grundwasser": "ground", "Seewasser": "lake",
           "Zugekauftes Wasser": "bought_in"}[m.group(1)]] = int(m.group(2))
    return d or None


muni = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
ids = set(muni.LAU_ID)

rows = []
for r in pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype=str).fillna("").itertuples():
    if r.country != "CH" or r.lau_id not in ids:
        continue
    chunks = CHUNK.findall(r.evidence)
    if not chunks:
        rows.append({"lau_id": r.lau_id, "area": "", "url": "", "shares_on_page": "", "category": r.category,
                     "note": "evidence could not be parsed"})
        continue
    name, supplier, year, sp, gr, la, bi = chunks[0]
    got, url = None, ""
    for cand in links.get(name.strip().lower(), [])[:3]:
        got = page_shares(cand)
        time.sleep(0.3)
        if got:
            url = cand
            break
    cat = r.category
    g = (got or {}).get("spring", 0) + (got or {}).get("ground", 0)
    s = (got or {}).get("lake", 0)
    if got and (g + s) > 0:
        cat = "Groundwater" if g > 50 else "Surface water" if s > 50 else "Mixed"
    note = ""
    if got and cat != r.category:
        note = f"category changed on the current page ({r.category} -> {cat})"
    elif not got:
        note = "no current page found for this supply area; value unchanged"
    rows.append({"lau_id": r.lau_id, "area": name.strip(), "url": url, "shares_on_page": json.dumps(got), "category": cat,
                 "note": note})

out = pd.DataFrame(rows)
out.to_csv(HERE / "carried_bern.csv", index=False)
print(len(out), "Bern originals |", (out.url != "").sum(), "with a current URL |", (out.note != "").sum(), "flagged")
print(out[out.note != ""].to_string(index=False))
