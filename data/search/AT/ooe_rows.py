#!/usr/bin/env python3
"""Oberösterreich: type the open municipalities from the public Wasserbuch extracts.

The Land Oberösterreich publishes its water-right register ("Wasserbuch") in DORIS
as a webgis-cloud map ("Wasser\\Anlagen Wasserbuch", layer 3, and "Anlage\\
Trinkwasseranlagen (Wasserbuch)", layer 30).  The map's own API (signed with the
public HMAC key that the viewer page hands to every browser) answers a query per
layer and returns every plant as a point with its name, its WIS id and the
``Wasserbuch-Auszug`` link; the query result is capped at 20 000 sub-plants, which
is the first slice of the layer.

Every plant has a public extract,
``https://e-gov.ooe.gv.at/wiswb2/wbo_wb_auszug.aspx?ANL_ID=…``, which prints:

  * ``Typ: Versorgungsanlage - Trinkwasser`` and ``Postzahl / Rechtsstatus``,
  * the holder of the water right (``Name und Anschrift der Personen des
    Wasserrechtes`` — "Stadtgemeinde Altheim", "Wassergenossenschaft Bad
    Leonfelden", or a private person),
  * ``Lage: Bez / Gde / KG`` — the municipality (5-digit Gemeindekennzahl) the
    plant stands in,
  * the plant tree: every intake plant with its type ("Quelle - Spaltquelle
    (Kluftquelle)", "Brunnen - Bohrbrunnen", "Speicher, Trinkwasserbauwerk -
    Quellsammerschacht", …).

Reading rules, applied here and not by eye:

  * only plants of the type "Versorgungsanlage - Trinkwasser" are read;
  * the plant must stand in the municipality it types (``Lage: Gde`` equals the
    LAU id), and its holder must be a public drinking-water supply — a Gemeinde,
    Stadtgemeinde, Marktgemeinde, a Wassergenossenschaft, a Wasserverband or the
    municipality's Stadtwerke.  Private persons, businesses and hotels are dropped
    (the same operator check as in the Tirol and Kärnten passes);
  * springs (Quelle, Quellschacht, Quellsammelschacht, …) and wells (Bohrbrunnen,
    Schachtbrunnen, Schlagbrunnen, …) and Grundwasseranlagen are groundwater; a
    Fließgewässer-, See-, Teich- or Stauanlagen-Entnahme is surface water;
  * a municipality takes a kind only when every intake found for it resolves to
    that kind.  A surface-water intake next to spring and well intakes leaves the
    row ``needs check`` (the register publishes no share);
  * ``medium`` when the cited plant is the municipality's own (the holder is the
    Gemeinde and the plant carries the municipality's name), ``low`` with
    "utility-level" in ``notes`` otherwise (a cooperative's or association's
    plant, or a plant that does not carry the municipality's name).

Rows are written to ``AT/ooe_evidence.py`` for ``AT/build_at.py``; the extracts
are cached outside the repository (``/tmp/opencode/ooe_cache``).

Usage: python ooe_rows.py [--fetch]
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
CACHE = os.path.join(WORK, "ooe_cache")
OUT = os.path.join(HERE, "ooe_evidence.py")
AT = os.path.join(HERE, "..", "AT.csv")
CHUNK = os.path.join(WORK, "ooe_trinkwasseranlagen_wasserbuch.json")
CHUNK2 = os.path.join(WORK, "ooe_anlagen_wasserbuch.json")
EXTRACT = "https://e-gov.ooe.gv.at/wiswb2/wbo_wb_auszug.aspx?ANL_ID=%s"
SRC = "Amt der Oberösterreichischen Landesregierung, Wasserbuch (WIS Oberösterreich)"
YEAR = "2026"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126 Safari/537.36")

GW = ("quelle", "quell", "brunnen", "grundwasser", "fassung")
SW = ("fliessgewaesser", "fließgewässer", "oberflaechenwasser", "oberflächenwasser",
      "uferfiltrat", "see - ", "see-", "teich", "stauanlage", "talsperre",
      "entnahme aus gewässer", "entnahme aus gewaesser", "bach", "fluss")
NEUTRAL = ("speicher", "hochbehaelter", "hochbehälter", "tiefbehaelter", "tiefbehälter",
           "behaelter", "behälter", "desinfektion", "entsaeuerung", "entsäuerung",
           "enteisenung", "enthärtung", "enthaertung", "uebergabeschacht",
           "übergabeschacht", "uebernahmeschacht", "übernahmeschacht", "leitung",
           "zaehler", "zähler", "aufbereitung", "filtration", "filter", "pumpwerk",
           "druckerhoehung", "druckerhöhung", "schacht", "turm", "einleitung",
           "versickerung", "kanalisation", "reinwasser", "mischwasser")


def fetch(url, key=None):
    os.makedirs(CACHE, exist_ok=True)
    key = key or re.sub(r"[^A-Za-z0-9]", "_", url.rsplit("=", 1)[-1])
    path = os.path.join(CACHE, key + ".html")
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as fh:
            data = fh.read()
        if len(data) < 1000:
            raise RuntimeError("short page for %s" % url)
        open(path, "wb").write(data)
    raw = open(path, "rb").read()
    for enc in ("utf-8", "latin-1"):
        try:
            t = raw.decode(enc)
            if "Wasserbuch" in t:
                break
        except UnicodeDecodeError:
            t = raw.decode("latin-1", "ignore")
    return html.unescape(re.sub(r"<[^>]+>", "\n", t))


def parse(text):
    """Header fields, Lage blocks and the plant tree of one extract."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    head = {"gde": [], "bez": []}
    tree = []
    name = typ = parent = None
    holder = []
    in_holder = False
    for i, l in enumerate(lines):
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if l == "Name:":
            name = nxt
        elif l == "Typ:":
            typ = nxt
            if name:
                tree.append((name, typ, parent))
                if name == head.get("name"):
                    head["typ"] = typ
            name = None
        elif l == "Teil von:":
            parent = nxt
        elif l == "Gde:":
            head["gde"].append((nxt, (lines[i + 2] if i + 2 < len(lines) else "")))
        elif l.startswith("Name und Anschrift"):
            in_holder = True
        elif in_holder and l in ("Lage:", "Adresse:", "Kategorie:"):
            in_holder = False
        elif in_holder and not l.endswith(":") and l != "(Berechtigter)":
            holder.append(l)
    # first tree entry is the plant itself
    if tree:
        head["name"] = tree[0][0]
        head["typ"] = tree[0][1]
        tree = tree[1:]
    head["holder"] = holder[:3]
    head["tree"] = tree
    return head


def kind_of(typ):
    t = typ.lower()
    # "Fließgewässeranlage - Einleitung" is a discharge into the watercourse, not an
    # abstraction: it types nothing.  Only an "Entnahme" is an intake.
    if "einleitung" in t or "ausleitung" in t or "einlauf" in t:
        return None
    if "stauquelle" in t or "quelle" in t or "quell" in t:
        return "gw"
    if "brunnen" in t or "grundwasser" in t:
        return "gw"
    for s in SW:
        if s in t:
            return "sw"
    return None


def bucket(typ):
    """gw / sw / None, with the neutral list used only for reporting."""
    k = kind_of(typ)
    if k:
        return k
    t = typ.lower()
    if any(n in t for n in NEUTRAL):
        return None
    return None


PUBLIC = re.compile(r"gemeinde|stadt|marktgemeinde|verband|genossenschaft|"
                    r"gemeinschaft|\bwg\b|\bgwv\b|stadtwerke|wasserversorg",
                    re.I)
PRIVATE = re.compile(r"^(herr|frau|mag\.|ing\.)", re.I)


def norm(s):
    s = s.lower().replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)


def toks(s):
    return [norm(x) for x in re.split(r"[\s,;\(\)/\-]+", s) if norm(x)]


def short(name):
    for sep in (" im ", " am ", " an der ", " in ", " bei ", " ob ", "/"):
        if sep in name:
            return name.split(sep)[0]
    return name.strip()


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
    args = ap.parse_args()

    # Two slices of the same register were read through DORIS: the layer
    # "Trinkwasseranlagen (Wasserbuch)" and the layer "Anlagen Wasserbuch" (every
    # plant of the province).  Each query answers at most 20 000 sub-plants, so
    # only two different slices are known here; they are merged by WIS id.
    cand_plants = {}
    for f in json.load(open(CHUNK))["features"]:
        p = f["properties"]
        if p["Typ Teilanlage"] == "Trinkwasser":
            cand_plants.setdefault(p["WIS_ID"], p["Anlagenname"])
    for f in json.load(open(CHUNK2))["features"]:
        p = f["properties"]
        if p.get("Anlagentyp") == "Versorgungsanlage":
            cand_plants.setdefault(p["WIS_ID"], p["Anlagenname"])
    tw = [{"properties": {"Anlagenname": n, "WIS_ID": w}}
          for w, n in cand_plants.items()]

    op = open_munis("4")
    rows = [{"lau_id": k, "municipality": v} for k, v in sorted(op.items())]
    print("%d open Oberösterreich municipalities" % len(rows), flush=True)

    cand = {}
    for r in rows:
        mt = toks(r["municipality"])
        hit = [f for f in tw
               if toks(f["properties"]["Anlagenname"].split(" - ")[0])[:len(mt)] == mt]
        cand[r["lau_id"]] = (r["municipality"], hit)
    todo = [(lid, nm, f["properties"]["WIS_ID"]) for lid, (nm, hit) in cand.items()
            for f in hit]
    print("%d candidate extracts for %d municipalities"
          % (len(todo), sum(1 for lid, (nm, h) in cand.items() if h)), flush=True)

    def read(item):
        lid, nm, wid = item
        try:
            return lid, wid, parse(fetch(EXTRACT % wid, wid))
        except Exception as e:
            return lid, wid, {"error": repr(e)}

    got = collections.defaultdict(list)
    with ThreadPoolExecutor(max_workers=6) as pool:
        for lid, wid, p in pool.map(read, todo):
            got[lid].append((wid, p))
            if args.fetch:
                print(" ", lid, wid, p.get("name"), p.get("gde"), flush=True)

    out, skipped = [], []
    for lid in sorted(cand):
        name, _ = cand[lid]
        plants = []
        for wid, p in got.get(lid, []):
            if "error" in p:
                skipped.append((lid, name, "unreadable %s: %s" % (wid, p["error"])))
                continue
            if p.get("typ") != "Versorgungsanlage - Trinkwasser":
                continue
            gdes = [g for g, gn in p["gde"]]
            if lid not in gdes:
                continue                        # stands in another municipality
            holder = " ".join(p.get("holder") or [])
            if not holder or PRIVATE.match(holder):
                skipped.append((lid, name, "private holder: %s" % holder[:40]))
                continue
            if not PUBLIC.search(holder):
                skipped.append((lid, name, "not a public supply: %s" % holder[:40]))
                continue
            plants.append((wid, p, holder))
        if not plants:
            skipped.append((lid, name, "no public supply plant of the municipality in the register"))
            continue

        intakes, kinds, neutral, resell = [], set(), [], []
        for wid, p, holder in plants:
            ks = [(n, t) for n, t, par in p["tree"] if bucket(t)]
            if not ks:
                resell.append(p.get("name") or wid)
            for n, t in ks:
                kinds.add(bucket(t))
                intakes.append((wid, n, t))
            neutral += [t for n, t, par in p["tree"] if not bucket(t)]
        if "sw" in kinds:
            wid, p, holder = plants[0]
            sw = [(n, t) for wid2, n, t in intakes if bucket(t) == "sw"]
            gw = [(n, t) for wid2, n, t in intakes if bucket(t) == "gw"]
            ev = ('Wasserbuch-Auszug "%s" (holder "%s", "Typ: Versorgungsanlage - '
                  'Trinkwasser"): besides %d spring/well intake(s) the plant tree lists '
                  'the surface-water intake %s.'
                  % (p.get("name"), holder, len(gw),
                     "; ".join('"%s" ("Typ: %s")' % (n, t) for n, t in sw)))
            out.append(dict(muni=name, lau_id=lid, cat="", conf="low", ev=ev,
                            src=SRC, url=EXTRACT % wid, status="needs check",
                            note=("needs check: the water-right record shows a "
                                  "surface-water intake of the public supply beside "
                                  "spring and well intakes and publishes no share for "
                                  "either, so no majority kind can be derived.")))
            continue
        if not intakes:
            skipped.append((lid, name, "plants without a recorded intake: %s"
                            % ", ".join(resell[:3])))
            continue

        def rank(pl):
            wid, p, holder = pl
            own = lid in [g for g, gn in p["gde"]] and norm(name) in norm(p.get("name") or "")
            return (0 if own else 1, 0 if PUBLIC.search(holder) else 1,
                    -len([1 for w, n, t in intakes if w == wid]), wid)

        best = sorted(plants, key=rank)[0]
        wid, p, holder = best
        mine = norm(name) in norm(p.get("name") or "")
        own_holder = bool(re.search(r"(stadt|markt)?gemeinde\s+" + re.escape(short(name)),
                                    holder, re.I))
        own_intakes = [(n, t) for w, n, t in intakes if w == wid]
        quote = "; ".join('"%s" ("Typ: %s")' % (n, t) for n, t in own_intakes[:4])
        more = (" and %d more" % (len(own_intakes) - 4)) if len(own_intakes) > 4 else ""
        ev = ('Wasserbuch-Auszug "%s" (holder "%s"; "Typ: Versorgungsanlage - '
              'Trinkwasser"; "Lage: Gde: %s %s"): the plant tree it prints lists %s%s '
              'as the intake plants of the municipality\'s public drinking-water '
              'supply. Springs and wells are groundwater.'
              % (p.get("name"), holder, lid, name, quote, more))
        conf = "medium" if (mine and own_holder) else "low"
        note = ("%d public drinking-water supply plant(s) of the register stand in %s; "
                "%d intake plant(s) are recorded for them, all of them springs, wells "
                "or groundwater abstractions. The register is a water-right record and "
                "gives no share of the municipality's consumption."
                % (len(plants), name, len(intakes)))
        if len(plants) > 1:
            note += (" The other plant(s): %s."
                     % ", ".join('"%s"' % q.get("name") for w2, q, h2 in plants
                                 if w2 != wid))
        if resell:
            note += (" %d further plant(s) list no intake of their own (%s)."
                     % (len(resell), ", ".join('"%s"' % q for q in resell[:3])))
        if neutral:
            note += (" Reservoirs, treatment and pump plants (%d entries, e.g. \"%s\") "
                     "give no kind and were not read as an intake."
                     % (len(neutral), neutral[0]))
        if conf == "low":
            note = ("utility-level: " + note +
                    " The cited plant is a cooperative's or association's plant, or it "
                    "does not carry the municipality's name, and no share is published, "
                    "so the row is low.")
        out.append(dict(muni=name, lau_id=lid, cat="Groundwater", conf=conf, ev=ev,
                        src=SRC, url=EXTRACT % wid, note=note, status="found"))

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write('"""Oberösterreich Wasserbuch evidence, generated by ooe_rows.py - '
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
