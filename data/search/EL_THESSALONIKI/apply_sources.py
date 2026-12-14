"""Write units_result.csv for the 14 municipalities of Thessaloniki. Run from the repository root."""
import csv

import pandas as pd

BASE = "data/search/EL_THESSALONIKI/"
REPORT = "https://investors.eyath.gr/wp-content/uploads/2026/09/CP269626CH-EYATH-ESG-Annual-Report_2025_GR_Sep2026.pdf"
REPORT_NAME = "EYATH, annual consolidated report 2025"
EYATH = ('EYATH annual report 2025: water intakes "Επιφανειακά ύδατα (Αλιάκμονας μέσω ΕΥΑΘ Α.Ε. — κύρια πηγή), '
         'γεωτρήσεις, πηγές Αραβησσού" [surface water (Aliakmonas) is the main source; boreholes, Aravissos springs] '
         '(p.76 of the PDF). Its water-supply area by law names this municipality (p.20).')

head = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")
units = pd.read_csv("data/search/units/EL.csv", dtype=str)
units = units[units.unit_id.str.startswith("EL-07")].drop_duplicates("unit_id").set_index("unit_id")
rows = {}


def found(uid, cat, conf, evidence, name, url, year, notes, water=""):
    rows[uid] = [cat, conf, evidence, name, url, year, "found", notes, water]


for uid in ["EL-0701", "EL-0702", "EL-0707", "EL-0708", "EL-0710", "EL-0711"]:
    extra = " The report also lists an external network still to be built for the community of Pefka." if uid == "EL-0710" else ""
    found(uid, "Surface water", "low", EYATH, REPORT_NAME, REPORT, "2025", "Utility-level." + extra, "Αλιάκμονας")
found("EL-0706", "Groundwater", "medium",
      'DEYA Thermis: "Η υδροδότηση των κατοίκων του Δήμου Θέρμης γίνεται από υδρευτικές γεωτρήσεις" '
      "[the residents of Thermi municipality are supplied from water boreholes].",
      "DEYA Thermis, about page", "https://www.deya-thermis.gr/sxetika/", "",
      "Utility's own statement; the page is undated and may be old. EYATH lists new connections in Thermi as pending.")


def check(uid, evidence, name, url, year, notes):
    rows[uid] = ["", "", evidence, name, url, year, "needs check", notes, ""]


check("EL-0704", 'DEYA Delta: supply from "υφιστάμενων γεωτρήσεων εντός των διοικητικών ορίων του Δήμου Δέλτα" and '
      '"με προμήθεια (αγορά) πόσιμου νερού από την ΕΥΑΘ Α.Ε." [own boreholes and water bought from EYATH].',
      "DEYA Delta, water supply page", "https://deyadelta.gr/ydrefsi/ydrefsi/", "",
      "Both kinds, no share given for either.")
check("EL-0712", "EYATH annual report 2025 names Pylaia-Chortiatis in its water-supply area (p.20), but lists new "
      "connections there as pending and an external network still to be built for Filyro, Asvestochori, Exochi and "
      "Chortiatis (p.10, p.52).", REPORT_NAME, REPORT, "2025",
      "Part is supplied by EYATH, part not; share not stated. The municipality's site refused the fetch (HTTP 403).")
check("EL-0714", "EYATH annual report 2025 names Oraiokastro in its water-supply area (p.20), but lists applications "
      "to connect it and water works for it as pending (p.52, p.53).", REPORT_NAME, REPORT, "2025",
      "Legal area is not proof of current supply. The municipality's DEYA pages state no source.")

NONE = {
    "EL-0703": "Tried deyavolvis.gr (home, water regulation: mentions springs and boreholes it monitors, no source of supply) and dimosvolvis.gr.",
    "EL-0705": "Tried deyath.gr (home, about page) and thermaikos.gr: no source stated. EYATH lists connection as pending.",
    "EL-0709": "Tried deyalagada.gr (home, water-quality map) and lagadas.gr: no source stated.",
    "EL-0713": "Tried deyachalkidonas.gr (does not resolve) and dimos-chalkidonos.gr (parked domain); web search found no statement.",
}
for uid, note in NONE.items():
    rows[uid] = ["", "", "", "", "", "", "no source found", note, ""]

assert set(rows) == set(units.index), set(units.index) ^ set(rows)
with open(BASE + "units_result.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(head)
    for uid in sorted(rows, key=lambda u: -int(units.unit_pop[u])):
        cat, conf, ev, name, url, year, status, notes, water = rows[uid]
        w.writerow(["EL", uid, units.unit_name[uid], units.unit_pop[uid], "", "", cat, conf, ev, name, url, year,
                    status, notes, water, "", ""])

m = pd.read_csv("data/search/lau_2021_list.csv", dtype=str)
m[(m.CNTR_CODE == "EL") & m.LAU_ID.str.startswith("07")].to_csv(BASE + "municipalities.csv", index=False)
