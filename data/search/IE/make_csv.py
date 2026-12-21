"""Write data/search/IE.csv (one row per local electoral area, GISCO LAU 2021) and IE/municipalities.csv.

Region-wide pass from the supplier's (Uisce Éireann) and the regulator's (EPA audit reports) statements about the
supplies of the five cities: every electoral area of Dublin's four councils and of Cork, Galway, Limerick and Waterford
cities. Every other electoral area is `no source found` / `not searched (time box)`.
Run from the repository root: python data/search/IE/make_csv.py
"""
import csv
from pathlib import Path

SEARCH = Path(__file__).resolve().parents[1]
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]
EPA = "https://www.epa.ie/publications/compliance--enforcement/drinking-water/audit-reports/"
# city: (LAU_ID test, confidence, evidence, source name, URL, year, notes, water body)
CITIES = {
    "Dublin": (lambda i: i.startswith("132604"), "low",
               '"The River Liffey supplies 85% of the water requirements for 1.7 million people in Dublin, Meath, '
               'Kildare and Wicklow." and "Today, we have just one source to supply 85% of the water for the Greater '
               'Dublin Area"',
               "Uisce Éireann, Water Supply Project (Eastern and Midlands)",
               "https://www.water.ie/projects/national-projects/water-supply-project-east-1", "2026",
               "utility-level: the statement is for the Greater Dublin Area supply as a whole (85% River Liffey, the "
               "rest mainly Vartry reservoir), applied to every electoral area of Dublin's four councils; not "
               "measured per electoral area.",
               "River Liffey"),
    "Cork City": (lambda i: i.startswith("0134041"), "low",
                  'Cork City PWS: "serving a population of 87,265 people. The supply is sourced from the River Lee which '
                  'runs adjacent to the plant on the Lee Road." Cork City and Harbour PWS (Inniscarra WTP, '
                  f'{EPA}cork-city/Inniscarra-WTP-Audit-14122023.pdf): "Raw water is abstracted from the River Lee at '
                  'the Inniscarra Lake."',
                  "EPA, Cork City PWS audit report (18/09/2024)",
                  f"{EPA}cork-city/Cork-City-PWS-Audit-18092024.pdf", "2024",
                  "utility-level: the city's two public supplies (Lee Road and Inniscarra) both take River Lee water; "
                  "which supply serves each electoral area is not stated.",
                  "River Lee"),
    "Galway City": (lambda i: i in {"01360420", "01360421", "01360422"}, "medium",
                    '"Uisce Éireann has successfully relocated the raw water intake infrastructure on the River Corrib." '
                    '... "a more secure water supply can be provided from Terryland Water Treatment Plant to Galway City '
                    'and surrounding areas."',
                    "Uisce Éireann, news: Terryland raw water intake on the River Corrib",
                    "https://water.ie/news/uisce-eireann-secures-sup", "2024",
                    "supply-area statement for Galway City (Terryland WTP).", "River Corrib"),
    "Limerick City": (lambda i: i in {"13120420", "13120421", "13120422"}, "medium",
                      '"The water supply for Limerick City comes from the River Shannon and is treated at the Clareville '
                      'Water Works."',
                      "Limerick City and County Council, Limerick a Green City: Water",
                      "https://www.limerick.ie/node/37023", "undated",
                      "supply-area statement for Limerick City.", "River Shannon"),
    "Waterford City": (lambda i: i in {"13220420", "13220421", "13220422"}, "medium",
                       '"The East Waterford Water Supply Scheme (EWWSS) serves a population of 66,046 including Waterford '
                       'City, Tramore, Dunmore East and surrounding areas." 2026 audit '
                       f'({EPA}waterford-county/East-Waterford-Audit-17042026.pdf): "The sources of the supply are the '
                       'Ballyshunnock impoundment, River Clodiagh and River Mahon"',
                       "EPA, East Waterford Water Supply Scheme audit report (2021)",
                       f"{EPA}waterford-county/East-Waterford-Water-Supply-Scheme-Audit-Report.pdf", "2021",
                       "supply-area statement naming Waterford City and Tramore; all three sources are surface water.",
                       "River Clodiagh; River Mahon; Ballyshunnock impoundment"),
}

lau = [r for r in csv.DictReader(open(SEARCH / "lau_2021_list.csv", encoding="utf-8")) if r["CNTR_CODE"] == "IE"]
with open(Path(__file__).with_name("municipalities.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, ["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021"], lineterminator="\n")
    w.writeheader()
    w.writerows(lau)
rows = []
for r in lau:
    pop = str(int(float(r["POP_2021"]))) if r["POP_2021"] else ""
    hit = [(c, v) for c, v in CITIES.items() if v[0](r["LAU_ID"])]
    if hit:
        city, (_, conf, ev, sname, url, year, notes, wb) = hit[0]
        rows.append(["IE", r["LAU_ID"], r["LAU_NAME"], pop, "", "", "Surface water", conf, ev, sname, url, year,
                     "found", f"region-wide: city supply statements ({city}); " + notes, wb, "", ""])
    else:
        rows.append(["IE", r["LAU_ID"], r["LAU_NAME"], pop, "", "", "", "", "", "", "", "", "no source found",
                     "not searched (time box)", "", "", ""])
with open(SEARCH / "IE.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(COLS)
    w.writerows(rows)
print(sum(r[12] == "found" for r in rows), "found of", len(rows))
