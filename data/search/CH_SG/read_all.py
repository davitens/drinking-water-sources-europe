#!/usr/bin/env python3
"""Read every open CH_SG municipality's trinkwasser.ch supply area(s): shares + remarks."""
import re, sys
import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36", "Accept-Language": "de-CH,de;q=0.9"}
AREAS = "data/search/CH_SG/trinkwasser_sg_areas.csv"


def flat(url):
    r = requests.get(url, timeout=60, headers=UA)
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", r.text)
    h = re.sub(r"<[^>]+>", "|", h)
    for a, b in (("&nbsp;", " "), ("&amp;", "&"), ("&quot;", '"'), ("&auml;", "ä"), ("&ouml;", "ö"),
                 ("&uuml;", "ü"), ("&szlig;", "ss"), ("&#39;", "'")):
        h = h.replace(a, b)
    return r.status_code, re.sub(r"[|\s]+", " ", h)


d = pd.read_csv("data/search/CH_SG.csv", dtype=str).fillna("")
a = pd.read_csv(AREAS, dtype=str)
want = set(sys.argv[1:])
for _, row in d[d.status == "found"].iterrows():
    pass
for _, row in d.iterrows():
    if row.status == "found":
        continue
    if want and row.municipality not in want and row.lau_id not in want:
        continue
    sub = a[a.lau_id == row.lau_id]
    print(f"\n########## {row.lau_id} {row.municipality} pop={row.population} current={row.current_category or '-'}"
          f" areas={len(sub)}")
    for _, ar in sub.iterrows():
        try:
            code, t = flat(ar.url)
        except Exception as e:
            print("   FAIL", ar.url, e)
            continue
        shares = re.findall(r"(Quellwasser|Grundwasser|Seewasser|Zugekauft) \((\d+(?:[.,]\d+)?)\s?%\)", t)
        seen, out = set(), []
        for k, v in shares:
            if k in seen:
                continue
            seen.add(k)
            out.append(f"{k} {v}%")
        year = re.search(r"Messwerte (\d{4}) für", t)
        rem = re.findall(r"Bemerkung(?:en)? zum zugekauften Wasser (.{0,200}?)Technische", t)
        print(f"  - {ar.area}  [{code}] {year.group(1) if year else '?'}  " + ", ".join(out))
        if rem and "Keine Bemerkung" not in rem[0]:
            print(f"      zugekauft: {rem[0][:200]}")
