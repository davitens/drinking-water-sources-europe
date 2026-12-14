#!/usr/bin/env python3
"""Search units: the level at which drinking water is managed, when it is coarser than the map's LAU units.

    python data/search/build_units.py

Writes data/search/units/<CC>.csv with one row per LAU unit: unit_id, unit_name, unit_level, lau_id, lau_name,
pop_2021, plus the unit's total population (unit_pop). Agents search each unit once (see CONTRIBUTING.md, "Search
units") and expand_units.py copies the result to the unit's LAU units.

Portugal: LAU units are freguesias (code DDCCFF); water is run by the concelho (municipality, DDCC). Names of the
308 concelhos from Wikidata (property P6324, INE code), units/pt_concelhos_wikidata.tsv.

Greece: LAU units are local communities (code DDMMxxxx); water is run by the municipality (dimos, DDMM, usually through
its DEYA utility). Names of the 333 municipalities (Mount Athos included) from Wikidata (property P1116, ELSTAT
Kallikratis code), units/el_dimoi_wikidata.tsv.
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE / "units"


def portugal(lau):
    d = lau[lau["CNTR_CODE"] == "PT"].copy()
    names = pd.read_csv(OUT / "pt_concelhos_wikidata.tsv", sep="\t", dtype=str).set_index("code")["name"]
    d["unit_id"] = "PT-" + d["LAU_ID"].str[:4]
    d["unit_name"] = d["LAU_ID"].str[:4].map(names)
    d["unit_level"] = "concelho (município)"
    return d


def greece(lau):
    d = lau[lau["CNTR_CODE"] == "EL"].copy()
    names = pd.read_csv(OUT / "el_dimoi_wikidata.tsv", sep="\t", dtype=str).set_index("code")["name"]
    d["unit_id"] = "EL-" + d["LAU_ID"].str[:4]
    d["unit_name"] = d["LAU_ID"].str[:4].map(names)
    d["unit_level"] = "municipality (dimos)"
    return d


def main():
    lau = pd.read_csv(BASE / "lau_2021_list.csv", dtype={"LAU_ID": str})
    for cc, fn in {"PT": portugal, "EL": greece}.items():
        d = fn(lau)
        assert d["unit_name"].notna().all(), d.loc[d["unit_name"].isna(), "LAU_ID"].tolist()
        d = d.rename(columns={"LAU_ID": "lau_id", "LAU_NAME": "lau_name", "POP_2021": "pop_2021"})
        d["pop_2021"] = d["pop_2021"].fillna(0).astype(int)
        d["unit_pop"] = d.groupby("unit_id")["pop_2021"].transform("sum")
        d = d[["unit_id", "unit_name", "unit_level", "unit_pop", "lau_id", "lau_name", "pop_2021"]]
        d.to_csv(OUT / f"{cc}.csv", index=False)
        print(f"{cc}: {d['unit_id'].nunique()} units for {len(d)} LAU units")


if __name__ == "__main__":
    main()
