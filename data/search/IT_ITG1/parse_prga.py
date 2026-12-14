#!/usr/bin/env python3
"""Per-comune water sources from the Sicilian PRGA (Piano Regolatore Generale degli Acquedotti).

Source document (opened 2026-12-10):
  Regione Siciliana, Piano di Tutela delle Acque della Sicilia, All. 17
  "Piano Regolatore Generale degli Acquedotti 2006" (SOGESID, dicembre 2007)
  https://www.regione.sicilia.it/system/files/2021-07/all.17%20-%20prga.pdf

The document holds, for each of the nine Sicilian ATOs plus the Sovrambito, tables
R1 (wells), R2 (springs), R3 (reservoirs) and R4 (river diversions).  Every row is one
resource with the "Bacino di utenza della risorsa" it feeds - the comuni and frazioni that
receive that water - plus the annual volume used for drinking water.  This script turns
that into one record per (resource, utenza).

Usage:
  pdftotext -layout prga.pdf prga.txt
  python3 parse_prga.py prga.txt   ->  prga_utenze.csv
PDF and text file are NOT committed.
"""
import csv
import re
import sys

# 19AG00 G0023 S0001   (ATO, group, resource: P=pozzo, S=sorgente, L=invaso, F=derivazione)
ANCHOR = re.compile(r"^ {0,40}(19[A-Z]{2}00)\s+([GL]\d{4})\s+([PSFL]\d{4})\b(.*)$")
# "Agrigento - centro urbano", "Vittoria - Fraz. Scoglitti", "Bivona - C/da S. Rosalia"
UTENZA = re.compile(r"^\s{10,}([A-ZÀ-Ý][A-Za-zÀ-ÿ'’\.\(\)/ ]{2,40}?)\s+-\s+(\S.*?)\s*$")
VOL = re.compile(r"\d{1,3}(?:\.\d{3})+")
KIND = {"P": "Groundwater", "S": "Groundwater", "L": "Surface water", "F": "Surface water"}


def main(path: str) -> int:
    lines = open(path, encoding="utf-8", errors="replace").read().split("\n")

    recs = []
    cur = None
    section = None
    head = re.compile(r"Tabella\s+(SA|[A-Z]{2})\s*/\s*([A-Z]\d)")
    for ln in lines:
        h = head.search(ln)
        if h:
            section = h.group(2) if h.group(2).startswith("R") else None
            cur = None
        if section is None:
            continue
        m = ANCHOR.match(ln)
        if m:
            if cur:
                recs.append(cur)
            rest = m.group(4)
            vol = VOL.findall(rest)
            name = re.split(r"\s{2,}", rest.strip())[0] if rest.strip() else ""
            cur = {
                "ato": m.group(1)[2:4],
                "tipo": m.group(3)[0],
                "codice": f"{m.group(1)} {m.group(2)} {m.group(3)}",
                "nome": re.sub(r"\s+", " ", name)[:80],
                "volume": vol[-1].replace(".", "") if vol else "",
                "utenze": [],
            }
        elif cur is not None:
            u = UTENZA.match(ln)
            if u:
                cur["utenze"].append((u.group(1).strip(), re.sub(r"\s+", " ", u.group(2)).strip()))
    if cur:
        recs.append(cur)

    rows = []
    for r in recs:
        for comune, dettaglio in r["utenze"]:
            rows.append({
                "ato": r["ato"],
                "tipo": r["tipo"],
                "categoria": KIND[r["tipo"]],
                "codice_risorsa": r["codice"],
                "risorsa": r["nome"],
                "volume_m3": r["volume"],
                "comune_utenza": comune,
                "dettaglio_utenza": dettaglio,
            })

    with open("prga_utenze.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else
                           ["ato", "tipo", "categoria", "codice_risorsa", "risorsa",
                            "volume_m3", "comune_utenza", "dettaglio_utenza"])
        w.writeheader()
        w.writerows(rows)
    print(f"risorse: {len(recs)} | righe utenza: {len(rows)}")
    for r in recs[:5]:
        print(r["codice"], r["nome"], r["volume"], r["utenze"][:4])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
