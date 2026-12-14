#!/usr/bin/env python3
"""Crawl the public Niederösterreich Wasserbuch plant extracts (WIS NÖ).

Every page https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=<id> is a public
water-right extract that hyperlinks all related plants under "bezieht Wasser
von" and "liefert Wasser an", so the register can be walked breadth-first from
one known plant id.

This script only *reads* the register: it follows the links, caches the pages
under /tmp/opencode/noe_cache (never committed) and writes the extracted facts
to ``noe_plants.json`` next to this file:

    anl_id, name, altname, typ, berechtigter, gewaesser, fed_by, delivers

Usage:
    python noe_crawl.py                 # breadth-first from the seeds, 4 workers
    python noe_crawl.py --limit 200     # stop after 200 plants
    python noe_crawl.py --no-fetch      # re-parse the cache only

The crawl is polite: four concurrent requests, one retry, and the whole page
(~0.5 MB) is cached so a re-run costs nothing.
"""
import argparse
import html as htmlmod
import json
import os
import re
import sys
import time
import urllib.error
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/tmp/opencode/noe_plants.json"   # derived facts, never committed
CACHE = "/tmp/opencode/noe_cache"
BASE = "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID="

SEEDS = [
    "N8911321R3",   # EVN Wasser, Nördliches Wienerfeld / Industrieviertel BL-1907
    "N1220465R3",   # EVN Wasser, An der Leitha BL-837
    "N232530R3",    # seed of the twelfth pass (EVN Wasser well field)
    "N7545094R3",   # WVA Langenzersdorf (EVN) KO-1385
    "N236160R3",    # Schutzgebiet / WVA Herzogenburg PL-2060
    "N1438094R3",   # WVA GWVV Ebenfurth-Pottendorf BN-2529
    "N18995404",    # WVA St. Valentin AM-2416
]

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")


def text_of(fragment):
    """Tags to readable text, one item per line (BR, </td>, </tr> break)."""
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", fragment)
    t = re.sub(r"(?i)<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", "\n", t)
    t = re.sub(r"(?i)</tr>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = htmlmod.unescape(t)
    t = t.replace("\xa0", " ")
    t = re.sub(r"[ \t\r]+", " ", t)
    lines = [ln.strip() for ln in t.split("\n")]
    return [ln for ln in lines if ln]


def table_block(page, table_id):
    """Inner HTML of <TABLE id="table_id">, by bracket counting."""
    m = re.search(r'(?is)<table[^>]*id="%s"[^>]*>' % re.escape(table_id), page)
    if not m:
        return ""
    start = m.end()
    depth = 1
    pos = start
    for tag in re.finditer(r"(?i)</?table\b", page[start:]):
        if tag.group(0).lower().startswith("</"):
            depth -= 1
        else:
            depth += 1
        pos = start + tag.end()
        if depth == 0:
            return page[start:pos]
    return page[start:]


def label_value(lines, label):
    """Value that follows a label line in a text dump."""
    for i, ln in enumerate(lines):
        if ln.rstrip(":").strip().lower() == label.lower():
            for nxt in lines[i + 1:i + 4]:
                if nxt and not nxt.endswith(":"):
                    return nxt
    return ""


def links(page, label):
    """(anl_id, title) pairs of the plant list under a label."""
    m = re.search(r'(?is)>%s</td>' % re.escape(label), page)
    if not m:
        return []
    chunk = page[m.end():m.end() + 60000]
    nxt = re.search(r'(?is)class="WISAuszugLabel"', chunk)
    if nxt:
        chunk = chunk[:nxt.start()]
    out = []
    for a in re.finditer(r'(?is)<a[^>]*href="[^"]*ANL_ID=([A-Za-z0-9]+)"[^>]*>(.*?)</a>',
                         chunk):
        out.append((a.group(1), re.sub(r"\s+", " ", text_of(a.group(2))[0]).strip()
                    if text_of(a.group(2)) else ""))
    return out


def parse(page):
    lines = text_of(page)
    gew = table_block(page, "tblRootAnlageGewaesser")
    gew_lines = [ln for ln in text_of(gew) if not ln.startswith("</")]
    # every sub-plant's "Gewässer" table belongs to the same extract
    sub_gew = []
    for m in re.finditer(r'(?is)id="[^"]*tblSubAnlageGewaesser"', page):
        start = m.start()
        sub_gew += [ln for ln in text_of(page[start:start + 4000])[:14]
                    if not ln.startswith("</")]
    gden = []
    for m in re.finditer(r"Gde:\s*(\d+)\s*\n\s*([^\n]+)", "\n".join(lines)):
        gden.append((m.group(1), m.group(2).strip()))
    return dict(
        name=label_value(lines, "Name"),
        altname=label_value(lines, "Alternativname"),
        typ=label_value(lines, "Typ"),
        berechtigter=label_value(lines, "Name und Anschrift der Personen des Wasserrechtes"),
        gewaesser=gew_lines,
        sub_gewaesser=sub_gew,
        gden=gden,
        fed_by=links(page, "bezieht Wasser von"),
        delivers=links(page, "liefert Wasser an"),
    )


def fetch(anl_id, tries=3):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, anl_id + ".html")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return open(path, encoding="utf-8", errors="replace").read()
    url = BASE + anl_id
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as fh:
                data = fh.read().decode("utf-8", "replace")
            if len(data) < 1000:
                raise ValueError("short page")
            open(path, "w", encoding="utf-8").write(data)
            return data
        except Exception as exc:  # noqa: BLE001
            print("  retry %s (%s): %s" % (anl_id, k + 1, exc), file=sys.stderr)
            time.sleep(2 + 3 * k)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seeds", default="")
    ap.add_argument("--no-fetch", action="store_true")
    args = ap.parse_args()

    seeds = [s for s in args.seeds.split(",") if s] or SEEDS
    facts = {}
    if os.path.exists(OUT):
        facts = json.load(open(OUT))
    queue = []
    seen = set(facts)          # everything already parsed
    queued = set()
    for anl_id, f in facts.items():
        for nid, _ in f.get("fed_by", []) + f.get("delivers", []):
            if nid not in seen and nid not in queued:
                queue.append(nid)
                queued.add(nid)
    for s in seeds:
        if s not in seen and s not in queued:
            queue.append(s)
            queued.add(s)
    fetched = 0
    t0 = time.time()

    while queue:
        batch = []
        while queue and len(batch) < args.workers:
            i = queue.pop(0)
            if i in seen:
                continue
            seen.add(i)
            batch.append(i)
        if not batch:
            break
        if args.limit and fetched >= args.limit:
            print("limit reached, %d still queued" % (len(queue) + len(batch)))
            break

        def work(anl_id):
            if args.no_fetch:
                path = os.path.join(CACHE, anl_id + ".html")
                return anl_id, (open(path, encoding="utf-8", errors="replace").read()
                                if os.path.exists(path) else None)
            return anl_id, fetch(anl_id)

        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(work, batch))
        for anl_id, page in results:
            fetched += 1
            if not page:
                facts[anl_id] = dict(error=True)
                continue
            f = parse(page)
            f["anl_id"] = anl_id
            facts[anl_id] = f
            for nid, _ in f["fed_by"] + f["delivers"]:
                if nid not in seen and nid not in queued:
                    queue.append(nid)
                    queued.add(nid)
        json.dump(facts, open(OUT, "w"), ensure_ascii=False, indent=1)
        print("%d plants, %d queued, %.0fs" % (len(facts), len(queue), time.time() - t0),
              flush=True)

    json.dump(facts, open(OUT, "w"), ensure_ascii=False, indent=1)
    ok = sum(1 for v in facts.values() if not v.get("error"))
    print("done: %d plants (%d parsed, %d failed), %d queued"
          % (len(facts), ok, len(facts) - ok, len(queue)))


if __name__ == "__main__":
    main()
