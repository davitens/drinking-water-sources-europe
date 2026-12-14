#!/usr/bin/env python3
"""Extract ZAP -> source type from the DSP Vrancea county report (2025).

The report lists, for every non-compliance, the supply zone (ZAP) and its water
source ("Sursa de apa: profunzime" = deep groundwater, "de suprafata -paraul X" =
surface water). This script turns those entries into one row per ZAP.

    python data/search/RO_RO22/parse_vrancea_zap.py /tmp/opencode/ro22/vn_apa2025.txt

Output: data/search/RO_RO22/vrancea_zap.csv (zap, source_raw, category, uat, consumers)
"""
import csv
import re
import sys
from pathlib import Path

txt = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
lines = txt.split("\n")
entries, cur = [], None


def flush(c):
    if c and c.get("zap") and c.get("source_raw"):
        entries.append(c)


for line in lines:
    m = re.search(r"ZAP afectat:\s*(.+?)\s*$", line)
    if m:
        flush(cur)
        cur = {"zap": m.group(1)}
        continue
    if cur is None:
        continue
    m = re.search(r"Sursa de ap[ăa]:\s*(.+?)\s*$", line)
    if m and "source_raw" not in cur:
        cur["source_raw"] = m.group(1)
        continue
    m = re.search(r"consumatorilor posibil afecta[țt]i:\s*([\d\.]+)", line)
    if m and "consumers" not in cur:
        c = re.sub(r"[^0-9]", "", m.group(1))
        cur["consumers"] = int(c) if c else 0
        continue
    m = re.search(r"UAT\s+([A-Za-zĂÂÎȘȚăâîșț \-]+?)\.?$", line)
    if m and "uat" not in cur:
        cur["uat"] = m.group(1).strip()
flush(cur)

rows = {}
for r in entries:
    src = r.get("source_raw", "")
    low = src.lower()
    if "suprafa" in low:
        cat = "Surface water"
    elif "profunzime" in low or "subteran" in low or "adancime" in low or "pânză" in low:
        cat = "Groundwater"
    else:
        cat = ""
    key = re.sub(r"\s+", " ", r["zap"]).strip().lower()
    cons = r.get("consumers", 0)
    old = rows.get(key)
    if old is None or cons > old["consumers"]:
        rows[key] = {"zap": r["zap"], "source_raw": src, "category": cat,
                     "uat": r.get("uat", ""), "consumers": cons}

dst = Path(__file__).resolve().parent / "vrancea_zap.csv"
with dst.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["zap", "source_raw", "category", "uat", "consumers"])
    w.writeheader()
    for k in sorted(rows):
        w.writerow(rows[k])
print(f"wrote {dst} ({len(rows)} ZAPs from {len(entries)} entries)")
for k in sorted(rows):
    r = rows[k]
    print(f"{r['zap'][:56]:56s} | {r['category'][:13]:13s} | {r['uat'][:22]:22s} | {r['consumers']}")
