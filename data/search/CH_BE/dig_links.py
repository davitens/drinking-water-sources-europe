#!/usr/bin/env python3
"""Discovery helper: from a site's home page, list the links that look like drinking-water pages.

usage: python3 dig_links.py <home-url> [<home-url> ...]
Prints absolute links whose href or text mentions water. Nothing is committed.
"""
import hashlib
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

import requests

CACHE = Path("/tmp/opencode/chbe2/pages")
CACHE.mkdir(parents=True, exist_ok=True)
PAT = re.compile(r"wasser|eau|water|acqua|aew|ew[A-Z]?|werk|service.?industriel|utility", re.I)


def get(url):
    f = CACHE / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".html")
    if f.exists():
        return f.read_text(encoding="utf-8", errors="replace")
    r = requests.get(url, timeout=45, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"},
                     allow_redirects=True)
    f.write_text(r.text, encoding="utf-8")
    return r.text


for home in sys.argv[1:]:
    try:
        h = get(home)
    except Exception as e:  # noqa: BLE001
        print(f"\n##### {home}\nFAILED {e}")
        continue
    seen = {}
    for m in re.finditer(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', h, re.S | re.I):
        href, label = m.group(1), re.sub(r"<[^>]+>", " ", m.group(2))
        label = re.sub(r"\s+", " ", label).strip()
        if PAT.search(href) or PAT.search(label):
            u = urljoin(home, href)
            if u not in seen:
                seen[u] = label
    print(f"\n##### {home}  ({len(seen)} water-ish links)")
    for u, label in seen.items():
        print(f"  {u}   [{label[:70]}]")
