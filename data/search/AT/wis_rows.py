#!/usr/bin/env python3
"""Turn the Salzburg and Tirol WIS harvests into rows for AT/wis_evidence.py.

Input (never committed):
  /tmp/opencode/wis_salzburg.json   - every public extract reachable from the
                                      Wasserverband Salzburger Becken seed
                                      (AT/wis_crawl.py salzburg)
  /tmp/opencode/tirol_harvest.json  - the candidate plants per open Tyrolean
                                      municipality and their extracts
                                      (AT/tirol_harvest.py)

Reading rules (same as AT/noe_rows.py, CONTRIBUTING "Region-wide pass"):
  * a plant types a municipality only when the plant's own "Lage" (Gde) is
    that municipality;
  * a public drinking-water supply plant is one whose "Teil von" or
    "Urkunden" reference names a "WVA" (Wasserversorgungsanlage) - private
    works (BWVA/EWVA/NWVA/TWVA/LWVA) and plants outside the public Wasserbuch
    category are dropped;
  * the kind comes from the intake plants the extract lists inline: Quelle,
    Brunnen and Grundwasseranlage (entnahme) are groundwater, a
    Fließgewässeranlage "Entnahme" is surface water; protection zones,
    reservoirs, UV plants and "Wasserentnahme aus dem Trinkwassernetz" give
    no kind; abandoned and unused intakes are ignored;
  * a municipality takes a kind only when every intake found for it resolves
    to that kind; otherwise it stays open (never Mixed by guesswork);
  * confidence is medium when the supply plant's water right names the
    municipality itself, low (and "utility-level" in notes) otherwise.

Usage: python wis_rows.py && python build_at.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "wis_evidence.py")
# the municipalities still open at the start of the pass, frozen so that the
# script is re-runnable after AT.csv has been rebuilt
REM = os.path.join(HERE, "open_before_wis_pass.txt")
SB = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "wis_salzburg.json")
TI = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "tirol_harvest.json")
TI2 = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "tirol_harvest2.json")
SUP = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "wis_supply.json")

SB_URL = "https://service.salzburg.gv.at/wisonline/wbo_wb_auszug.aspx?ANL_ID="
TI_URL = "https://wis.tirol.gv.at/wisSrvPublic/wis/wbo_wb_auszug.aspx?ANL_ID=%s&TYPE=S"
SB_SRC = "Amt der Salzburger Landesregierung, Wasserbuch (WIS Salzburg)"
TI_SRC = ("Amt der Tiroler Landesregierung, Wasserbuch (WIS Tirol), via "
          "data.tiris Wasserinformationen")

PRIVATE = re.compile(r"\b(B|E|N|T|L|F|H)WVA\b")
WVA = re.compile(r"\bWVA\b|\bWasserversorgungsanlage\b", re.I)
ABANDONED = re.compile(r"aufgelassen|ungenutzt|entfernt|ausgeleitet|nicht mehr|"
                       r"alt\b|projektiert", re.I)
GW = ("Quelle", "Brunnen", "Grundwasseranlage")
SW = ("Fließgewässeranlage", "Stehendes Gewässer", "Speicher", "See", "Stausee",
      "Talsperre", "Uferfiltrat")


def kind(sub):
    """Kind of one intake sub-plant, or None when it names no intake."""
    typ = sub.get("typ") or ""
    name = sub.get("name") or ""
    if not typ or ":" in name:
        return None
    if ABANDONED.search(name) or ABANDONED.search(typ):
        return None
    head, _, sub2 = typ.partition(" - ")
    head, sub2 = head.strip(), sub2.strip()
    if head == "Grundwasseranlage":
        if sub2 in ("Grundwasserrückgabe", "Versickerung", "Grundwassersonde"):
            return None
        return "Groundwater"
    if head in ("Quelle", "Brunnen"):
        return "Groundwater"
    if head == "Fließgewässeranlage":
        return "Surface water" if sub2.startswith("Entnahme") else None
    if head in SW:
        return "Surface water"
    return None


def intakes(plant):
    out = []
    for s in plant.get("sub", []):
        k = kind(s)
        if k and (s.get("gde") in ("", None) or s.get("gde") == plant.get("gde")):
            out.append((s, k))
    return out


NONSUPPLY = re.compile(r"Löschzwecke|Bewässerung|Beschneiung|Wärmenutzung|"
                       r"Kühlwasser|Grundwassersonde|Versickerung|Rückgabe|"
                       r"Kraftwerk|Turbine|Fischaufstieg", re.I)


def wva_node(plant):
    """(id, name) of the water right ("3/2919 WVA Knabl") in the plant's tree."""
    for anl, nm in plant.get("tree") or []:
        if nm and re.search(r"\bWVA\b|Wasserversorgung", nm):
            return anl, nm
    return None, None


def reftext(plant, limit=None):
    tree = [t[1] for t in (plant.get("tree") or []) if t[1]]
    if limit:
        tree = tree[:limit]
    return " | ".join([plant.get("teil_von") or "",
                       " ".join(plant.get("urkunden") or []),
                       " ".join(tree)])


def usable_salzburg(plant):
    """Salzburg names its supply plants "TWA GD/TWA WG" (Trinkwasseranlage der
    Gemeinde / der Genossenschaft), not "WVA"; the Sparte field says whether the
    plant is a public drinking-water supply."""
    if not (plant.get("typ") or "").startswith("Versorgungsanlage - Trinkwasser"):
        return False
    if not (plant.get("sparte") or "").startswith("Trinkwasserversorgungsanlage"):
        return False
    return bool(intakes(plant))


def usable(plant):
    ref = reftext(plant)
    if PRIVATE.search(ref) or NONSUPPLY.search(ref):
        return False
    if not WVA.search(ref):
        return False
    return bool(intakes(plant))


def quote_intakes(pl):
    parts = []
    for s, _ in intakes(pl)[:6]:
        parts.append('"%s (%s)"' % (s["name"], s["typ"]))
    if len(intakes(pl)) > 6:
        parts.append("and %d further intake plants" % (len(intakes(pl)) - 6))
    return ", ".join(parts)


def kinds_text(pl):
    heads = []
    for s, _ in intakes(pl):
        head = (s["typ"] or "").split(" - ")[0].strip()
        word = {"Quelle": "springs", "Brunnen": "wells",
                "Grundwasseranlage": "groundwater abstraction plants"}.get(
                    head, "surface-water intakes")
        if word not in heads:
            heads.append(word)
    if len(heads) == 1:
        return heads[0]
    return ", ".join(heads[:-1]) + " and " + heads[-1]


def own_intake(plant):
    """Kind of a plant that is itself an intake (well, spring, river intake).

    The second Tirol harvest reads the deep wells and spring catchments of the
    open municipalities directly: their extract names the water right they
    belong to ("Teil von: VZ Dorf (3/469 WVA Kolsass)") and their own type is
    the intake ("Grundwasseranlage - Grundwasserentnahme mit Schutzgebiet",
    "Quelle - Quellart nicht näher bestimmt").  Reservoirs, chambers and other
    works give no kind here; they are read through their inline intakes.
    """
    typ = plant.get("typ") or ""
    name = plant.get("name") or ""
    if not typ or ABANDONED.search(name) or ABANDONED.search(typ):
        return None
    head, _, tail = typ.partition(" - ")
    head, tail = head.strip(), tail.strip()
    if head in ("Quelle", "Brunnen"):
        return "Groundwater"
    if head == "Grundwasseranlage":
        if tail.startswith("Grundwasserentnahme"):
            return "Groundwater"
        return None
    if head == "Fließgewässeranlage":
        return "Surface water" if tail.startswith("Entnahme") else None
    return None


def row_self(url, src, reg, plant, muni_name, op, conf):
    """Row for a plant that is itself an intake of a public supply right."""
    cat = own_intake(plant)
    typ = plant["typ"]
    head = typ.split(" - ")[0].strip()
    word = {"Quelle": "a spring", "Brunnen": "a well",
            "Grundwasseranlage": "a groundwater abstraction plant",
            "Fließgewässeranlage": "a surface-water intake"}.get(
                head, "an intake")
    ev = ('%s Wasserbuch extract "%s" ("Typ: %s"' % (reg, plant["name"], typ))
    if plant.get("teil_von"):
        ev += '; "Teil von: %s"' % plant["teil_von"]
    ev += ('), whose water right "%s" is "%s" of "%s". The plant itself is %s, '
           'i.e. %s.' % (op.get("wva_name") or "", op.get("wva_typ") or "",
                         op.get("berechtigter") or "", word, cat.lower()))
    return dict(muni=muni_name, cat=cat, conf=conf, ev=ev, src=src, url=url,
                note="", n=1, kinds=word.lstrip("a ").lstrip("an "))


def row(url, src, reg, plant, muni_name, conf):
    ks = {k for _, k in intakes(plant)}
    cat = ks.pop()
    n = len(intakes(plant))
    kinds = kinds_text(plant)
    ev = ('%s Wasserbuch extract "%s" ("Typ: %s"' % (reg, plant["name"],
                                                     plant["typ"]))
    if plant.get("teil_von"):
        ev += '; "Teil von: %s"' % plant["teil_von"]
    if n == 1:
        one = {"springs": "a spring", "wells": "a well",
               "groundwater abstraction plants": "a groundwater abstraction plant",
               "surface-water intakes": "a surface-water intake"}.get(kinds, kinds)
        if not one.startswith("a "):
            one = "a " + one
        ev += ('); the intake plant it lists is %s. It is %s, i.e. %s.'
               % (quote_intakes(plant), one, cat.lower()))
    else:
        ev += ('); the intake plants it lists are %s. All %d intakes are %s, '
               'i.e. %s.' % (quote_intakes(plant), n, kinds, cat.lower()))
    return dict(muni=muni_name, cat=cat, conf=conf, ev=ev, src=src, url=url,
                note="", n=n, kinds=kinds)


def main():
    rem = {}
    for line in open(REM):
        lid, name = line.rstrip("\n").split("\t")
        rem[lid] = name

    rows = {}
    # ---- Salzburg: one component of the register -------------------------
    if os.path.exists(SB):
        facts = json.load(open(SB))
        for anl, f in facts.items():
            if f.get("error") or not f.get("gde") or f["gde"] not in rem:
                continue
            if not usable_salzburg(f):
                continue
            ks = {k for _, k in intakes(f)}
            if len(ks) != 1:
                continue
            name = rem[f["gde"]]
            ref = (f.get("sparte") or "") + " " + f["name"]
            conf = "medium" if municipality_in(ref, name) else "low"
            r = row(SB_URL + anl, SB_SRC, "Salzburg", f, name, conf)
            r["note"] = ('The water right of the supply plant "%s" is "%s" '
                         '(Sparte "%s") and every intake plant it lists is %s; '
                         'the register gives no share, and a cooperative or a '
                         'second plant may add.'
                         % (f["name"], f.get("typ") or "", f.get("sparte") or "",
                            r["kinds"]))
            rows.setdefault(f["gde"], []).append(r)

    # ---- Tirol: the harvested candidate plants ---------------------------
    if os.path.exists(TI) or os.path.exists(TI2):
        st = {"plants": {}}
        for path in (TI, TI2):
            if os.path.exists(path):
                d = json.load(open(path))
                st["plants"].update(d.get("plants", {}))
        sup = json.load(open(SUP)) if os.path.exists(SUP) else {}
        for anl, f in st["plants"].items():
            if not f.get("gde") or f["gde"] not in rem:
                continue
            nid, nname = wva_node(f)
            op = sup.get(nid) or {}
            if not op.get("public"):
                continue      # a farm or estate water right, not the supply
            name = rem[f["gde"]]
            who = op.get("berechtigter") or ""
            communal = bool(re.search(r"gemeinde|stadt|marktgemeinde|stadtwerke",
                                      who, re.I))
            if usable(f):
                ks = {k for _, k in intakes(f)}
                if len(ks) != 1:
                    continue
                conf = "medium" if communal else "low"
                r = row(TI_URL % anl, TI_SRC, "Tirol", f, name, conf)
                r["ev"] = r["ev"].replace(
                    "); the intake plants it lists are",
                    '), whose water right "%s" is "%s" of "%s"; the intake plants '
                    'it lists are' % (op.get("wva_name") or nname,
                                      op.get("wva_typ") or "", who))
            elif (own_intake(f)
                  and municipality_in((op.get("wva_name") or "") + " "
                                      + (f.get("teil_von") or ""), name)):
                # the plant is itself the intake (a deep well, a spring) of a
                # public water right that names this municipality
                conf = "medium" if communal else "low"
                r = row_self(TI_URL % anl, TI_SRC, "Tirol", f, name, op, conf)
            else:
                continue
            if conf == "medium":
                r["note"] = ('The water right of the supply plant is held by %s '
                             '("%s") and every intake plant the extract lists is '
                             'of one kind (%s); the register gives no share, and a '
                             'cooperative or a second plant may add.'
                             % (who, op.get("wva_typ") or "", r["kinds"]))
            else:
                r["note"] = ('utility-level: the water right of the supply plant '
                             'is held by %s ("%s"), i.e. not by the municipality '
                             'itself, and every intake plant the extract lists is '
                             'of one kind (%s); the register gives no share of the '
                             'municipality\'s supply.'
                             % (who, op.get("wva_typ") or "", r["kinds"]))
            rows.setdefault(f["gde"], []).append(r)

    final = []
    for gde, rs in sorted(rows.items()):
        cats = {r["cat"] for r in rs}
        if len(cats) != 1:
            print("skip %s %s: mixed kinds %s" % (gde, rem.get(gde), cats))
            continue
        # prefer the plant whose water right names the municipality
        rs.sort(key=lambda r: (r["conf"] != "medium",))
        r = dict(rs[0])
        r["lau_id"] = gde
        if len(rs) > 1:
            r["note"] += (" The register shows %d supply plants of the "
                          "municipality; all resolve to %s."
                          % (len(rs), r["cat"].lower()))
        final.append(r)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write('"""Salzburg and Tirol Wasserbuch evidence, generated by '
                 'wis_rows.py - do not edit.\n\n'
                 'One row per municipality whose public water-right extract names its '
                 'drinking-water\nsupply plant and the intake plants that feed it. Each '
                 'row quotes the extract cited\nin its source_url.\n"""\n\n')
        fh.write("ROWS = [\n")
        for r in final:
            fh.write("    dict(muni=%r, lau_id=%r, cat=%r, conf=%r, ev=%r, src=%r, "
                     "url=%r, note=%r),\n"
                     % (r["muni"], r["lau_id"], r["cat"], r["conf"], r["ev"],
                        r["src"], r["url"], r["note"]))
        fh.write("]\n")
    print("wrote %d rows to %s" % (len(final), OUT))
    for r in final:
        print(" ", r["lau_id"], r["muni"], r["cat"], r["conf"])


def municipality_in(text, name):
    """Does the water-right text name the municipality itself?"""
    def norm(s):
        s = s.lower()
        for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
            s = s.replace(a, b)
        return re.sub(r"[^a-z0-9]", "", s)
    t, n = norm(text), norm(name)
    if not n:
        return False
    if n in t:
        return True
    # the register often uses a short form ("WVA Arzl i. P." for Arzl im Pitztal)
    for tok in sorted(re.split(r"[^a-zA-ZäöüÄÖÜß]+", name), key=len, reverse=True):
        if len(tok) < 4:
            break
        if norm(tok) in t:
            return True
    return False


if __name__ == "__main__":
    main()
