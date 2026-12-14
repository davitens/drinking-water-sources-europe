#!/usr/bin/env python3
"""Build data/search/CH_GL.csv for Kanton Glarus.

Two passes, in the order of CONTRIBUTING.md:

1. Region-wide pass over trinkwasser.ch (SVGW): every supply area whose point falls inside a
   Glarus LAU polygon, with the latest reading that carries a complete split. 15 areas fall in the
   canton, 14 of them in Glarus Nord and 1 in Glarus; **Glarus Süd has no area**, so the platform
   covers two of the three municipalities. Both of those already carry a trinkwasser.ch value in
   data/places_ch_communes.csv, which is kept in current_category and not re-researched.
2. The gap pass, which here is one municipality: Glarus Süd's own yearly consumer information
   ("Information über die Trinkwasserqualität von Glarus Süd 2024", in MANUAL).

Nothing here is guessed; a municipality without a statement stays `no source found`.
"""
import json
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RAW = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/ch_trinkwasser/karte.html")
LAU = Path("/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp")
OUT = ROOT / "data" / "search" / "CH_GL.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
        "notes", "water_body", "water_body_lat", "water_body_lon"]

TW = "trinkwasser.ch (SVGW) — Glarus supply-area pages"
GL_Sued = "Gemeinde Glarus Süd — Information über die Trinkwasserqualität von Glarus Süd 2024"
GL_Sued_URL = ("https://www.glarus-sued.ch/public/upload/assets/59562/"
               "Information%20%C3%BCber%20die%20Trinkwasserqualit%C3%A4t%20von%20Glarus%20S%C3%BCd"
               "%202024.pdf?fp=1740032754075")

MANUAL = {
    "CH1631": dict(
        found_category="Groundwater", confidence="high",
        evidence=("\"Herkunft des Wassers: Das Trinkwasser stammt, nebst den Grundwasserpumpwerken "
                  "Wyden in Schwanden und unterer Boden in Mitlödi, aus Quellwasser.\" (Origin of the "
                  "water: apart from the groundwater pumping works Wyden in Schwanden and Unterer "
                  "Boden in Mitlödi, the drinking water comes from spring water.) Springs and "
                  "groundwater are both groundwater. The same sheet reports 120 drinking-water samples "
                  "in 2024, 20% of the water untreated and 80% gently disinfected with UV light, and "
                  "lists all 24 supply zones with their hardness (5.5 to 25.0 °fH) and nitrate "
                  "(below 2 to 2.6 mg/l): Betschwanden, Braunwald, Diesbach, Elm Dorf, Elm Empächli, "
                  "Elm Obererbs, Elm Steinibach, Elm Töniberg, Elm Wald, Engi, Haslen, Hätzingen, "
                  "Leuggelbach, Linthal, Linthal Auen Schülfen, Linthal Auen Stürcken, Luchsingen, "
                  "Matt, Mitlödi, Nidfurn, Rüti, Schwanden, Schwändi, Sool."),
        source_name=GL_Sued, source_url=GL_Sued_URL, year="2024", status="found",
        notes=("municipality-level: the municipality's own consumer information, which it owes under "
               "the Informationspflicht der Trinkwasserverteiler (the inspectorate for Glarus is the "
               "Veterinär- und Lebensmittelamt Graubünden). Published in the Online-Schalter under "
               "Tiefbau und Werke, product 576; the 2024 edition is the newest one there on "
               "2026-12-10. It covers the whole municipality: the 24 zones it lists are the four "
               "supply areas of the Abteilung Wasserversorgung (Sernftal, Schwanden, Grosstal, "
               "Braunwald). No share between the two groundwater pumping works and the springs is "
               "given, and none is needed: both are groundwater.")),
}

# documented negatives from the gap pass: lau_id -> note
NOSOURCE = {}

# The area page to cite for a municipality with several trinkwasser.ch areas. Both were opened on
# 2026-12-10. (data/places_ch_communes.csv carries these URLs cut off at the numeric id — .../2917
# and .../3442 — and those truncated addresses answer 404, so they are not reused here.)
PREFERRED = {
    "CH1630": "https://trinkwasser.ch/de/versorger/976/wasserversorgung-glarus-nord/2917/niederurnen",
    "CH1632": "https://trinkwasser.ch/de/versorger/681/technische-betriebe-glarus/3442/gemeinde-glarus",
}


def classify(rd):
    g = rd["spring_water"] + rd["ground_water"]
    s, b = rd["lake_water"], rd["bought_in"]
    if b >= 50:
        return None
    return "Groundwater" if g > 50 else "Surface water" if s > 50 else "Mixed"


def main():
    muni = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    existing = pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype={"lau_id": str})
    existing = existing[existing["country"] == "CH"].set_index("lau_id")

    t = RAW.read_text(encoding="utf-8")
    regions = json.JSONDecoder().raw_decode(t[t.find("var regions = ") + len("var regions = "):])[0]
    areas = []
    for reg in regions:
        rd = [x for x in reg["readings"] or []
              if None not in (x["spring_water"], x["ground_water"], x["lake_water"], x["bought_in"])
              and x["spring_water"] + x["ground_water"] + x["lake_water"] + x["bought_in"] >= 90]
        if not rd:
            continue
        latest = max(rd, key=lambda x: x["year"])
        url = re.findall(r'href="([^"]+)"', (reg["tooltip"] or {}).get("de", ""))
        areas.append({"area": reg["name"], "supplier": (reg["supplier"] or {}).get("name", ""),
                      "year": latest["year"], "spring": latest["spring_water"],
                      "ground": latest["ground_water"], "lake": latest["lake_water"],
                      "bought": latest["bought_in"], "category": classify(latest),
                      "url": url[0] if url else "", "lon": reg["long"], "lat": reg["lat"]})
    a = pd.DataFrame(areas)
    pts = gpd.GeoDataFrame(a, geometry=gpd.points_from_xy(a["lon"], a["lat"]), crs=4326)
    lau = gpd.read_file(LAU, where="CNTR_CODE='CH'")[["LAU_ID", "geometry"]]
    lau = lau[lau["LAU_ID"].isin(muni["LAU_ID"])]
    j = gpd.sjoin(pts, lau, predicate="within").sort_values("year")

    rows = []
    for lid in muni["LAU_ID"]:
        name = muni.loc[muni["LAU_ID"] == lid, "LAU_NAME"].iloc[0]
        pop = muni.loc[muni["LAU_ID"] == lid, "POP_2021"].iloc[0]
        cur_cat = existing["category"].get(lid, "")
        cur_type = existing["value_type"].get(lid, "")
        d = j[j["LAU_ID"] == lid]
        row = dict(country="CH", lau_id=lid, municipality=name,
                   population="" if pd.isna(pop) else int(pop),
                   current_category=cur_cat or "", current_value_type=cur_type or "",
                   water_body="", water_body_lat="", water_body_lon="")
        if len(d) and d["category"].notna().any():
            cats = set(d["category"].dropna())
            ev = " | ".join(f"{x.area} ({x.supplier}, {int(x.year)}): spring {int(x.spring)}%, "
                            f"ground {int(x.ground)}%, lake {int(x.lake)}%, bought in {int(x.bought)}%"
                            for x in d.itertuples() if x.category)
            cat = cats.pop() if len(cats) == 1 else "Mixed"
            newest = d[d["category"].notna()].iloc[-1]
            if cur_cat:
                # Cite one of this municipality's area pages explicitly (see PREFERRED).
                url = PREFERRED.get(lid) or newest.url
                row.update(found_category=cur_cat, confidence="high", evidence=ev,
                           source_name=TW, source_url=url, year=str(int(d["year"].max())),
                           status="found",
                           notes=("region-wide: trinkwasser.ch (SVGW) supplier reading, already the "
                                  "value in data/places_ch_communes.csv; not re-researched in this "
                                  "pass, only recorded. Shares published by the supplier for its "
                                  f"supply areas in this municipality ({len(d)} area pages on the "
                                  "supplier account; source_url is one of them)."))
            else:
                row.update(found_category=cat, confidence="high", evidence=ev,
                           source_name=TW, source_url=newest.url, year=str(int(d["year"].max())),
                           status="found",
                           notes=("region-wide: trinkwasser.ch supplier readings (SVGW platform). Shares "
                                  "published by the supplier for its supply area, placed in the "
                                  "municipality that contains the area's point."))
        elif lid in MANUAL:
            row.update(MANUAL[lid])
            if cur_cat:
                row["current_category"] = cur_cat
                row["current_value_type"] = cur_type
                row["notes"] += (" The existing trinkwasser.ch value for this municipality is recorded "
                                 "in current_category and not re-researched here.")
        else:
            row.update(found_category="", confidence="", evidence="", source_name="", source_url="",
                       year="", status="no source found",
                       notes=NOSOURCE.get(lid, "not searched (time box)"))
        rows.append(row)

    out = pd.DataFrame(rows)[COLS]
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT} ({len(out)} rows)")
    print(out["status"].value_counts().to_string())
    print(out.groupby("status")["population"].apply(
        lambda s: pd.to_numeric(s, errors="coerce").sum()).to_string())
    print(out["found_category"].value_counts().to_string())
    print(out["confidence"].value_counts().to_string())


if __name__ == "__main__":
    main()
