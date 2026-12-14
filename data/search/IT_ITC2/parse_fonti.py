#!/usr/bin/env python3
"""Regenerate data/search/IT_ITC2/source_works.json from the BIM supply-source census.

The input is the 9-page PDF "Tabelle impianti - Fonti di approvvigionamento"
(doc. 3710-01-00700, rev. 00, December 2021) of the Valle d'Aosta water-service master
plan. It is NOT committed (downloaded documents are git-ignored). Fetch it with

  curl -L -o fonti.pdf "https://www.bimvda.it/wp-content/uploads/2022/06/\\
FONTI-DI-APPROVVIGIONAMENTO-3710-01-00700.pdf"

or, if bimvda.it does not answer, from the Internet Archive copy of the same file
(see IT_ITC2_README.md), then

  pdftotext -layout fonti.pdf fonti.txt
  python3 parse_fonti.py fonti.txt

The file has two tables, "Denominazione sorgente" (springs) and "Denominazione pozzo"
(wells); each row is "comune | name | locality | X | Y | altitude [| SCT code]".
Names that pdftotext mangles (they come out with "?") are kept out of the quoted examples.
"""
import collections
import json
import os
import re
import sys

SPRING = re.compile(r"^(\S.{0,24}?)\s{2,}(.{0,42}?)\s{2,}(.{0,36}?)\s+"
                    r"(\d{5,7})\s+(\d{3,7})\s+(\d{3,5})\s*$")
WELL = re.compile(r"^(\S.{0,24}?)\s{2,}(.{0,55}?)\s{2,}(.{0,45}?)\s+"
                  r"(\d{5,7})\s+(\d{4,7})\s+(\d{2}/\w+/\d+)\s*$")


def main(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    first_well = next(i for i, l in enumerate(lines) if "Denominazione pozzo" in l)

    springs, wells = [], []
    for line in lines[:first_well]:
        m = SPRING.match(line)
        if m:
            springs.append((m.group(1).strip(), m.group(2).strip()))
    for line in lines[first_well:]:
        m = WELL.match(line)
        if m:
            wells.append((m.group(1).strip(), m.group(2).strip()))

    out = {}
    for comune, n in collections.Counter(c for c, _ in springs).items():
        names = list(dict.fromkeys(x for c, x in springs if c == comune))
        out[comune] = {"n_springs": n, "springs": [x for x in names if "?" not in x][:3],
                       "n_wells": 0, "wells": []}
    for comune, n in collections.Counter(c for c, _ in wells).items():
        names = list(dict.fromkeys(x for c, x in wells if c == comune))
        d = out.setdefault(comune, {"n_springs": 0, "springs": [], "n_wells": 0, "wells": []})
        d["n_wells"] = n
        d["wells"] = [x for x in names if "?" not in x][:3]

    target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "source_works.json")
    json.dump(out, open(target, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(out)} comuni, {len(springs)} spring rows, {len(wells)} well rows -> {target}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "fonti.txt")
