#!/usr/bin/env python3
"""Download the canton Valais register of public drinking-water catchments (a read-only search helper).

    python data/search/CH_VS/fetch_register.py

Source: opendata.swiss dataset "Grundwasseraustritte, Fassungen und Anreicherungsanlagen" / "Résurgences, captages et
installations d'alimentation artificielle", owner Canton du Valais — Service de l'environnement (SEN), metadata record
13c8d6a0-0e83-4971-a976-4be0865d873c. The points are published as an ArcGIS Feature Service:
services1.arcgis.com/rMlsWo8szOzlrpCq/ArcGIS/rest/services/eaux_souterrainesSPE/FeatureServer/Sources_Public
Fields used: COMMUNE_NOM, TYPE_FR (Source/Puits), USAGE_FR, tapped (Y/N), CAPTAGE_FR.
The downloaded JSON is not committed; it is written to /tmp/opencode/register_sources_public.json and read from
there by build_csv.py.
"""
import json
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
URL = ("https://services1.arcgis.com/rMlsWo8szOzlrpCq/ArcGIS/rest/services/eaux_souterrainesSPE/"
       "FeatureServer/Sources_Public/query?where=1%3D1&outFields=*&returnGeometry=false&f=json&resultRecordCount=5000")


def main():
    r = requests.get(URL, timeout=180, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    d = r.json()
    assert "features" in d, d.keys()
    out = Path("/tmp/opencode/register_sources_public.json")
    out.write_text(json.dumps(d), encoding="utf-8")
    print(f"{len(d['features'])} intake points written to {out}")


if __name__ == "__main__":
    main()
