#!/usr/bin/env python3
"""Burgenland: type the open municipalities from the public Wasserbuch extracts.

The Land Burgenland publishes its water-right register ("Wasserbuch") in the
"Geodaten Burgenland" map
(https://giswebgis.bgld.gv.at/webgis/geodaten/map/GeoDatenBurgenland/Wasserbuch).
The map's own API — the same webgis-cloud platform as DORIS and the Salzburg OGD
viewer, signed with the public HMAC key the page hands to every browser — answers
the layer query ``wis@geodaten:versorgungsanlagen`` with every supply plant of the
province as a point: its name, its sub-type ("Trinkwasser"), its status and the
public extract URL ``https://wis.bgld.gv.at/WISOnline/wbo_wb_auszug.aspx?ANL_ID=…``.

The extract prints the plant tree with every intake and its type ("Quelle -
Quellart nicht näher bestimmt", "Brunnen - Bohrbrunnen", "Fließgewässeranlage -
Entnahme"), the operator category (``Sparte``: "Trinkwasserversorgung durch eine
Gemeinde / für eine Genossenschaft / für einen Verband / für Gemeinschaften") and
the municipality the plant stands in (``Lage: Gde``).  It is the same ASP.NET page
as the Niederösterreich, Salzburg, Tirol and Kärnten extracts.

Reading rules, applied in the script:

  * only plants whose ``Sparte`` is a public drinking-water supply (Gemeinde,
    Genossenschaft, Verband, Gemeinschaften) are read; "Trink-und
    Nutzwasserversorgung für betriebliche Versorgung", "… für Einzelne",
    "Löschwasserversorgung", "Bewässerung" and private holders are dropped;
  * springs, wells and groundwater abstractions are groundwater, a
    Fließgewässer-/Stehendes-Gewässer-/Stauanlagen-Entnahme is surface water;
  * a municipality is typed only when at least one intake is recorded for it and
    **no** intake of its public supply plants is a surface-water intake;
  * ``medium`` when the cited plant is the municipality's own (Sparte "… durch
    eine Gemeinde" and the plant carries the municipality's name), ``low`` with
    "utility-level" in ``notes`` otherwise;
  * the register is a water-right record: it shows the permitted intakes, not the
    share of the municipality's tap water, so no row is ``high``.

Rows are written to ``AT/bgld_evidence.py`` for ``AT/build_at.py``; the extracts
are cached outside the repository (``/tmp/opencode/bgld_cache``).

Usage: python bgld_rows.py [--fetch]
"""
import argparse
import collections
import csv
import html
import json
import os
import re
import unicodedata
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("AT_WORK", "/tmp/opencode")
CACHE = os.path.join(WORK, "bgld_cache")
LAYER = os.path.join(WORK, "bgld_versorgungsanlagen.json")
OUT = os.path.join(HERE, "bgld_evidence.py")
AT = os.path.join(HERE, "..", "AT.csv")
EXTRACT = "https://wis.bgld.gv.at/WISOnline/wbo_wb_auszug.aspx?ANL_ID=%s"
SRC = "Amt der Burgenländischen Landesregierung, Wasserbuch (WIS Burgenland), via Geodaten Burgenland"
YEAR = "2026"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126 Safari/537.36")

# The register's operator categories ("Sparte") are worded differently from the
# Kärnten ones: "Trinkwasserversorgung einer Gemeinde", "… einer Genossenschaft",
# "… eines Verbandes", "… für einen Verband", "… von Gemeinschaften".  A public
# drinking-water supply is a category that starts with "Trinkwasserversorgung" and
# names a Gemeinde, Genossenschaft, Verband or Gemeinschaften; the operational,
# single-user and private categories are excluded.
PUBLIC_WORDS = ("gemeinde", "genossenschaft", "verband", "gemeinschaft")
NOT_PUBLIC = ("nutzwasserversorgung", "einzelne", "betrieb", "privat",
              "großverbraucher", "grossverbraucher", "löschwasser", "loeschwasser",
              "bewässerung", "bewaesserung")


def is_public(sparte):
    s = (sparte or "").strip().lower()
    if not s.startswith("trinkwasserversorgung"):
        return False
    if any(x in s for x in NOT_PUBLIC):
        return False
    return any(x in s for x in PUBLIC_WORDS)
GW = ("Quelle", "Brunnen", "Grundwasseranlage")
SW = ("Fließgewässeranlage", "Stehendes Gewässer", "Bodensee", "Stauanlage",
      "Staubecken", "Oberflächenwasser")


def fetch(url, key=None, only_cached=False):
    os.makedirs(CACHE, exist_ok=True)
    key = key or re.sub(r"[^A-Za-z0-9]", "_", url.rsplit("=", 1)[-1])
    path = os.path.join(CACHE, key + ".html")
    if not os.path.exists(path):
        if only_cached:
            raise RuntimeError("not cached: %s" % url)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as fh:
            data = fh.read()
        if len(data) < 1000:
            raise RuntimeError("short page for %s" % url)
        open(path, "wb").write(data)
    raw = open(path, "rb").read()
    t = raw.decode("utf-8", "ignore")
    if "auszug" not in t.lower():
        t = raw.decode("latin-1", "ignore")
    return html.unescape(re.sub(r"<[^>]+>", "\n", t))


def parse(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    head = {"gde": []}
    tree, name, typ = [], None, None
    for i, l in enumerate(lines):
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if l == "Name:":
            name = nxt
        elif l == "Typ:":
            typ = nxt
            if name:
                tree.append((name, typ))
            name = None
        elif l == "Sparte:":
            head["sparte"] = nxt
        elif l == "Status:":
            head["status"] = nxt
        elif l.startswith("Gde:"):
            rest = l[4:].strip()
            if rest:                       # "Gde: 10306" on one line (Burgenland HTML)
                head["gde"].append((rest, lines[i + 1] if i + 1 < len(lines) else ""))
            else:
                head["gde"].append((nxt, lines[i + 2] if i + 2 < len(lines) else ""))
    if tree:
        head["name"], head["typ"] = tree[0]
        head["tree"] = tree[1:]
    else:
        head["tree"] = []
    return head


def kind_of(typ):
    t = typ.lower()
    # "Fließgewässeranlage - Einleitung" is a discharge into the watercourse, not an
    # abstraction: it types nothing.  Only an "Entnahme" is an intake.
    if "einleitung" in t or "ausleitung" in t:
        return None
    base = typ.split(" - ")[0].strip()
    if base in GW:
        return "gw"
    if base in SW:
        return "sw"
    return None


def norm(s):
    s = s.lower().replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)


def short(name):
    for sep in (" im ", " am ", " an der ", " in ", " bei ", " ob ", " und Umgebung", "/"):
        if sep in name:
            return name.split(sep)[0]
    return name.strip()


def mentions(plant, muni):
    s = re.escape(short(muni)).replace(r"\ ", r"\s+").replace("St\\.", "St\\.?")
    return re.search(r"(?<![\w])" + s + r"(?![\w])", plant, re.I) is not None


def open_munis(prefix):
    """Municipalities that were open when this pass started.

    The frozen list (``AT/open_before_pass19.txt``) lets the script be re-run after
    ``AT.csv`` has been rebuilt with its rows.
    """
    path = os.path.join(HERE, "open_before_pass19.txt")
    out = {}
    if os.path.exists(path):
        for line in open(path):
            lid, nm = line.rstrip("\n").split("\t")
            if lid.startswith(prefix):
                out[lid] = nm
        return out
    return {r["lau_id"]: r["municipality"] for r in csv.DictReader(open(AT))
            if r["lau_id"].startswith(prefix) and r["status"] != "found"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--only-cached", action="store_true")
    args = ap.parse_args()

    feats = json.load(open(LAYER))["features"]
    plants = []
    for f in feats:
        p = f["properties"]
        if p.get("Subtyp") != "Trinkwasser" or p.get("Status") != "besteht":
            continue
        m = re.search(r"ANL_ID=([A-Za-z0-9]+)", p.get("Wasserbuch") or "")
        if m:
            plants.append((m.group(1), p.get("Anlagenname") or ""))
    print("%d Trinkwasser plants in the register" % len(plants), flush=True)

    openb = open_munis("1")
    print("%d open Burgenland municipalities" % len(openb), flush=True)

    def read(item):
        pid, nm = item
        try:
            return pid, nm, parse(fetch(EXTRACT % pid, pid, args.only_cached))
        except Exception as e:
            return pid, nm, {"error": repr(e)}

    got = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        for pid, nm, p in pool.map(read, plants):
            got[pid] = p
            if args.fetch:
                print(" ", pid, p.get("name"), p.get("sparte"), p.get("gde"), flush=True)

    bymuni = collections.defaultdict(list)
    for pid, nm in plants:
        p = got[pid]
        if "error" in p or not p.get("sparte"):
            continue
        if not is_public(p["sparte"]):
            continue
        for g, gn in p["gde"]:
            if g in openb:
                bymuni[g].append((pid, p))
    print("%d open municipalities with a public supply plant" % len(bymuni), flush=True)

    out, skipped, check = [], [], []
    allnames = [(norm(v), v) for v in openb.values()]
    for lid in sorted(bymuni):
        name = openb[lid]
        pls = bymuni[lid]
        kinds, intakes, resell = set(), [], []
        for pid, p in pls:
            ks = [(n, t) for n, t in p["tree"] if kind_of(t)]
            if not ks:
                resell.append(p.get("name") or pid)
            for n, t in ks:
                kinds.add(kind_of(t))
                intakes.append((pid, n, t))
        if "sw" in kinds:
            check.append((lid, name, intakes))
            continue
        if not intakes:
            skipped.append((lid, name, "only plants without a recorded intake: %s"
                            % ", ".join(resell[:3])))
            continue

        def rank(pid):
            p = got[pid]
            own = mentions(p.get("name") or "", name)
            gemeinde = (p.get("sparte") or "").endswith("Gemeinde")
            return (0 if own else 1, 0 if gemeinde else 1,
                    -sum(1 for q, _, _ in intakes if q == pid), pid)

        best = sorted({pid for pid, _, _ in intakes}, key=rank)[0]
        p = got[best]
        mine = mentions(p.get("name") or "", name)
        foreign = [x for n, x in allnames
                   if n != norm(name) and mentions(p.get("name") or "", x)]
        if not mine and foreign:
            skipped.append((lid, name, "only the plant of %s stands here" % foreign[0]))
            continue
        conf = "medium" if ((p.get("sparte") or "").endswith("Gemeinde") and mine) else "low"
        own_intakes = [(n, t) for q, n, t in intakes if q == best]
        quote = "; ".join('"%s" ("Typ: %s")' % (n, t) for n, t in own_intakes[:4])
        more = (" and %d more" % (len(own_intakes) - 4)) if len(own_intakes) > 4 else ""
        ev = ('Burgenland Wasserbuch extract "%s" ("Typ: Versorgungsanlage - '
              'Trinkwasser"; Sparte "%s"): the plant tree it prints lists %s%s as the '
              'intake plants of the municipality\'s public drinking-water supply. '
              'Springs and wells are groundwater.'
              % (p.get("name"), p.get("sparte"), quote, more))
        note = ("%d public drinking-water supply plant(s) of the register stand in %s; "
                "%d intake plant(s) are recorded for them, all of them springs, wells or "
                "groundwater abstractions. The register is a water-right record and gives "
                "no share of the municipality's consumption."
                % (len(pls), name, len(intakes)))
        if resell:
            note += (" %d further plant(s) list no intake of their own (%s)."
                     % (len(resell), ", ".join('"%s"' % q for q in resell[:3])))
        if conf == "low":
            note = ("utility-level: " + note +
                    " The cited plant is a cooperative's or association's plant, or it "
                    "does not carry the municipality's name, and no share is published, "
                    "so the row is low.")
        out.append(dict(muni=name, lau_id=lid, cat="Groundwater", conf=conf, ev=ev,
                        src=SRC, url=EXTRACT % best, note=note, status="found"))

    for lid, name, intakes in check:
        sw = [(n, t) for _, n, t in intakes if kind_of(t) == "sw"]
        gw = [(n, t) for _, n, t in intakes if kind_of(t) == "gw"]
        pid = intakes[0][0]
        p = got[pid]
        ev = ('Burgenland Wasserbuch extract "%s" (Sparte "%s"): besides %d '
              'spring/well intake(s) the plant tree lists the surface-water intake %s.'
              % (p.get("name"), p.get("sparte"), len(gw),
                 "; ".join('"%s" ("Typ: %s")' % (n, t) for n, t in sw)))
        out.append(dict(muni=name, lau_id=lid, cat="", conf="low", ev=ev, src=SRC,
                        url=EXTRACT % pid, status="needs check",
                        note=("needs check: the register shows a surface-water intake of "
                              "the public supply beside spring and well intakes and "
                              "publishes no share for either, so no majority kind can be "
                              "derived.")))

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write('"""Burgenland Wasserbuch evidence, generated by bgld_rows.py - '
                 'do not edit."""\n\nYEAR = %r\nSRC = %r\n\nROWS = [\n' % (YEAR, SRC))
        for r in out:
            fh.write("    dict(muni=%r, lau_id=%r, cat=%r, conf=%r, ev=%r, src=%r, "
                     "url=%r, note=%r, status=%r),\n"
                     % (r["muni"], r["lau_id"], r["cat"], r["conf"], r["ev"],
                        r["src"], r["url"], r["note"], r.get("status", "found")))
        fh.write("]\n")
    print("wrote %d rows to %s" % (len(out), OUT))
    print("%d skipped" % len(skipped))
    for s in skipped:
        print("  ", s)


if __name__ == "__main__":
    main()
