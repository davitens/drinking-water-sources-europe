#!/usr/bin/env python3
"""Build data/search/IT_ITC2.csv (Valle d'Aosta / Vallée d'Aoste, NUTS 2 ITC2).

Input : data/search/IT_ITC2/municipalities.csv  (GISCO LAU 2021, LAU_ID prefix 007)
        data/search/IT_ITC2/source_works.json    (per-comune summary of the BIM census)
Output: data/search/IT_ITC2.csv

The per-comune summary below was extracted once from the supply-source tables of the
Valle d'Aosta water-service master plan:

  Consorzio dei Comuni della Valle d'Aosta - Bacino Imbrifero Montano (EGA del SII)
  "Piano d'ambito del servizio idrico integrato della Valle d'Aosta - Ricognizione
  delle reti e degli impianti - Tabelle impianti - Fonti di approvvigionamento",
  doc. 3710-01-00700, rev. 00, December 2021.
  https://www.bimvda.it/wp-content/uploads/2022/06/FONTI-DI-APPROVVIGIONAMENTO-3710-01-00700.pdf

That 9-page PDF holds two tables: "Denominazione sorgente" (spring intakes, 534 rows)
and "Denominazione pozzo" (wells, 37 rows), each row carrying the comune, the intake
name, the locality, the coordinates and the altitude. It lists no surface-water intake
at all. To regenerate the summary: download the PDF, run
`pdftotext -layout`, and parse the two tables with the regexes in `parse_fonti.py`.
"""
import json
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SEARCH = os.path.dirname(HERE)

SRC_URL = ("https://www.bimvda.it/wp-content/uploads/2022/06/"
           "FONTI-DI-APPROVVIGIONAMENTO-3710-01-00700.pdf")
SRC_NAME = ("BIM Valle d'Aosta (EGA del servizio idrico integrato) - Piano d'ambito, "
            "Ricognizione delle reti e degli impianti: tabelle impianti, fonti di "
            "approvvigionamento (doc. 3710-01-00700)")
DOC = ("The supply-source census of the Valle d'Aosta water service (BIM Valle d'Aosta, "
       "\"Tabelle impianti - Fonti di approvvigionamento\", December 2021)")

NOTE = ("Works list, no published volume share: the category rests on the kind of works "
        "the operator lists for the comune. Read from the Internet Archive copy of the BIM "
        "document (bimvda.it was unreachable from the search machine, 2026-12-10); "
        "see IT_ITC2_README.md.")

MORGEX_NOTE = ("Four of the 18 intakes are named after the Arpy lakes (\"Lago d'Arpy 1\", "
               "\"Lago d'Arpy 2a/2b/2c\"): the census lists them in its spring table "
               "(\"Denominazione sorgente\"), so they are counted as groundwater here, not "
               "as a lake abstraction. " + NOTE)

# comune -> (spring intakes as counted in the table, named springs, wells, named wells)
# Names flagged with "?" by pdftotext (broken accents) are left out of the quotes.
WORKS = json.load(open(os.path.join(HERE, "source_works.json"), encoding="utf-8"))


def join_it(items):
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def evidence(mun, w):
    ns, sp = w["n_springs"], w["springs"]
    nw, wl = w["n_wells"], w["wells"]
    if ns and nw:
        return (f"{DOC} lists {ns} spring intakes and {nw} well" + ("s" if nw > 1 else "") +
                f" for {mun} "
                f"(springs: {join_it(sp)}; wells: {join_it(wl)}). Springs and wells are "
                f"both groundwater, and the census lists no surface-water intake for the "
                f"comune.")
    if ns:
        head = (f"{ns} spring intake" if ns == 1 else f"{ns} spring intakes")
        tail = (f": the spring {join_it(sp)}." if ns == 1
                else f", among them {join_it(sp)}.")
        return (f"{DOC} lists {head} for {mun}{tail} Springs count as groundwater, and the "
                f"census lists no well or surface-water intake for the comune.")
    return (f"{DOC} lists {nw} well" + ("s" if nw > 1 else "") +
            f" (\"Denominazione pozzo\") for {mun}: {join_it(wl)}. "
            f"Wells count as groundwater, and the census lists no spring or surface-water "
            f"intake for the comune.")


def main():
    m = pd.read_csv(os.path.join(HERE, "municipalities.csv"), dtype={"LAU_ID": str})
    rows = []
    for _, r in m.iterrows():
        mun = r["LAU_NAME"]
        row = {
            "country": "IT",
            "lau_id": r["LAU_ID"],
            "municipality": mun,
            "population": int(r["POP_2021"]) if pd.notna(r["POP_2021"]) else "",
            "current_category": "Groundwater",
            "current_value_type": "average",
            "found_category": "",
            "confidence": "",
            "evidence": "",
            "source_name": "",
            "source_url": "",
            "year": "",
            "status": "no source found",
            "notes": "not searched (time box)",
        }
        if mun in WORKS:
            row.update({
                "found_category": "Groundwater",
                "confidence": "medium",
                "evidence": evidence(mun, WORKS[mun]),
                "source_name": SRC_NAME,
                "source_url": SRC_URL,
                "year": 2021,
                "status": "found",
                "notes": MORGEX_NOTE if mun == "Morgex" else NOTE,
            })
        elif mun == "Gaby":
            row.update({
                "found_category": "Groundwater",
                "confidence": "medium",
                "evidence": ("The supply-source census of the Valle d'Aosta water service "
                             "(BIM Valle d'Aosta, \"Tabelle impianti - Fonti di "
                             "approvvigionamento\", December 2021) records, under the "
                             "neighbouring comune of Gressoney-Saint-Jean, a well at "
                             "Champsil \"al servizio acquedotto di Gaby\" (at the service "
                             "of Gaby's aqueduct). A well is groundwater; no spring or "
                             "surface-water intake is listed for Gaby itself."),
                "source_name": SRC_NAME,
                "source_url": SRC_URL,
                "year": 2021,
                "status": "found",
                "notes": ("Utility-level for Gaby: the well is located in Gressoney-Saint-Jean "
                          "and the census says it serves Gaby's aqueduct, so the intake is "
                          "not inside the comune. " + NOTE),
            })
        elif mun == "Nus":
            row["notes"] = ("Checked the SII supply-source census (no Nus intake listed) and "
                            "the comune website (no statement on the source); no per-comune "
                            "statement found. The rest of the gap pass was not done (time box).")
        rows.append(row)

    out = pd.DataFrame(rows)
    cols = ["country", "lau_id", "municipality", "population", "current_category",
            "current_value_type", "found_category", "confidence", "evidence",
            "source_name", "source_url", "year", "status", "notes"]
    out = out[cols]
    out.to_csv(os.path.join(SEARCH, "IT_ITC2.csv"), index=False)
    print(out["status"].value_counts().to_string())
    print("rows:", len(out))


if __name__ == "__main__":
    main()
