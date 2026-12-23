#!/usr/bin/env python3
"""Read-only validation of the search files in data/search/.

    python data/search/validate_countries.py              # every <CC>.csv and <CC>_<REGION>.csv
    python data/search/validate_countries.py PT_PT11 MK   # only these
    python data/search/validate_countries.py --require-leads PT_PT11   # also require <CC>/leads.md (pull requests)

It does not modify any file. It checks schema, uniqueness, allowed values, that found rows have evidence and a URL,
that lau_id exists in the GISCO LAU 2021 list (lau_2021_list.csv) for countries that have LAU units, and, when a
municipality list was saved in <STEM>/municipalities.csv (or <CC>/municipalities.csv), that every listed unit has a row.
With --require-leads it also checks the country's leads file, <CC>/leads.md (CONTRIBUTING.md, "Leads first"): a
Markdown table with the columns Lead | URL | Checked | Verdict | What it gives, at least 5 checked leads, each with an
http URL and an allowed verdict. The water_body columns (optional for older files) are checked: same number of
items, decimal degrees inside Europe. If <CC>/reuse.csv exists (CONTRIBUTING.md, "Reuse terms") its columns and reuse
values are checked; source names of found and needs-check rows missing from it are listed as a warning only.
Exit code 1 if anything is wrong.
"""
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
COLS = [
    "country", "lau_id", "municipality", "population", "current_category",
    "current_value_type", "found_category", "confidence", "evidence",
    "source_name", "source_url", "year", "status", "notes",
]
WATER = ["water_body", "water_body_lat", "water_body_lon"]   # added 2026-12-10; files without them still pass
CATEGORIES = {"", "Groundwater", "Surface water", "Mixed", "Bank filtration", "Desalinated seawater"}
STATUS = {"found", "needs check", "no source found"}
CONFIDENCE = {"", "high", "medium", "low"}

REUSE_COLS = ["source_name", "terms_url", "reuse", "licence", "quote", "checked", "notes"]
REUSE = {"allowed", "allowed with conditions", "not allowed", "not stated", "not checked"}
VERDICTS = {"usable", "partial", "login", "no source type", "wrong level", "unreachable", "not checked"}
args = sys.argv[1:]
require_leads = "--require-leads" in args
args = [a for a in args if a != "--require-leads"]
stems = args or sorted(p.stem for p in [*BASE.glob("??.csv"), *BASE.glob("??_*.csv")])
lau = pd.read_csv(BASE / "lau_2021_list.csv", dtype=str)
lau["CNTR_CODE"] = lau["CNTR_CODE"].replace({"EL": "GR"})
ok = True


def bad(msg, rows=None):
    global ok
    ok = False
    print("ERROR", msg)
    if rows is not None and len(rows):
        print(rows.head(10).to_string(index=False))


def check_water(d):
    surf = d["status"].eq("found") & d["found_category"].isin(["Surface water", "Bank filtration", "Mixed"])
    named = surf & d["water_body"].str.strip().ne("")
    print(f"\nsurface-water, bank-filtration or mixed found rows: {surf.sum()} | water body named: {named.sum()} "
          f"| with coordinates: {(surf & d['water_body_lat'].ne('')).sum()}")
    for i, r in d[(d["water_body_lat"] != "") | (d["water_body_lon"] != "")].iterrows():
        try:
            lat = [float(x) for x in r["water_body_lat"].split(";")]
            lon = [float(x) for x in r["water_body_lon"].split(";")]
        except ValueError:
            bad(f"water_body_lat/lon must be decimal degrees separated by '; ' ({r['lau_id']})")
            continue
        names = [x for x in r["water_body"].split(";") if x.strip()]
        if len(lat) != len(lon) or len(lat) != len(names):
            bad(f"water_body, water_body_lat and water_body_lon need the same number of '; '-separated items "
                f"({r['lau_id']})")
        elif not all(27 <= a <= 72 for a in lat) or not all(-32 <= o <= 45 for o in lon):
            bad(f"water_body coordinates outside Europe (lat 27..72, lon -32..45; lat first) ({r['lau_id']})")


def check_reuse(cc, d):
    path = BASE / cc / "reuse.csv"
    used = d.loc[d["status"].isin(["found", "needs check"]), "source_name"].str.strip()
    used = used[used != ""]
    if not path.exists():
        print(f"\nWARNING no {path.relative_to(BASE)}: record the reuse terms of the {used.nunique()} sources used "
              "(CONTRIBUTING.md, 'Reuse terms')")
        return
    r = pd.read_csv(path, dtype=str).fillna("")
    if list(r.columns) != REUSE_COLS:
        bad(f"{path.relative_to(BASE)} header must be exactly: {','.join(REUSE_COLS)}")
        return
    if not set(r["reuse"]) <= REUSE:
        bad(f"reuse values outside {sorted(REUSE)}: {sorted(set(r['reuse']) - REUSE)}")
    names = set(r["source_name"].str.strip())
    missing = sorted(set(used) - names)
    rows = d[d["status"].eq("found")].merge(r[["source_name", "reuse"]].drop_duplicates("source_name"),
                                            on="source_name", how="left")
    print(f"\nreuse terms of found rows:\n" + rows["reuse"].fillna("(not in reuse.csv)").value_counts().to_string())
    if missing:
        print(f"WARNING {len(missing)} source names not in {path.relative_to(BASE)}, first: {missing[:10]}")


for stem in stems:
    path = BASE / f"{stem}.csv"
    print(f"\n=== {stem} ===")
    if not path.exists():
        bad(f"missing: {path}")
        continue
    d = pd.read_csv(path, dtype=str).fillna("")
    print(f"rows: {len(d)} | unique lau_id: {d['lau_id'].nunique() if 'lau_id' in d else 0}")

    if list(d.columns) not in (COLS, COLS + WATER):
        bad(f"header must be exactly: {','.join(COLS + WATER)}")
        continue
    if list(d.columns) == COLS:
        print("WARNING old header: add the columns water_body,water_body_lat,water_body_lon (CONTRIBUTING.md, "
              "'Surface water: name the water body')")
    else:
        check_water(d)
    cc = {"EL": "GR"}.get(stem[:2], stem[:2])   # Greek files may be named EL_..., rows use GR
    if set(d["country"].replace({"EL": "GR"})) != {cc}:
        bad(f"country column must be {cc} everywhere, found {sorted(set(d['country']))}")
    bad("duplicate lau_id", d[d["lau_id"].duplicated(keep=False)][["lau_id", "municipality"]]) \
        if d["lau_id"].duplicated().any() else None
    for col, allowed in [("found_category", CATEGORIES), ("status", STATUS), ("confidence", CONFIDENCE)]:
        print(f"\n{col}:\n" + d[col].replace("", "(blank)").value_counts().to_string())
        if not set(d[col]) <= allowed:
            bad(f"{col} has values outside {sorted(allowed)}: {sorted(set(d[col]) - allowed)}")

    f = d[d["status"] == "found"]
    miss = f[(f["source_url"] == "") | (f["evidence"] == "") | (f["found_category"] == "")]
    if len(miss):
        bad("found rows without category, evidence or URL", miss[["lau_id", "municipality"]])
    nohttp = d[(d["source_url"] != "") & ~d["source_url"].str.startswith("http")]
    if len(nohttp):
        bad("source_url must start with http", nohttp[["lau_id", "source_url"]])
    cat_not_found = d[(d["status"] != "found") & (d["found_category"] != "")]
    if len(cat_not_found):
        print(f"note: {len(cat_not_found)} rows have a category but status is not 'found' (ignored by the merge)")

    pop = pd.to_numeric(d["population"], errors="coerce").fillna(0)
    share = pop[d["status"] == "found"].sum() / pop.sum() if pop.sum() else float("nan")
    print("\nsourced population: no populations in the file" if share != share else
          f"\nsourced population (status found): {share:.0%} of the file's population (target about 80%)")

    known = set(lau.loc[lau["CNTR_CODE"] == cc, "LAU_ID"])
    if known:
        unknown = d[~d["lau_id"].isin(known)]
        if len(unknown):
            bad("lau_id not in lau_2021_list.csv (check leading zeros)", unknown[["lau_id", "municipality"]])

    check_reuse(cc, d)

    lst = next((p for p in [BASE / stem / "municipalities.csv", BASE / cc / "municipalities.csv"] if p.exists()), None)
    if lst:
        m = pd.read_csv(lst, dtype=str).fillna("")
        idcol = next((c for c in ["lau_id", "LAU_ID"] if c in m.columns), m.columns[0])
        expected, actual = set(m[idcol]), set(d["lau_id"])
        print(f"\nlist {lst.relative_to(BASE)}: {len(expected)} | covered: {len(expected & actual)} "
              f"| missing: {len(expected - actual)} | extra: {len(actual - expected)}")
        if expected - actual and stem == lst.parent.name:
            bad(f"municipalities in the list without a row, first: {sorted(expected - actual)[:10]}")
    else:
        print(f"\n(no municipality list at {stem}/municipalities.csv)")

def check_leads(cc):
    path = BASE / cc / "leads.md"
    print(f"\n=== leads {path.relative_to(BASE)} ===")
    if not path.exists():
        bad(f"missing {path.relative_to(BASE)}: list the datasets you checked before searching per municipality "
            "(CONTRIBUTING.md, 'Leads first')")
        return
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip().startswith("|") and not set(line.strip()) <= set("|-: ")]
    if not rows or [c.lower() for c in rows[0][:5]] != ["lead", "url", "checked", "verdict", "what it gives"]:
        bad("leads table header must be: | Lead | URL | Checked | Verdict | What it gives |")
        return
    rows = [r for r in rows[1:] if [c.lower() for c in r[:5]] != [c.lower() for c in rows[0][:5]]]  # repeated headers
    for r in rows:
        if len(r) < 5:
            bad(f"leads row with fewer than 5 columns: {r}")
        elif r[3] not in VERDICTS:
            bad(f"leads verdict '{r[3]}' not in {sorted(VERDICTS)} ({r[0]})")
        elif not r[1].startswith("http"):
            bad(f"leads URL must start with http ({r[0]})")
    checked = [r for r in rows if len(r) >= 5 and r[3] in VERDICTS - {"not checked"}]
    print(f"leads: {len(rows)} | checked: {len(checked)} | usable or partial: "
          f"{sum(r[3] in ('usable', 'partial') for r in checked)}")
    if len(checked) < 5:
        bad(f"only {len(checked)} checked leads; check at least 5 before searching per municipality")


WB_COLS = ["country", "lau_id", "table", "water_body", "intake", "water_body_lat", "water_body_lon", "quote",
           "source_url", "checked"]


def check_water_body_files():
    """data/search/water_bodies/<CC>.csv (CONTRIBUTING.md, "Water-body pull requests")."""
    tables = {f.name for f in (BASE.parent).glob("places_*_communes.csv")}
    for path in sorted((BASE / "water_bodies").glob("*.csv")):
        print(f"\n=== water bodies {path.relative_to(BASE)} ===")
        w = pd.read_csv(path, dtype=str).fillna("")
        if list(w.columns) != WB_COLS:
            bad(f"header must be exactly: {','.join(WB_COLS)}")
            continue
        cc = path.stem[:2]
        if set(w["country"].replace({"EL": "GR"})) - {{"EL": "GR"}.get(cc, cc)}:
            bad(f"country column must be {cc} everywhere")
        if w.duplicated(["lau_id", "table"]).any():
            bad("duplicate lau_id + table", w[w.duplicated(["lau_id", "table"], keep=False)][["lau_id", "table"]])
        if not set(w["table"]) <= tables:
            bad(f"table must be one of the map's tables (the `table` column of data/water_body_gaps.csv): "
                f"{sorted(set(w['table']) - tables)}")
        empty = w[(w["water_body"].str.strip() == "") & (w["intake"].str.strip() == "")]
        if len(empty):
            bad("rows with neither water_body nor intake", empty[["lau_id"]])
        noev = w[(w["quote"].str.strip() == "") | ~w["source_url"].str.startswith("http")]
        if len(noev):
            bad("every row needs the source's own words in quote and an http source_url", noev[["lau_id"]])
        cl = lau.loc[lau["CNTR_CODE"] == {"EL": "GR"}.get(cc, cc), "LAU_ID"]
        if len(cl) and not w["lau_id"].isin(set(cl)).all():
            bad("lau_id not in lau_2021_list.csv", w.loc[~w["lau_id"].isin(set(cl)), ["lau_id"]])
        check_water(w.assign(status="found", found_category="Surface water"))
        print(f"rows: {len(w)} | water body named: {(w['water_body'] != '').sum()}")


check_water_body_files()

if require_leads:
    for cc in sorted({s[:2] for s in stems}):
        check_leads(cc)

print("\nALL OK" if ok else "\nPROBLEMS FOUND")
sys.exit(0 if ok else 1)
