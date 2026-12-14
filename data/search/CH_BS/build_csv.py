#!/usr/bin/env python3
"""Write data/search/CH_BS.csv (Kanton Basel-Stadt) from the sources read on 2026-12-10.

    python data/search/CH_BS/build_csv.py

Three municipalities, one source story: the whole canton's household water comes from the two
Rhine-recharge plants (IWB in the Lange Erlen, Hardwasser AG in the Hardwald), where pre-treated
Rhine water is infiltrated into the aquifer. The project counts river water infiltrated into an
aquifer (artificial recharge) as Surface water.
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "CH_BS.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
        "notes", "water_body", "water_body_lat", "water_body_lon"]

IWB = "Industrielle Werke Basel (IWB) — IWB Wasser, Wassergewinnung"
IWB_URL = "https://www.iwb.ch/angebote/produkte/wasser"
RR = "Kanton Basel-Stadt — Regierungsrat, Antwort auf die Schriftliche Anfrage 26.5298.02 (23.09.2026)"
RR_URL = "https://grosserrat.bs.ch/dokumente/100413/000000413321.pdf"
WATER = "Rhine (Rhein), infiltrated in the Lange Erlen and the Hardwald"

REGIERUNGSRAT = ("The cantonal government, answering a written question on the water supply of Basel, "
                 "Riehen and Bettingen, states that the drinking water for Basel-Stadt is won in the Lange "
                 "Erlen by IWB and in the Hardwald by Hardwasser AG, and that at both sites groundwater is "
                 "enriched with pre-treated Rhine water [An beiden Standorten wird Grundwasser in den "
                 "umliegenden Waldgebieten mit vorgereinigtem Rheinwasser angereichert].")

rows = [
    {
        "country": "CH", "lau_id": "CH2701", "municipality": "Basel", "population": "173232",
        "current_category": "Mixed", "current_value_type": "original",
        "found_category": "Surface water", "confidence": "medium",
        "evidence": ("The city's utility states that its supply is based on regional groundwater recharge "
                     "[Die Basis der Wasserversorgung durch IWB ist die regionale Grundwasseranreicherung]: "
                     "50% of the drinking water is produced in the Lange Erlen and the other 50% comes from "
                     "the Hardwald in Muttenz, where the native groundwater is enriched with Rhine water "
                     "because it is not sufficient on its own [Da das Grundwasser nicht ausreichend ist, "
                     "wird es mit zusätzlichem Wasser aus dem Rhein angereichert]. Rhine water infiltrated "
                     "into the aquifer is artificial recharge, which the project counts as surface water."),
        "source_name": IWB, "source_url": IWB_URL, "year": "undated", "status": "found",
        "notes": ("IWB runs the city's works and supplies about 210,000 people; the cantonal government "
                  "describes the same two plants as the source for Basel-Stadt and contrasts them with "
                  "supplies that use only naturally formed groundwater "
                  "(https://grosserrat.bs.ch/dokumente/100413/000000413321.pdf). IWB gives no split between "
                  "the infiltrated Rhine water and the native groundwater (the 50/50 is Lange Erlen versus "
                  "Hardwald, both recharge plants), so the category rests on recharge being called the basis "
                  "of the supply. The value already on the map for the city (data/places_cities_communes.csv) "
                  "is Mixed, recorded here as current_category. Cross-check: Hardwasser AG delivered "
                  "8'997'360 m3 to Basel-Stadt in 2024, 68.33% of its deliveries."),
        "water_body": WATER, "water_body_lat": "", "water_body_lon": "",
    },
    {
        "country": "CH", "lau_id": "CH2703", "municipality": "Riehen", "population": "21449",
        "current_category": "", "current_value_type": "",
        "found_category": "Surface water", "confidence": "low",
        "evidence": (REGIERUNGSRAT + " The municipality adds that Riehen's households are supplied through "
                     "that cantonal network [Die Versorgung der Haushalte mit Trinkwasser erfolgt im Kanton "
                     "Basel-Stadt über das kantonale Wassernetz, welches von den IWB (Industrielle Werke "
                     "Basel) betrieben und unterhalten wird]."),
        "source_name": RR, "source_url": RR_URL, "year": "2026", "status": "found",
        "notes": ("utility-level: the kind is that of the central IWB/Hardwasser recharge plants feeding the "
                  "cantonal network, not a statement of Riehen's own works. Riehen's own Au- and Moostäli "
                  "springs still feed most of its fountains and form a separate network that serves as "
                  "emergency supply (https://www.riehen.ch/das-gruene-riehen/wasser/), and the canton calls "
                  "the Riehen-Bettingen protection zones emergency supply only "
                  "(https://www.bs.ch/wsu/aue/abteilung-gewaesser-und-boden/grundwasserschutzzonen); standby "
                  "sources do not count, so they are left out. The cantonal laboratory confirms the two "
                  "Riehen networks (https://media.bs.ch/original_file/0f3d8c8a3676007d48b2d10dc195b5945300c040/"
                  "2025-trinkwasser-mik-chem.pdf)."),
        "water_body": WATER, "water_body_lat": "", "water_body_lon": "",
    },
    {
        "country": "CH", "lau_id": "CH2702", "municipality": "Bettingen", "population": "1163",
        "current_category": "", "current_value_type": "",
        "found_category": "Surface water", "confidence": "low",
        "evidence": (REGIERUNGSRAT + " The municipality states that Bettingen's drinking water comes through "
                     "that cantonal network [Die Trinkwasserversorgung in Bettingen erfolgt über das kantonale "
                     "Wassernetz, welches von den Industriellen Werken Basel (IWB) betrieben und unterhalten "
                     "wird]."),
        "source_name": RR, "source_url": RR_URL, "year": "2026", "status": "found",
        "notes": ("utility-level: the kind is that of the central IWB/Hardwasser recharge plants feeding the "
                  "cantonal network. Bettingen names no water source of its own; its six public fountains are "
                  "fed with the same drinking water "
                  "(https://www.bs.ch/bettingen/umwelt/wasser/trinkwasserversorgung-und-brunnenanlagen)."),
        "water_body": WATER, "water_body_lat": "", "water_body_lon": "",
    },
]

with OUT.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL)
    w.writeheader()
    w.writerows(rows)
print(f"wrote {OUT}: {len(rows)} rows")
