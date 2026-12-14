#!/usr/bin/env python3
"""Build data/search/IT_ITH2.csv (Provincia Autonoma di Trento, NUTS-2 ITH2).

The category of every row comes from the provincial **Carta delle Risorse Idriche**
(Piano Urbanistico Provinciale, art. 21 of the norms of implementation; D.G.P. 2248/2008,
updated by D.G.P. 1941/2018 and kept up to date by the Servizio Geologico with APRIE).
The map marks the springs, wells and surface waters "utilizzate a scopo potabile"
(used for drinking water) that feed public aqueducts.

Three point layers were downloaded on 2026-12-10 (WGS84/UTM32N, EPSG:25832):

    Sorgenti (tutelate)        1853 points   p_TN:f1c4eec0-911a-4f04-91dc-37da7fc552f1
        https://siatservices.provincia.tn.it/idt/vector/p_TN_f1c4eec0-911a-4f04-91dc-37da7fc552f1.zip
    Pozzi (tutelati)            157 points   p_TN:d3e0a406-dc82-4049-90e3-8bf365e4ebd1
        https://siatservices.provincia.tn.it/idt/vector/p_TN_d3e0a406-dc82-4049-90e3-8bf365e4ebd1.zip
    Acque superficiali           31 points   p_TN:a387306b-ba44-4c6a-8836-fbd043956350
        https://siatservices.provincia.tn.it/idt/vector/p_TN_a387306b-ba44-4c6a-8836-fbd043956350.zip

The three layers carry no municipality field, so each point was joined to the
municipal boundary polygons of the Provincia (layer "Limiti comuni" of
https://geoservices.provincia.tn.it/agol/rest/services/appa/Servizio_AGOL_Comuni_Provincia/MapServer/1,
field `istat`, zero-padded to the 6-digit ISTAT/LAU code) with a point-in-polygon join.
Three springs fall outside every municipal polygon (border cases); each was assigned to
the nearest comune (Capriana, Grigno, Tesero). Counts below are the result of that join.

Rule applied (CONTRIBUTING.md, "How to read the source's words"): with a list of intakes
and no shares, a category is only set when every intake of the comune is of one kind.
Springs and wells are both Groundwater, so a comune with only springs and/or wells is
Groundwater; a comune with a surface-water intake as well is left `needs check`.

Output: data/search/IT_ITH2.csv.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "IT_ITH2.csv"
MUNI = BASE / "municipalities.csv"

# lau_id -> (protected drinking-water springs, wells, surface-water intakes) in the comune
COUNTS = {
    "022001": (15, 3, 0),
    "022002": (0, 0, 0),
    "022003": (0, 0, 0),
    "022005": (0, 2, 0),
    "022006": (16, 5, 0),
    "022007": (18, 1, 0),
    "022009": (41, 0, 2),
    "022011": (45, 0, 1),
    "022013": (0, 10, 0),
    "022015": (8, 0, 0),
    "022017": (10, 0, 0),
    "022018": (4, 0, 0),
    "022021": (6, 0, 0),
    "022022": (6, 0, 0),
    "022025": (40, 1, 0),
    "022026": (5, 0, 0),
    "022029": (5, 1, 0),
    "022032": (0, 2, 0),
    "022033": (8, 0, 0),
    "022034": (11, 3, 0),
    "022035": (3, 1, 0),
    "022036": (4, 0, 0),
    "022037": (3, 0, 0),
    "022038": (11, 0, 0),
    "022039": (22, 1, 0),
    "022040": (2, 0, 0),
    "022042": (5, 0, 0),
    "022043": (0, 0, 0),
    "022045": (21, 0, 0),
    "022047": (6, 0, 0),
    "022048": (20, 1, 0),
    "022049": (8, 0, 0),
    "022050": (5, 3, 1),
    "022051": (7, 1, 0),
    "022052": (2, 0, 0),
    "022053": (5, 0, 0),
    "022054": (2, 0, 0),
    "022058": (7, 0, 0),
    "022059": (2, 0, 0),
    "022060": (0, 0, 0),
    "022061": (10, 2, 0),
    "022062": (9, 0, 0),
    "022064": (19, 0, 0),
    "022068": (2, 0, 0),
    "022071": (0, 0, 0),
    "022074": (2, 0, 0),
    "022078": (14, 2, 0),
    "022079": (3, 3, 0),
    "022081": (2, 3, 0),
    "022083": (8, 0, 0),
    "022085": (15, 0, 0),
    "022087": (41, 1, 0),
    "022089": (3, 0, 0),
    "022090": (17, 0, 0),
    "022091": (5, 1, 0),
    "022092": (7, 0, 0),
    "022093": (12, 0, 0),
    "022095": (13, 0, 0),
    "022097": (9, 0, 0),
    "022098": (21, 4, 0),
    "022102": (1, 0, 0),
    "022103": (0, 1, 0),
    "022104": (46, 2, 1),
    "022106": (3, 0, 0),
    "022108": (8, 0, 1),
    "022109": (6, 0, 0),
    "022110": (14, 0, 0),
    "022112": (7, 0, 0),
    "022113": (4, 0, 0),
    "022114": (23, 0, 1),
    "022115": (16, 0, 0),
    "022116": (2, 2, 0),
    "022117": (0, 3, 0),
    "022118": (16, 0, 1),
    "022120": (5, 0, 2),
    "022123": (14, 1, 0),
    "022124": (0, 2, 0),
    "022127": (1, 1, 0),
    "022128": (0, 1, 0),
    "022129": (7, 1, 0),
    "022130": (2, 1, 0),
    "022131": (7, 0, 0),
    "022133": (7, 0, 0),
    "022134": (3, 0, 0),
    "022135": (6, 1, 0),
    "022136": (21, 1, 0),
    "022137": (9, 0, 2),
    "022138": (3, 0, 0),
    "022139": (32, 12, 0),
    "022142": (11, 0, 0),
    "022143": (24, 3, 5),
    "022144": (4, 2, 0),
    "022147": (14, 0, 0),
    "022150": (18, 0, 0),
    "022153": (10, 4, 0),
    "022155": (0, 0, 0),
    "022156": (12, 0, 0),
    "022157": (8, 0, 0),
    "022159": (0, 2, 0),
    "022160": (4, 1, 0),
    "022161": (2, 5, 0),
    "022162": (25, 0, 0),
    "022163": (12, 0, 0),
    "022164": (5, 0, 0),
    "022165": (5, 0, 0),
    "022167": (7, 1, 0),
    "022168": (15, 0, 0),
    "022169": (0, 0, 0),
    "022170": (3, 1, 0),
    "022171": (8, 0, 0),
    "022172": (10, 0, 2),
    "022173": (5, 0, 0),
    "022176": (15, 0, 0),
    "022177": (10, 0, 0),
    "022179": (7, 0, 0),
    "022180": (8, 0, 0),
    "022181": (1, 0, 0),
    "022182": (6, 2, 0),
    "022183": (31, 1, 0),
    "022184": (3, 0, 0),
    "022188": (5, 0, 0),
    "022189": (4, 0, 0),
    "022190": (1, 0, 0),
    "022191": (5, 0, 1),
    "022193": (21, 0, 0),
    "022195": (0, 0, 0),
    "022196": (20, 0, 1),
    "022199": (12, 0, 0),
    "022200": (3, 0, 0),
    "022202": (15, 0, 0),
    "022203": (11, 0, 0),
    "022205": (58, 24, 0),
    "022209": (10, 0, 0),
    "022210": (13, 0, 0),
    "022213": (16, 0, 3),
    "022216": (20, 0, 0),
    "022222": (11, 0, 0),
    "022224": (5, 3, 0),
    "022226": (4, 0, 0),
    "022228": (13, 0, 0),
    "022229": (37, 2, 1),
    "022230": (13, 5, 0),
    "022231": (11, 4, 0),
    "022232": (6, 0, 0),
    "022233": (3, 0, 0),
    "022234": (22, 0, 0),
    "022235": (18, 0, 0),
    "022236": (42, 0, 0),
    "022237": (10, 0, 0),
    "022238": (11, 1, 0),
    "022239": (7, 0, 0),
    "022240": (10, 0, 0),
    "022241": (9, 1, 0),
    "022242": (10, 1, 0),
    "022243": (4, 2, 0),
    "022244": (5, 0, 0),
    "022245": (40, 4, 1),
    "022246": (19, 0, 0),
    "022247": (25, 0, 0),
    "022248": (14, 0, 0),
    "022249": (5, 0, 0),
    "022250": (45, 1, 1),
    "022251": (1, 1, 0),
    "022252": (33, 3, 1),
    "022253": (41, 1, 0),
    "022254": (34, 2, 3),
}

SOURCES = {
    "spring": dict(
        name="Provincia Autonoma di Trento, Servizio Geologico - Carta delle Risorse Idriche (PUP): Sorgenti (tutelate)",
        url="https://siat.provincia.tn.it/geonetwork/srv/ita/catalog.search#/metadata/p_TN_f1c4eec0-911a-4f04-91dc-37da7fc552f1",
    ),
    "well": dict(
        name="Provincia Autonoma di Trento, Servizio Geologico - Carta delle Risorse Idriche (PUP): Pozzi (tutelati)",
        url="https://siat.provincia.tn.it/geonetwork/srv/ita/catalog.search#/metadata/p_TN_d3e0a406-dc82-4049-90e3-8bf365e4ebd1",
    ),
}

WHAT = ('the provincial Carta delle Risorse Idriche, which per the PTA 2022-2027 covers "le captazioni '
        'di acqua destinate all\'uso potabile per l\'alimentazione di acquedotti pubblici" (abstractions of '
        'water for drinking use feeding public aqueducts) and which "individua le sorgenti, i pozzi e le '
        'acque superficiali utilizzate a scopo potabile" (identifies the springs, wells and surface waters '
        'used for drinking water)')

SURFACE_NAMES = {
    "022009": "Rio di Valle Molinara, Rio di Brusago",
    "022011": "Rio Spruggio",
    "022050": "Rio Val Moena",
    "022104": "Rio di Valle Scura o Bianco",
    "022108": "Rio Vasoni",
    "022114": "Rio Valle Lores",
    "022118": "Torrente Biois",
    "022120": "Rio Masso' o Val delle Seghe (bassa and alta)",
    "022137": "Rio Foce di Valle Fazzon (two intakes)",
    "022143": "Rio del Colarin, Lago Serodoli, Torrente Meledrio (three intakes)",
    "022172": "Rio di Regnana (Val de Quaras), Rio Gaggio",
    "022191": "Torrente Magnone - Varone",
    "022196": "Lago Bombasel",
    "022213": "Rio Valbiolo (three intakes)",
    "022229": "Rio Asat de Grest",
    "022245": "Rio Neva",
    "022250": "Rio di Peniola",
    "022252": "Rio Rabiola",
    "022254": "Rio Solaiolo (Stonfer) dx and sx, Rio Val de Ru",
}


def row_note(s, w, c):
    base = ("intake-level: the category comes from the provincial register of drinking-water intakes "
            "located inside the comune (Carta delle Risorse Idriche; Servizio Geologico with APRIE), not "
            "from a statement of what is delivered, so a comune that imports water is typed by the intakes "
            "inside it. The register also lists mineral springs in concession and springs kept as future "
            "reserves; those are groundwater as well.")
    return base + f" Counts in the comune: {s} springs, {w} wells, {c} surface-water intakes."


def main():
    import pandas as pd
    muni = pd.read_csv(MUNI, dtype={"LAU_ID": str})
    rows = []
    for _, m in muni.iterrows():
        lid = m["LAU_ID"]
        s, w, c = COUNTS[lid]
        pop = int(m["POP_2021"]) if m["POP_2021"] == m["POP_2021"] else ""
        r = dict(country="IT", lau_id=lid, municipality=m["LAU_NAME"], population=pop,
                 current_category="", current_value_type="", found_category="", confidence="",
                 evidence="", source_name="", source_url="", year="2026", status="", notes="")

        if c == 0 and (s + w) > 0:
            r["found_category"] = "Groundwater"
            r["confidence"] = "low"
            r["status"] = "found"
            if s and not w:
                r["evidence"] = (
                    f"In this comune {WHAT} maps {s} drinking-water springs and no well and no "
                    f"surface-water intake. Every drinking-water intake registered in the comune is a "
                    f"spring, so the supply drawn here is groundwater.")
            elif w and not s:
                r["evidence"] = (
                    f"In this comune {WHAT} maps {w} drinking-water wells and no spring and no "
                    f"surface-water intake. Every drinking-water intake registered in the comune is a "
                    f"well, so the supply drawn here is groundwater.")
            else:
                r["evidence"] = (
                    f"In this comune {WHAT} maps {s} drinking-water springs and {w} drinking-water wells, "
                    f"and no surface-water intake. Springs and wells are both groundwater, so every "
                    f"drinking-water intake registered in the comune is groundwater.")
            r["source_name"] = SOURCES["spring" if s else "well"]["name"]
            r["source_url"] = SOURCES["spring" if s else "well"]["url"]
            r["notes"] = row_note(s, w, c)
        elif c > 0 and (s + w) > 0:
            names = SURFACE_NAMES.get(lid, "")
            r["status"] = "needs check"
            r["evidence"] = (
                f"In this comune {WHAT} maps {s} drinking-water springs, {w} drinking-water wells and {c} "
                f"surface-water intakes ({names}). The register gives no volume or share for either kind, "
                f"and a list of intakes of both kinds does not show which one supplies more than half of "
                f"the comune, so no category is set.")
            r["source_name"] = SOURCES["spring"]["name"]
            r["source_url"] = SOURCES["spring"]["url"]
            r["notes"] = ("needs check: groundwater intakes (springs/wells) and surface-water intakes are "
                          "both registered in the comune and the source publishes no shares. "
                          + row_note(s, w, c))
        else:
            r["status"] = "no source found"
            r["evidence"] = (
                f"In this comune {WHAT} maps no drinking-water spring, well or surface-water intake: the "
                f"comune has no registered drinking-water abstraction of its own, so its water is "
                f"presumably imported from a neighbouring aqueduct or from an intake outside the municipal "
                f"boundary, and the source of that imported water is not stated.")
            r["source_name"] = SOURCES["spring"]["name"]
            r["source_url"] = SOURCES["spring"]["url"]
            r["notes"] = ("no drinking-water intake inside the comune in the provincial register, so no "
                          "category can be derived; not a 'not searched' row, the absence itself is the "
                          "documented finding.")
        rows.append(r)

    cols = ["country", "lau_id", "municipality", "population", "current_category",
            "current_value_type", "found_category", "confidence", "evidence", "source_name",
            "source_url", "year", "status", "notes"]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        wtr = csv.DictWriter(f, fieldnames=cols)
        wtr.writeheader()
        wtr.writerows(rows)
    print(f"wrote {OUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
