"""Write units_result.csv for the 5 municipalities of Achaea. Run from the repository root."""
import csv

import pandas as pd

BASE = "data/search/EL_ACHAEA/"
RBMP = "https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL02_2REV_P4.8_Oikonomiki-Analisi.pdf"
RBMP_NAME = "Ministry of Environment and Energy, RBMP EL02 2nd revision, economic analysis (Table 4-4)"
TABLE = ('RBMP EL02 2nd revision, Table 4-4 "Απολήψεις ανά πάροχο και χρήση, 2020 (χιλ. m3)" '
         "[abstractions per provider and use, 2020, thousand m3]: ")

head = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")
units = pd.read_csv("data/search/units/EL.csv", dtype=str)
units = units[units.unit_id.str.startswith("EL-37")].drop_duplicates("unit_id").set_index("unit_id")

# unit_id: (category, confidence, quoted row, page of the PDF (printed page), notes)
ROWS = {
    "EL-3701": ("Groundwater", "low",
                '"ΔΕΥΑ ΠΑΤΡΕΩΝ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 14.941,83 ... ΥΠΟΓΕΙΑ ΥΣ 30.203,74 ... ΣΥΝΟΛΟ ... 45.145,56" '
                "[surface 14,942; groundwater 30,204; total 45,146] = 67% groundwater", "p.44 (p.36)",
                "2020 figures. The Peiros-Parapeiros dam was coming into service then (5,079 of the surface volume is "
                "already its reservoir, EL0228RL00404001H); news reports say DEYAP plans to use the dam water to the "
                "maximum and keep the Glafkos river and boreholes in reserve, so the share may have shifted to surface "
                "water since. Low for that reason."),
    "EL-3702": ("Groundwater", "medium",
                '"ΔΕΥΑ ΑΙΓΙΑΛΕΙΑΣ (Αιγίου) ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 10.500,00" '
                "[surface 0; groundwater 10,500]", "p.43 (p.35)", "2020 figures; no surface abstraction."),
    "EL-3703": ("Groundwater", "medium",
                '"ΔΕΥΑ ΔΥΜΑΙΩΝ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.800,00" [surface 0; groundwater 1,800]',
                "p.44-45 (p.36-37)",
                "2020 figures; no surface abstraction. DEYA Dymaion is the utility of the municipality of West Achaea: "
                'the national register lists "ΔΗΜΟΤΙΚΗ ΕΠΙΧΕΙΡΗΣΗ ΥΔΡΕΥΣΗΣ ΑΠΟΧΕΤΕΥΣΗΣ ΔΥΜΑΙΩΝ (Δ.Ε.Υ.Α.Δ)" under '
                '"ΔΗΜΟΣ ΔΥΤΙΚΗΣ ΑΧΑΪΑΣ" (https://mitos.gov.gr/index.php/Ειδικό:EMDViewOrg?org=91321). The '
                "Peiros-Parapeiros project is to bring dam water to West Achaea villages later."),
    "EL-3704": ("Groundwater", "medium",
                '"ΔΗΜΟΣ ΕΡΥΜΑΝΘΟΥ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.550,00" [surface 0; groundwater 1,550]',
                "p.45 (p.37)", "2020 figures; no surface abstraction."),
    "EL-3705": ("Groundwater", "medium",
                '"ΔΗΜΟΣ ΚΑΛΑΒΡΥΤΩΝ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.610,13" [surface 0; groundwater 1,610]',
                "p.43 (p.35)", "2020 figures; no surface abstraction."),
}
assert set(ROWS) == set(units.index), set(units.index) ^ set(ROWS)

with open(BASE + "units_result.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(head)
    for uid in sorted(ROWS, key=lambda u: -int(units.unit_pop[u])):
        cat, conf, quote, page, notes = ROWS[uid]
        evidence = f"{TABLE}{quote} ({page} of the PDF; printed page in brackets)."
        w.writerow(["EL", uid, units.unit_name[uid], units.unit_pop[uid], "", "", cat, conf, evidence, RBMP_NAME,
                    RBMP, "2020", "found", notes, "", "", ""])

m = pd.read_csv("data/search/lau_2021_list.csv", dtype=str)
m[(m.CNTR_CODE == "EL") & m.LAU_ID.str.startswith("37")].to_csv(BASE + "municipalities.csv", index=False)
