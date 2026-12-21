"""Write units_result.csv for the 7 municipalities of Ilia. Run from the repository root."""
import csv

import pandas as pd

BASE = "data/search/EL_ILIA/"
EL01 = ("https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL01_2REV_P4.8_Oikonomiki-Analisi.pdf",
        "Ministry of Environment and Energy, RBMP EL01 2nd revision, economic analysis (Table 4-3)",
        'RBMP EL01 2nd revision, Table 4-3 "Απολήψεις ανά πάροχο και χρήση, 2020 (χιλ. m3)" '
        "[abstractions per provider and use, 2020, thousand m3]: ")
EL02 = ("https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL02_2REV_P4.8_Oikonomiki-Analisi.pdf",
        "Ministry of Environment and Energy, RBMP EL02 2nd revision, economic analysis (Table 4-4)",
        'RBMP EL02 2nd revision, Table 4-4 "Απολήψεις ανά πάροχο και χρήση, 2020 (χιλ. m3)" '
        "[abstractions per provider and use, 2020, thousand m3]: ")
ALFEIOS = "EL0129R000206011N (river water body, Alfeios basin)"

head = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")
units = pd.read_csv("data/search/units/EL.csv", dtype=str)
units = units[units.unit_id.str.startswith("EL-39")].drop_duplicates("unit_id").set_index("unit_id")

# unit_id: (plan, category, quoted row, page of the PDF (printed page), notes, water body)
ROWS = {
    "EL-3901": (EL01, "Surface water",
                '"ΔΕΥΑ ΠΥΡΓΟΥ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 1.880,23 ... EL0129R000206011N ... ΥΠΟΓΕΙΑ ΥΣ 1.243,77 ... ΣΥΝΟΛΟ ... 3.124,00" '
                "[surface 1,880; groundwater 1,244; total 3,124] = 60% surface", "p.40 (p.32)",
                "2020 figures. News search results (article not opened, HTTP 403) say Pyrgos and Ancient Olympia get "
                "water from the Erymanthos treatment plant via the Vasilaki tank.", ALFEIOS),
    "EL-3902": (EL02, "Groundwater",
                '"ΔΗΜΟΣ ΗΛΙΔΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 5.102,07" [surface 0; groundwater 5,102]',
                "p.45 (p.37)", "2020 figures; no surface abstraction.", ""),
    "EL-3903": (EL02, "Groundwater",
                '"ΔΗΜΟΣ ΑΝΔΡΑΒΙΔΑΣ - ΚΥΛΛΗΝΗΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 936,00 104,00 1.040,00" '
                "[surface 0; groundwater 936 for drinking water, 104 industrial]", "p.44 (p.36)",
                "2020 figures; no surface abstraction.", ""),
    "EL-3904": (EL01, "Groundwater",
                '"ΔΗΜΟΣ ΑΝΔΡΙΤΣΑΙΝΑΣ - ΚΡΕΣΤΕΝΩΝ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 629,39 ... ΥΠΟΓΕΙΑ ΥΣ 813,65 ... ΣΥΝΟΛΟ ... 1.443,04" '
                "[surface 629 for drinking water; groundwater 814] = 56% groundwater", "p.40 (p.32)",
                "2020 figures. Close to half: 44% is surface water from " + ALFEIOS + ".", ""),
    "EL-3905": (EL01, "Surface water",
                '"ΔΕΥΑ ΑΡΧΑΙΑΣ ΟΛΥΜΠΙΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 935,15 ... EL0129R000206011N ... ΥΠΟΓΕΙΑ ΥΣ 646,95 ... ΣΥΝΟΛΟ ... 1.582,10" '
                "[surface 935; groundwater 647; total 1,582] = 59% surface", "p.39 (p.31)", "2020 figures.", ALFEIOS),
    "EL-3906": (EL01, "Groundwater",
                '"ΔΕΥΑ ΖΑΧΑΡΩΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 394,25 ... ΥΠΟΓΕΙΑ ΥΣ 707,39 ... ΣΥΝΟΛΟ ... 1.101,64" '
                "[surface 394; groundwater 707; total 1,102] = 64% groundwater", "p.40 (p.32)", "2020 figures.", ""),
    "EL-3907": (EL02, "Groundwater",
                '"ΔΗΜΟΣ ΠΗΝΕΙΟΥ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 3.757,37" [surface 0; groundwater 3,757]',
                "p.45 (p.37)",
                "2020 figures; no surface abstraction. The Pineios water-supply association (ΣΥΝΔΕΣΜΟΣ ΥΔΡΕΥΣΗΣ "
                "ΠΗΝΕΙΟΣ) is listed with 0 abstractions.", ""),
}
assert set(ROWS) == set(units.index), set(units.index) ^ set(ROWS)

with open(BASE + "units_result.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(head)
    for uid in sorted(ROWS, key=lambda u: -int(units.unit_pop[u])):
        (url, name, table), cat, quote, page, notes, water = ROWS[uid]
        evidence = f"{table}{quote} ({page} of the PDF; printed page in brackets)."
        w.writerow(["EL", uid, units.unit_name[uid], units.unit_pop[uid], "", "", cat, "medium", evidence, name, url,
                    "2020", "found", notes, water, "", ""])

m = pd.read_csv("data/search/lau_2021_list.csv", dtype=str)
m[(m.CNTR_CODE == "EL") & m.LAU_ID.str.startswith("39")].to_csv(BASE + "municipalities.csv", index=False)
