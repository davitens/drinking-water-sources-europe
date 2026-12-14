#!/usr/bin/env python3
"""List of the public water supplies of Kanton Bern, from the canton's own PDF list (AWA, Amt für Wasser und Abfall).

Source (opened 2026-12-10):
https://www.bvd.be.ch/content/dam/bvd/dokumente/de/awa/wasser/wasserversorgung/chlorothalonil/liste-der-wasserversorgungen-des-kantons-bern.pdf
"Öffentliche Wasserversorgungen im Kanton Bern / Alimentation en eau publique du canton de Berne", Stand 19.12.2019.
It gives, per supply: name, address, PLZ, place and the supply's own website — no source type. Used as the
municipality -> utility -> website index for the gap pass (the PDF itself is not committed).

Usage: pdftotext -layout liste.pdf /tmp/opencode/awa.txt && python3 parse_awa_list.py /tmp/opencode/awa.txt
Output: awa_supplies_ch_be.csv (supply, plz, place, url)
"""
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
txt = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/awa.txt").read_text(encoding="utf-8")

rows = []
for line in txt.splitlines():
    if not line.strip() or "Wasserversorgung / service" in line or "Stand:" in line or line.strip().startswith("PLZ"):
        continue
    m = re.search(r"\s(\d{4})\s{1,6}(\S.*)$", line)
    if not m:
        continue
    plz, rest = m.group(1), m.group(2).strip()
    u = re.search(r"(https?://\S+|www\.\S+)$", rest)
    url = u.group(1) if u else ""
    place = rest[: u.start()].strip() if u else rest
    name = line[: m.start()].strip()
    # the address column follows the name; keep the name only (it ends before a wide gap of the address column)
    name = re.split(r"\s{3,}", name)[0]
    rows.append({"supply": name, "plz": plz, "place": place, "url": url})

d = pd.DataFrame(rows).drop_duplicates()
d.to_csv(HERE / "awa_supplies_ch_be.csv", index=False)
print(len(d), "supplies")
print(d.head(8).to_string(index=False))
print("\nplaces:", d.place.nunique())
print("no url:", (d.url == "").sum())
