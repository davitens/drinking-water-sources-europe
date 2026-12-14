#!/usr/bin/env python3
"""Probe candidate commune domains of a St. Gallen municipality and print their water pages.

    python data/search/CH_SG/sites.py wittenbach.ch grabs.ch ...

For each domain: fetch the home page, print the status and the title, then list the links whose href or text mentions
water. Read-only helper; every page that ends up in the CSV is opened again and quoted.
"""
import re
import sys

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
PAT = re.compile(r"wasser|trink|quell|grundwasser|brunnen|versorg|umwelt|werke|entsorgung", re.I)


def get(url):
    return requests.get(url, timeout=30, headers={"User-Agent": UA, "Accept-Language": "de-CH,de;q=0.9"},
                        allow_redirects=True)


for dom in sys.argv[1:]:
    url = dom if dom.startswith("http") else "https://" + dom
    try:
        r = get(url)
    except Exception as e:                                        # noqa: BLE001
        print(f"\n### {dom}: FAILED {e}")
        continue
    h = r.text
    title = re.search(r"<title[^>]*>(.*?)</title>", h, re.S | re.I)
    print(f"\n### {dom} -> {r.url} {r.status_code} | {(title.group(1).strip() if title else '')[:80]}")
    seen = set()
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', h, re.S | re.I):
        href, label = m.group(1), re.sub(r"<[^>]+>", " ", m.group(2))
        label = re.sub(r"\s+", " ", label).strip()
        if not (PAT.search(href) or PAT.search(label)):
            continue
        if href in seen or href.startswith(("mailto:", "tel:", "#")):
            continue
        seen.add(href)
        print(f"   {href} | {label[:70]}")
        if len(seen) >= 25:
            break
