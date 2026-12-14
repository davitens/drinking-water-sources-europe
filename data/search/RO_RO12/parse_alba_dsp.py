"""Parse the DSP Alba 2024 county drinking-water report into ZAP blocks.

The report (data/search/RO_RO12/README.md gives the URL) lists, for every supply
zone (ZAP), the communes and villages it covers and the line
    Sursa de apă ZAP Mari/Mic: - <source>
so one block gives both the source and the places it serves.
"""
import re
import sys

TXT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/ro12/dsp/alba2024.txt"
text = open(TXT, encoding="utf-8").read()

# split on ZAP headers such as "RO-AB-L-001 : ALBA-OCNA MUREȘ"
parts = re.split(r"\n(?=\s*RO-AB-[LS]-\d{3}\s*:)", text)
blocks = []
for p in parts:
    m = re.match(r"\s*(RO-AB-[LS]-\d{3})\s*:\s*(.*)", p)
    if not m:
        continue
    code, name = m.group(1), m.group(2).strip()
    src = re.search(r"Sursa de ap[ăa] ZAP M(?:ari|ic)\s*:\s*(.+)", p)
    loc = p
    blocks.append({
        "code": code,
        "name": name,
        "source": src.group(1).strip() if src else "",
        "text": loc,
    })

for b in blocks:
    print(f"{b['code']}\t{b['name']}\t{b['source']}")
print(len(blocks), "blocks", file=sys.stderr)
