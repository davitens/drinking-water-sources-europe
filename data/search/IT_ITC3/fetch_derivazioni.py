#!/usr/bin/env python3
"""Regenerate IT_ITC3/liguria_derivazioni_umano.csv from the Regione Liguria WFS.

Source: Regione Liguria, "Derivazioni Idriche" (geoportale id 1916), GeoServer workspace M1916.
  * M1916:L6303  "Grandi Derivazioni"
  * M1916:L6304  "Piccole Derivazioni"
Every feature is one point of abstraction ("opera di presa") or of restitution, with the fields
  tipo_uso          use of the derivation ("UMANO" = drinking water)
  tipo_presa        kind of work: SORGENTE | POZZO | PRESA SUPERFICIALE | N.D.
  nome_comune_punto comune where the work stands
  nome_comune_conc  comune of the concession
  concessionari     holder(s) of the concession
  portata_media     mean discharge, l/s (0 or null on many rows)

The layer is updated dynamically by the regional Difesa del Suolo offices; the metadata record
(http://srvcarto.regione.liguria.it/geoservices/REST/metadata/scheda_xml/1916) is dated 2026-12-14
and licenses the data CC BY 4.0.

Nothing downloaded is committed. Usage:
    python3 data/search/IT_ITC3/fetch_derivazioni.py            # writes the extract next to this file
"""
import csv
import json
import re
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "liguria_derivazioni_umano.csv"
WFS = ("https://geoservizi.regione.liguria.it/geoserver/M1916/ows?service=WFS&version=2.0.0"
       "&request=GetFeature&typeNames=M1916:{layer}&outputFormat=application/json&count={count}"
       "&startIndex={start}")

# the register abbreviates a few names; map them onto the LAU 2021 spelling
ALIAS = {
    "S STEFANO D AVETO": "SANTO STEFANO D AVETO",
    "AQUILA DI ARROSCIA": "AQUILA D ARROSCIA",
    "S MARGHERITA LIGURE": "SANTA MARGHERITA LIGURE",
    "SAN COLOMBANO CERT": "SAN COLOMBANO CERTENOLI",
}


def norm(s):
    s = (s or "").strip()
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    s = s.replace("'", " ").replace(".", " ").replace("-", " ")
    return re.sub(r"\s+", " ", s).strip()


def features(layer):
    start = 0
    out = []
    while True:
        url = WFS.format(layer=layer, count=5000, start=start)
        with urllib.request.urlopen(url, timeout=180) as r:
            d = json.load(r)
        got = d["features"]
        out += got
        if len(got) < 5000:
            return out
        start += 5000


def main():
    agg = defaultdict(Counter)
    original = {}
    for layer in ("L6303", "L6304"):
        for f in features(layer):
            p = f["properties"]
            if not (p.get("tipo_uso") or "").startswith("UMANO"):
                continue
            raw = (p.get("nome_comune_punto") or "").strip()
            if not raw or raw == "+":          # a few rows carry no comune
                continue
            key = ALIAS.get(norm(raw), norm(raw))
            original.setdefault((key, layer), raw)
            agg[(key, layer)][p["tipo_presa"]] += 1
    rows = [{
        "comune": key,
        "register_name": original[(key, layer)],
        "layer": layer,
        "springs": c["SORGENTE"],
        "wells": c["POZZO"],
        "surface_intakes": c["PRESA SUPERFICIALE"],
        "not_classified": c["N.D."],
        "total": sum(c.values()),
    } for (key, layer), c in sorted(agg.items())]
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} comune/layer rows -> {OUT}")


if __name__ == "__main__":
    main()
