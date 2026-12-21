"""Write units_result.csv for the 7 municipalities of Aetolia-Acarnania. Run from the repository root."""
import csv

import pandas as pd

BASE = "data/search/EL_AETOLIA_ACARNANIA/"
URL = "https://wfdver.ypeka.gr/wp-content/uploads/2026/04/EL04_2REV_P6_8_Oikonomiki_Analysi.pdf"
NAME = "Ministry of Environment and Energy, RBMP EL04 2nd revision, economic analysis (Table 4-4)"
TABLE = ('RBMP EL04 (Western Sterea Ellada) 2nd revision, Table 4-4 "ΑΠΟΛΗΨΕΙΣ ΑΝΑ ΠΑΡΟΧΟ ΚΑΙ ΧΡΗΣΗ, 2020 (m³)" '
         "[abstractions per provider and use, m3; first column ΥΔΡΕΥΣΗ, drinking water]: ")

head = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")
units = pd.read_csv("data/search/units/EL.csv", dtype=str)
units = units[units.unit_id.str.startswith("EL-38")].drop_duplicates("unit_id").set_index("unit_id")

GW_ONLY = "2020 figures; groundwater only (the provider has no surface-water row)."
# unit_id: (category, quoted row as in the PDF text, page of the PDF (printed page), notes, water body)
ROWS = {
    "EL-3803": ("Surface water",
                '"Δ.Ε.Υ.Α. ΑΓΡΙΝΙΟΥ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 9.544.112 ... EL0415RL00200003H ΤΕΧΝΗΤΗ ΛΙΜΝΗ ΚΑΣΤΡΑΚΙΟΥ 8.277.718 '
                '... EL0415L000000004N ΛΙΜΝΗ ΤΡΙΧΩΝΙΔΑ 1.266.394 ... ΥΠΟΓΕΙΑ ΥΣ 1.620.018 ... ΣΥΝΟΛΟ ΕΠΙΦΑΝΕΙΑΚΑ ΚΑΙ '
                'ΥΠΟΓΕΙΑ ΥΣ 11.164.130" [drinking water: surface 9,544,112 (Kastraki reservoir 8,277,718; Lake '
                "Trichonida 1,266,394), groundwater 1,620,018, total 11,164,130] = 85% surface",
                "p.49 (p.39)", "2020 figures.", "Τεχνητή λίμνη Καστρακίου; Λίμνη Τριχωνίδα"),
    "EL-3801": ("Groundwater", '"Δ.Ε.Υ.Α. ΜΕΣΟΛΟΓΓΙΟΥ ΥΠΟΓΕΙΑ ΥΣ 2.377.177" [groundwater 2,377,177 for drinking water]',
                "p.49 (p.39)", GW_ONLY, ""),
    "EL-3806": ("Groundwater", '"Δ.Ε.Υ.Α ΝΑΥΠΑΚΤΙΑΣ ΥΠΟΓΕΙΑ ΥΣ 2.701.380" [groundwater 2,701,380 for drinking water]',
                "p.50 (p.40)", GW_ONLY, ""),
    "EL-3802": ("Groundwater",
                '"ΔΗΜΟΣ ΑΚΤΙΟΥ- ΒΟΝΙΤΣΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 354.476 ... ΥΠΟΓΕΙΑ ΥΣ 994.457 ... ΣΥΝΟΛΟ ΕΠΙΦΑΝΕΙΑΚΑ ΚΑΙ '
                'ΥΠΟΓΕΙΑ ΥΣ 1.348.934" [drinking water: surface 354,476 (Voutoumias river), groundwater 994,457, '
                "total 1,348,934] = 74% groundwater", "p.50-51 (p.40-41)", "2020 figures.", ""),
    "EL-3804": ("Groundwater", '"ΔΗΜΟΣ ΑΜΦΙΛΟΧΙΑΣ ΥΠΟΓΕΙΑ ΥΣ 1.104.173" [groundwater 1,104,173 for drinking water]',
                "p.51 (p.41)", GW_ONLY, ""),
    "EL-3807": ("Groundwater", '"ΔΗΜΟΣ ΞΗΡΟΜΕΡΟΥ ΥΠΟΓΕΙΑ ΥΣ 1.374.247" [groundwater 1,374,247 for drinking water]',
                "p.53 (p.43)", GW_ONLY, ""),
    "EL-3805": ("Groundwater", '"ΔΗΜΟΣ ΘΕΡΜΟΥ ΥΠΟΓΕΙΑ ΥΣ 618.692" [groundwater 618,692 for drinking water]',
                "p.51 (p.41)", GW_ONLY, ""),
}
assert set(ROWS) == set(units.index), set(units.index) ^ set(ROWS)

with open(BASE + "units_result.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(head)
    for uid in sorted(ROWS, key=lambda u: -int(units.unit_pop[u])):
        cat, quote, page, notes, water = ROWS[uid]
        evidence = f"{TABLE}{quote} ({page} of the PDF; printed page in brackets)."
        w.writerow(["EL", uid, units.unit_name[uid], units.unit_pop[uid], "", "", cat, "medium", evidence, NAME, URL,
                    "2020", "found", notes, water, "", ""])

m = pd.read_csv("data/search/lau_2021_list.csv", dtype=str)
m[(m.CNTR_CODE == "EL") & m.LAU_ID.str.startswith("38")].to_csv(BASE + "municipalities.csv", index=False)
