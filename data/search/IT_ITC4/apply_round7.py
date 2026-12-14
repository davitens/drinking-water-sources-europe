#!/usr/bin/env python3
"""Round 7 of the Lombardia (ITC4) search: apply the per-comune statements found in
the PGT elaborati served by Regione Lombardia's PGTWEB portal (and, for Cairate,
in the PGT deposited on the Halley Lombardia portal).

Rows whose elaborato states what feeds the municipal aqueduct move to `found`
(medium, per-comune). Rows whose elaborato names both groundwater and a surface
intake without a share keep `needs check`; only their evidence is enriched with
the quote. No `found` row is modified or deleted.

Run from the repository root (expects the elaborati cached in /tmp/opencode/pgt7,
see the README round 7 section):
    python data/search/IT_ITC4/apply_round7.py
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV = BASE.parent / "IT_ITC4.csv"
CACHE = Path("/tmp/opencode/pgt7/cache")
URL = "https://www.multiplan.servizirl.it/pgtwebn/#/public/dettaglio-piano/{}/dati-generali"
PGT = ("Regione Lombardia, PGTWEB — archivio dei PGT comunali "
       "(elaborati del PGT: componente geologica, documento di piano, piano dei servizi)")

sys.path.insert(0, str(BASE))
from round7_decisions import D, DOC  # noqa: E402


def flat_file(id_file):
    pdf = CACHE / f"{id_file}.pdf"
    txt = CACHE / f"{id_file}.txt"
    if not txt.exists() and pdf.exists():
        subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], capture_output=True)
    if not txt.exists():
        return ""
    return flat(txt.read_text(errors="ignore"))


def flat(text):
    t = re.sub(r"[ \t]+", " ", text)
    t = re.sub(r"\s*\n\s*", " ", t)
    return re.sub(r"\s+", " ", t)


def has(haystack, needle):
    return flat(needle).lower() in haystack.lower()


def main():
    rows = list(csv.DictReader(CSV.open()))
    header = list(rows[0].keys())
    moved = doc = skipped = 0
    for r in rows:
        lau = r["lau_id"]
        d = D.get(lau)
        doc_row = DOC.get(lau)
        if not d and not doc_row:
            continue
        if r["status"] != "needs check":
            print("SKIP (already found)", lau, r["municipality"])
            skipped += 1
            continue
        if d:
            text = (flat(Path(d["text"]).read_text(errors="ignore"))
                    if d.get("text") else flat_file(d["idfile"]))
            if not has(text, d["quote"]):
                print("QUOTE NOT FOUND", lau, d.get("idfile"), d["quote"][:70])
                skipped += 1
                continue
            r["status"] = "found"
            r["found_category"] = d["cat"]
            r["confidence"] = "medium"
            r["evidence"] = f'{d["en"]} ["{d["quote"]}"]'
            r["source_name"] = d.get("src") or PGT
            r["source_url"] = d.get("url") or URL.format(d["idpiano"])
            r["year"] = str(d["year"])
            r["notes"] = d["notes"]
            r["water_body"] = ""
            moved += 1
        if doc_row:
            text = (flat(Path(doc_row["text"]).read_text(errors="ignore"))
                    if doc_row.get("text") else flat_file(doc_row["idfile"]))
            if not has(text, doc_row["quote"]):
                print("DOC QUOTE NOT FOUND", lau, doc_row.get("idfile"),
                      doc_row["quote"][:70])
                skipped += 1
                continue
            if r["status"] == "found":
                r["notes"] = (r["notes"].rstrip() + " " + doc_row["en"]).strip()
            else:
                r["evidence"] = (r["evidence"].rstrip() + " " + doc_row["en"]
                                 + f' ["{doc_row["quote"]}"]')
                r["notes"] = doc_row["notes"]
            doc += 1
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"moved {moved}, documented {doc}, skipped {skipped}")


if __name__ == "__main__":
    main()
