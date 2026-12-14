"""Write data/search/CH_NW.csv (Nidwalden, 11 communes + the lake unit).

Sources were opened one by one; the wording quoted here is from those pages
(see data/search/CH_NW_README.md for the URL of each and CH/leads.md for the
leads checked first). Population is GISCO LAU 2021 (POP_2021), the same value as
data/search/CH_NW/municipalities.csv.

Run: python data/search/CH_NW/write_rows.py
"""
import csv
import os

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

ROWS = [
    dict(lau_id="CH1501", municipality="Beckenried", population=3697,
         current_category="Groundwater", current_value_type="original", found_category="", confidence="",
         evidence="", source_name="", source_url="", year="", status="no source found",
         notes=("already has a trinkwasser.ch original in data/places_ch_communes.csv (Groundwater, 2025; four "
                "Beckenried supply areas, spring 100%); not re-researched here. The commune's water-quality online "
                "service (https://www.beckenried.ch/online-schalter/11462/detail) opens but carries no origin "
                "statement, and the canton's AUE site is unreachable from this machine. Population: GISCO LAU 2021.")),
    dict(lau_id="CH1502", municipality="Buochs", population=5285,
         current_category="", current_value_type="", found_category="Groundwater", confidence="high",
         evidence=("The commune's water-quality sheet for 2025 gives the origin of its drinking water "
                   "[Herkunft des Wassers: 100 % Grundwasser]: 100% groundwater, drawn at the Schürmatt groundwater "
                   "pumping station and delivered without any treatment; 5,611 people supplied in 2025."),
         source_name="Gemeinde Buochs — Wasserversorgung (Wasserqualität 2025)",
         source_url="https://www.buochs.ch/dienstleistungen/20159", year="2025", status="found",
         notes="whole commune, commune's own utility; population: GISCO LAU 2021"),
    dict(lau_id="CH1503", municipality="Dallenwil", population=1832,
         current_category="Groundwater", current_value_type="original", found_category="Groundwater", confidence="high",
         evidence=("The commune's water service lists its intakes [Das Dallenwiler Trinkwasser kommt von den "
                   "Wasserquellen Dürrenboden, Wolfenschiessen und aus dem Grundwasserpumpwerk Oberau]: two springs "
                   "(Dürrenboden, Wolfenschiessen) and the Oberau groundwater pumping station, i.e. springs and wells "
                   "only."),
         source_name="Gemeinde Dallenwil — Wasserversorgung Dallenwil/Wiesenberg",
         source_url="https://www.dallenwil.ch/dienstleistungen/13135", year="undated", status="found",
         notes=("already had a trinkwasser.ch original (Groundwater, 2025; Wiesenberg spring 100%); this row adds "
                "the commune's own list of intakes. Population: GISCO LAU 2021")),
    dict(lau_id="CH1504", municipality="Emmetten", population=1440,
         current_category="", current_value_type="", found_category="Groundwater", confidence="high",
         evidence=("The 2025 consumer information gives the origin [Herkunft des Wassers: 85 % Quellen Neublätz und "
                   "Geissboden, Kohltal, 15 % Quelle Schyn]: spring water only, from the Neublätz, Geissboden "
                   "(Kohltal) and Schyn springs; 1,611 people supplied."),
         source_name="Gemeinde Emmetten — Information zur Trinkwasserqualität 2025",
         source_url="https://www.emmetten.ch/_doc/7123318", year="2025", status="found",
         notes="whole commune; population: GISCO LAU 2021"),
    dict(lau_id="CH1505", municipality="Ennetbürgen", population=4779,
         current_category="Groundwater", current_value_type="original", found_category="Groundwater", confidence="high",
         evidence=("The commune's water service says [Das Wasser - Grundwasser - stammt aus dem Filterbrunnen "
                   "«Riedmatt»]: the water is groundwater from the Riedmatt filter well."),
         source_name="Gemeinde Ennetbürgen — Wasserversorgung",
         source_url="https://www.ennetbuergen.ch/dienstleistungen/14514", year="undated", status="found",
         notes=("already had a trinkwasser.ch original (Groundwater, 2025; spring 3%, ground 97%); this row adds the "
                "commune's own statement. Population: GISCO LAU 2021")),
    dict(lau_id="CH1506", municipality="Ennetmoos", population=2199,
         current_category="", current_value_type="", found_category="Groundwater", confidence="high",
         evidence=("The supply area of the Ennetmoos utility publishes its origin [Grundwasser (100%)], with the area "
                   "note [Das Wasser ist zu 100% Grundwasser, welches zusätzlich UV-Entkeimt wird]: 100% groundwater, "
                   "UV-disinfected."),
         source_name="trinkwasser.ch (SVGW) — supply-area page of Ennetmoos",
         source_url="https://trinkwasser.ch/de/versorger/1193/wasserversorgung-ennetmoos/688/ennetmoos",
         year="2022", status="found",
         notes=("whole commune (the utility's only supply area, named Ennetmoos). The reading is 2022 because the "
                "2024 entry has no shares; build_ch.py takes the latest year and so missed this commune. "
                "Population: GISCO LAU 2021")),
    dict(lau_id="CH1507", municipality="Hergiswil (NW)", population=5776,
         current_category="", current_value_type="", found_category="Groundwater", confidence="high",
         evidence=("The supply area of the Hergiswil utility publishes its origin for the municipality "
                   "[Quellwasser (98%), Zugekauft (2%)]: 98% spring water and 2% bought-in water in 2022, i.e. "
                   "groundwater; the supplier page says its five springs supply the commune."),
         source_name="trinkwasser.ch (SVGW) — supply-area page of Hergiswil",
         source_url=("https://trinkwasser.ch/de/versorger/941/wasserversorgung-hergiswil/1054/"
                     "gemeinde-hergiswil-am-see"),
         year="2022", status="found",
         notes=("whole commune (single supply area 'Gemeinde Hergiswil am See', PLZ 6052). The reading is 2022 "
                "because the 2024 and 2026 entries have no shares; build_ch.py takes the latest year and so missed "
                "this commune. Population: GISCO LAU 2021")),
    dict(lau_id="CH1508", municipality="Oberdorf (NW)", population=3114,
         current_category="Groundwater", current_value_type="original", found_category="Groundwater", confidence="high",
         evidence=("The commune states that Oberdorf and Büren are supplied by the Stans water utility and that "
                   "Niederrickenbach is supplied to 100% from its own spring water in the Morschfeld area "
                   "[Die Einwohnerinnen und Einwohner von Niderrickenbach werden zu 100% mit eigenem Quellwasser aus "
                   "dem Gebiet Morschfeld versorgt]. Stans itself reports 95% spring and 5% groundwater, so the whole "
                   "commune is on groundwater."),
         source_name="Gemeinde Oberdorf — Wasserversorgung",
         source_url="https://www.oberdorf-nw.ch/wasserversorgung", year="undated", status="found",
         notes=("already had a trinkwasser.ch original (Groundwater, 2025; the 'Stans: Hochzone Büren' area, spring "
                "100%); this row adds the commune's own attribution. Population: GISCO LAU 2021")),
    dict(lau_id="CH1509", municipality="Stans", population=8254,
         current_category="Groundwater", current_value_type="original", found_category="Groundwater", confidence="high",
         evidence=("The commune's water page gives the origin of the water [Herkunft des Wassers: aus Quellen: 95 %, "
                   "aus Grundwasser: 5 %]: 95% spring water and 5% groundwater for 11,147 supplied people."),
         source_name="Gemeinde Stans — Wasserversorgung",
         source_url="https://www.stans.ch/wasserversorgung", year="undated", status="found",
         notes=("already had a trinkwasser.ch original (Groundwater, 2025); this row adds the commune's own statement. "
                "The utility also supplies Stansstad and the Oberdorf/Büren part of Oberdorf. "
                "Population: GISCO LAU 2021")),
    dict(lau_id="CH1510", municipality="Stansstad", population=4624,
         current_category="", current_value_type="", found_category="Groundwater", confidence="medium",
         evidence=("The commune's message to the 2024 spring municipal assembly states [Die Wasserversorgung Stansstad "
                   "bezieht bekanntlich das Trinkwasser für das gesamte Gemeindegebiet über die Wasserversorgung "
                   "Stans]: the whole commune is supplied by the Stans utility, whose own page reports 95% spring and "
                   "5% groundwater."),
         source_name="Gemeinde Stansstad — Botschaft Frühjahrsgemeindeversammlung 2024",
         source_url=("https://www.stansstad.ch/public/upload/assets/991/"
                     "Botschaft%20Fr%C3%BChjahrsgemeindeversammlung%202024.pdf?fp=1"),
         year="2024", status="found",
         notes=("utility-level: the commune has no water works of its own and buys the whole supply from Stans; the "
                "category follows Stans's published mix (springs and wells, both groundwater). Population: "
                "GISCO LAU 2021")),
    dict(lau_id="CH1511", municipality="Wolfenschiessen", population=2087,
         current_category="", current_value_type="", found_category="", confidence="",
         evidence="", source_name="", source_url="", year="", status="no source found",
         notes=("no origin statement found: the commune is not on trinkwasser.ch and its website has no water page; "
                "the municipal magazine 'Frequenz' publishes only the annual quality values (UV-treated drinking "
                "water, sample points Dorfbrunnen, Neufallenbach, Talstation Niederrickenbach) without the origin. "
                "Population: GISCO LAU 2021")),
    dict(lau_id="CH9184", municipality="Vierwaldstättersee (NW)", population=0,
         current_category="", current_value_type="", found_category="", confidence="",
         evidence="", source_name="", source_url="", year="", status="no source found",
         notes="GISCO lake unit with 0 inhabitants; no water supply of its own."),
]


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "CH_NW.csv")
    with open(os.path.normpath(out), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        for r in ROWS:
            row = {c: r.get(c, "") for c in COLS}
            row["country"] = "CH"
            w.writerow(row)
    print("wrote", os.path.normpath(out), len(ROWS), "rows")


if __name__ == "__main__":
    main()
