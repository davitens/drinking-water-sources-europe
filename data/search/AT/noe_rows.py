#!/usr/bin/env python3
"""Turn the crawled NÖ Wasserbuch extracts into evidence rows for AT/build_at.py.

Reads ``noe_plants.json`` (written by ``noe_crawl.py``) and the current
``data/search/AT.csv``, then proposes one row per Niederösterreich municipality
whose water kind is unambiguous in the register:

* a plant of the municipality (its own supply plant, named after the
  municipality) whose "Gewässer" is groundwater only, or
* a plant that the extract of a groundwater plant names under "liefert Wasser
  an" (utility-level; the kind is inherited along the delivery chain).

Municipalities whose plants mix groundwater and surface water, whose plant
names cannot be matched, or that already have a row are left alone. The result
is written to ``noe_evidence.py`` (imported by ``build_at.py``) and printed as
a summary.

Run: python noe_rows.py [--min-pop N] [--write]
"""
import argparse
import collections
import csv
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
AT_CSV = os.path.join(HERE, "..", "AT.csv")
MUNI = os.path.join(HERE, "municipalities.csv")
SRC = ("Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS "
       "Niederösterreich)")
PLANTS = "/tmp/opencode/noe_plants.json"   # written by noe_crawl.py
OUT = os.path.join(HERE, "noe_evidence.py")

# --- water-kind vocabulary of the register --------------------------------
GW_CODES = re.compile(r"(?i)\b(GR|GW|QU|QF)\b|Grundwasser|Quellwasser|\bQuellen?\b|"
                      r"Bohrbrunnen|Tiefbrunnen|Brunnenfeld|\bBrunnen\b|"
                      r"Horizontalfilterbrunnen|\bHFB\b")
SW_CODES = re.compile(r"(?i)\b(FL|SE|UF)\b|Fließgewässer|Oberflächenwasser|"
                      r"Uferfiltrat|Seewasser|Stausee|Talsperre")
# "Neufelder See" is a place name, not an intake, so a bare "See" is not used.
# A water body is only called surface water when the register says so with a code
# or an explicit word. River names are not used: "WVA An der Leitha" is the name
# of EVN's plant, not the river, and guessing from a name would invent evidence.

# Names that carry a water kind but are not intakes (organisation names).
FALSE = re.compile(r"(?i)NÖSIWAG|EVN|GmbH|GesmbH|Wasserleitungsverband|Wasserverband|"
                   r"WVA|Wasserversorgungsanlage|Trink- und Nutzwasser")


def norm(s):
    s = s.lower()
    s = re.sub(r"\b(st|sankt)\.?\s+", "sankt ", s)
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)


def muni_regex(name):
    """Case-insensitive word-boundary regex for a municipality name."""
    parts = []
    for tok in name.split():
        if tok.lower().rstrip(".") in ("st", "sankt"):
            parts.append(r"(?:St\.|Sankt)")
        else:
            parts.append(re.escape(tok))
    body = r"\s+".join(parts)
    return re.compile(r"(?<![A-Za-zÄÖÜäöüß])" + body + r"(?![A-Za-zÄÖÜäöüß])", re.I)


def classify(plant):
    """Groundwater / Surface water / None for one plant's own Gewässer block."""
    kinds = set()
    for ln in plant.get("gewaesser", []) + plant.get("sub_gewaesser", []):
        if not ln or ln.endswith(":"):
            continue
        txt = FALSE.sub(" ", ln)
        gw = bool(GW_CODES.search(txt))
        sw = bool(SW_CODES.search(txt))
        # "Quellwasser" in an organisation name is not an intake; codes decide.
        if gw and not sw:
            kinds.add("G")
        elif sw and not gw:
            kinds.add("S")
        elif gw and sw:
            kinds.add("?")
    if kinds == {"G"}:
        return "G"
    if kinds == {"S"}:
        return "S"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--min-pop", type=int, default=0)
    args = ap.parse_args()

    plants = {k: v for k, v in json.load(open(PLANTS)).items()
              if not v.get("error") and v.get("name")}
    munis = list(csv.DictReader(open(MUNI)))
    rows = {r["lau_id"]: r for r in csv.DictReader(open(AT_CSV))}

    def is_open(row):
        """A municipality is still open unless another source typed it."""
        if not row:
            return False
        if row["status"] == "no source found":
            return True
        # a row this generator wrote in an earlier run of the same pass may be
        # re-proposed; a row from an earlier *pass* (also from the Wasserbuch,
        # e.g. Herzogenburg) must be left alone
        return (row["status"] == "found" and row["source_name"] == SRC
                and "crawled from the public extract" in row["notes"])

    own = {pid: classify(p) for pid, p in plants.items()}

    # --- propagate kinds along "liefert Wasser an" (donor -> recipient) ----
    donors = collections.defaultdict(set)      # recipient -> {donor ids}
    recipients = collections.defaultdict(set)   # donor -> {recipient ids}
    for pid, p in plants.items():
        for rid, _ in p.get("delivers", []):
            if rid in plants:
                recipients[pid].add(rid)
                donors[rid].add(pid)
    reach = {pid: set() for pid in plants}
    changed = True
    while changed:
        changed = False
        for pid in plants:
            cur = set(reach[pid])
            if own[pid]:
                cur.add(own[pid])
            for d in donors[pid]:
                if own[d]:
                    cur.add(own[d])
                cur |= reach[d]
            if cur != reach[pid]:
                reach[pid] = cur
                changed = True

    # --- match plants to municipalities by name --------------------------
    # Tier 1: the full municipality name appears in the plant name.
    # Tier 2: an unambiguous short form does ("WVA Götzendorf/L. …" for
    #         "Götzendorf an der Leitha"). Both require the plant to stand in
    #         the municipality, so a village of the same name cannot match.
    base_of = {}
    for nm in [m["LAU_NAME"] for m in munis]:
        base_of[nm] = re.split(r"\s+(?:an der|am|im|ob der|bei|in|an|ob|unter|vor)\s+",
                               nm)[0]
    base_count = collections.Counter(base_of.values())
    by_lau = collections.defaultdict(list)
    tier = collections.defaultdict(set)
    for m in munis:
        if not m["LAU_ID"].startswith("3"):    # Niederösterreich
            continue
        rx = muni_regex(m["LAU_NAME"])
        base = base_of[m["LAU_NAME"]]
        rx2 = (muni_regex(base)
               if base != m["LAU_NAME"] and base_count[base] == 1 and len(base) >= 6
               else None)
        for pid, p in plants.items():
            nm = (p.get("name") or "") + " || " + (p.get("altname") or "")
            in_gde = any(norm(g) == norm(m["LAU_NAME"]) for _, g in p["gden"])
            if rx.search(nm) and in_gde:
                by_lau[m["LAU_ID"]].append(pid)
                tier[m["LAU_ID"]].add(1)
            elif (rx2 and in_gde
                    and re.search(r"(?i)^\s*(WVA|WG|Wassergenossenschaft)", nm)
                    and rx2.search(nm)):
                # short form only when the plant also stands in this municipality,
                # so that a village of the same name elsewhere cannot match
                by_lau[m["LAU_ID"]].append(pid)
                tier[m["LAU_ID"]].add(2)

    def clean_gew(plant):
        out = []
        for ln in plant.get("gewaesser", []):
            if not ln or ln.endswith(":") or ln.startswith("</"):
                continue
            ln = ln.replace('"', "'")
            if ln not in out:
                out.append(ln)
        return " / ".join(out)

    OWN_STOP = re.compile(r"(?i)^(wva|wg|wasserversorgungsanlage|wassergenossenschaft)\b"
                          r"[\s,:]*"
                          r"(der\s+|des\s+)?"
                          r"(stadtgemeinde|marktgemeinde|gemeinde|stadt|mgde|mg|gde|"
                          r"markt|stadt\s+)?[\s,:]*")

    def own_supply(plant, muni):
        """True when the plant name says it is the municipality's own plant."""
        nm = OWN_STOP.sub("", plant["name"].strip()).lower()
        for cand in (muni, base_of.get(muni, muni)):
            c = re.sub(r"^(st\.|sankt)\s+", "", cand.lower())
            c = re.sub(r"^(st\.|sankt)\s+", "", c)
            if nm.startswith(c.lower().split(" an der ")[0].split(" im ")[0]
                             .split(" am ")[0]):
                return True
        return False

    proposed = []
    for lau_id, pids in sorted(by_lau.items()):
        row = rows.get(lau_id)
        if not row or not is_open(row):
            continue
        kinds = set()
        for pid in pids:
            kinds |= reach[pid]
        if kinds not in ({"G"}, {"S"}):
            continue
        plant_ids = [p for p in pids if reach[p] == kinds]
        if not plant_ids:
            continue
        # prefer the municipality's own supply plant, then a plant whose own
        # Gewässer is unambiguous
        plant_ids.sort(key=lambda p: (0 if own_supply(plants[p], row["municipality"])
                                      else 1,
                                      0 if own.get(p) in ("G", "S") else 1,
                                      len(plants[p]["name"])))
        pid = plant_ids[0]
        p = plants[pid]
        donor = None
        donors_of = {}
        if not own.get(pid):
            for d in sorted(donors.get(pid, ())):
                if own.get(d) == ("G" if kinds == {"G"} else "S"):
                    donor = plants[d]
                    donors_of[pid] = d
                    break
        if not own.get(pid) and not donor:
            continue          # nothing in the register states the kind here
        cat = "Groundwater" if kinds == {"G"} else "Surface water"
        own_plant = (own_supply(p, row["municipality"]) and own.get(pid)
                     and 1 in tier[lau_id]
                     and "versorgungsanlage" in (p.get("typ") or "").lower())
        conf = "medium" if own_plant else "low"
        if donor:
            conf = "low"
        ev = ("NÖ Wasserbuch extract \"%s\"" % p["name"])
        if p.get("typ"):
            ev += " (\"Typ: %s\")" % p["typ"]
        if own.get(pid):
            ev += ": \"Gewässer: %s\"." % clean_gew(p)
        elif donor:
            ev = ("NÖ Wasserbuch extract \"%s\" (\"Typ: %s\"): \"Gewässer: %s\"; its "
                  "\"liefert Wasser an\" list names \"%s\"."
                  % (donor["name"], donor.get("typ", ""), clean_gew(donor), p["name"]))
        else:
            ev += ": \"bezieht Wasser von\" names a plant with \"Gewässer: %s\"." % (
                clean_gew(p))
        if len(plant_ids) > 1:
            ev += (" The register has %d plants of the municipality; all of them resolve "
                   "to %s." % (len(plant_ids), cat.lower()))
        note = []
        if donor:
            note.append("utility-level: the water-right record of \"%s\" names the "
                        "municipality's supply plant \"%s\" as a recipient, and that "
                        "plant's water is groundwater" % (donor["name"], p["name"]))
        elif own.get(pid):
            note.append("The municipality's supply plant draws from %s"
                        % ("groundwater" if cat == "Groundwater" else "surface water"))
        else:
            note.append("Plant-level record; the plant receives water from groundwater")
        if 2 in tier[lau_id] and 1 not in tier[lau_id]:
            note.append("the plant name abbreviates the municipality name "
                        "(\"%s\")" % p["name"])
        if own.get(pid):
            note.append("the record gives no share, and a local cooperative or a "
                        "second plant may add" if len(plant_ids) == 1 else
                        "the register lists %d plants of the municipality and all of "
                        "them resolve to %s" % (len(plant_ids), cat.lower()))
        else:
            note.append("the municipality publishes no intake of its own and the "
                        "record gives no share")
        if cat == "Surface water":
            note.append("the register names no water body beyond the entry quoted")
        if donor:
            note.append("the recipient's own extract is "
                        "https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=" + pid)
        note.append("crawled from the public extract's related-plant links")
        proposed.append(dict(
            muni=row["municipality"], lau_id=lau_id, cat=cat, conf=conf, ev=ev,
            note="; ".join(note) + ".",
            url="https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID="
                + (donors_of[pid] if donor else pid),
            plant=p["name"], anl_id=pid, gew=clean_gew(p), n=len(plant_ids),
            tier=min(tier[lau_id])))

    print("plants parsed: %d" % len(plants))
    print("municipality matches: %d" % len(by_lau))
    print("proposed rows: %d" % len(proposed))
    print("by kind:", collections.Counter(p["cat"] for p in proposed))
    print("by confidence:", collections.Counter(p["conf"] for p in proposed))
    for p in proposed[:20]:
        print("  %-30s %-13s %-6s %s | %s" % (p["muni"][:30], p["cat"], p["conf"],
                                              p["anl_id"], p["plant"][:55]))
    amb = [rows[i]["municipality"] for i in by_lau if i in rows
           and rows[i]["status"] == "no source found"
           and len({k for pid in by_lau[i] for k in reach[pid]}) > 1]
    print("ambiguous (both kinds):", len(amb), amb[:10])
    unk = [rows[i]["municipality"] for i in by_lau if i in rows
           and rows[i]["status"] == "no source found"
           and not {k for pid in by_lau[i] for k in reach[pid]}]
    print("matched but no kind:", len(unk), unk[:10])

    # --- delivery lists that name a plant we did not fetch ----------------
    # The extract of a groundwater plant names every recipient plant; when the
    # recipient's own page is still in the crawl queue, its link title is the
    # only record of which municipality it serves.
    typed = {p["muni"] for p in proposed}
    open_muni = [(m, muni_regex(m["LAU_NAME"])) for m in munis
                 if m["LAU_ID"].startswith("3")
                 and is_open(rows.get(m["LAU_ID"], {}))
                 and m["LAU_NAME"] not in typed]
    titles = {}
    for pid, p in plants.items():
        # the cited extract must itself state the kind, or the quote would be empty
        if reach[pid] != {"G"} or own.get(pid) != "G":
            continue
        for rid, title in p.get("delivers", []):
            if rid in plants:
                continue
            titles.setdefault(title, (pid, rid))
    extra = 0
    for title, (pid, rid) in titles.items():
        for m, rx in open_muni:
            if not re.search(r"(?i)^\s*(WVA|WG|Wassergenossenschaft)", title):
                continue
            if not rx.search(title):
                continue
            donor = plants[pid]
            proposed.append(dict(
                muni=m["LAU_NAME"], lau_id=m["LAU_ID"], cat="Groundwater", conf="low",
                ev=("NÖ Wasserbuch extract \"%s\" (\"Typ: %s\"): \"Gewässer: %s\"; its "
                    "\"liefert Wasser an\" list names \"%s\" (ANL_ID %s)."
                    % (donor["name"], donor.get("typ", ""), clean_gew(donor), title, rid)),
                note=("utility-level: the water-right record of \"%s\" names the "
                      "municipality's plant \"%s\" as a recipient and states groundwater; "
                      "the recipient's own extract had not been read when this row was "
                      "written, and no share is given." % (donor["name"], title)),
                url="https://wis.noe.gv.at/wbo_wb_auszug.aspx?ANL_ID=" + pid,
                plant=title, anl_id=rid, gew=clean_gew(donor), n=1, tier=3))
            extra += 1
            open_muni = [(x, y) for x, y in open_muni if x["LAU_ID"] != m["LAU_ID"]]
            break
    print("delivery-list rows without the recipient's page:", extra)

    if args.write:
        with open(OUT, "w") as fh:
            fh.write('"""NÖ Wasserbuch evidence, generated by noe_rows.py - do not edit.\n\n'
                     'One row per Niederösterreich municipality whose supply plant\'s water\n'
                     'kind is unambiguous in the public water-right register. Each row was\n'
                     'read from the plant extract cited in its source_url.\n"""\n\n')
            fh.write("YEAR = \"2026\"\nSRC = \"Amt der Niederösterreichischen Landesregierung, Wasserbuch (WIS Niederösterreich)\"\n\n")
            fh.write("ROWS = [\n")
            for p in proposed:
                fh.write("    dict(muni=%r, lau_id=%r, cat=%r, conf=%r, ev=%r, "
                         "note=%r, url=%r),\n"
                         % (p["muni"], p["lau_id"], p["cat"], p["conf"], p["ev"],
                            p["note"], p["url"]))
            fh.write("]\n")
        print("written", OUT)


if __name__ == "__main__":
    main()
