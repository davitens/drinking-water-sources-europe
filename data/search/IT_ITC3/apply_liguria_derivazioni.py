#!/usr/bin/env python3
"""Fill the gap rows of data/search/IT_ITC3.csv from the Regione Liguria derivations register.

Reads
- IT_ITC3/liguria_derivazioni_umano.csv   per-comune counts of the drinking-water ("uso umano")
                                          abstraction works of strato "Piccole Derivazioni" (WFS
                                          M1916:L6304), produced by fetch_derivazioni.py
- IT_ITC3.csv                             the file to patch

It never deletes or rewrites a `found` row: only rows whose status is not `found` are touched, and a
row is promoted to `found` only when the register places at least one drinking-water abstraction in
the comune and none of them is a surface intake. Where springs, wells and surface intakes all appear
the row stays `needs check`: the register publishes no volume per work, so no kind can be shown to
supply more than half of the comune.

Usage:  python3 data/search/IT_ITC3/apply_liguria_derivazioni.py
"""
import csv
import re
import unicodedata
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSV = HERE.parent / "IT_ITC3.csv"
EXTRA = HERE / "liguria_derivazioni_umano.csv"

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]

SRC_NAME = "Regione Liguria — Derivazioni idriche, strato 'Piccole Derivazioni' (WFS M1916:L6304)"
WFS = ("https://geoservizi.regione.liguria.it/geoserver/M1916/ows?service=WFS&version=2.0.0"
       "&request=GetFeature&typeNames=M1916:L6304&outputFormat=application/json&CQL_FILTER=")
YEAR = "2026"

# the ATO Centro-Est publishes one page per comune with the operator of each service
ATO = ("ATO Centro-Est — scheda del comune (Città Metropolitana di Genova)",
       "https://ambiente.cittametropolitana.genova.it/it/comune/{}", "2026")
ATO_COMUNI = {
    "Serra Riccò": "serra-ricc%C3%B2",
    "Zoagli": "zoagli",
    "Coreglia Ligure": "coreglia-ligure",
}

NO_WORK = {
    "Vallecrosia", "San Biagio della Cima", "Soldano", "Isolabona", "Serra Riccò", "Zoagli",
}


def url_for(register_name):
    cql = "nome_comune_punto='{}' AND tipo_uso='UMANO'".format(register_name.replace("'", "''"))
    return WFS + urllib.parse.quote(cql)


def norm(s):
    """Same normalisation as fetch_derivazioni.py, so the LAU spelling finds the extract key."""
    s = (s or "").strip()
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    s = s.replace("'", " ").replace(".", " ").replace("-", " ")
    return re.sub(r"\s+", " ", s).strip()


def main():
    rows = list(csv.DictReader(CSV.open(encoding="utf-8", newline="")))
    counts = {r["comune"]: r for r in csv.DictReader(EXTRA.open(encoding="utf-8", newline=""))
              if r["layer"] == "L6304"}

    changed = promoted = 0
    for r in rows:
        if r["status"] == "found":
            continue
        c = counts.get(norm(r["municipality"]))
        if c is None:
            if r["municipality"] in ATO_COMUNI:
                name, url, year = ATO
                r["evidence"] = (
                    "The Regione Liguria derivations register records no drinking-water ('uso umano') "
                    "abstraction work whose point lies in the comune, and the ATO Centro-Est's sheet for "
                    "the comune names the acquedotto operator: 'Gestore Acquedotto: IRETI S.P. A.' No "
                    "statement of the source of the water was found.")
                r["source_name"], r["source_url"], r["year"] = name, url.format(ATO_COMUNI[r["municipality"]]), year
                r["status"] = "needs check"
                r["found_category"] = r["confidence"] = ""
                r["notes"] = ("needs check: the register lists no potable abstraction in the comune, so the water "
                              "is imported; the acquedotto operator is now established (Ireti S.p.A.) but not its source.")
            else:
                r["notes"] = ("no source found: the Regione Liguria derivations register lists no drinking-water "
                              "('uso umano') abstraction work in the comune and no other statement was found.")
            changed += 1
            continue

        springs, wells = int(c["springs"]), int(c["wells"])
        surface, other = int(c["surface_intakes"]), int(c["not_classified"])
        total = int(c["total"])
        parts = [f"{springs} 'SORGENTE'" + (" (springs)" if springs != 1 else " (spring)"),
                 f"{wells} 'POZZO'" + (" (wells)" if wells != 1 else " (well)"),
                 f"{surface} 'PRESA SUPERFICIALE'" + (" (surface intakes)" if surface != 1 else " (surface intake)")]
        if other:
            parts.append(f"{other} 'N.D.'")
        head = (f"The Regione Liguria 'Derivazioni Idriche' register, strato 'Piccole Derivazioni', returns "
                f"{total} works with 'tipo_uso' = 'UMANO' whose point lies in the comune of "
                f"{c['register_name']}: " + ", ".join(parts) + ". ")
        if surface == 0:
            ev = head + ("Every drinking-water abstraction the register places in the comune is a spring or a "
                         "well and none is a surface intake; the register publishes no volume per work.")
            note = ("per-comune register of the drinking-water abstraction works located in the comune; springs "
                    "and wells both count as Groundwater. The register gives the works, not the volume each supplies.")
            r["status"], r["found_category"], r["confidence"] = "found", "Groundwater", "medium"
            promoted += 1
        else:
            ev = head + ("Springs, wells and surface intakes are all recorded for the comune and the register gives "
                         "no volume per work, so no kind can be shown to supply more than half.")
            note = ("needs check: the register documents springs, wells and surface intakes in the comune but no "
                    "share of the volume of each; the works are listed, the mix is not.")
            r["status"], r["found_category"], r["confidence"] = "needs check", "", ""
        r["evidence"] = ev
        r["source_name"], r["source_url"], r["year"] = SRC_NAME, url_for(c["register_name"]), YEAR
        r["notes"] = note
        changed += 1

    with CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print(f"{changed} rows updated, {promoted} promoted to found")


if __name__ == "__main__":
    main()
