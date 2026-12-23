"""Write units_result.csv for the 6 municipalities of Messinia. Run from the repository root."""
import csv

import pandas as pd

BASE = "data/search/EL_MESSINIA/"
URL = "https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL01_2REV_P4.8_Oikonomiki-Analisi.pdf"
NAME = "Ministry of Environment and Energy, RBMP EL01 2nd revision, economic analysis (Table 4-3)"
TABLE = ('RBMP EL01 2nd revision, Table 4-3 "Απολήψεις ανά πάροχο και χρήση, 2020 (χιλ. m3)" '
         "[abstractions per provider and use, 2020, thousand m3]: ")

head = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")
units = pd.read_csv("data/search/units/EL.csv", dtype=str)
units = units[units.unit_id.str.startswith("EL-44")].drop_duplicates("unit_id").set_index("unit_id")

# unit_id: (quoted row, page of the PDF (printed page), notes); all groundwater only
ROWS = {
    "EL-4401": ('"ΔΕΥΑ ΚΑΛΑΜΑΤΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 9.500,00" [surface 0; groundwater 9,500]',
                "p.40 (p.32)",
                "The water-supply association of Kalamata, Messini and West Mani (ΣΥΝΔΕΣΜΟΣ ΥΔΡΕΥΣΗΣ ΔΗΜΩΝ ΚΑΛΑΜΑΤΑΣ, "
                "ΜΕΣΣΗΝΗΣ & Δ. ΜΑΝΗΣ) is listed with 0 abstractions (p.41)."),
    "EL-4402": ('"ΔΗΜΟΣ ΔΥΤΙΚΗΣ ΜΑΝΗΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.323,49" [surface 0; groundwater 1,323]',
                "p.40 (p.32)", ""),
    "EL-4403": ('"ΔΕΥΑ ΜΕΣΣΗΝΗΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 3.000,37" [surface 0; groundwater 3,000]',
                "p.40-41 (p.32-33)", ""),
    "EL-4404": ('"ΔΗΜΟΣ ΟΙΧΑΛΙΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 2.642,85" [surface 0; groundwater 2,643]',
                "p.40 (p.32)", ""),
    "EL-4405": ('"ΔΕΥΑ ΠΥΛΟΥ-ΝΕΣΤΟΡΟΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 2.684,55" [surface 0; groundwater 2,685]',
                "p.41 (p.33)", ""),
    "EL-4406": ('"ΔΕΥΑ ΤΡΙΦΥΛΙΑΣ (Κυπαρισσίας) ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 3.495,27" '
                "[surface 0; groundwater 3,495]", "p.41 (p.33)", ""),
}
assert set(ROWS) == set(units.index), set(units.index) ^ set(ROWS)

with open(BASE + "units_result.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(head)
    for uid in sorted(ROWS, key=lambda u: -int(units.unit_pop[u])):
        quote, page, extra = ROWS[uid]
        evidence = f"{TABLE}{quote} ({page} of the PDF; printed page in brackets)."
        notes = ("2020 figures; no surface abstraction. " + extra).strip()
        w.writerow(["EL", uid, units.unit_name[uid], units.unit_pop[uid], "", "", "Groundwater", "medium", evidence,
                    NAME, URL, "2020", "found", notes, "", "", ""])

m = pd.read_csv("data/search/lau_2021_list.csv", dtype=str)
m[(m.CNTR_CODE == "EL") & m.LAU_ID.str.startswith("44")].to_csv(BASE + "municipalities.csv", index=False)
