"""Write data/search/LI.csv (11 GISCO LAU 2021 municipalities of Liechtenstein) and LI/municipalities.csv.

Oberland: each municipal water works publishes a yearly consumer sheet ("Information zum Trinkwasser", annex 2.5x of
the Gruppenwasserversorgung Liechtensteiner Oberland, GWO) with "Herkunft des Trinkwassers" in percent: springs,
groundwater pumping stations, and spring water bought from another GWO municipality. Springs and groundwater both
count as Groundwater. Planken: the municipality's 2008 annual report. Triesenberg: no sheet could be reached
(the municipality's site answers with a reCAPTCHA bot check), so it stays `needs check`.
Unterland: the Wasserversorgung Liechtensteiner Unterland (WLU) is the cooperative of Eschen, Gamprin, Mauren,
Ruggell and Schellenberg and states that its water comes from spring water and groundwater (springs 30-75% of the
yearly total, groundwater 25-70%); utility-level, confidence low.
The quotes were read in the opened pages and PDFs on 2026-12-23 (see LI_README.md); this script only writes them.

    python data/search/LI/build_li.py
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SEARCH = HERE.parent
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]

SHEET = "consumer sheet 'Information zum Trinkwasser' (Stand 31 March 2026), yearly averages; springs and groundwater both count as Groundwater"
WLU_SRC = "https://www.wlu.li/kundenportal/wasserqualitaet"
WLU_EV = ("WLU: 'Das Wasser der WLU wird aus Quellwasser und Grundwasser gewonnen' (the WLU's water is obtained from "
          "spring water and groundwater). Its springs page adds 'Bei der WLU schwankt der jährliche Anteil des "
          "Quellwassers am Gesamtverbrauch zwischen 30 % und 75 %' and the Oberau pumping-station page the groundwater "
          "share 'zwischen 25 % und 70 %'.")
WLU_NOTE = ("utility-level: WLU is the cooperative 'der Gemeinden Eschen, Gamprin, Mauren, Ruggell und Schellenberg' "
            "(https://www.wlu.li/ueber-uns/die-genossenschaft); springs and groundwater both count as Groundwater; "
            "pages undated (springs: https://www.wlu.li/infrastruktur/quellen, groundwater: "
            "https://www.wlu.li/infrastruktur/grundwasserpumpwerk)")

ROWS = {
    "LI00001001": dict(  # Vaduz
        found_category="Groundwater", confidence="high",
        evidence="'98 % aus Quellen: Schneeflucht / Malbun; 2% aus Grundwasser: Pumpwerke Neugut und Wiesen; 0% "
                 "Quellwasser zugekauft von den Gemeinden Triesen und Triesenberg' (98% from springs, 2% groundwater).",
        source_name="Gemeinde Vaduz, Wasserversorgung (GWO annex 2.5d, Wasserqualität Infopflicht)",
        source_url="https://www.vaduz.li/download_file/12858/324", year="2025", status="found",
        notes=f"Vaduz water works {SHEET}; about 6,000 residents supplied"),
    "LI00001002": dict(  # Triesen
        found_category="Groundwater", confidence="high",
        evidence="'89 % aus Quellen: Quellgebiete Badtobel und Litzenen. 1% aus Grundwasser: Pumpwerk Heilos. 10 % "
                 "Quellwasser zugekauft von den Gemeinden Triesenberg und Vaduz' (89% springs, 1% groundwater, 10% "
                 "bought-in spring water).",
        source_name="Gemeinde Triesen, Wasserversorgung (GWO annex 2.5b, Wasserqualität Infopflicht)",
        source_url="https://www.triesen.li/files/attachments/2-5b-Wasserqualitaet-Triesen-2026.pdf", year="2025",
        status="found", notes=f"Triesen water works {SHEET}; about 5,800 residents supplied"),
    "LI00001003": dict(  # Balzers
        found_category="Groundwater", confidence="high",
        evidence="'22 % aus Quellen: Wiesle und Köpf; 28 % aus Grundwasser: Pumpwerke Rheinau und Heilos; 50 % "
                 "Quellwasser zugekauft von der Gemeinde Triesen' (22% springs, 28% groundwater, 50% spring water "
                 "bought from Triesen).",
        source_name="Gemeinde Balzers, Wasserwerk (Information zum Trinkwasser)",
        source_url="https://www.balzers.li/Portal/UserFiles/files/Service/90_Wasserqualitaet.pdf", year="2025",
        status="found", notes=f"Balzers water works {SHEET} (Jahr 2025/2026); about 4,800 residents supplied"),
    "LI00001004": dict(  # Triesenberg
        status="needs check",
        source_name="Gemeinde Triesenberg (spring protection ordinances, gesetze.li)",
        source_url="https://www.gesetze.li/konso/pdf/2011026000?version=5", year="2011",
        evidence="Government ordinances protect Triesenberg's spring intakes 'Bergwald' (2011) and 'Wasserchopf' "
                 "(2012); Vaduz and Triesen buy 'Quellwasser' (spring water) from Triesenberg. No share of the "
                 "municipality's own supply found.",
        notes="Triesenberg's own consumer sheet (GWO annex, as for Vaduz, Triesen, Schaan) not reached: "
              "www.triesenberg.li answers with a reCAPTCHA 'Bot Verification' page; trinkwasser.ch refused the "
              "connection (2026-12-23). Likely springs, but not stated as main source"),
    "LI00001005": dict(  # Schaan
        found_category="Groundwater", confidence="high",
        evidence="'8% aus Quellen: Wisseler und Rudabach; 72 % aus Grundwasser: Pumpwerke Wiesen und Unterau; 20 % "
                 "Quellwasser zugekauft von der Gemeinde Vaduz' (8% springs, 72% groundwater, 20% bought-in spring "
                 "water).",
        source_name="Gemeinde Schaan, Wasserversorgung (GWO annex 2.5e, Wasserqualität Infopflicht)",
        source_url="https://www.schaan.li/application/files/2417/7695/2636/2_5e_Wasserqualitaet_Schaan.pdf",
        year="2025", status="found", notes=f"Schaan water works {SHEET}; about 6,300 residents supplied"),
    "LI00001006": dict(  # Planken
        found_category="Groundwater", confidence="medium",
        evidence="'Planken bezieht sein Wasser ausschliesslich von den Quellen am Alpweg sowie vom «Wissa Stä»' "
                 "(Planken takes its water exclusively from the Alpweg springs and the Wissa Stä spring); surplus "
                 "is delivered to the WLU.",
        source_name="Gemeinde Planken, Jahresbericht 2008",
        source_url="https://www.planken.li/download_file/414/452", year="2008", status="found",
        notes="municipality's own annual report; 2008, medium for age. The council minutes of 31 Oct 2006 "
              "(https://www.planken.li/download_file/375/451) say Planken 'ausschliesslich mit Quellwasser' supplies "
              "itself and has no groundwater option"),
}
for lau_id in ["LI00002001", "LI00002002", "LI00002003", "LI00002004", "LI00002005"]:
    ROWS[lau_id] = dict(found_category="Groundwater", confidence="low", evidence=WLU_EV,
                        source_name="Wasserversorgung Liechtensteiner Unterland (WLU)", source_url=WLU_SRC,
                        year="undated", status="found", notes=WLU_NOTE)
ROWS["LI00002004"]["notes"] = WLU_NOTE + "; Ruggell's own page 'Wasser - WLU' (https://www.ruggell.li/wasser-wlu) names the WLU as its water supplier"

lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
lau = lau[lau.CNTR_CODE == "LI"].rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                                                 "POP_2021": "population"})
lau["population"] = lau.population.astype(float).astype(int)
out = lau[["country", "lau_id", "municipality", "population"]].copy()
for c in COLS[4:]:
    out[c] = ""
assert set(ROWS) == set(out.lau_id), set(out.lau_id) ^ set(ROWS)
for k, v in ROWS.items():
    for c, x in v.items():
        out.loc[out.lau_id == k, c] = x
out[COLS].to_csv(SEARCH / "LI.csv", index=False)
out[["country", "lau_id", "municipality", "population"]].to_csv(HERE / "municipalities.csv", index=False)
f = out.status == "found"
print(len(out), "rows;", f.sum(), "found;", round(out[f].population.sum() / out.population.sum() * 100, 1), "% pop")
