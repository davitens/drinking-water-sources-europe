#!/usr/bin/env python3
"""Round 5 of the Lombardia (ITC4) search: apply the per-comune statements found in
the PGT elaborati served by Regione Lombardia's PGTWEB portal (Brescia, Varese,
Monza e Brianza) and in Lereti's plant pages (Como, Brunate).

Only rows whose evidence is a per-comune (or per-scheme-for-that-comune) statement
are moved from `needs check` to `found`; every other row is left untouched and no
found row is modified. The statements live in `round5_decisions.py`; each quote is
checked against the text extracted from the PGTWEB PDF (expects the elaborati cached
in /tmp/opencode/pgt, see the README round 5 section).

Run from the repository root:
    python data/search/IT_ITC4/apply_round5.py
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV = BASE.parent / "IT_ITC4.csv"
CACHE = Path("/tmp/opencode/pgt")
URL = "https://www.multiplan.servizirl.it/pgtwebn/#/public/dettaglio-piano/{}/dati-generali"
PGT_GENERIC = ("Regione Lombardia, PGTWEB - archivio dei PGT comunali "
               "(elaborati del PGT: componente geologica, documento di piano, piano dei servizi)")

sys.path.insert(0, str(BASE))
from round5_decisions import D  # noqa: E402


def text_of(id_file):
    pdf = CACHE / f"{id_file}.pdf"
    txt = CACHE / f"{id_file}.txt"
    if not txt.exists() and pdf.exists():
        subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], capture_output=True)
    return re.sub(r"\s+", " ", txt.read_text(errors="ignore")) if txt.exists() else ""


def main():
    rows = list(csv.DictReader(CSV.open()))
    header = list(rows[0].keys())
    moved = skipped = 0
    for r in rows:
        d = D.get(r["lau_id"])
        if not d:
            continue
        if r["status"] != "needs check":
            print("SKIP (already found)", r["lau_id"], r["municipality"])
            skipped += 1
            continue
        if d.get("idfile"):
            txt = text_of(d["idfile"])
            q = re.sub(r"\s+", " ", d["quote"])
            if q not in txt:
                print("QUOTE NOT FOUND", r["lau_id"], d["idfile"], q[:70])
                skipped += 1
                continue
        r["status"] = "found"
        r["found_category"] = d["cat"]
        r["confidence"] = "medium"
        r["evidence"] = f'{d["en"]} ["{d["quote"]}"]'
        r["source_name"] = (PGT_GENERIC if d.get("idfile") else d["src"])
        r["source_url"] = d.get("url") or URL.format(d["idpiano"])
        r["year"] = str(d["year"])
        r["notes"] = d["notes"]
        r["water_body"] = d.get("water_body", "")
        moved += 1
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"moved {moved}, skipped {skipped}")


if __name__ == "__main__":
    main()
