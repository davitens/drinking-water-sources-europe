#!/usr/bin/env python3
"""Re-open every found row of CH_SG.csv and check that its source page carries the quoted shares and year."""
import re

import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36", "Accept-Language": "de-CH,de;q=0.9"}
d = pd.read_csv("data/search/CH_SG.csv", dtype=str).fillna("")
bad = 0
for _, r in d[d.status == "found"].iterrows():
    try:
        resp = requests.get(r.source_url, timeout=60, headers=UA)
    except Exception as e:
        print(f"FAIL {r.lau_id} {r.municipality}: {e}")
        bad += 1
        continue
    t = re.sub(r"[|\s]+", " ", re.sub(r"<[^>]+>", "|", resp.text))
    shares = re.findall(r"(Quellwasser|Grundwasser|Seewasser|Zugekauft) \((\d+)%\)", t)
    year = re.search(r"Messwerte (\d{4}) für", t)
    ok = f"[{resp.status_code}]"
    note = ""
    if shares:
        if f"'{shares[0][0]} ({shares[0][1]}%)'" not in r.evidence and shares[0][0] not in r.evidence:
            note = "  <-- first share not in evidence"
            bad += 1
        if year and year.group(1) != r.year:
            note += f"  <-- year on page {year.group(1)} vs csv {r.year}"
            bad += 1
        print(f"{ok} {r.lau_id} {r.municipality[:22]:22s} {'/'.join(f'{k}{v}' for k, v in shares[:4]):32s} "
              f"year={r.year} cat={r.found_category}{note}")
    else:
        print(f"{ok} {r.lau_id} {r.municipality[:22]:22s} (no register shares on the page) cat={r.found_category}")
print("\nproblems:", bad)
