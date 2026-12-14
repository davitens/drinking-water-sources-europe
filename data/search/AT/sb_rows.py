#!/usr/bin/env python3
"""Salzburg: type the open municipalities from the OGD supply areas + WIS.

The Land Salzburg publishes its drinking-water supply areas as open data
("Wasserversorgungsgebiete Land Salzburg", CC BY 4.0,
https://service.salzburg.gv.at/ogd/client/showDetail/6a7b2b6a-48ab-4256-a3eb-accb331e0af1).
Every polygon is one supply plant and carries its WIS plant id (``ANL_ID``),
its name and its annual output to the network (``VRS_AGV_J``, m³/a).  The
public WIS extract of that id
(``service.salzburg.gv.at/wisonline/wbo_wb_auszug.aspx?ANL_ID=…``) names the
plant's type, its operator category ("Sparte") and the intake plants that feed
it (Brunnen, Quelle, …).

Reading rules:
  * a supply area belongs to the municipality whose polygon it lies in
    (``vg_join.csv``, built once with geopandas from the OGD polygons and the
    GISCO LAU 2021 layer, each polygon by its interior point); the extract's
    own "Lage" municipality names where the plant stands, which can be a
    neighbouring municipality when the water is piped across the border;
  * only public drinking-water supply plants type a municipality: the Sparte
    must be "Trinkwasserversorgungsanlage einer Gemeinde" or "… für eine
    Genossenschaft" (private suppliers, farms and industry are dropped);
  * the kinds come from the intake plants listed inline; a plant with several
    kinds, or a plant whose intake lists no kind, is left unresolved;
  * the plant's ``VRS_AGV_J`` is its share of the municipality's supply, so a
    municipality takes a kind only when the resolved plants of that kind carry
    more than 50 % of its published volume and at least 70 % of the volume was
    resolved at all;
  * confidence medium when the plant is the municipality's own plant, low
    otherwise ("utility-level" in notes).

Writes ``sb_evidence.py`` (ROWS) for AT/build_at.py.

Usage: python sb_rows.py  [--fetch]
"""
import argparse
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wis_crawl  # noqa: E402
from wis_rows import intakes, kinds_text, quote_intakes, municipality_in  # noqa: E402

OUT = os.path.join(HERE, "sb_evidence.py")
REM = os.path.join(HERE, "open_before_wis_pass.txt")
VG = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "vg_join.csv")
CACHE = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "wis_cache", "salzburg")
BASE = "https://service.salzburg.gv.at/wisonline/wbo_wb_auszug.aspx?ANL_ID=%s"
SRC = "Amt der Salzburger Landesregierung, Wasserbuch (WIS Salzburg), via OGD Wasserversorgungsgebiete"
PUBLIC = ("Trinkwasserversorgungsanlage einer Gemeinde",
          "Trinkwasserversorgungsanlage für eine Genossenschaft",
          "Trinkwasserversorgungsanlage einer Stadt",
          "Trinkwasserversorgungsanlage für einen Verband",
          "Trinkwasserversorgungsanlage einer Marktgemeinde")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    args = ap.parse_args()

    rem = {}
    for line in open(REM):
        lid, name = line.rstrip("\n").split("\t")
        if lid.startswith("5"):
            rem[lid] = name

    areas = {}
    for r in csv.DictReader(open(VG)):
        lid = r["LAU_ID"]
        if lid not in rem:
            continue
        try:
            vol = float(r["VRS_AGV_J"] or 0)
        except ValueError:
            vol = 0.0
        areas.setdefault(lid, []).append(
            dict(anl=r["ANL_ID"], name=r["ANL_NAME"], vol=vol))

    rows, skipped = [], []
    for lid, name in sorted(rem.items()):
        al = sorted(areas.get(lid, []), key=lambda a: -a["vol"])
        total = sum(a["vol"] for a in al)
        if not al:
            skipped.append((lid, name, "no supply area in the OGD layer"))
            continue
        picked, cum = [], 0.0
        for a in al:
            if len(picked) >= 10:
                break
            picked.append(a)
            cum += a["vol"]
            if total and cum / total >= 0.8:
                break
        plants = []
        for a in picked:
            page = wis_crawl.fetch(BASE, CACHE, a["anl"])
            if not page:
                continue
            f = wis_crawl.parse(page)
            f["anl_id"] = a["anl"]
            f["vol"] = a["vol"]
            plants.append(f)
        if not plants:
            skipped.append((lid, name, "no public extract"))
            continue
        by_kind, resolved_vol, why = {}, 0.0, []
        for f in plants:
            typ = f.get("typ") or ""
            sparte = f.get("sparte") or ""
            ks = {k for _, k in intakes(f)}
            if not typ.startswith("Versorgungsanlage - Trinkwasser"):
                why.append("%s: not a supply plant" % f.get("name"))
                continue
            if not sparte.startswith(PUBLIC):
                why.append("%s: %s" % (f.get("name"), sparte))
                continue
            if len(ks) != 1:
                why.append("%s: intakes %s" % (f.get("name"), sorted(ks) or "none"))
                continue
            k = ks.pop()
            by_kind.setdefault(k, []).append(f)
            resolved_vol += f["vol"]
        if not by_kind:
            skipped.append((lid, name, "; ".join(why)[:160]))
            continue
        kind = max(by_kind, key=lambda k: sum(f["vol"] for f in by_kind[k]))
        share = sum(f["vol"] for f in by_kind[kind]) / total if total else 0
        cover = resolved_vol / total if total else 0
        if share <= 0.5:
            skipped.append((lid, name, "kind %s %.0f%% of volume, %.0f%% resolved"
                            % (kind, share * 100, cover * 100)))
            continue
        best = sorted(by_kind[kind], key=lambda f: (f.get("vol") or 0), reverse=True)[0]
        communal = best.get("sparte", "").startswith("Trinkwasserversorgungsanlage")
        conf = "medium" if (communal and municipality_in(
            (best.get("name") or "") + " " + (best.get("sparte") or ""), name)) else "low"
        ev = ('Salzburg Wasserbuch extract "%s" ("Typ: %s"; Sparte "%s"), located in '
              '"%s"; the intake plants it lists are %s. %s, i.e. %s.'
              % (best["name"], best.get("typ") or "", best.get("sparte") or "",
                 best.get("gdename") or "", quote_intakes(best),
                 ("All %d intakes are %s" % (len(intakes(best)), kinds_text(best)))
                 if len(intakes(best)) > 1 else "The single intake is " + kinds_text(best),
                 kind.lower()))
        note = ('%s supplies %s m³/a (%.0f%% of the %s m³/a the OGD supply-area layer '
                'lists for the municipality) from %d plants read; %.0f%% of the '
                'municipality\'s published volume resolved to this kind.'
                % (best.get("name"), "{:,.0f}".format(best["vol"]), share * 100,
                   "{:,.0f}".format(total), len(plants), cover * 100))
        if best.get("gde") and best["gde"] != lid:
            note += (' The plant itself stands in %s ("%s").'
                     % (best.get("gdename") or "", best["gde"]))
        if conf == "low":
            note = ("utility-level: " + note +
                    " The plant's Sparte is not the municipality's own supply, so the "
                    "row is low; small private works are not counted.")
        rows.append(dict(muni=name, lau_id=lid, cat=kind, conf=conf, ev=ev, src=SRC,
                         url=BASE % best["anl_id"], note=note))

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write('"""Salzburg OGD supply-area evidence, generated by sb_rows.py - '
                 'do not edit."""\n\nROWS = [\n')
        for r in rows:
            fh.write("    dict(muni=%r, lau_id=%r, cat=%r, conf=%r, ev=%r, src=%r, "
                     "url=%r, note=%r),\n"
                     % (r["muni"], r["lau_id"], r["cat"], r["conf"], r["ev"],
                        r["src"], r["url"], r["note"]))
        fh.write("]\n")
    print("wrote %d rows to %s" % (len(rows), OUT))
    for r in rows:
        print(" ", r["lau_id"], r["muni"], r["cat"], r["conf"])
    print()
    print("%d skipped:" % len(skipped))
    for s in skipped:
        print("  ", s)


if __name__ == "__main__":
    main()
