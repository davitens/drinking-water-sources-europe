"""Write units_result.csv for the 4 municipalities of Argolida. Run from the repository root."""
import csv

import pandas as pd

BASE = "data/search/EL_ARGOLIDA/"
URL = "https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL03_2REV_P4.8_Oikonomiki-Analisi.pdf"
NAME = "Ministry of Environment and Energy, RBMP EL03 2nd revision, economic analysis (Table 4-4)"
TABLE = ('RBMP EL03 2nd revision, Table 4-4 "Απολήψεις ανά πάροχο και χρήση, 2020 (χιλ. m3)" '
         "[abstractions per provider and use, 2020, thousand m3]: ")

head = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")
units = pd.read_csv("data/search/units/EL.csv", dtype=str)
units = units[units.unit_id.str.startswith("EL-41")].drop_duplicates("unit_id").set_index("unit_id")

# unit_id: (quoted row as in the PDF text, page of the PDF (printed page)); all groundwater only
ROWS = {
    "EL-4101": ('"ΔΕΥΑ ΝΑΥΠΛΙΕΩΝ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 3.138,00 522,75 250,00 3.910,75" '
                "[surface 0; groundwater 3,138 for drinking water, plus 523 and 250 for other uses]", "p.42 (p.34)"),
    "EL-4102": ('"ΔΕΥΑ ΑΡΓΟΥΣ - ΜΥΚΗΝΩΝ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 3.800,00 443,95 4.243,95" '
                "[surface 0; groundwater 3,800 for drinking water, plus 444 for another use]", "p.40 (p.32)"),
    "EL-4103": ('"ΔΕΥΑ ΕΠΙΔΑΥΡΟΥ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 888,00 570,00 25,00 1.483,00" '
                "[surface 0; groundwater 888 for drinking water, plus 570 and 25 for other uses]", "p.41 (p.33)"),
    "EL-4104": ('"ΔΕΥΑ ΕΡΜΙΟΝΙΔΑΣ (Κρανιδίου) ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.786,04" '
                "[surface 0; groundwater 1,786]", "p.42 (p.34)"),
}
assert set(ROWS) == set(units.index), set(units.index) ^ set(ROWS)

with open(BASE + "units_result.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(head)
    for uid in sorted(ROWS, key=lambda u: -int(units.unit_pop[u])):
        quote, page = ROWS[uid]
        evidence = f"{TABLE}{quote} ({page} of the PDF; printed page in brackets)."
        w.writerow(["EL", uid, units.unit_name[uid], units.unit_pop[uid], "", "", "Groundwater", "medium", evidence,
                    NAME, URL, "2020", "found", "2020 figures; no surface abstraction.", "", "", ""])

m = pd.read_csv("data/search/lau_2021_list.csv", dtype=str)
m[(m.CNTR_CODE == "EL") & m.LAU_ID.str.startswith("41")].to_csv(BASE + "municipalities.csv", index=False)
