#!/usr/bin/env python3
"""Read a blocked commune site through a text reader and print its water pages.

    python data/search/CH_SG/jina.py DOMAIN [DOMAIN ...]        # list water links of the home page
    python data/search/CH_SG/jina.py --read URL [URL ...]       # print the water sentences of these pages

For the St. Gallen communes hosted on 195.65.10.x the host does not answer this machine at all (connection timeout,
also over http); the same text is read live through r.jina.ai, a reader service that fetches the page itself. The CSV
marks those rows in `notes` so the maintainer can tell them apart.
"""
import re
import sys

import requests

KEYS = ("Quell", "Grundwasser", "Seewasser", "Bodensee", "Zürichsee", "Walen", "Pumpwerk", "Fassung",
        "Trinkwasser", "bezieht", "stammt", "Herkunft", "Prozent", "Anteil", "Brunnen", "Rhein", "Thur")


def read(url):
    if url.startswith("https://r.jina.ai/"):
        full = url
    else:
        full = "https://r.jina.ai/" + url
    r = requests.get(full, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    return r.status_code, re.sub(r"[ \t]+", " ", r.text)


def sentences(t, n=14):
    out = []
    for m in re.finditer(r"[^.\n]{0,260}(?:%s)[^.\n]{0,260}\." % "|".join(KEYS), t):
        s = re.sub(r"\s+", " ", m.group(0)).strip()
        if len(s) < 40:
            continue
        out.append(s[:560])
        if len(out) >= n:
            break
    return out


args = sys.argv[1:]
if args and args[0] == "--read":
    for u in args[1:]:
        code, t = read(u)
        print(f"\n=== {u} ({code}) {len(t)} chars")
        for s in sentences(t):
            print("  *", s)
    sys.exit()

for dom in args:
    code, t = read(dom if dom.startswith("http") else "https://" + dom)
    print(f"\n### {dom} ({code}) {len(t)} chars")
    seen = set()
    for m in re.finditer(r"\[([^\]]{0,70})\]\((https?://[^)]+)\)", t):
        label, href = m.group(1), m.group(2)
        if not re.search(r"wasser|trink|quell|grundwasser|brunnen|versorg|werke", href + " " + label, re.I):
            continue
        if href in seen:
            continue
        seen.add(href)
        print("   ", href, "|", label[:60])
