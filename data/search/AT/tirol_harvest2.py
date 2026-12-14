#!/usr/bin/env python3
"""Second Tirol harvest: every water-right plant of the municipalities still open.

The first harvest (``tirol_harvest.py``) only looked at the layer's
"Trink- oder Nutzwasserbauwerk" plants and at springs/wells whose *name*
contains "WVA".  That left 102 municipalities open, mostly small ones whose
supply plant is a deep well ("Grundwasserentnahme …") or a cooperative's
spring.  This pass reads every plant of an open municipality that can carry a
supply right:

    ANL_NAME contains WVA / Wasserversorgung / Wassergenossenschaft,
    or ANL_SUBTYPE is a groundwater abstraction ("Grundwasserentnahme" …),
    or the plant is a "Trink- oder Nutzwasserbauwerk" (reservoir, chamber).

Each plant's public extract names the water right it belongs to
("Teil von: VZ Dorf (3/469 WVA Kolsass)") and, for a well or spring, is the
intake itself.  Cached outside the repository; writes
``/tmp/opencode/tirol_harvest2.json`` in the same shape as the first harvest.

Usage:
    python tirol_harvest2.py --limit 20
    python tirol_harvest2.py --resume
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wis_crawl  # noqa: E402

LAYER = ("https://services3.arcgis.com/hG7UfxX49PQ8XkXh/arcgis/rest/services/"
         "Wasserinformationen/FeatureServer/0/query")
OUT = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "tirol_harvest2.json")
CACHE = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "wis_cache", "tirol")
BASE = wis_crawl.PROV["tirol"]["base"]
REM = os.path.join(HERE, "open_before_wis_pass.txt")

SUPPLY = re.compile(r"\bWVA\b|Wasserversorgung|Wassergenossenschaft", re.I)


def layer(where):
    out, off = [], 0
    while True:
        p = dict(where=where, outFields="ANL_ID,ANL_NAME,ANL_TYPE,ANL_SUBTYPE,GEMNR",
                 returnGeometry="false", f="json", resultOffset=off,
                 resultRecordCount=1000, orderByFields="OBJECTID")
        with urllib.request.urlopen(LAYER + "?" + urllib.parse.urlencode(p),
                                    timeout=120) as fh:
            d = json.load(fh)
        fs = d.get("features", [])
        out += [f["attributes"] for f in fs]
        if len(fs) < 1000:
            return out
        off += 1000


def rank(plant):
    n = plant.get("ANL_NAME") or ""
    st = plant.get("ANL_SUBTYPE") or ""
    r = 50
    if SUPPLY.search(n):
        r = 0
    elif st == "Grundwasserentnahme mit Schutzgebiet":
        r = 1
    elif plant.get("ANL_TYPE") == "Trink- oder Nutzwasserbauwerk":
        r = 2
    elif st.startswith("Grundwasserentnahme"):
        r = 3
    elif plant.get("ANL_TYPE") == "Quelle":
        r = 4
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--per-muni", type=int, default=12)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    rem = {}
    for line in open(REM):
        lid, name = line.rstrip("\n").split("\t")
        if lid.startswith("7"):
            rem[lid] = name

    state = {"munis": {}, "plants": {}}
    if args.resume and os.path.exists(OUT):
        state = json.load(open(OUT))

    where = ("ANL_NAME LIKE '%WVA%' OR ANL_NAME LIKE '%Wasserversorgung%' OR "
             "ANL_NAME LIKE '%Wassergenossenschaft%' OR "
             "ANL_SUBTYPE LIKE 'Grundwasserentnahme%' OR "
             "ANL_TYPE='Trink- oder Nutzwasserbauwerk'")
    plants = layer(where)
    bymuni = defaultdict(list)
    for p in plants:
        if p.get("GEMNR"):
            bymuni[p["GEMNR"]].append(p)

    todo = [g for g in sorted(bymuni) if g in rem and g not in state["munis"]]
    if args.limit:
        todo = todo[:args.limit]
    print("%d municipalities to do, %d plants in %d open Tyrolean ones"
          % (len(todo), sum(len(bymuni[g]) for g in todo), len(rem)), flush=True)

    def work(g):
        cands = sorted(bymuni[g], key=rank)[:args.per_muni]
        out = []
        for p in cands:
            page = wis_crawl.fetch(BASE, CACHE, p["ANL_ID"])
            if not page:
                out.append(dict(plan=p, error="fetch"))
                continue
            if "nicht in der Kategorie Wasserbuch" in page:
                out.append(dict(plan=p, error="not public"))
                continue
            f = wis_crawl.parse(page)
            f["anl_id"] = p["ANL_ID"]
            out.append(dict(plan=p, facts=f))
        return g, out

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for g, out in pool.map(work, todo):
            state["munis"][g] = rem[g]
            for o in out:
                if "facts" in o:
                    state["plants"][o["facts"]["anl_id"]] = o["facts"]
            json.dump(state, open(OUT, "w"), ensure_ascii=False, indent=1)
            print("%s %-28s %d plants" % (g, rem[g], len(out)), flush=True)

    print("done: %d municipalities, %d plant extracts"
          % (len(state["munis"]), len(state["plants"])))


if __name__ == "__main__":
    main()
