#!/usr/bin/env python3
"""Fetch the official list of Graubünden municipalities and their websites (Amt für Gemeinden, gr.ch).

    python data/search/CH_GR/commune_sites.py            # writes /tmp/opencode/ch_gr_sites.csv

Source page: https://www.gr.ch/DE/institutionen/verwaltung/dfg/afg/gemeinden/UnsereGemeinden/Seiten/InfoSeiteNeu.aspx
("Unsere Gemeinden", table Gemeinde | GEFIS | Webseite | BFS Nr). This is an INDEX to find each commune's own site;
nothing from it is quoted in the CSV. Read-only apart from the cache under /tmp/opencode.
"""
import re
from pathlib import Path

import pandas as pd
import requests

URL = ("https://www.gr.ch/DE/institutionen/verwaltung/dfg/afg/gemeinden/UnsereGemeinden/Seiten/"
       "InfoSeiteNeu.aspx")
CACHE = Path("/tmp/opencode/ch_gr_gemeinden.html")
OUT = Path("/tmp/opencode/ch_gr_sites.csv")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"


def main():
    if not CACHE.exists():
        CACHE.write_text(requests.get(URL, timeout=60, headers={"User-Agent": UA}).text, encoding="utf-8")
    html = CACHE.read_text(encoding="utf-8")
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I):
        cells = [re.sub(r"<[^>]+>", " ", c).replace("&nbsp;", " ").strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)]
        if len(cells) < 4:
            continue
        m = re.fullmatch(r"(\d{4})", cells[-1])
        if not m:
            continue
        site = next((c for c in cells if re.search(r"\.(ch|swiss|net|li)\b", c, re.I)), "")
        site = re.sub(r"\s+", "", site).lstrip(".")
        rows.append({"name": cells[0], "bfs": m.group(1), "site": site})
    d = pd.DataFrame(rows).drop_duplicates("bfs")
    d.to_csv(OUT, index=False)
    print(d.to_string(index=False))
    print(f"\n{len(d)} communes -> {OUT}")


if __name__ == "__main__":
    main()
