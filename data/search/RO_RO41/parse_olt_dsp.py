#!/usr/bin/env python3
"""Extract the Olt ZAP -> source table from the DSP Olt 2024 county report.

Input (not committed): pdftotext -layout of
https://dspolt.ro/wp-content/uploads/2025/02/RAPORT-CALITATE-APA-POTABILA-2024.pdf
Each block starts with "-ZAP afectat: <name> (<localities>)" and the next field is
"-Sursa de apă: ...". Writes olt_zap.tsv with zap, source, localities.
"""
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
txt = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/ro41/olt2024.txt").read_text()
lines = txt.splitlines()

rows = []
for i, line in enumerate(lines):
    m = re.search(r"ZAP afectat\s*:\s*(.+)$", line, re.I)
    if not m:
        continue
    raw = m.group(1).strip()
    name = re.split(r"[\(\[]", raw)[0].strip(" ,:-")
    locs = ""
    if "(" in raw:
        locs = raw.split("(", 1)[1].strip(" )")
    source = ""
    for j in range(i + 1, min(i + 6, len(lines))):
        s = re.search(r"Sursa de ap[ăa]\s*:\s*(.+)$", lines[j], re.I)
        if s:
            source = s.group(1).strip()
            break
    rows.append((name, source, locs))

out = BASE / "olt_zap.tsv"
with out.open("w") as fh:
    for r in rows:
        fh.write("\t".join(r) + "\n")
print(len(rows), "ZAP rows ->", out)
for r in rows[:10]:
    print(r)
