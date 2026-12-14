#!/usr/bin/env python3
"""Dump the trinkwasser.ch supply-area details (supplier, year, shares, remarks) for chosen municipalities."""
import json
import re
import sys

import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36", "Accept-Language": "de-CH,de;q=0.9"}
a = pd.read_csv("data/search/CH_SG/trinkwasser_sg_areas.csv", dtype=str)
want = sys.argv[1:]


def flat(url):
    r = requests.get(url, timeout=60, headers=UA)
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", r.text)
    h = re.sub(r"<[^>]+>", "|", h)
    h = re.sub(r"[|\s]+", " ", h)
    return r.status_code, h


out = []
for _, x in a.iterrows():
    if want and x.lau_id not in want:
        continue
    code, t = flat(x.url)
    sup = re.search(r'Der Wasserversorger "([^"]+)" versorgt', t)
    year = re.search(r"Messwerte (\d{4}) für", t)
    shares = re.findall(r"(Quellwasser|Grundwasser|Seewasser|Zugekauft) \((\d+(?:[.,]\d+)?)%\)", t)
    seen, sh = set(), []
    for k, v in shares:
        if k in seen:
            continue
        seen.add(k)
        sh.append([k, v])
    eg = re.search(r"Einzugsgebiet (.{0,160}?) Mikrobiologische", t)
    rem = {}
    for kind in ("Quellwasser", "Grundwasser", "Seewasser"):
        m = re.search(rf"Bemerkungen zum {kind} (.{{0,180}}?) (?:Aufbereitung|Bemerkungen|Bemerkung zum)", t)
        if m and "Keine Bemerkung" not in m.group(1):
            rem[kind] = m.group(1)
    m = re.search(r"Bemerkung zum zugekauften Wasser (.{0,180}?) (?:Wasserversorger|Wasserversorgung|Der Wasserversorger)", t)
    if m and "Keine Bemerkung" not in m.group(1):
        rem["zugekauft"] = m.group(1)
    served = re.search(r"versorgt die folgenden Gebiete mit Wasser: (.{0,400}?)Messwerte", t)
    out.append({"lau_id": x.lau_id, "municipality": x.municipality, "area": x.area, "url": x.url,
                "code": code, "supplier": sup.group(1) if sup else "", "year": year.group(1) if year else "",
                "shares": sh, "einzugsgebiet": (eg.group(1) if eg else ""), "remarks": rem,
                "served": served.group(1) if served else ""})
print(json.dumps(out, ensure_ascii=False, indent=1))
