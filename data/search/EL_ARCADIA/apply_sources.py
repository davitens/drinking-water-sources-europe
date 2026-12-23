"""Write units_result.csv for the 5 municipalities of Arcadia. Run from the repository root."""
import csv

import pandas as pd

BASE = "data/search/EL_ARCADIA/"


def plan(code, table):
    return (f"https://wfdver.ypeka.gr/wp-content/uploads/2023/10/{code}_2REV_P4.8_Oikonomiki-Analisi.pdf",
            f"Ministry of Environment and Energy, RBMP {code} 2nd revision, economic analysis (Table {table})",
            f'RBMP {code} 2nd revision, Table {table} "Απολήψεις ανά πάροχο και χρήση, 2020 (χιλ. m3)" '
            "[abstractions per provider and use, 2020, thousand m3]: ")


EL01, EL03 = plan("EL01", "4-3"), plan("EL03", "4-4")

head = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")
units = pd.read_csv("data/search/units/EL.csv", dtype=str)
units = units[units.unit_id.str.startswith("EL-40")].drop_duplicates("unit_id").set_index("unit_id")

# unit_id: (plan, quoted row as in the PDF text, page of the PDF (printed page), extra note); all groundwater only
ROWS = {
    "EL-4001": (EL03, '"ΔΕΥΑ ΤΡΙΠΟΛΗΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 4.276,49" [surface 0; groundwater 4,276]',
                "p.40 (p.32)", "The Methydrio water-works association (ΣΥΝΔΕΣΜΟΣ ΥΔΑΤΙΚΩΝ ΕΡΓΩΝ ΜΕΘΥΔΡΙΟΥ) is listed "
                "with 0 abstractions."),
    "EL-4002": (EL03, '"ΔΕΥΑ ΒΟΡEΙΑΣ ΚΥΝΟΥΡΙΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.327,50" '
                "[surface 0; groundwater 1,328]", "p.40 (p.32)", ""),
    "EL-4003": (EL01, '"ΔΗΜΟΣ ΓΟΡΤΥΝΙΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.025,99" [surface 0; groundwater 1,026]',
                "p.40 (p.32)", ""),
    "EL-4004": (EL01, '"ΔΗΜΟΣ ΜΕΓΑΛΟΠΟΛΗΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.125,32" [surface 0; groundwater 1,125]',
                "p.40 (p.32)", ""),
    "EL-4005": (EL03, '"ΔΗΜΟΣ ΝΟΤΙΑΣ ΚΥΝΟΥΡΙΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 2.000,00 143,97 2.143,97" '
                "[surface 0; groundwater 2,000 for drinking water, 144 other]", "p.41 (p.33)", ""),
}
assert set(ROWS) == set(units.index), set(units.index) ^ set(ROWS)

with open(BASE + "units_result.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(head)
    for uid in sorted(ROWS, key=lambda u: -int(units.unit_pop[u])):
        (url, name, table), quote, page, extra = ROWS[uid]
        evidence = f"{table}{quote} ({page} of the PDF; printed page in brackets)."
        notes = ("2020 figures; no surface abstraction. " + extra).strip()
        w.writerow(["EL", uid, units.unit_name[uid], units.unit_pop[uid], "", "", "Groundwater", "medium", evidence,
                    name, url, "2020", "found", notes, "", "", ""])

m = pd.read_csv("data/search/lau_2021_list.csv", dtype=str)
m[(m.CNTR_CODE == "EL") & m.LAU_ID.str.startswith("40")].to_csv(BASE + "municipalities.csv", index=False)
