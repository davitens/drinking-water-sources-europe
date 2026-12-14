#!/usr/bin/env python3
"""Build data/search/CH_SH.csv for Kanton Schaffhausen.

Three passes, in the order of CONTRIBUTING.md:

1. Region-wide pass over trinkwasser.ch (SVGW): every supply area whose point falls inside a
   Schaffhausen LAU polygon, with the latest reading that carries a complete split (the four
   percentages sum to 90 or more). A kind above 50% wins; spring and groundwater count as
   Groundwater, lake water as Surface water. Municipalities that already have a value in
   data/places_ch_communes.csv keep it as current_category and the same category is written to
   found_category.
2. Municipality-level statements (Zweckverband Neunkirch-Gächlingen, Beringen, Hallau, Ramsen,
   Hemishofen) and the city of Schaffhausen's own water balance.
3. Utility-level statements of suppliers that name the municipalities they serve (RWV Reiat for
   Lohn and Stetten, Grundwassergewinnung Stadtforen for Buchberg and Rüdlingen), confidence=low.

Rows added by hand live in MANUAL; nothing here is guessed. Municipalities without a statement
stay `no source found` with the reason in notes.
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
OUT = ROOT / "data" / "search" / "CH_SH.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
        "notes", "water_body", "water_body_lat", "water_body_lon"]

TW = "trinkwasser.ch (SVGW) — Schaffhausen supply-area pages"
TW_IMPRESSUM = "https://trinkwasser.ch/impressum"
ZW_NK = "Zweckverband Wasserversorgung Neunkirch – Gächlingen — Trinkwasser-Information 2026"
ZW_NK_URL = ("https://www.neunkirch.ch/public/upload/assets/3927/"
             "Information%20Bev%C3%B6lkerung%202026.pdf?fp=1")
Beringen = "Gemeinde Beringen — Beringer Trinkwasser April 2026"
Beringen_URL = ("https://www.beringen.ch/uploads/files/pdf/Beringen%20Online/Dokumente/"
                "Tiefbau%20Dokumente/Beringer%20Trinkwasser%20April%202026.pdf")
Hallau = "Gemeinde Hallau — Wasserversorgung"
Hallau_URL = "https://hallau.ch/CMS/Webseite/x-22216305-DE.html"
Ramsen = "Gemeinde Ramsen — Wasserversorgung"
Ramsen_URL = "https://www.ramsen.ch/_rte/dienst/30281"
Hemishofen = "Gemeinde Hemishofen — Unser Trinkwasser braucht Schutz"
Hemishofen_URL = "https://www.hemishofen.ch/unser-trinkwasser-braucht-schutz/"
Stadt = "Stadt Schaffhausen — Verwaltungsbericht 2017 (Städtische Werke)"
Stadt_URL = "https://www.stadt-schaffhausen.ch/_rte/dokument/5042593"
RWV = "RWV Reiat Wasserversorgung Lohn Stetten Büttenhardt — supply area page (trinkwasser.ch)"
RWV_URL = ("https://trinkwasser.ch/de/versorger/910/rwv-reiat-wasserversorgung-lohn-stetten-"
           "buttenhardt/2795/rwv-reiat-wasserversorgung-lohn-stetten-buttenhardt")
GWS = "Grundwassergewinnung Stadtforen (GWS) — Verbandsseite, Gemeinde Eglisau"
GWS_URL = ("https://www.eglisau.ch/de/politik-behoerden/ueberkommunale-zusammenarbeit/"
           "grundwassergewinnung-stadtforen/")

MANUAL = {
    "CH2939": dict(
        found_category="Groundwater", confidence="medium",
        evidence=("The city's own waterworks reports for 2017: \"Gepumpte Wassermenge Schaffhausen "
                  "4'027'421\" m3 from the groundwater pumping works, \"Quellwasserzufluss "
                  "Schaffhausen 69'965\" m3 and \"Quellwasserzufluss Hemmental 59'282\" m3 of spring "
                  "water, \"Total Wassergewinnung 4'156'668\" m3, with the operating hours of the "
                  "\"GW-Pumpwerk Rheinhalde\", \"GW-Pumpwerk Warthau\" and \"GW-Pumpwerk Engestieg\" "
                  "(pumped volume from the groundwater works; spring inflow of Schaffhausen and "
                  "Hemmental; total yield; GW works Rheinhalde, Warthau, Engestieg). About 97% of the "
                  "water is pumped groundwater and 3% spring water, and both count as groundwater. "
                  "The same chapter says the city of Schaffhausen, Hemmental and the municipality of "
                  "Büsingen were supplied with drinking water of the best quality all year."),
        source_name=Stadt, source_url=Stadt_URL, year="2017", status="found",
        notes=("operator-level: the city's own annual report (Städtische Werke Schaffhausen, "
               "Wasserversorgung Schaffhausen und Hemmental), water balance for 2017. Newer editions "
               "of the annual report are published as separate partial PDFs that were not opened in "
               "the time box; the kind does not depend on the year, because all three works are "
               "groundwater pumping works and the rest is spring inflow.")),
    "CH2904": dict(
        found_category="Groundwater", confidence="high",
        evidence=("Trinkwasser-Information 2026 of the Zweckverband Wasserversorgung Neunkirch – "
                  "Gächlingen: \"Herkunft des Wassers: 100 % aus den Grundwasserpumpwerken «Chrummen "
                  "Lande» und «Erlen»\" (origin of the water: 100% from the groundwater pumping works "
                  "Chrummen Lande and Erlen). 3,750 inhabitants supplied; 289,700 m3 delivered to "
                  "Neunkirch in 2025; untreated."),
        source_name=ZW_NK, source_url=ZW_NK_URL, year="2026", status="found",
        notes="municipality-level: the joint water utility's own consumer information names Neunkirch "
              "with its delivered volume."),
    "CH2901": dict(
        found_category="Groundwater", confidence="high",
        evidence=("The same Trinkwasser-Information 2026 of the Zweckverband Wasserversorgung Neunkirch "
                  "– Gächlingen (114,200 m3 delivered to Gächlingen in 2025) states: \"Herkunft des "
                  "Wassers: 100 % aus den Grundwasserpumpwerken «Chrummen Lande» und «Erlen»\" (100% "
                  "from the groundwater pumping works Chrummen Lande and Erlen)."),
        source_name=ZW_NK, source_url=ZW_NK_URL, year="2026", status="found",
        notes="municipality-level: Gächlingen is the second member of the joint utility and has its own "
              "delivered volume in the same information sheet."),
    "CH2971": dict(
        found_category="Groundwater", confidence="high",
        evidence=("\"Für den täglichen Wasserbedarf betreiben wir eine Grundwasserfassung in Hallau. "
                  "Diese befindet sich in der Grundwasserschutzzone Wunderklingen\" (for the daily water "
                  "demand the municipality operates a groundwater catchment in Hallau, in the "
                  "Wunderklingen groundwater protection zone). \"Mit zwei Stufenpumpwerken werden die "
                  "höher gelegenen Reservoirs (Rummelen/Bergkirche/Schooren) befüllt.\""),
        source_name=Hallau, source_url=Hallau_URL, year="2026", status="found",
        notes="municipality's own page (dated 20.05.2026)."),
    "CH2932": dict(
        found_category="Groundwater", confidence="high",
        evidence=("\"Das Beringer Trinkwasser wird aus Quellwasser gewonnen und durch UV-Anlagen "
                  "schonend aufbereitet.\" (Beringen's drinking water is obtained from spring water and "
                  "gently treated with UV units.) The April 2026 analysis sheet names the two catchments "
                  "\"Fassung Tal\" and \"Chääsergasse / Röhrenhalde\"."),
        source_name=Beringen, source_url=Beringen_URL, year="2026", status="found",
        notes="municipality-level: the waterworks' own consumer information, published on the "
              "municipality's download page."),
    "CH2963": dict(
        found_category="Groundwater", confidence="high",
        evidence=("\"Unser Trinkwasser wird in zwei Reservoirs gelagert und setzt sich aus "
                  "naturbelassenem Grund-und Quellwasser zusammen.\" (Our drinking water is stored in two "
                  "reservoirs and consists of natural groundwater and spring water; hardness 38.7 °fH, "
                  "network about 40 km.)"),
        source_name=Ramsen, source_url=Ramsen_URL, year="2026", status="found",
        notes="municipality's own service page."),
    "CH2962": dict(
        found_category="Groundwater", confidence="medium",
        evidence=("\"Die Grundwasserfassung Seewadel ist durch Nitrat belastet und kann derzeit nicht für "
                  "die Trinkwasserversorgung genutzt werden. Hemishofen ist damit faktisch auf die "
                  "Bruderhansenmoosquelle auf deutschem Gebiet angewiesen.\" (The Seewadel groundwater "
                  "catchment is nitrate-loaded and cannot be used for drinking water at present; "
                  "Hemishofen therefore depends in practice on the Bruderhansenmoos spring on German "
                  "territory.)"),
        source_name=Hemishofen, source_url=Hemishofen_URL, year="undated", status="found",
        notes=("municipality-level, but the active source is a spring outside Switzerland; the page "
               "says the water delivered today is impeccable.")),
    # ---- utility-level: suppliers that name the municipalities they serve --------------------
    **{lid: dict(
        found_category="Groundwater", confidence="low",
        evidence=("The supply area is called \"RWV Reiat Wasserversorgung Lohn Stetten Büttenhardt\" — "
                  "the three municipalities it serves — and carries a 2025 reading of \"Herkunft und "
                  "Aufbereitung des Wassers: Grundwasser (98%) / Zugekauft (2%)\" for the postcode area "
                  "8234, 8235 and 8236 (origin of the water: 98% groundwater, 2% bought in)."),
        source_name=RWV, source_url=RWV_URL, year="2025", status="found",
        notes=("utility-level: the association's supply area is named after the three municipalities, "
               "but the shares are the utility's own, not a measurement per municipality; Büttenhardt "
               "already had the same reading in data/places_ch_communes.csv."))
        for lid in ["CH2919", "CH2917"]},
    **{lid: dict(
        found_category="Groundwater", confidence="low",
        evidence=("\"Die Politischen Gemeinden Bülach, Eglisau, Hüntwangen, Rafz, Wasterkingen, Wil "
                  "(Kanton Zürich) sowie die Einwohnergemeinden Buchberg und Rüdlingen (Kanton "
                  "Schaffhausen) bilden unter der Bezeichnung Grundwassergewinnung Stadtforen (GWS) auf "
                  "unbestimmte Zeit einen Zweckverband\" … \"Die GWS bezweckt die Sicherstellung der "
                  "Wasserbeschaffung für die angeschlossenen Gemeinden\" (… form an association called "
                  "groundwater extraction Stadtforen, whose purpose is to secure the water supply of the "
                  "member municipalities)."),
        source_name=GWS, source_url=GWS_URL, year="undated", status="found",
        notes=("utility-level: the association's name and purpose state groundwater extraction and no "
               "other intake is named. Rüdlingen's own site lists the supply as \"Wasserversorgung - GWS "
               "Grundwasserversorgung\" (https://ruedlingen.ch/CMS/Webseite/x-7019401-DE.html)."))
        for lid in ["CH2933", "CH2938"]},
}

# documented negatives from the gap pass: lau_id -> note
NOSOURCE = {
    "CH2937": ("own site opened (neuhausen.ch home, sitemap of 117 pages, /technische_betriebe, "
               "/downloads, /heim_werk_kulturreferat): there is no water page and no separate utility "
               "site (wvn.ch, wasserversorgung-neuhausen.ch do not resolve); trinkwasser.ch has no "
               "Neuhausen supply area. The Technische Betriebe do waste, roads, green spaces and the "
               "cemetery. No statement of origin found (time box)."),
    "CH2974": ("own site opened (wilchingen.ch navigation, \"Erneuerung Wasserversorgung\" page): the "
               "water pages are a building commission, fees and connection permits; no origin. No "
               "Trinkwasser-Information found (time box)."),
    "CH2953": ("own site opened (siblingen.ch navigation): the water pages are connection permits and "
               "laboratory reports of 2021/22 (Untersuchungsbericht Trinkwasser) with chemistry only; no "
               "statement of origin (time box)."),
    "CH2936": ("own site opened (merishausen.ch navigation, 77 content pages scanned for Wasser / "
               "Trinkwasser / Versorgung): no water page at all; no other source found (time box)."),
    "CH2973": ("own site opened (trasadingen.ch home and sitemap): no water page; no other source found "
               "(time box)."),
    "CH2951": ("own site opened (beggingen.ch home): no water page; no other source found (time box)."),
    "CH2972": ("own site opened (oberhallau.ch navigation): the water pages are the Wasserreglement and "
               "the water fee; no statement of origin (time box)."),
    "CH2961": ("own site opened (buch-sh.ch home and WP sitemap): no water page; no other source found "
               "(time box)."),
    "CH2931": ("own site opened (bargen.ch navigation, 178 content pages scanned): no water page; no "
               "other source found (time box)."),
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
                row.update(found_category=cur_cat, confidence="high", evidence=ev,
                           source_name=TW, source_url=newest.url, year=str(int(d["year"].max())),
                           status="found",
                           notes=("region-wide: trinkwasser.ch (SVGW) supplier reading, already the "
                                  "value in data/places_ch_communes.csv; not re-researched in this "
                                  "pass, only recorded. Shares published by the supplier for the supply "
                                  "area in this municipality."))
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
    print(out.groupby("status")["population"].apply(lambda s: pd.to_numeric(s, errors="coerce").sum()).to_string())
    print(out["found_category"].value_counts().to_string())
    print(out["confidence"].value_counts().to_string())


if __name__ == "__main__":
    main()
