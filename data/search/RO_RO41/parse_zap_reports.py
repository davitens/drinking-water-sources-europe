#!/usr/bin/env python3
"""Extract ZAP -> source tables from the Gorj and Mehedinti county reports.

Inputs (not committed), pdftotext -layout:
  Gorj 2024 https://dsp-gorj.centruldecalcul.ro/wp-content/uploads/2025/03/Raport-Judetean-Calitatea-Apei-Potabile-2024.pdf
  Mehedinti 2025 https://www.dspmh.ro/data_files/content/raport-calitate-apa-potabila/files/raport-judetean-calitatea-apei-potabile-2025-mehedinti.pdf
  Mehedinti 2023 https://www.dspmh.ro/data_files/content/raport-calitate-apa-potabila/files/raport-judetean-apa-2023-mehedinti.pdf
Writes gorj_zap.tsv, mh2025_zap.tsv, mh2023_zap.tsv.
"""
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent

ZAP = re.compile(r"ZAP\s+afectat\s*:?\s*(.+)$", re.I)
SRC = re.compile(r"(?:-|\u2022)?\s*Sursa de ap[ăa]\s*:?\s*(.+)$", re.I)


def parse(path):
    lines = Path(path).read_text().splitlines()
    rows = []
    for i, line in enumerate(lines):
        m = ZAP.search(line)
        if not m:
            continue
        name = m.group(1).strip(" .:-")
        name = re.sub(r"^\d+\.?", "", name).strip()
        source = ""
        for j in range(i + 1, min(i + 5, len(lines))):
            s = SRC.search(lines[j])
            if s:
                source = s.group(1).strip()
                break
        rows.append((name, source))
    return rows


for key, path, out in [
    ("gorj", "/tmp/opencode/ro41/gorj2024.txt", "gorj_zap.tsv"),
    ("mh2025", "/tmp/opencode/ro41/mh2025.txt", "mh2025_zap.tsv"),
    ("mh2023", "/tmp/opencode/ro41/mh2023.txt", "mh2023_zap.tsv"),
]:
    rows = parse(path)
    with (BASE / out).open("w") as fh:
        for r in rows:
            fh.write("\t".join(r) + "\n")
    print(key, len(rows), "rows; empty source:", sum(1 for r in rows if not r[1]))
