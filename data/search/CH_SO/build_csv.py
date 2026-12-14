#!/usr/bin/env python3
"""Build data/search/CH_SO.csv for Kanton Solothurn.

Three passes, in the order of CONTRIBUTING.md:

1. Region-wide pass over trinkwasser.ch (SVGW): every supply area whose point falls inside a
   Solothurn LAU polygon, with the latest reading that carries a complete split (the four
   percentages sum to 90 or more). A kind above 50% wins; spring and groundwater count as
   Groundwater, lake water as Surface water; 50% or more bought in leaves the origin unknown.
   Municipalities that already have a value in data/places_ch_communes.csv keep it as
   current_category and the same category is written to found_category.
2. Utility-level statements of suppliers that name the municipalities they serve (Wasseramt AG,
   Untergäu, WHL AG, SWG/Gruppenwasserversorgung Grenchen), confidence=low.
3. Municipality-level statements of the cantonal regional supply plan (RWP Olten Gösgen,
   Anhang H Datenblätter: own works by kind, and the works water is bought from).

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
OUT = ROOT / "data" / "search" / "CH_SO.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
        "notes", "water_body", "water_body_lat", "water_body_lon"]

TW = "trinkwasser.ch (SVGW)"
GOS = ("https://so.ch/fileadmin/internet/bjd/bjd-afu/pdf/wasser/Reg_WVP_OG/"
       "H_4501.01_Datenbaetter_Region_Goesgen.pdf")
OLT = ("https://so.ch/fileadmin/internet/bjd/bjd-afu/pdf/wasser/Reg_WVP_OG/"
       "H_4501.01_Datenbaetter_Region_Olten.pdf")
RWP = "Kanton Solothurn, Amt für Umwelt — RWP Olten Gösgen, Anhang H Datenblatt"
WASSERAMT = "Wasserversorgung Wasseramt AG — supply area page"
UNTERGAEU = "Zweckverband Wasserversorgung Untergäu — supply area page"
WHL = "WHL AG — supply area 'Solothurnisches Leimental'"
SWG = "SWG (Stadtwerke Grenchen) — Versorgungsgebiet"

RWP_NOTE = ("utility-level? no: the Datenblatt is the canton's own supply plan for this municipality "
            "(own works by kind and the works it buys from); balance data 2012, plan declared binding 2016")


def rwp(evidence, conf, url, note=""):
    return dict(found_category="Groundwater", confidence=conf, evidence=evidence, source_name=RWP,
                source_url=url, year="2016", status="found",
                notes=("RWP Olten Gösgen Datenblatt (data 2012); every own work and every imported volume "
                       "named for this municipality is a groundwater ('GW') or spring ('QW') work. " + note).strip())


MANUAL = {
    # ---- Region Gösgen: cantonal supply plan, Datenblatt per municipality -------------------------
    "CH2583": rwp("Datenblatt Wasserversorgung Schönenwerd: the municipality's own supply is one groundwater "
                  "work, 'Wasserdargebot: GW; Spitzacker' with 2,500 m3/d against a demand of 1,532 m3/d (2012), "
                  "and no water is bought from another supply.", "high", GOS),
    "CH2495": rwp("Datenblatt Wasserversorgung Niedergösgen: own works 'GW; Inseli' (1,350 m3/d) and "
                  "'GW; Düberten, Aufgabe' (360 m3/d) against a demand of 1,132 m3/d (2012); no water bought in.",
                  "high", GOS),
    "CH2503": rwp("Datenblatt Wasserversorgung Erlinsbach SO: own work 'GW; Gillacker' (1,800 m3/d) against a "
                  "demand of 886 m3/d (2012); the only purchase is 157 m3/d from Erlinsbach AG.",
                  "high", GOS),
    "CH2576": rwp("Datenblatt Wasserversorgung Gretzenbach: the municipality has no works of its own; the whole "
                  "demand (570 m3/d, 2012) is bought — 552 m3/d from Schönenwerd ('Spitzacker'), 10 m3/d from "
                  "Däniken and 8 m3/d from Walterswil, all groundwater works of the same plan.", "medium", GOS),
    "CH2497": rwp("Datenblatt Wasserversorgung Obergösgen: own work 'GW; Obergösgen-Lostorf Aufgabe' "
                  "(750 m3/d) against a demand of 470 m3/d (2012); no water bought in.",
                  "high", GOS),
    "CH2574": rwp("Datenblatt Wasserversorgung Eppenberg-Wöschnau: no works of its own; the whole demand "
                  "(85 m3/d, 2012) is bought — 17 m3/d from Schönenwerd ('-> Eppenberg') and 68 m3/d from Aarau "
                  "('-> Wöschnau').", "medium", GOS,
                  "the Aargau works are outside this plan; Eniwa's own reading for Aarau is 100% groundwater."),
    "CH2585": rwp("Datenblatt Wasserversorgung Walterswil: no works of its own; the demand (221 m3/d, 2012) is "
                  "bought from Däniken (groundwater work Kürzefeld).", "medium", GOS),
    "CH2499": rwp("Datenblatt Wasserversorgung Stüsslingen: own spring work 'QW: Aengi' (314 m3/d) against a "
                  "demand of 260 m3/d (2012), plus 40 m3/d bought from Niedergösgen (groundwater).",
                  "high", GOS),
    "CH2498": rwp("Datenblatt Wasserversorgung Rohr: own spring work 'QW: Oberacker' (147 m3/d) against a demand "
                  "of 20 m3/d (2012); no water bought in.", "high", GOS),
    # ---- Region Olten: same plan ----------------------------------------------------------------
    "CH2500": rwp("Datenblatt Wasserversorgung Olten / Trimbach: the joint supply's own works are "
                  "'GW; Gheid 2, 3, B, C' with 10,800 m3/d against a joint demand of 7,548 m3/d (2012); the sheet "
                  "covers Trimbach together with the city of Olten.", "high", OLT,
                  "one Datenblatt covers Olten and Trimbach; Olten's own row rests on trinkwasser.ch."),
    "CH2584": rwp("Datenblatt Wasserversorgung Starrkirch-Wil: no works of its own; the whole demand "
                  "(403 m3/d, 2012) is bought from Olten/Trimbach, i.e. from the Gheid groundwater works.",
                  "medium", OLT),
    "CH2501": rwp("Datenblatt Wasserversorgung Winznau: own spring work 'QW: Ankenmatt' (143 m3/d) and "
                  "groundwater work 'GW; Schachen' (1,080 m3/d) against a demand of 440 m3/d (2012); 1 m3/d "
                  "bought from Olten/Trimbach.", "high", OLT),
    "CH2502": rwp("Datenblatt Wasserversorgung Wisen: no works of its own; the demand (88 m3/d, 2012) is bought "
                  "from Olten/Trimbach (Gheid groundwater works).", "medium", OLT),
    "CH2491": rwp("Datenblatt Wasserversorgung Hauenstein-Ifenthal: no works of its own; the demand "
                  "(83 m3/d, 2012) is bought from Olten/Trimbach (Gheid groundwater works).", "medium", OLT),
    "CH2582": rwp("Datenblatt Wasserversorgung Rickenbach: no works of its own; the whole demand "
                  "(250 m3/d, 2012) is bought from Wangen b. Olten, whose works are the spring 'Bienzmätteli' "
                  "and the groundwater works 'Bornstrasse'.", "medium", OLT),

    # ---- Utility-level: trinkwasser.ch supplier pages naming the municipalities they serve -------
    **{lid: dict(found_category="Groundwater", confidence="low",
                 evidence=("Supply area page (2025): \"Ab dem Grundwasserpumpwerk werden folgende Gemeinden "
                           "versorgt. Derendingen, Deitingen, Subingen, Kriegstetten, Halten, Oekingen, Horriwil, "
                           "Etziken, Aeschi, Bolken, Hüniken, Drei Höfe\" (from the groundwater pumping station "
                           "these municipalities are supplied). Reading: spring 0%, ground 100%, lake 0%, "
                           "bought in 0%."),
                 source_name=WASSERAMT,
                 source_url="https://trinkwasser.ch/de/versorger/682/wasserversorgung-wasseramt-ag/2906/"
                            "wasserversorgung-wasseramt-ag",
                 year="2025", status="found",
                 notes="utility-level: the utility names this municipality among the ones it supplies; "
                       "the shares are the utility's, not a measurement per municipality.")
         for lid in ["CH2532", "CH2516", "CH2525", "CH2520", "CH2529", "CH2523", "CH2518", "CH2511",
                     "CH2514", "CH2524", "CH2535"]},
    **{lid: dict(found_category="Groundwater", confidence="low",
                 evidence=("\"Der Zweckverband Wasserversorgung Untergäu versorgt die vier Gemeinden Boningen, "
                           "Gunzgen, Härkingen und Kappel vollständig mit Wasser. Es ist ausschliesslich "
                           "Grundwasser aus dem Pumpwerk Zelgli in Kappel.\" (supplies all four municipalities "
                           "entirely with groundwater from the Zelgli works in Kappel). Reading 2023: spring 0%, "
                           "ground 100%, lake 0%, bought in 0%."),
                 source_name=UNTERGAEU,
                 source_url="https://trinkwasser.ch/de/versorger/931/zweckverband-wasserversorgung-untergau/"
                            "1247/zweckverband-wasserversorgung-untergau",
                 year="2023", status="found",
                 notes="utility-level: the association states it supplies this municipality completely; "
                       "single reading, no per-municipality measurement.")
         for lid in ["CH2580", "CH2578", "CH2402", "CH2571"]},
    **{lid: dict(found_category="Groundwater", confidence="medium",
                 evidence=("\"Witterswil, Bättwil, Hofstetten-Flüh, Metzerlen-Mariastein, Rodersdorf\" — the "
                           "municipalities the supply serves. Reading 2025: spring 64%, ground 36%, lake 0%, "
                           "bought in 36%: the whole own production is spring and groundwater, and 64% of the "
                           "delivered volume is that own groundwater."),
                 source_name=WHL, source_url="https://trinkwasser.ch/de/versorger/1187/whl-ag/3421/"
                                             "solothurnisches-leimental",
                 year="2025", status="found",
                 notes="utility-level: a bulk supply naming this municipality among the ones it serves; "
                       "36% of the volume is bought in and its origin is not stated.")
         for lid in ["CH2479", "CH2477", "CH2471"]},
    # Bättwil: the eastern part is also supplied by Wasserversorgung Witterswil (86% spring)
    **{lid: dict(found_category="Groundwater", confidence="low",
                 evidence=("\"Gruppenwasserversorgung: Grenchen, Bettlach, Biberist, Buchegg, "
                           "Lüsslingen-Nennigkofen, Lüterkofen-Ichertswil, Obergerlafingen, Recherswil, Selzach, "
                           "Wiler bei Utzenstorf\" (the municipalities of the Gruppenwasserversorgung Grenchen). "
                           "The operator's water page: \"Beim Grenchner Trinkwasser handelt es sich um Mischwasser, "
                           "bestehend aus Quell- und Grundwasser\" and the groundwater comes from works \"in Kyburg, "
                           "Obergerlafingen und Recherswil\"."),
                 source_name=SWG, source_url="https://www.swg.ch/netze-versorgung/versorgung",
                 year="undated", status="found",
                 notes="utility-level: the operator names this municipality as a member of the "
                       "Gruppenwasserversorgung; springs and wells only, so Groundwater.")
         for lid in ["CH2513", "CH2543", "CH2556", "CH2528", "CH2530", "CH2455"]},
}

MANUAL.update({
    # ---- gap pass: the municipality's own page -----------------------------------------------
    "CH2526": dict(found_category="Groundwater", confidence="medium",
                   evidence=("\"Das aus einem 'Grundwasserstrom' in Kriegstetten gewonnene Trinkwasser wird in die "
                             "beiden Wasserreservoirs in Lohn-Ammannsegg gepumpt und von dort in die Gemeinden "
                             "Biberist und Lohn-Ammannsegg verteilt.\" (the drinking water is won from a groundwater "
                             "stream in Kriegstetten and distributed to Biberist and Lohn-Ammannsegg)."),
                   source_name="Gemeinde Lohn-Ammannsegg — Wasserversorgung",
                   source_url="https://www.lohn-ammannsegg.ch/verwaltung/wasserversorgung.html/97",
                   year="undated", status="found",
                   notes="municipality's own page; the same sentence independently confirms groundwater for Biberist."),
    "CH2406": dict(found_category="Groundwater", confidence="medium",
                   evidence=("\"Die Wasserversorgung ist verantwortlich für die Gewinnung, die Aufbereitung und die "
                             "Verteilung von Trinkwasser … Sie plant, baut, betreibt und unterhält die Quellfassungen, "
                             "Brunnstuben, Reservoire, Zonenpumpwerke …\" (the waterworks extracts the water and "
                             "maintains the spring catchments, well houses, reservoirs and zone pumping stations). "
                             "No river or lake intake is named anywhere on the page."),
                   source_name="Gemeinde Oberbuchsiten — Werkkommission",
                   source_url="https://www.oberbuchsiten.ch/werkkommission",
                   year="undated", status="found",
                   notes="facility list of the municipality's own waterworks (springs and wells); read through a "
                         "text proxy because the host does not answer this machine."),
    # ---- trinkwasser.ch area page, kind stated but 100% bought in -----------------------------
    "CH2473": dict(found_category="Groundwater", confidence="medium",
                   evidence=("\"Herkunft und Aufbereitung des Wassers: Grundwasser (100%) … Zugekauft (100%)\" — the "
                             "supplier states that the water it distributes is groundwater, and that all of it is "
                             "bought in from another supply."),
                   source_name="trinkwasser.ch (SVGW), Wasserversorgung Dornach",
                   source_url="https://trinkwasser.ch/de/versorger/1358/wasserversorgung-dornach/3803/dornach",
                   year="2026", status="found",
                   notes=("the same reading gives 'bought in 100%', and the supply it buys from is not named; the "
                          "kind rests on the supplier's own 'Grundwasser (100%)' line. build_ch.py leaves Dornach "
                          "untyped because of the bought-in share.")),
    "CH2550": dict(found_category="", confidence="",
                   evidence=("Reading 2026: spring 100%, ground 0%, lake 0%, bought in 58% — the supply states that "
                             "its own production is spring water (as the Bürgergemeinde's springs Widlisbach and "
                             "Brüggmoos) but that 58% of the volume is bought in, and the origin of that part is not "
                             "stated."),
                   source_name="trinkwasser.ch (SVGW), Bürgergemeinde Langendorf",
                   source_url="https://trinkwasser.ch/de/versorger/734/burgergemeinde-langendorf/3755/"
                              "gemeinde-langendorf",
                   year="2026", status="needs check",
                   notes=("the reading sums to 158% (own production and bought-in share are entered separately), so "
                          "no kind reaches 50% of the delivered volume. The city of Solothurn names the Langendorf "
                          "springs Widlisbach/Brüggmoos as a quarter of its own supply, not Langendorf's.")),
})

# notes appended to region-wide trinkwasser.ch rows whose area name is another place
NOTE_EXTRA = {
    "CH2401": (" Warning: the only supply area whose point falls in Egerkingen is the 'Aarburg' area of tba energie ag "
               "(Aargau). The reading is 100% groundwater, but the placement of the point may be wrong, so the "
               "current value is recorded rather than re-researched; see the README."),
}

# documented negatives from the gap pass: lau_id -> note
NOSOURCE = {
    "CH2579": "own site opened (home page, sitemap, /wasser, /trinkwasser, /wasserversorgung all 404): no water "
              "page, no origin statement; the cantonal RWP Olten Gösgen has no Datenblatt for Hägendorf either "
              "(it only records that Hägendorf can deliver to Wangen/Rickenbach). Not searched further (time box).",
    "CH2614": "own page 'Wasserversorgung' opened: it lists the reservoir Stierboden and the pumping works "
              "Chesselgraben and Kirsgarten and the Lüsseltaler Wasserversorgung (LWV) as operator, but names no "
              "intake kind. Not searched further (time box).",
    "CH2621": "own page 'Wasserversorgung' opened: quality and hardness only, no origin. Not searched further "
              "(time box).",
    "CH2554": "site does not answer this machine (connection reset) and r.jina.ai returns 422; no other source "
              "found (time box).",
    "CH2408": "own site opened: no water page; not searched further (time box).",
    "CH2428": "'/wasserversorgung' returns 404 on the municipal site; not searched further (time box).",
    "CH2403": "'/wasserversorgung' returns 404 on the municipal site; not searched further (time box).",
    "CH2404": "own site opened: no water page; not searched further (time box).",
    "CH2545": "own site opened: no water page; not searched further (time box).",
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
            row.update(found_category=cur_cat or cat, confidence="high", evidence=ev,
                       source_name=f"{TW}, {newest.supplier}", source_url=newest.url,
                       year=str(int(d["year"].max())), status="found",
                       notes=("region-wide: trinkwasser.ch supplier readings (SVGW platform). Shares published by "
                              "the supplier for its supply area, placed in the municipality that contains the "
                              "area's point. current_category is the value already in "
                              "data/places_ch_communes.csv, kept unchanged." + NOTE_EXTRA.get(lid, "")))
        elif lid in MANUAL:
            row.update(MANUAL[lid])
            if cur_cat:
                row["current_category"] = cur_cat
                row["current_value_type"] = cur_type
                row["notes"] += " The existing trinkwasser.ch value for this municipality is recorded in " \
                                "current_category and not re-researched here."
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


if __name__ == "__main__":
    main()
