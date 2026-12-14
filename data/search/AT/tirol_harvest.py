#!/usr/bin/env python3
"""Harvest the public Tirol Wasserbuch extracts for municipalities still open in AT.csv.

The Tirol open-data layer "Wasserinformationen" (data.tiris / ArcGIS FeatureServer,
services3.arcgis.com/hG7UfxX49PQ8XkXh, layer 0) carries one point per water-right
plant with its ``ANL_ID``, ``ANL_TYPE``, ``ANL_SUBTYPE`` and the municipality
number ``GEMNR``.  The public extract of each plant
(``wis.tirol.gv.at/wisSrvPublic/wis/wbo_wb_auszug.aspx?ANL_ID=...&TYPE=S``) renders
the plant *and its intake plants* ("Teil von: VZ Halbeis (3/3115 WVA Vögelsberg)",
"Typ: Quelle ..."), so one extract names the springs or wells that feed a supply
network of the municipality.

This script only reads the register: it picks a few candidate plants per open
municipality from the layer (supply-named plants and reservoirs first), fetches
their extracts (cached outside the repository), and writes the parsed facts plus a
per-municipality candidate list to ``/tmp/opencode/tirol_harvest.json``.

Usage:
    python tirol_harvest.py --limit 40      # municipalities
    python tirol_harvest.py --resume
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
OUT = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "tirol_harvest.json")
CACHE = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "wis_cache", "tirol")
BASE = wis_crawl.PROV["tirol"]["base"]
REM = os.path.join(HERE, "open_before_wis_pass.txt")

SUPPLY = re.compile(r"(?<![BENWTS])WVA\b|Wasserversorgung|Wassergenossenschaft|"
                    r"\bWG\b|Gemeinde|Stadt|Hochbehälter|\bHB\b|\bUS\b", re.I)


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
    if re.search(r"(?<![BENWTS])WVA\b", n):
        r = 0
    elif "Wasserversorgung" in n or "Wassergenossenschaft" in n or "WG " in n:
        r = 1
    elif st in ("Behälter", "Quellsammelbehälter"):
        r = 2
    elif st == "Unterbrecherschatz" or st == "Unterbrecherschacht":
        r = 3
    elif "Hochbehälter" in n or n.startswith("HB "):
        r = 3
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--per-muni", type=int, default=4)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    rem = {}
    for line in open(REM):
        lid, name = line.rstrip("\n").split("\t")
        rem[lid] = name

    state = {"munis": {}, "plants": {}}
    if args.resume and os.path.exists(OUT):
        state = json.load(open(OUT))

    tw = layer("ANL_TYPE='Trink- oder Nutzwasserbauwerk'")
    src = layer("(ANL_TYPE='Quelle' OR ANL_TYPE='Grundwasseranlage') AND "
                "(ANL_NAME LIKE '%WVA%' OR ANL_NAME LIKE '%Wasserversorgung%')")
    bymuni = defaultdict(list)
    for p in tw + src:
        if p.get("GEMNR"):
            bymuni[p["GEMNR"]].append(p)

    todo = [g for g in sorted(bymuni) if g in rem and g.startswith("7")
            and g not in state["munis"]]
    if args.limit:
        todo = todo[:args.limit]
    print("%d municipalities to do, %d open Tirol ones"
          % (len(todo), sum(1 for g in rem if g.startswith("7"))), flush=True)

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
