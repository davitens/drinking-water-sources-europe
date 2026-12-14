#!/usr/bin/env python3
"""Probe common water-page paths on Graubünden commune websites and print the origin sentences.

    python data/search/CH_GR/probe_paths.py [--only NAME ...]

The official site list (commune_sites.py) gives only the home page; most Bündner commune CMSs put the water page
under one of a few paths. For every commune it tries that list of paths and prints the sentences of the pages that
answer. Direct HTTP first, then the text reader r.jina.ai for hosts that refuse this machine. Discovery only: the
pages that end up in CH_GR.csv are re-opened and quoted by hand. Nothing is written to disk.
"""
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
SITES = Path("/tmp/opencode/ch_gr_sites.csv")
MUNI = Path(__file__).resolve().parent / "municipalities.csv"
PATHS = [
    "/betriebe/wasser/", "/betriebe/wasserversorgung/", "/gemeindebetriebe/wasserversorgung",
    "/verwaltung/wasserversorgung", "/wohnen/wasserversorgung", "/dienstleistungen/wasserversorgung",
    "/wasser", "/wasserversorgung", "/services/wasserversorgung",
    "/services/technische-betriebe/wasserversorgung", "/technische-betriebe/wasserversorgung",
    "/gemeinde/wasserversorgung", "/it/servizi/acquedotti", "/polo-tecnico/acqua-potabile",
    "/it/servizi/acqua-potabile", "/werkbetriebe/wasser", "/werke/wasser", "/gemeindewerke/wasser",
    "/de/gemeinde/wasserversorgung", "/leben-wohnen/wasserversorgung", "/umwelt/wasser",
    "/trinkwasser", "/trinkwasserqualitaet", "/wasserqualitaet", "/gemeinde/trinkwasser",
    "/betriebe/trinkwasser", "/umwelt/trinkwasser", "/werke/trinkwasser", "/dienstleistungen/wasser",
    "/gemeindebetriebe/wasser", "/technische-betriebe/wasser", "/werkdienst/wasser", "/bauamt/wasser",
    "/it/servizi/acqua", "/servizi/acquedotto", "/gemeinde/gemeindebetriebe/wasserversorgung",
    "/gemeindeverwaltung/wasserversorgung", "/verwaltung/werke/wasser", "/aktuell/trinkwasser",
    "/wasser-trinkwasser", "/infrastruktur/wasserversorgung", "/bau-und-umwelt/wasser",
]
KEYS = ("Grundwasser", "Quell", "Seewasser", "Trinkwasser", "Wasserfassung", "Brunnen", "Pumpwerk", "Fassung",
        "Bergquellen", "Herkunft", "stammt", "gewinnt", "gewonnen", "bezieht", "Quellwasser", "sorgente",
        "falda", "acqua potabile", "lago", "pozzo", "Prozent", "Anteil", "%")


def fetch(url, timeout=10):
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent": UA,
                                                      "Accept-Language": "de-CH,de;q=0.9,en;q=0.6"})
        if r.status_code < 400 and len(r.text) > 800:
            html = re.sub(r"<script.*?</script>|<style.*?</style>", " ", r.text, flags=re.S | re.I)
            t = re.sub(r"<[^>]+>", " ", html)
            return r.status_code, re.sub(r"\s+", " ", t), r.url, "direct"
    except Exception:  # noqa: BLE001
        pass
    return 0, "", url, ""


def sentences(t, n=8):
    out = []
    for m in re.finditer(r"[^.\n]{0,300}(?:%s)[^.\n]{0,300}\." % "|".join(re.escape(k) for k in KEYS), t):
        s = m.group(0).strip()
        if len(s) < 45 or s in out:
            continue
        out.append(s[:480])
        if len(out) >= n:
            break
    return out


def one(row):
    name, pop, site = row
    if not isinstance(site, str) or not site:
        return ""
    base = "https://" + site
    hits = []
    for p in PATHS:
        st, t, final, via = fetch(base + p)
        if st == 0:
            continue
        ss = sentences(t)
        if ss:
            hits.append(f"\n### {name} ({pop:.0f}) {final} [{via}]")
            hits.extend("    * " + s for s in ss)
    return "\n".join(hits)


def main():
    args = sys.argv[1:]
    only = args[args.index("--only") + 1:] if "--only" in args else []
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else 999
    m = pd.read_csv(MUNI, dtype=str)
    m["bfs"] = m["LAU_ID"].str[2:]
    m["pop"] = m["POP_2021"].astype(float)
    s = pd.read_csv(SITES, dtype=str)
    d = m.merge(s, on="bfs", how="left").sort_values("pop", ascending=False)
    if only:
        d = d[d["LAU_NAME"].isin(only) | d["name"].isin(only)]
    d = d.head(limit)
    rows = [(r.LAU_NAME, r.pop, r.site if isinstance(r.site, str) else "") for r in d.itertuples()]
    with ThreadPoolExecutor(max_workers=10) as ex:
        for txt in ex.map(one, rows):
            if txt:
                print(txt, flush=True)


if __name__ == "__main__":
    main()
