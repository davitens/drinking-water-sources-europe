#!/usr/bin/env python3
"""Read a trinkwasser.ch supply-area page and print its origin block.

    python data/search/CH_SG/trinkwasser_read.py URL [URL ...]

Prints the "Einzugsgebiet" sentence, the four shares (Quellwasser/Grundwasser/Seewasser/Zugekauft) and the list of
areas the supplier serves. Read-only: the wording used in the CSV is re-checked on the live page.
"""
import re
import sys

import requests

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"


def text(url):
    r = requests.get(url, timeout=60, headers={"User-Agent": UA, "Accept-Language": "de-CH,de;q=0.9"})
    h = re.sub(r"<script.*?</script>", " ", r.text, flags=re.S | re.I)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<[^>]+>", " ", h)
    for a, b in (("&nbsp;", " "), ("&amp;", "&"), ("&quot;", '"'), ("&auml;", "ä"), ("&ouml;", "ö"),
                 ("&uuml;", "ü"), ("&szlig;", "ss")):
        h = h.replace(a, b)
    return r.status_code, re.sub(r"\s+", " ", h)


for u in sys.argv[1:]:
    code, t = text(u)
    print(f"\n=== {u}  ({code})")
    m = re.search(r"Einzugsgebiet[^.]{0,400}\.", t)
    if m:
        print("  Einzugsgebiet:", m.group(0)[:420])
    shares = re.findall(r"(Quellwasser|Grundwasser|Seewasser|Zugekauft)\s*\((\d+(?:[.,]\d+)?)\s*%\)", t)
    seen, out = set(), []
    for k, v in shares:
        if k in seen:
            continue
        seen.add(k)
        out.append(f"{k} {v}%")
    print("  shares:", "; ".join(out) if out else "(none found)")
    s = re.search(r"versorgt die folgenden Gebiete mit Wasser:(.{0,400})", t)
    if s:
        print("  served:", s.group(1)[:400])
    j = re.search(r"Jahr\s*(\d{4})|Messwerte\s*(\d{4})", t)
    if j:
        print("  year hint:", j.group(0))
