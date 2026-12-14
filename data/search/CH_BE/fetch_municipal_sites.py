#!/usr/bin/env python3
"""Second pass for municipalities whose supplied website said nothing: try the municipality's own site and a few
water-page paths, and keep the sentences that say where the water comes from.

Usage: python3 fetch_municipal_sites.py Name1 Name2 ...   (LAU names)
Output: /tmp/opencode/muni/<name>.txt with the URLs and the matching sentences.
"""
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

OUT = Path("/tmp/opencode/muni")
OUT.mkdir(parents=True, exist_ok=True)
HEAD = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
KEY = re.compile(r"(Quellwasser|Quellfassung|Grundwasser|Seewasser|Seewasserwerk|Trinkwasser|Wasserfassung|Herkunft|"
                 r"eau potable|source|nappe)", re.I)
PATHS = ["", "/wasser", "/de/wasser", "/trinkwasser", "/de/trinkwasser", "/umwelt/wasser", "/verwaltung/wasser",
         "/de/verwaltung/wasser", "/wasserversorgung", "/de/wasserversorgung"]


def slug(n):
    n = n.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("è", "e").replace("é", "e")
    return re.sub(r"[^a-z0-9]", "", n.lower())


def get(u):
    try:
        r = requests.get(u, timeout=15, headers=HEAD, verify=False)
        if r.status_code == 200:
            return r.text
    except Exception:
        return None
    return None


def txt(h):
    h = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<br\s*/?>|</p>|</li>|</h\d>", "\n", h, flags=re.I)
    h = re.sub(r"<[^>]+>", " ", h)
    h = re.sub(r"&[a-z]+;", " ", h)
    return re.sub(r"[ \t\xa0]+", " ", h)


def one(name):
    f = OUT / (slug(name) + ".txt")
    if f.exists():
        return
    base = slug(name)
    cands = [f"https://www.{base}.ch{p}" for p in PATHS] + [f"https://{base}.ch{p}" for p in PATHS]
    hits, seen_urls = [], set()
    for u in cands:
        if u in seen_urls:
            continue
        seen_urls.add(u)
        h = get(u)
        if not h:
            continue
        t = txt(h)
        s = []
        for m in re.finditer(r"[^.\n]{0,200}(Quellwasser|Quellfassung|Grundwasser|Seewasser|Trinkwasser|Herkunft|"
                             r"eau potable)[^.\n]{0,250}", t, flags=re.I):
            x = " ".join(m.group(0).split())
            if 60 < len(x) < 330 and x not in s:
                s.append(x)
        if s:
            hits.append(f"### {u}\n" + "\n".join(f"- {x}" for x in s[:8]))
            if len(hits) >= 3:
                break
    f.write_text("\n\n".join(hits) if hits else "(nothing found)\n", encoding="utf-8")


if __name__ == "__main__":
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(one, sys.argv[1:]))
    print("done in", round(time.time() - t0), "s")
