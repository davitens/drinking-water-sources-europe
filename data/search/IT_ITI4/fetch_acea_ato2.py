#!/usr/bin/env python3
"""Read the Acea Ato 2 (ATO2 Roma) per-supply-zone water-quality sheets.

The zone list is the GeoJSON used by the map on
https://www.aceaato2.a-acqua.it/qualita-acqua :
  /content/dam/acea-ato2/json/mappa-qualita-ato-2.json
Each zone has a PDF whose right-hand column "Fonti di approvvigionamento" names the
source(s) serving that supply zone.  PDFs are cached under /tmp/opencode/ato2 and NOT
committed.  Output: data/search/IT_ITI4/acea_ato2_zones.csv (one row per zone).
"""
import csv
import json
import re
import subprocess
import time
from pathlib import Path

BASE = "https://www.aceaato2.a-acqua.it"
OUT = Path(__file__).resolve().parent / "acea_ato2_zones.csv"
CACHE = Path("/tmp/opencode/ato2")


def get(url: str) -> bytes:
    return subprocess.run(["curl", "-sL", "--max-time", "60", url],
                          capture_output=True).stdout


JUNK = re.compile(r"(°C|µS/cm|NTU|mg/L|µg/L|Scala Pt|Diluiz|tasso diluz|^[\s\d.,<>/pH-]+$)")


def fonte_of(pdf: Path) -> str:
    """The right-hand 'Fonti di approvvigionamento' paragraph of the sheet."""
    t = subprocess.run(["pdftotext", "-layout", "-x", "290", "-y", "50",
                        "-W", "305", "-H", "560", str(pdf), "-"],
                       capture_output=True, text=True).stdout
    keep = [ln.strip() for ln in t.split("\n") if ln.strip() and not JUNK.search(ln)]
    s = " ".join(keep)
    m = re.search(r"Fonti di approvvigionamento(.*?)Trattamenti", s)
    return (m.group(1) if m else s).strip()


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    meta = json.loads(get(f"{BASE}/content/dam/acea-ato2/json/mappa-qualita-ato-2.json"))
    rows = []
    for i, f in enumerate(meta["features"], 1):
        p = f["properties"]
        link = p["link"].replace("mappe-qualità", "mappe-qualita")
        slug = link.rsplit("/", 1)[-1]
        pdf = CACHE / slug
        if not pdf.exists() or pdf.stat().st_size < 5000:
            pdf.write_bytes(get(BASE + link))
            time.sleep(0.2)
        fonte = fonte_of(pdf)
        rows.append({"comune": p["comune"], "zona": p["name"],
                     "fonte": fonte, "url_pdf": BASE + link})
        if i % 25 == 0:
            print(i, "/", len(meta["features"]), flush=True)
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "zones,", len({r['comune'] for r in rows}), "comuni ->", OUT)


if __name__ == "__main__":
    main()
