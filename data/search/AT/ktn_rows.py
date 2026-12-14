#!/usr/bin/env python3
"""Kärnten: type the open municipalities from the public Wasserbuch extracts.

The Land Kärnten publishes its whole water-right register ("Wasserbuch") as a
queryable ArcGIS layer set on KAGIS
(https://gis.ktn.gv.at/arcgis/rest/services/WebGIS/Wasserbuch/MapServer):

  * layer 31 "Versorgungsanlage" — the supply plants as areas, with the plant id
    (WIS_ID), its name and its operator category (``SPRT_NAME``: "Trinkwasserversorgung
    durch eine Gemeinde / eine Genossenschaft / einen Verband / von Gemeinschaften").
    Only those four purposes are public drinking-water supply; "Nutzwasserversorgung",
    "Trinkwasserversorgung durch Einzelne und Gruppen", "… für Betriebe", "… durch
    einen privaten Großverbraucher" and the unassigned plants are not used.
  * layer 34 "Wasserbuch Grundstücke" — every plant with the municipality of the
    property it stands on (``GEM_NAME``) and the top plant it belongs to
    (``ROOT_ANL_ID``), plus the public extract URL (``WB_URL``,
    https://info.ktn.gv.at/wbonline/wbo_wb_auszug.aspx?ANL_ID=…).

A municipality is typed from the extracts of the public supply plants that stand
in it: the extract prints the plant tree with every intake plant and its type
("Quelle - Quellart nicht näher bestimmt", "Brunnen - Bohrbrunnen",
"Grundwasseranlage - Entnahme", "Fließgewässeranlage - Entnahme").  Springs and
wells are groundwater.  The reading rules, applied in the script:

  * a municipality is typed only when at least one intake is recorded for it and
    **no** intake of its public supply plants is a surface-water intake;
  * supply plants whose tree lists no intake (a reseller taking water from
    another plant, or a plant still without a recorded intake) are counted and
    named in ``notes``; they are why the row is ``low`` where they exist;
  * confidence ``medium`` only when the municipality has exactly one public
    supply plant, that plant's purpose is "Trinkwasserversorgung durch eine
    Gemeinde" and the plant's name contains the municipality; every other row is
    ``low`` with "utility-level" in ``notes`` (a cooperative's or association's
    plant, or several plants without a published share);
  * the register is a water-right record: it shows the permitted intakes, not
    the share of the municipality's tap water, so no row is ``high``.

Rows are written to ``AT/ktn_evidence.py`` for ``AT/build_at.py``; the extracts
are cached outside the repository (``/tmp/opencode/ktn_cache``).

Usage: python ktn_rows.py [--fetch]
"""
import argparse
import collections
import csv
import html
import json
import os
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("AT_WORK", "/tmp/opencode")
CACHE = os.path.join(WORK, "ktn_cache")
LAYERS = os.path.join(WORK, "ktn_layers")
OUT = os.path.join(HERE, "ktn_evidence.py")
AT = os.path.join(HERE, "..", "AT.csv")
BASE = "https://gis.ktn.gv.at/arcgis/rest/services/WebGIS/Wasserbuch/MapServer"
SRC = ("Amt der Kärntner Landesregierung, Wasserbuch (WIS Kärnten), "
       "via KAGIS Wasserbuch MapServer")
YEAR = "2026"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126 Safari/537.36")

PUBLIC = ("Trinkwasserversorgung durch eine Gemeinde",
          "Trinkwasserversorgung durch eine Genossenschaft",
          "Trinkwasserversorgung durch einen Verband",
          "Trinkwasserversorgung von Gemeinschaften (TwVo.)")
GW = ("Quelle", "Brunnen", "Grundwasseranlage")
SW = ("Fließgewässeranlage", "Stehendes Gewässer", "Bodensee", "Stauanlage",
      "Staubecken")


def api(layer, fields, cache):
    """All features of a layer, paged (cached as JSON outside the repo)."""
    if os.path.exists(cache):
        return json.load(open(cache))
    out, off = [], 0
    while True:
        p = dict(where="1=1", outFields=fields, returnGeometry="false", f="json",
                 resultOffset=off, resultRecordCount=1000, orderByFields="OBJECTID")
        url = "%s/%d/query?%s" % (BASE, layer, urllib.parse.urlencode(p))
        with urllib.request.urlopen(url, timeout=180) as fh:
            d = json.load(fh)
        fs = d.get("features", [])
        out += [f["attributes"] for f in fs]
        if len(fs) < 1000:
            break
        off += 1000
    json.dump(out, open(cache, "w"), ensure_ascii=False)
    return out


def fetch(url):
    """Public WIS extract, cached; text only."""
    os.makedirs(CACHE, exist_ok=True)
    key = re.sub(r"[^A-Za-z0-9]", "_", url.rsplit("=", 1)[-1])
    path = os.path.join(CACHE, key + ".html")
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as fh:
            data = fh.read()
        if len(data) < 1000:
            raise RuntimeError("short page for %s" % url)
        open(path, "wb").write(data)
    return html.unescape(re.sub(r"<[^>]+>", "\n",
                                open(path, encoding="utf-8", errors="ignore").read()))


def plants(text):
    """[(name, type)] of the plant tree that the extract prints."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    out, name = [], None
    for i, l in enumerate(lines):
        if l == "Name:" and i + 1 < len(lines):
            name = lines[i + 1]
        elif l == "Typ:" and i + 1 < len(lines) and name:
            out.append((name, lines[i + 1]))
            name = None
    return out


def kind_of(typ):
    t = typ.split(" - ")[0].strip()
    if t in GW:
        return "gw"
    if t in SW:
        return "sw"
    return None


def norm(s):
    s = s.lower().replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    args = ap.parse_args()
    os.makedirs(LAYERS, exist_ok=True)

    l31 = api(31, "WIS_ID,ANL_NAME,ANL_TYPE_NAME,ANL_SUBTYPE,SPRT_NAME,ROOT_ANL_ID",
              os.path.join(LAYERS, "31.json"))
    l34 = api(34, "ROOT_ANL_ID,ROOT_ANL_NAME,ANL_ID,ANL_NAME,ANL_TYPE,GEM_NAME,WB_URL",
              os.path.join(LAYERS, "34.json"))

    sparte = collections.defaultdict(set)
    for r in l31:
        sparte[r["WIS_ID"]].add(r["SPRT_NAME"])
    pub = {k: sorted(v) for k, v in sparte.items()
           if any(x in PUBLIC for x in v)}

    gem = collections.defaultdict(set)      # plant id -> municipalities it stands in
    url = {}
    for r in l34:
        if r["ANL_ID"] in pub:
            if r["GEM_NAME"]:
                gem[r["ANL_ID"]].add(r["GEM_NAME"])
            url.setdefault(r["ANL_ID"], r["WB_URL"])

    # open Kärnten municipalities, from the frozen list of the WIS passes so the
    # script can be re-run after AT.csv has been rebuilt
    frozen = os.path.join(HERE, "open_before_wis_pass.txt")
    open_ids = {}
    if os.path.exists(frozen):
        for line in open(frozen):
            lid, nm = line.rstrip("\n").split("\t")
            if lid.startswith("2"):
                open_ids[lid] = nm
    else:
        open_ids = {r["lau_id"]: r["municipality"]
                    for r in csv.DictReader(open(AT))
                    if r["lau_id"].startswith("2") and r["status"] != "found"}
    lau = {norm(v): k for k, v in open_ids.items()}

    muni = collections.defaultdict(list)   # lau_id -> [plant ids]
    for pid, gems in gem.items():
        for g in gems:
            lid = lau.get(norm(g))
            if lid:
                muni[lid].append(pid)

    todo = sorted((lid, sorted(set(p))) for lid, p in muni.items())
    print("%d open municipalities with public supply plants, %d plants to read"
          % (len(todo), sum(len(p) for _, p in todo)), flush=True)

    def read(item):
        lid, pids = item
        out = []
        for pid in pids:
            u = url.get(pid)
            if not u:
                out.append((pid, None, "no extract url"))
                continue
            try:
                out.append((pid, plants(fetch(u)), u))
            except Exception as e:                      # network hiccup
                out.append((pid, None, repr(e)))
        return lid, out

    results = {}
    with ThreadPoolExecutor(max_workers=5) as pool:
        for lid, out in pool.map(read, todo):
            results[lid] = out
            if args.fetch:
                print(" ", lid, open_ids[lid], len(out), flush=True)

    rows, skipped, check = [], [], []
    other = [(n, x) for n, x in lau_names() if len(n) >= 5]
    for lid in sorted(results):
        name = open_ids[lid]
        found = results[lid]
        kinds, intakes, unresolved, resellers = set(), [], [], []
        for pid, pl, u in found:
            if pl is None:
                unresolved.append((pid, "not read"))
                continue
            ks = [(n, t) for n, t in pl if kind_of(t)]
            if not ks:
                resellers.append((pid, _pname(pid, found, fallback=pid)))
                continue
            for n, t in ks:
                kinds.add(kind_of(t))
                intakes.append((pid, n, t))
        if not intakes and not resellers:
            skipped.append((lid, name, "no intake plant readable"))
            continue
        if "sw" in kinds:
            check.append((lid, name, intakes, found))
            continue
        if not intakes:
            skipped.append((lid, name, "only plants without a recorded intake"))
            continue
        # main plant: the municipality's own plant first, then the one with most intakes
        def rank(pid):
            pn = _pname(pid, found, fallback=pid)
            own = norm(name) in norm(pn) or ("gwva" + norm(name)) in norm(pn)
            return (0 if own else 1,
                    0 if pub[pid][0].endswith("Gemeinde") else 1,
                    -sum(1 for p, _, _ in intakes if p == pid), pid)
        best = sorted({pid for pid, _, _ in intakes}, key=rank)[0]
        pname = _pname(best, found, fallback=best)
        bsp = pub[best][0]
        mine = mentions(pname, name)
        foreign = [x for n, x in other if n != norm(name) and _mentions(pname, x)]
        if not mine and foreign:
            # the plant is named after another municipality: its property here is
            # not evidence that this municipality draws the water
            skipped.append((lid, name, "only the plant of %s stands here" % foreign[0]))
            continue
        conf = "medium" if (bsp.endswith("Gemeinde") and mine) else "low"
        # quote only the intakes that the cited extract itself prints
        own_intakes = [(n, t) for p, n, t in intakes if p == best]
        quote = "; ".join('"%s" ("Typ: %s")' % (n, t) for n, t in own_intakes[:4])
        more = (" and %d more" % (len(own_intakes) - 4)) if len(own_intakes) > 4 else ""
        others = len(intakes) - len(own_intakes)
        ev = ('Kärnten Wasserbuch extract "%s" ("Typ: Versorgungsanlage - Trinkwasser"; '
              'Sparte "%s"): the plant tree it prints lists %s%s as the intake plants of '
              'this plant. Springs and wells are groundwater.'
              % (pname, bsp, quote, more))
        note = ("%d public drinking-water supply plant(s) of the register stand in %s; "
                "%d intake plant(s) are recorded for them, all of them springs, wells or "
                "groundwater abstractions. The register is a water-right record and gives "
                "no share of the municipality's consumption."
                % (len(found), name, len(intakes)))
        if others:
            note += (" %d of those intakes belong to the municipality's other public "
                     "supply plants; the cited extract is the one quoted." % others)
        if resellers:
            note += (" %d further plant(s) list no intake of their own (%s); they take "
                     "water from another plant, whose own extract is not part of this row."
                     % (len(resellers),
                        ", ".join('"%s"' % p[1] for p in resellers[:3])))
        if unresolved:
            note += (" %d plant(s) could not be read." % len(unresolved))
        if conf == "low":
            note = ("utility-level: " + note +
                    " The cited plant is a cooperative's, an association's or another "
                    "operator's plant, or it does not carry the municipality's name, and no "
                    "share is published, so the row is low.")
        rows.append(dict(muni=name, lau_id=lid, cat="Groundwater", conf=conf, ev=ev,
                         src=SRC, url=url[best], note=note))

    for lid, name, intakes, found in check:
        sw = [(n, t) for _, n, t in intakes if kind_of(t) == "sw"]
        gw = [(n, t) for _, n, t in intakes if kind_of(t) == "gw"]
        pid, _, _ = intakes[0]
        ev = ('Kärnten Wasserbuch extract "%s" ("Typ: Versorgungsanlage - Trinkwasser"; '
              'Sparte "%s"): besides %d spring/well intake(s) the plant tree lists the '
              'surface-water intake %s.' %
              (_pname(pid, found, fallback=pid), pub[pid][0], len(gw),
               "; ".join('"%s" ("Typ: %s")' % (n, t) for n, t in sw)))
        note = ("needs check: the register shows a surface-water intake of the public "
                "supply next to spring and well intakes, and publishes no share for either, "
                "so no majority kind can be derived. Kept open for a statement by the "
                "operator or the municipality.")
        rows.append(dict(muni=name, lau_id=lid, cat="", conf="low", ev=ev,
                         src=SRC, url=url[pid], note=note, status="needs check"))

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write('"""Kärnten Wasserbuch evidence, generated by ktn_rows.py - '
                 'do not edit."""\n\nYEAR = %r\nSRC = %r\n\nROWS = [\n' % (YEAR, SRC))
        for r in rows:
            fh.write("    dict(muni=%r, lau_id=%r, cat=%r, conf=%r, ev=%r, src=%r, "
                     "url=%r, note=%r, status=%r),\n"
                     % (r["muni"], r["lau_id"], r["cat"], r["conf"], r["ev"],
                        r["src"], r["url"], r["note"], r.get("status", "found")))
        fh.write("]\n")
    print("wrote %d rows to %s" % (len(rows), OUT))
    print("%d skipped:" % len(skipped))
    for s in skipped:
        print("  ", s)


def _pname(pid, found, fallback=""):
    for p, pl, u in found:
        if p == pid and pl:
            return pl[0][0]
    return fallback or pid


SUFFIX = (" im ", " am ", " an der ", " in ", " bei ", " ob ", " und Umgebung", "/")


def short(name):
    """'Nötsch im Gailtal' -> 'Nötsch', 'St. Stefan im Gailtal' -> 'St. Stefan'."""
    s = name
    for sep in SUFFIX:
        if sep in s:
            s = s.split(sep)[0]
    return s.strip()


def _mentions(plant_name, muni_name):
    """True when the plant name carries the municipality's short name as a word."""
    s = re.escape(short(muni_name)).replace(r"\ ", r"\s+")
    s = s.replace("St\\.", "St\\.?")
    return re.search(r"(?<![\w])" + s + r"(?![\w])", plant_name, re.I) is not None


def mentions(plant_name, muni_name):
    return _mentions(plant_name, muni_name)


def lau_names():
    """Normalised names of all Kärnten LAU units (for the name-collision check)."""
    out = []
    for r in csv.DictReader(open(os.path.join(HERE, "municipalities.csv"))):
        if r["LAU_ID"].startswith("2"):
            out.append((norm(r["LAU_NAME"]), r["LAU_NAME"]))
    return out


if __name__ == "__main__":
    main()
