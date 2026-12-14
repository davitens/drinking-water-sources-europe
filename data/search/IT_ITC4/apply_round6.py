#!/usr/bin/env python3
"""Round 6 of the Lombardia (ITC4) search: apply the per-comune statements found in
the PGT elaborati served by Regione Lombardia's PGTWEB portal for the comuni left
`needs check` after round 5.

Rows whose elaborato states what feeds the municipal aqueduct move to `found`
(medium, per-comune). Rows whose elaborato names both groundwater and a surface
intake without a share keep `needs check`; only their evidence is enriched with
the quote. No `found` row is modified or deleted.

Run from the repository root (expects the elaborati cached in /tmp/opencode/pgt,
see the README round 6 section):
    python data/search/IT_ITC4/apply_round6.py
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV = BASE.parent / "IT_ITC4.csv"
CACHE = Path("/tmp/opencode/pgt")
OUT = Path("/tmp/opencode/pgt_out")
URL = "https://www.multiplan.servizirl.it/pgtwebn/#/public/dettaglio-piano/{}/dati-generali"
PGT = ("Regione Lombardia, PGTWEB — archivio dei PGT comunali "
       "(elaborati del PGT: componente geologica, documento di piano, piano dei servizi)")

sys.path.insert(0, str(BASE))
from round6_decisions import D  # noqa: E402


def flat(id_file):
    pdf = CACHE / f"{id_file}.pdf"
    txt = CACHE / f"{id_file}.txt"
    if not txt.exists() and pdf.exists():
        subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], capture_output=True)
    if not txt.exists():
        return ""
    t = txt.read_text(errors="ignore")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n+", " ", t)
    return re.sub(r"\s+", " ", t)


def sentence(text, match):
    i = text.find(match)
    if i < 0:
        return None
    a = text.rfind(". ", 0, i) + 2
    b = text.find(". ", i + len(match))
    return text[a:b + 1].strip() if b > 0 else text[a:].strip()


def elaborato(lau, id_file):
    p = OUT / f"{lau}.json"
    if not p.exists():
        return ""
    for h in json.loads(p.read_text())["hits"]:
        if h["idFile"] == id_file:
            return h["nomeFile"]
    return ""


def main():
    rows = list(csv.DictReader(CSV.open()))
    header = list(rows[0].keys())
    moved = doc = skipped = 0
    for r in rows:
        d = D.get(r["lau_id"])
        if not d:
            continue
        if r["status"] != "needs check":
            print("SKIP (already found)", r["lau_id"], r["municipality"])
            skipped += 1
            continue
        q = sentence(flat(d["idfile"]), d["match"])
        if not q:
            print("QUOTE NOT FOUND", r["lau_id"], d["idfile"], d["match"][:60])
            skipped += 1
            continue
        piano = d["idpgt"]
        if d["cat"]:
            r["status"] = "found"
            r["found_category"] = d["cat"]
            r["confidence"] = "medium"
            r["evidence"] = f'{d["en"]} ["{q}"]'
            r["source_name"] = PGT
            r["source_url"] = URL.format(piano)
            r["year"] = str(d["year"])
            r["notes"] = d["notes"]
            r["water_body"] = d.get("water_body", "")
            moved += 1
        else:
            r["evidence"] = (r["evidence"].rstrip() + " The comune's own PGT adds: "
                             + d["en"] + f' ["{q}"] (PGTWEB, piano {piano}, elaborato '
                             + f"'{elaborato(r['lau_id'], d['idfile'])}').")
            r["notes"] = d["notes"]
            doc += 1
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"moved {moved}, documented {doc}, skipped {skipped}")


if __name__ == "__main__":
    main()
