"""Write units_result.csv for the 5 municipalities of Laconia. Run from the repository root."""
import csv

import pandas as pd

BASE = "data/search/EL_LACONIA/"
URL = "https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL03_2REV_P4.8_Oikonomiki-Analisi.pdf"
NAME = "Ministry of Environment and Energy, RBMP EL03 2nd revision, economic analysis (Table 4-4)"
TABLE = ('RBMP EL03 2nd revision, Table 4-4 "Απολήψεις ανά πάροχο και χρήση, 2020 (χιλ. m3)" '
         "[abstractions per provider and use, 2020, thousand m3]: ")

head = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")
units = pd.read_csv("data/search/units/EL.csv", dtype=str)
units = units[units.unit_id.str.startswith("EL-43")].drop_duplicates("unit_id").set_index("unit_id")

# unit_id: (quoted row as in the PDF text, page of the PDF (printed page)); all groundwater only
ROWS = {
    "EL-4301": ('"ΔΕΥΑ ΣΠΑΡΤΗΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 3.050,00" [surface 0; groundwater 3,050]',
                "p.42 (p.34)"),
    "EL-4302": ('"ΔΕΥΑ ΑΝΑΤΟΛΙΚΗΣ ΜΑΝΗΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 740,00" [surface 0; groundwater 740]',
                "p.42 (p.34)"),
    "EL-4303": ('"ΔΗΜΟΣ ΕΛΑΦΟΝΗΣΟΥ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 82,22" [surface 0; groundwater 82]',
                "p.40 (p.32)"),
    "EL-4304": ('"ΔΗΜΟΣ ΕΥΡΩΤΑ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.850,70 402,22 440,00 2.692,92" '
                "[surface 0; groundwater 1,851 for drinking water, plus 402 and 440 for other uses]", "p.40 (p.32)"),
    "EL-4305": ('"ΔΗΜΟΣ ΜΟΝΕΜΒΑΣΙΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 2.475,00" [surface 0; groundwater 2,475]',
                "p.41 (p.33)"),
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
m[(m.CNTR_CODE == "EL") & m.LAU_ID.str.startswith("43")].to_csv(BASE + "municipalities.csv", index=False)
