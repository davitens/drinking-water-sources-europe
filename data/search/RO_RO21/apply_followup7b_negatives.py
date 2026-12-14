#!/usr/bin/env python3
"""Seventh pass, negative half: record what was checked for the communes that stay empty.

For every commune still `no source found` in the five Nord-Est counties the county
environment agency's (DJM) media library was searched by commune name and the
documents that mention it were opened: the environmental permits of the water
service (CAEN 3600), the memorii of the communes' water, gas, road and forestry
projects, the PUG files. Where none of them names the commune's intake, the row
says so instead of "not searched (time box)".

    python data/search/RO_RO21/apply_followup7b_negatives.py
"""
import csv
import unicodedata
from pathlib import Path

import pandas as pd

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)

NOTE_SV = ("checked in the 2026-12 DJM Suceava pass (the county environment agency's permit and "
           "project library, by commune name): the commune's files name no intake")
NOTE_NT = ("checked in the 2026-12 DJM Neamț pass (the county environment agency's permit and project "
           "library, by commune name): no document names this commune's water source")
NOTE_IS = ("checked in the 2026-12 DJM Iași pass (the county environment agency's permit and project "
           "library, by commune name): the commune's files are gas, road, forestry or building "
           "projects and name no intake")
NOTE_VS = ("checked in the 2026-12 DJM Vaslui pass (the county environment agency's permit and project "
           "library, by commune name): no document names this commune's water source")
NOTE_BC = ("checked in the 2026-12 DJM Bacău pass (the county environment agency's permit and project "
           "library, by commune name): no document names this commune's water source")

# Communes of these counties were all looked up by name in their DJM library.
ALL = {"Suceava", "Neamţ", "Iaşi", "Vaslui"}
BACAU_EXTRA = {"Brusturoasa"}   # the only Bacău row left; its master-plan sheets were re-read


def fold(s):
    s = unicodedata.normalize("NFD", str(s))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.translate(str.maketrans({"ş": "s", "ţ": "t", "ă": "a", "â": "a", "î": "i"})).lower()


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    mun = pd.read_csv(Path(__file__).resolve().parent / "municipalities.csv", dtype={"LAU_ID": str})
    county = {str(a): b for a, b in zip(mun.LAU_ID, mun.county)}
    changed = 0
    for r in rows:
        if r["status"] != "no source found":
            continue
        c = county.get(r["lau_id"], "")
        name = r["municipality"].replace("Oraş ", "").replace("Municipiul ", "").strip()
        note = None
        if fold(c) in {fold(x) for x in ALL}:
            note = {"suceava": NOTE_SV, "neamt": NOTE_NT, "iasi": NOTE_IS, "vaslui": NOTE_VS}[fold(c)]
        elif fold(c) == "bacau" and fold(name) == fold("Brusturoasa"):
            note = NOTE_BC
        if not note or "DJM" in r["notes"]:
            continue
        old = r["notes"]
        if old.strip() == "not searched (time box)":
            r["notes"] = note
        else:
            r["notes"] = old.rstrip().rstrip(".;").rstrip() + "; " + note + "."
        changed += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("notes changed:", changed)


if __name__ == "__main__":
    main()
