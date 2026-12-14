#!/usr/bin/env python3
"""Crawl the public water-right extracts (Wasserbuch-Auszug) of a provincial WIS.

The sixteenth pass found that the Salzburg, Tirol and Steiermark registers serve
the same public ASP.NET extract as Niederösterreich
(``wbo_wb_auszug.aspx?ANL_ID=<id>``, Tirol needs ``&TYPE=S``), and that each
page hyperlinks every plant of its "Baum" plus the plants it "bezieht Wasser
von" / "liefert Wasser an". So the register can be walked breadth-first from a
known plant id, exactly as ``noe_crawl.py`` does for Niederösterreich.

This script only reads the register. Pages are cached outside the repository
(``/tmp/opencode/wis_cache/<prov>``) and never committed; the extracted facts go
to ``/tmp/opencode/wis_<prov>.json``:

    anl_id, name, typ, sparte, gden, gewaesser, sub[], fed_by, delivers, tree

where ``sub`` holds the plants shown inline on the page (name, id, typ, sparte,
gde, gewaesser) -- the Salzburg pages put the wells and springs of a supply
plant there.

Usage:
    python wis_crawl.py salzburg --seeds A3581875 --limit 400
    python wis_crawl.py tirol --seeds T20698562R3
    python wis_crawl.py salzburg --no-fetch        # re-parse the cache only
"""
import argparse
import html as htmlmod
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

OUTDIR = os.environ.get("AT_WORK", "/tmp/opencode")
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")

PROV = {
    "salzburg": dict(
        base="https://service.salzburg.gv.at/wisonline/wbo_wb_auszug.aspx?ANL_ID=%s",
        seeds=["A3581875"]),
    "tirol": dict(
        base="https://wis.tirol.gv.at/wisSrvPublic/wis/wbo_wb_auszug.aspx?ANL_ID=%s&TYPE=S",
        seeds=[]),
    "steiermark": dict(
        base="https://wis.stmk.gv.at/wisonlineext/wbo_wb_auszug.aspx?ANL_ID=%s",
        seeds=["M10596602"]),
    "noe": dict(
        base="https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=%s",
        seeds=[]),
}


def text_of(fragment):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", fragment)
    t = re.sub(r"(?i)<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", "\n", t)
    t = re.sub(r"(?i)</tr>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = htmlmod.unescape(t)
    t = t.replace("\xa0", " ")
    t = re.sub(r"[ \t\r]+", " ", t)
    return [ln.strip() for ln in t.split("\n") if ln.strip()]


def table_by_id(page, table_id):
    """Inner HTML of the first table whose id ends with table_id."""
    m = re.search(r'(?is)<table[^>]*id="[^"]*%s"' % re.escape(table_id), page)
    if not m:
        return ""
    start = page.index(">", m.end()) + 1
    depth = 1
    for tag in re.finditer(r"(?i)</?table\b", page[start:]):
        depth += -1 if tag.group(0).lower().startswith("</") else 1
        if depth == 0:
            return page[start:start + tag.start()]
    return page[start:]


def tline(page, table_id):
    lines = text_of(table_by_id(page, table_id))
    for ln in lines:
        if not ln.endswith(":"):
            return ln
    return ""


def label_value(lines, label):
    for i, ln in enumerate(lines):
        if ln.rstrip(":").strip().lower() == label.lower():
            for nxt in lines[i + 1:i + 5]:
                if nxt and not nxt.endswith(":"):
                    return nxt
    return ""


def gde_of(fragment):
    """(Gde code, Gde name) of a 'Lage' block, first one only."""
    m = re.search(r"Gde:\s*(\d{5})\s*\n\s*([^\n]+)", "\n".join(text_of(fragment)))
    return (m.group(1), m.group(2).strip()) if m else ("", "")


def links(page, label):
    m = re.search(r'(?is)>\s*%s\s*</td>' % re.escape(label), page)
    if not m:
        return []
    chunk = page[m.end():m.end() + 80000]
    nxt = re.search(r'(?is)class="WISAuszugLabel', chunk)
    if nxt:
        chunk = chunk[:nxt.start()]
    out = []
    for a in re.finditer(r'(?is)<a[^>]*ANL_ID=([A-Za-z0-9]+)[^>]*>(.*?)</a>', chunk):
        txt = text_of(a.group(2))
        out.append((a.group(1), txt[0] if txt else ""))
    return out


def parse_sub(block):
    lines = text_of(block)
    name = ""
    m = re.search(r'(?is)FONT-SIZE:\s*larger">([^<]+)<', block)
    if m:
        name = re.sub(r"\s+", " ", htmlmod.unescape(m.group(1))).strip()
    m = re.search(r"<a name='([A-Za-z0-9]+)'", block)
    sid = m.group(1) if m else tline(block, "tblSubAnlagenID")
    gde, gdename = gde_of(table_by_id(block, "tblSubAnlageLage"))
    gew = text_of(table_by_id(block, "tblSubAnlageGewaesser"))
    return dict(id=sid, name=name, typ=tline(block, "tblSubAnlageType"),
                sparte=tline(block, "tblSubAnlageSparte"),
                gde=gde, gdename=gdename,
                gewaesser=[g for g in gew if not g.startswith("</")],
                name_guess=label_value(lines, "Name"))


def parse(page):
    lines = text_of(page)
    root_gew = text_of(table_by_id(page, "tblRootAnlageGewaesser"))
    root_gew = [g for g in root_gew if not g.startswith("</")]
    parts = re.split(r'(?is)(?=<table[^>]*id="tblSubAnlage")', page)
    subs = []
    for p in parts[1:]:
        s = parse_sub(p)
        if s["name"] or s["id"]:
            subs.append(s)
    if not root_gew:
        for s in subs:
            root_gew += [g for g in s["gewaesser"] if g not in root_gew]
    gde, gdename = gde_of(page)
    tree = []
    for m in re.finditer(r'(?is)<a[^>]*href="[^"]*ANL_ID=([A-Za-z0-9]+)[^"]*"[^>]*>(.*?)</a>', page):
        t = text_of(m.group(2))
        tree.append((m.group(1), t[0] if t else ""))
    return dict(
        name=label_value(lines, "Name"),
        altname=label_value(lines, "Alternativname"),
        typ=label_value(lines, "Typ"),
        teil_von=label_value(lines, "Teil von"),
        kategorie=label_value(lines, "Kategorie"),
        urkunden=text_of(table_by_id(page, "tblRootWRUrkunden"))[:10]
        or text_of(table_by_id(page, "tblSubWRUrkunden"))[:10],
        sparte=label_value(lines, "Sparte"),
        berechtigter=label_value(lines, "Name und Anschrift der Personen des Wasserrechtes"),
        gde=gde, gdename=gdename,
        gewaesser=root_gew,
        sub=subs,
        fed_by=links(page, "bezieht Wasser von"),
        delivers=links(page, "liefert Wasser an"),
        tree=tree,
    )


def fetch(base, cache, anl_id, tries=3):
    os.makedirs(cache, exist_ok=True)
    path = os.path.join(cache, anl_id + ".html")
    if os.path.exists(path) and os.path.getsize(path) > 800:
        return open(path, encoding="utf-8", errors="replace").read()
    url = base % anl_id
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as fh:
                data = fh.read().decode("utf-8", "replace")
            if len(data) < 800:
                raise ValueError("short page")
            open(path, "w", encoding="utf-8").write(data)
            return data
        except Exception as exc:  # noqa: BLE001
            print("  retry %s (%s): %s" % (anl_id, k + 1, exc), file=sys.stderr)
            time.sleep(2 + 3 * k)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("province", choices=sorted(PROV))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seeds", default="")
    ap.add_argument("--fresh", action="store_true", help="ignore the saved json")
    ap.add_argument("--no-fetch", action="store_true")
    args = ap.parse_args()
    conf = PROV[args.province]
    out = os.path.join(OUTDIR, "wis_%s.json" % args.province)
    cache = os.path.join(OUTDIR, "wis_cache", args.province)

    facts = {}
    if os.path.exists(out) and not args.fresh and not args.no_fetch:
        facts = json.load(open(out))
    seeds = [s for s in args.seeds.split(",") if s] or conf["seeds"]
    if args.no_fetch and os.path.isdir(cache):
        seeds = sorted(f[:-5] for f in os.listdir(cache) if f.endswith(".html"))
    seen = set(facts)
    queue, queued = [], set()
    for anl_id, f in facts.items():
        for nid, _ in (f.get("fed_by", []) + f.get("delivers", [])
                       + f.get("tree", [])):
            if nid not in seen and nid not in queued:
                queue.append(nid)
                queued.add(nid)
    for s in seeds:
        if s not in seen and s not in queued:
            queue.append(s)
            queued.add(s)

    fetched, t0 = 0, time.time()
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
            print("limit reached, %d queued" % len(queue))
            break

        def work(anl_id):
            if args.no_fetch:
                p = os.path.join(cache, anl_id + ".html")
                return anl_id, (open(p, encoding="utf-8", errors="replace").read()
                                if os.path.exists(p) else None)
            return anl_id, fetch(conf["base"], cache, anl_id)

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
            for nid, _ in f["fed_by"] + f["delivers"] + f["tree"]:
                if nid not in seen and nid not in queued:
                    queue.append(nid)
                    queued.add(nid)
        json.dump(facts, open(out, "w"), ensure_ascii=False, indent=1)
        print("%d plants, %d queued, %.0fs" % (len(facts), len(queue),
                                               time.time() - t0), flush=True)

    json.dump(facts, open(out, "w"), ensure_ascii=False, indent=1)
    ok = sum(1 for v in facts.values() if not v.get("error"))
    print("done: %d plants (%d parsed, %d failed)" % (len(facts), ok,
                                                      len(facts) - ok))


if __name__ == "__main__":
    main()
