#!/usr/bin/env python3
"""Build data/search/CH_OW.csv (Kanton Obwalden, 7 LAU 2021 units).

Every row is written here with its evidence; the script only joins the population from
municipalities.csv and checks that all 7 units are covered. Run:

    python data/search/CH_OW/build_csv.py
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "CH_OW.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
        "notes", "water_body", "water_body_lat", "water_body_lon"]

TW_ENGELBERG = "trinkwasser.ch (SVGW) — Wasserversorgung AG Engelberg, supply area Engelberg"
TW_ENGELBERG_URL = "https://trinkwasser.ch/de/versorger/1138/wasserversorgung-ag-engelberg/3719/engelberg"
TW_LUNGERN = "trinkwasser.ch (SVGW) — Wasserversorgung Lungern-Obsee, supply area Schweiz"
TW_LUNGERN_URL = "https://trinkwasser.ch/de/versorger/686/wasserversorgung-lungern-obsee/2673/schweiz"
TW_SACHSELN = "trinkwasser.ch (SVGW) — Wasserversorgung Sachseln, supply area Sachseln"
TW_SACHSELN_URL = "https://trinkwasser.ch/de/versorger/1118/wasserversorgung-sachseln/2927/sachseln"
TW_GISWIL = ("trinkwasser.ch (SVGW) — Wasserversorgung Giswil, supply area "
             "Dorf Giswil/Grossteil/Kleinteil/Mörlialp")
TW_GISWIL_URL = ("https://trinkwasser.ch/de/versorger/651/wasserversorgung-giswil/2929/"
                 "dorf-giswilgrossteilkleinteilmorlialp")
SARNEN = "Gemeinde Sarnen — Information über die Qualität und die Herkunft des Trinkwassers 2026"
SARNEN_URL = "https://www.sarnen.ch/_docn/7042759/Information_2026.pdf"
KERNS = "Gemeinde Kerns — Wasserversorgung Kerns"
KERNS_URL = "https://www.kerns.ch/uebersichtwasserversorgung"
ALPNACH = "Gemeinde Alpnach — Wasser, allgemeine Informationen (Trinkwasserqualität 2025)"
ALPNACH_URL = "https://www.alpnach.ch/dienstleistungen/16147"
CANTON = "Kanton Obwalden — Potenzialabschätzung Trinkwasserkraftwerke (Amt für Raumentwicklung und Energie)"
CANTON_URL = "https://www.ow.ch/_docn/452776/Potenzialabsch%C3%A4tzung_Trinkwasserkrafte_Obwalden.PDF"

TW_NOTE = ("region-wide: trinkwasser.ch (SVGW) supplier reading, already the value in "
           "data/places_ch_communes.csv; not re-researched in this pass. The URL in that file lacks the "
           "area slug and now returns 404; the working URL is given. ")
PROXY = " Read through a text proxy because the site does not answer this machine directly."

ROWS = [
    {
        "lau_id": "CH1407", "municipality": "Sarnen", "found_category": "Groundwater", "confidence": "high",
        "evidence": ("The municipality's drinking-water information sheet for 2026 gives the origin for the whole "
                     "municipality: \"Herkunft und Behandlung des Wassers in der gesamten Gemeinde Sarnen: 99 % "
                     "Quellwasser … 1 % Grundwasser\" (origin of the water in the entire municipality of Sarnen: "
                     "99 % spring water, 1 % groundwater). Springs and groundwater both count as groundwater, so "
                     "almost the whole supply is groundwater."),
        "source_name": SARNEN, "source_url": SARNEN_URL, "year": "2026", "status": "found",
        "notes": ("The same sheet gives the water hardness of the Stalden/Wilen/Oberwilen, Sarnen/Kägiswil, "
                  "Ramersberg and Kägiswil/Schwandi/Schwarzenberg zones. A municipal newsletter of October 2026 "
                  "puts the split at 98 % spring / 2 % groundwater for the year, which does not change the kind."
                  + PROXY),
    },
    {
        "lau_id": "CH1404", "municipality": "Kerns", "found_category": "Groundwater", "confidence": "medium",
        "evidence": ("The municipality's water-supply page: \"Die Versorgung der Gebiete Kerns Dorf, Ämlischwand "
                     "und Melchtal wird vollumfänglich durch Quellwasser sichergestellt\" (the supply of Kerns Dorf, "
                     "Ämlischwand and Melchtal is entirely from spring water). It adds that the whole municipal "
                     "area is served by 7 supplies and that the Wasserversorgung Kerns Dorf, the largest with about "
                     "4,900 inhabitants, runs those areas."),
        "source_name": KERNS, "source_url": KERNS_URL, "year": "undated", "status": "found",
        "notes": ("medium, not high: the statement covers the communal supply (Kerns Dorf, Ämlischwand, Melchtal), "
                  "which serves the large majority; the small independent alpine supplies are not covered — the "
                  "Melchsee-Frutt supply takes the Tali spring and tops it up with Melchsee lake water in winter "
                  "(melchsee-frutt.com/wasserversorgung), while the other named supplies (St. Niklausen: Heumattli, "
                  "Feldli; Kloster: Schwandholz) are springs. Groundwater is therefore well above 50 % of the "
                  "municipality. The canton's 2026 report counts 7 supplies in Kerns, 6 of them private." + PROXY),
    },
    {
        "lau_id": "CH1401", "municipality": "Alpnach", "found_category": "Groundwater", "confidence": "high",
        "evidence": ("The municipality's drinking-water quality notice for 2025: \"Herkunft des Wassers: 51 % des "
                     "Trinkwassers aus der Quelle Heiti, 49 % der Trinkwassers aus der Grundwasserfassung Feld "
                     "(Artesischer Brunnen)\" (51 % from the Heiti spring, 49 % from the Feld artesian well). Both a "
                     "spring and an artesian well are groundwater, so the whole supply is groundwater."),
        "source_name": ALPNACH, "source_url": ALPNACH_URL, "year": "2025", "status": "found",
        "notes": ("Alpnach has a single municipal water supply (Kanton Obwalden, Potenzialabschätzung "
                  "Trinkwasserkraftwerke 2026, Table 1: 1 supply, none private), so the notice covers the whole "
                  "municipality. The page also names the treatment (sand filter, UV) and gives 6,481 supplied "
                  "inhabitants." + PROXY + " Dataset reference: " + CANTON_URL),
    },
    {
        "lau_id": "CH1403", "municipality": "Giswil", "found_category": "Groundwater", "confidence": "high",
        "evidence": ("The supplier's entry on trinkwasser.ch gives the origin of the 2025 reading for the Giswil "
                     "supply area as \"Quellwasser (100%)\" (100 % spring water), with the catchment \"Kleinteiler- "
                     "u. Grossteilerberg\"; the area covers Dorf Giswil, Grossteil, Kleinteil and Mörlialp."),
        "source_name": TW_GISWIL, "source_url": TW_GISWIL_URL, "year": "2025", "status": "found",
        "notes": ("The Gemeindewasserversorgung Giswil is the municipal supply and the largest of the 5 supplies in "
                  "the municipality (Kanton Obwalden, Potenzialabschätzung Trinkwasserkraftwerke 2026, Table 1). "
                  "The reading had not been carried into data/places_ch_communes.csv. Dataset reference: "
                  + CANTON_URL),
    },
    {
        "lau_id": "CH1402", "municipality": "Engelberg", "current_category": "Groundwater",
        "current_value_type": "original", "found_category": "Groundwater", "confidence": "high",
        "evidence": ("trinkwasser.ch supplier reading for 2026: spring 95 %, ground 5 %, lake 0 %, bought in 0 % "
                     "(Wasserversorgung AG Engelberg, the municipality's main supply). Springs and groundwater are "
                     "both groundwater."),
        "source_name": TW_ENGELBERG, "source_url": TW_ENGELBERG_URL, "year": "2026", "status": "found",
        "notes": (TW_NOTE + "The canton's 2026 report counts 11 supplies in Engelberg, all private, with the "
                  "Wasserversorgung AG Engelberg by far the largest. Dataset reference: " + CANTON_URL),
    },
    {
        "lau_id": "CH1405", "municipality": "Lungern", "current_category": "Groundwater",
        "current_value_type": "original", "found_category": "Groundwater", "confidence": "high",
        "evidence": ("trinkwasser.ch supplier readings behind the existing value: Lungern-Obsee 2024 spring 95 %, "
                     "ground 5 %; Lungern Dorf 2023 spring 100 %; WV Bürglen/Kaiserstuhl 2023 spring 100 % for the "
                     "Bürglen/Kaiserstuhl and Ennenfluh/Vogelsberg/Schneit/Schäfis areas. The Obsee supplier adds: "
                     "\"Wir beziehen unser Wasser hauptsächlich aus dem Karstgebiet (Quellfassungen) um unsere "
                     "Gumme\" (we take our water mainly from the karst springs around our Gumme)."),
        "source_name": TW_LUNGERN, "source_url": TW_LUNGERN_URL, "year": "2024", "status": "found",
        "notes": (TW_NOTE + "The canton's 2026 report counts 3 supplies in Lungern, all private (three "
                  "cooperatives with separate areas)."),
    },
    {
        "lau_id": "CH1406", "municipality": "Sachseln", "current_category": "Groundwater",
        "current_value_type": "original", "found_category": "Groundwater", "confidence": "high",
        "evidence": ("trinkwasser.ch supplier reading for 2025: spring 80 %, ground 20 %, lake 0 %, bought in 0 %. "
                     "The supplier's own remarks: \"Im Jahresdurchschnitt werden ca. 80% vom Wasserbedarf mit "
                     "Quellwasser … von den Quellen Mettental abgedeckt\" and the remaining 20 % comes from the "
                     "groundwater pumping station in Sarnen."),
        "source_name": TW_SACHSELN, "source_url": TW_SACHSELN_URL, "year": "2025", "status": "found",
        "notes": (TW_NOTE + "The canton's 2026 report counts 3 supplies in Sachseln, 2 of them private; the "
                  "Wasserversorgung Sachseln is the communal one."),
    },
]


def main():
    municipalities = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    pop = dict(zip(municipalities["LAU_ID"], municipalities["POP_2021"]))
    rows = []
    for r in ROWS:
        row = {c: "" for c in COLS}
        row.update(r)
        row["country"] = "CH"
        row["population"] = int(pop[r["lau_id"]]) if pop.get(r["lau_id"]) == pop.get(r["lau_id"]) else ""
        row["water_body"] = row["water_body_lat"] = row["water_body_lon"] = ""
        rows.append(row)
    d = pd.DataFrame(rows, columns=COLS)
    missing = set(municipalities["LAU_ID"]) - set(d["lau_id"])
    extra = set(d["lau_id"]) - set(municipalities["LAU_ID"])
    assert not missing and not extra, (missing, extra)
    d.to_csv(OUT, index=False)
    print(f"wrote {OUT} ({len(d)} rows, population {d['population'].sum():.0f})")
    print(d[["lau_id", "municipality", "found_category", "confidence", "status"]].to_string(index=False))


if __name__ == "__main__":
    main()
