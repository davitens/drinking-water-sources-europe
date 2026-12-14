#!/usr/bin/env python3
"""Add the water_body columns to IT_ITC1.csv and name the water body of the surface-intake rows.

The names are the ones printed in the ATO 2 Piano d'Ambito annex A1.2.2 ("Nome" column of
every work whose "Tipologia" is "Acque superficiali"); the coordinates are the same annex's
"Coordinate X/Y" (UTM WGS84 32N), converted to WGS84 here.

    python add_water_bodies.py fonti_ato2.txt [--write]
"""

import collections
import csv
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data" / "search" / "IT_ITC1.csv"
FIELDS = ["water_body", "water_body_lat", "water_body_lon"]
ALIAS = {
    "borgovercelli": "Borgo Vercelli",
    "donato serve netro": "Donato",
    "motta dei conti": "Motta de' Conti",
    "roppolo serve cavaglia": "Roppolo",
    "sala biellese serve zubiena madonnina": "Sala Biellese",
}


def norm(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def main():
    text_path = pathlib.Path(sys.argv[1])
    write = "--write" in sys.argv
    rows = list(csv.DictReader(CSV_PATH.open(newline="", encoding="utf-8")))
    names = {norm(r["municipality"]): r["municipality"] for r in rows}

    surface = collections.defaultdict(list)
    for line in text_path.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^[A-Z]{3}\d{3}\s", line.strip()):
            continue
        fields = [f.strip() for f in re.split(r"\s{2,}", line.strip()) if f.strip()]
        comune = ci = None
        for i in range(3, len(fields)):
            key = norm(fields[i])
            if key in names or key in ALIAS:
                comune, ci = names.get(key) or ALIAS[key], i
                break
        ti = None
        if ci is not None:
            for i in range(ci + 1, len(fields)):
                if fields[i] in ("Sorgente", "Pozzo", "Acque superficiali"):
                    ti = i
                    break
        if ti is None or fields[ti] != "Acque superficiali" or "ATTUALMENTE NON IN USO" in line.upper():
            continue
        rest = fields[ti + 1:]
        di = next((i for i, f in enumerate(rest) if f.upper() == "CONTINUO"), None)
        flow = 0.0
        if di is not None:
            for token in (rest[di - 1], rest[di - 3]):
                try:
                    flow = max(flow, float(token.replace(".", "").replace(",", ".")))
                except (ValueError, IndexError):
                    pass
        surface[comune].append(
            {
                "nome": fields[ci + 1],
                "x": float(fields[1].replace(".", "").replace(",", ".")),
                "y": float(fields[2].replace(".", "").replace(",", ".")),
                "flow": flow,
            }
        )

    from pyproj import Transformer

    to_wgs84 = Transformer.from_crs("EPSG:32632", "EPSG:4326", always_xy=True)
    filled = 0
    for row in rows:
        for field in FIELDS:
            row.setdefault(field, "")
        if row.get("found_category") != "Surface water":
            continue
        works = surface.get(row["municipality"])
        if not works:
            continue
        works.sort(key=lambda w: -w["flow"])
        row["water_body"] = "; ".join(w["nome"] for w in works)
        coords = [to_wgs84.transform(w["x"], w["y"]) for w in works]
        row["water_body_lat"] = "; ".join(f"{lat:.5f}" for lon, lat in coords)
        row["water_body_lon"] = "; ".join(f"{lon:.5f}" for lon, lat in coords)
        filled += 1

    print(f"water body filled for {filled} surface-water rows")
    for row in rows:
        if row.get("water_body"):
            print(f'  {row["municipality"]}: {row["water_body"]} ({row["water_body_lat"]} / {row["water_body_lon"]})')
    if write:
        with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print("written", CSV_PATH)


if __name__ == "__main__":
    main()
