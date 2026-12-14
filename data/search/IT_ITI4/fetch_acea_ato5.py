#!/usr/bin/env python3
"""Acea Ato 5 (ATO5 Frosinone) supply basins.

The map on https://www.aceaato5.a-acqua.it/qualita-acqua is fed by
/content/dam/acea-ato5/json/old/mappa-qualita-ato-5.json . Each feature is a supply
basin with a COD_COMUNE (ISTAT code), a LOCALITA and a DESCRIZ line of the form
"Comune di Supino (FR)  Fonte: Capo Fiume ...".  The per-basin PDF
(Codice L_5) carries "La zona e' servita dalla fonte: ...".
Output: data/search/IT_ITI4/acea_ato5_basins.csv (one row per comune/basin).
"""
import csv
import json
import re
import subprocess
from pathlib import Path

BASE = "https://www.aceaato5.a-acqua.it"
JSON_URL = BASE + "/content/dam/acea-ato5/json/old/mappa-qualita-ato-5.json"
MAP = BASE + "/qualita-acqua"
OUT = Path(__file__).resolve().parent / "acea_ato5_basins.csv"

ALIAS = {"San Donato Val Comino": "San Donato Val di Comino"}


def main() -> None:
    raw = subprocess.run(["curl", "-sL", "--max-time", "90", JSON_URL],
                         capture_output=True).stdout
    meta = json.loads(raw)
    rows = {}
    for f in meta["features"]:
        p = f["properties"]
        desc = re.sub(r"\s+", " ", p["DESCRIZ"]).strip()
        m = re.search(r"Fonte:\s*(.+?)\s*La relazione", desc)
        if not m:
            continue
        fonte = m.group(1).strip()
        comune = ALIAS.get(p["LOCALITA"], p["LOCALITA"])
        pdf = p.get("Codice L_5") or ""
        url = BASE + pdf if pdf else MAP
        rows[(comune, fonte)] = {"comune": comune, "fonte": fonte, "url_pdf": url}
    # a few sheets are missing on the server: point those rows at the zone map instead
    for key, r in rows.items():
        code = subprocess.run(["curl", "-sL", "-o", "/dev/null", "-w", "%{http_code}",
                               "--max-time", "30", r["url_pdf"]],
                              capture_output=True, text=True).stdout
        if code != "200":
            r["url_pdf"] = MAP
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["comune", "fonte", "url_pdf"])
        w.writeheader()
        w.writerows(rows.values())
    print(len(rows), "comune/source pairs,", len({r['comune'] for r in rows.values()}), "comuni ->", OUT)


if __name__ == "__main__":
    main()
