#!/usr/bin/env python3
"""Map the trinkwasser.ch supply-area URLs of data/places_ch_communes.csv to their current addresses.

trinkwasser.ch added a slug to its supplier URLs: the old
    https://trinkwasser.ch/de/versorger/703/birsfelden/3310
now returns 404, the working address being
    https://trinkwasser.ch/de/versorger/703/birsfelden/3310/gemeinde-birsfelden

The map page (https://trinkwasser.ch/de/karte) embeds every supply area with its link, so the new
address is read from there instead of being guessed. Output: trinkwasser_urls.csv (old -> new, status).
"""
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAP = "https://trinkwasser.ch/de/karte"


def live_links():
    t = requests.get(MAP, timeout=120, headers={"User-Agent": "Mozilla/5.0"}).text
    start = t.find("var regions = ") + len("var regions = ")
    regions = __import__("json").JSONDecoder().raw_decode(t[start:])[0]
    links = {}
    for r in regions:
        tt = r.get("tooltip") or {}
        html = tt.get("de") or ""
        i = html.find('href="')
        if i >= 0:
            links.setdefault("", []).append(html[i + 6:html.find('"', i + 6)])
    return [u for v in links.values() for u in v]


def key(u):
    """'https://trinkwasser.ch/de/versorger/703/birsfelden/3310/...' -> '703/birsfelden/3310'"""
    i = u.find("/de/versorger/")
    if i < 0:
        return ""
    return "/".join(u[i + len("/de/versorger/"):].split("/")[:3])


def main():
    d = pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype={"lau_id": str})
    d = d[d.source_url.str.contains("trinkwasser.ch/de/versorger", na=False)]
    links = live_links()
    by_prefix, by_supplier = {}, {}
    for u in links:
        k = key(u)
        if k:
            full = "https://trinkwasser.ch" + u if u.startswith("/") else u
            by_prefix.setdefault(k, full)
            by_supplier.setdefault(k.split("/")[1], []).append(full)
    out = []
    for _, r in d.iterrows():
        k = key(str(r.source_url))
        new = by_prefix.get(k, "")
        if not new and k:
            same = by_supplier.get(k.split("/")[1], [])
            new = same[0] if len(same) == 1 else ""
        out.append({"lau_id": r.lau_id, "name": r["name"], "old_url": r.source_url, "new_url": new,
                    "status": "ok" if new else "not found"})
    a = pd.DataFrame(out)
    a.to_csv(HERE / "trinkwasser_urls.csv", index=False)
    print(a.status.value_counts().to_string())
    print(a[~a.lau_id.str.startswith(("CH1", "CH2", "CH3", "CH4", "CH5"))].to_string(index=False))


if __name__ == "__main__":
    main()
