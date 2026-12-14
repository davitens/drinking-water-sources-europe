#!/usr/bin/env python3
"""Sitemap-based discovery for CH-LU municipality sites: read /sitemap.xml (and one
level of sitemap index), print the URLs whose path mentions water. Also prints any
PDF names with 'trinkwasser'/'wasserqualitaet'.

Usage: python3 sitemaps.py <domain> [<domain> ...]
"""
import re
import sys
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120"}
PAT = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>")


def get(url):
    try:
        r = requests.get(url, headers=UA, timeout=15)
        return r.text if r.status_code == 200 else ""
    except Exception:
        return ""


def urls(domain):
    base = domain if domain.startswith("http") else "https://" + domain
    txt = get(base.rstrip("/") + "/sitemap.xml")
    if not txt:
        return []
    locs = PAT.findall(txt)
    if any(l.endswith(".xml") for l in locs) and not any("/" not in l for l in locs):
        out = []
        for l in locs[:12]:
            if l.endswith(".xml"):
                out += PAT.findall(get(l))
                time.sleep(0.2)
        locs = out or locs
    return locs


def main():
    for d in sys.argv[1:]:
        us = urls(d)
        hits = [u for u in us if re.search(r"wasser|trinkwasser|qualit", u, re.I)]
        print(f"### {d}: {len(us)} urls, {len(hits)} water")
        for u in hits[:15]:
            print("   ", u[:170])
        time.sleep(0.3)


if __name__ == "__main__":
    main()
