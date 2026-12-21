"""Write units_result.csv for the 6 municipalities of Corinthia. Run from the repository root."""
import csv

import pandas as pd

BASE = "data/search/EL_CORINTHIA/"
URL = "https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL02_2REV_P4.8_Oikonomiki-Analisi.pdf"
NAME = "Ministry of Environment and Energy, RBMP EL02 2nd revision, economic analysis (Table 4-4)"
TABLE = ('RBMP EL02 2nd revision, Table 4-4 "Απολήψεις ανά πάροχο και χρήση, 2020 (χιλ. m3)" '
         "[abstractions per provider and use, 2020, thousand m3; columns ΥΔΡΕΥΣΗ (drinking water), "
         "ΒΙΟΜΗΧΑΝΙΚΗ, ΑΓΡΟΤΙΚΗ, ΛΟΙΠΕΣ, ΣΥΝΟΛΟ]: ")

head = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")
units = pd.read_csv("data/search/units/EL.csv", dtype=str)
units = units[units.unit_id.str.startswith("EL-42")].drop_duplicates("unit_id").set_index("unit_id")

# unit_id: (quoted row as in the PDF text, page of the PDF (printed page), extra note); groundwater for drinking water
FOUND = {
    "EL-4201": ('"ΔΕΥΑ ΚΟΡΙΝΘΟΥ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 5.810,50" [surface 0; groundwater 5,811]',
                "p.44 (p.36)", ""),
    "EL-4202": ('"ΔΗΜΟΣ ΒΕΛΟΥ - ΒΟΧΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 3.094,31 0,00 10,00 3.104,31" '
                "[surface 0; groundwater 3,094 for drinking water, 10 for another use]", "p.43 (p.35)", ""),
    "EL-4204": ('"ΔΗΜΟΣ ΝΕΜΕΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 983,32" [surface 0; groundwater 983]',
                "p.43-44 (p.35-36)", ""),
    "EL-4205": ('"ΔΕΥΑ ΞΥΛΟΚΑΣΤΡΟΥ - ΕΥΡΩΣΤΙΝΗΣ- ΔΗΜΟΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 2.145,00 9,48 920,43 '
                '3.074,91" [surface 0; groundwater 2,145 for drinking water, plus 9 and 920 for other uses]',
                "p.44 (p.36)", ""),
    "EL-4206": ('"ΔΕΥΑ ΣΙΚΥΩΝΙΩΝ-ΔΗΜΟΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 0,00 5.500,00 5.500,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.746,62 0,00 '
                '7.527,60 9.274,22 ... ΣΥΝΟΛΟ ΕΠΙΦΑΝΕΙΑΚΑ ΚΑΙ ΥΠΟΓΕΙΑ ΥΣ 1.746,62 0,00 13.027,60 14.774,22" '
                "[surface 0 for drinking water (5,500 agricultural); groundwater 1,747 for drinking water, "
                "7,528 agricultural]", "p.44 (p.36)",
                "All 5,500 of surface water is agricultural (the totals row repeats the drinking-water 1,747)."),
}

with open(BASE + "units_result.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(head)
    for uid in sorted(units.index, key=lambda u: -int(units.unit_pop[u])):
        row = ["EL", uid, units.unit_name[uid], units.unit_pop[uid], "", ""]
        if uid in FOUND:
            quote, page, extra = FOUND[uid]
            evidence = f"{TABLE}{quote} ({page} of the PDF; printed page in brackets)."
            notes = ("2020 figures; no surface abstraction for drinking water. " + extra).strip()
            row += ["Groundwater", "medium", evidence, NAME, URL, "2020", "found", notes]
        else:  # EL-4203 Loutraki - Perachora - Agioi Theodoroi
            row += ["", "", "", "", "", "", "no source found",
                    "Not a provider in the EL02 or EL03 tables (EL02 puts 5.56% of its area in the basin); the EL06 "
                    "(Attica) economic analysis was not at the expected URL (HTTP 404). Tried loutraki.gr (timed out "
                    "twice) and a parliamentary question about its boreholes (HTTP 403). Search snippets mention "
                    "boreholes and a DEYA of Loutraki-Agioi Theodoroi, with no share."]
        w.writerow(row + ["", "", ""])

m = pd.read_csv("data/search/lau_2021_list.csv", dtype=str)
m[(m.CNTR_CODE == "EL") & m.LAU_ID.str.startswith("42")].to_csv(BASE + "municipalities.csv", index=False)
