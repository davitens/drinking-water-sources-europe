#!/usr/bin/env python3
"""Fifth pass, Vaslui part: chapter 4.2 of the county development strategy (2021-2027,
INS data for 2018) names the 23 communes where "the citizens were supplied only from
their own sources (booster pumps, wells)" in 2018 - 19 without any network and 4 whose
network delivered no drinking water that year. Those communes are groundwater (own
wells), low confidence, two-step reading of one document.

    python data/search/RO_RO21/apply_followup4c_vaslui.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)
URL = ("https://vechi.cjvs.eu/downloads/strategie/2020/"
       "Strategia_de_dezvoltare_a_judetului_Vaslui_2021-2027_final.pdf")
NAME = "Consiliul Judetean Vaslui, Strategia de dezvoltare economico-sociala a judetului Vaslui 2021-2027"
YEAR = "2020"
UMBRELLA = ("in anul 2018 existau un numar de 23 comune in care cetatenii se alimentau doar din "
            "surse proprii (hidrofor, fantani), necontrolate din perspectiva potabilitatii")
NO_NETWORK_LIST = ("comunele care nu dispuneau la acel moment de retea de alimentare Albesti, "
                   "Boganita, Bunesti-Averesti, Ciocani, Crestesti, Duda-Epureni, Dumesti, Feresti, "
                   "Gherghesti, Ivanesti, Malusteni, Muntenii de Sus, Oltenesti, Pungesti, Tacuta, "
                   "Tatarani, Valeni, Voinesti si Zapodeni")
NO_WATER_LIST = ("comunele care aveau retea, dar care nu a furnizat apa potabila catre consumatorii "
                 "casnici in cursul anului 2018: Banca, Cozmesti, Dimitrie Cantemir, Vutcani")

# lau_id -> (name as in the strategy, kind)
ROWS = {
    "162014": ("Albesti", "no-network"),
    "162791": ("Boganita", "no-network"),
    "162924": ("Bunesti-Averesti", "no-network"),
    "167268": ("Ciocani", "no-network"),
    "163208": ("Crestesti", "no-network"),
    "163734": ("Dumesti", "no-network"),
    "167295": ("Feresti", "no-network"),
    "163967": ("Gherghesti", "no-network"),
    "164829": ("Malusteni", "no-network"),
    "165069": ("Oltenesti", "no-network"),
    "166235": ("Tacuta", "no-network"),
    "166315": ("Tatarani", "no-network"),
    "166869": ("Voinesti", "no-network"),
    "162194": ("Banca", "network-no-water"),
    "167277": ("Cozmesti", "network-no-water"),
    "167035": ("Vutcani", "network-no-water"),
}

NOTE = ("two-step reading of one document: the county strategy records that in 2018 the commune "
        "{what} and that the citizens of those 23 communes were supplied only from their own booster "
        "pumps and wells. Not a per-commune intake; a network may have been commissioned since (the "
        "strategy lists PNDL water projects for many communes, and the regional project's annex 10 "
        "plans 78 new boreholes for the county).")


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        if r["lau_id"] not in ROWS:
            continue
        if r["status"] == "found":
            raise SystemExit(f"refusing to overwrite {r['municipality']} (found)")
        name, kind = ROWS[r["lau_id"]]
        if kind == "no-network":
            what = "had no water distribution network"
            second = (f"the commune is named in the list that follows the sentence (source text: "
                      f"\"{NO_NETWORK_LIST}\")")
        else:
            what = "had a network that supplied no drinking water to households"
            second = (f"the commune is named in the next line of the same list (source text: "
                      f"\"{NO_WATER_LIST}\")")
        r["found_category"] = "Groundwater"
        r["confidence"] = "low"
        r["evidence"] = ("Chapter 4.2 of the county development strategy records that in 2018 the "
                         f"citizens of 23 communes of Vaslui were supplied only from their own sources, "
                         f"wells and booster pumps (source text: \"{UMBRELLA}\"); {second}.")
        r["source_name"] = NAME
        r["source_url"] = URL
        r["year"] = YEAR
        r["status"] = "found"
        r["notes"] = NOTE.format(what=what)
        r["water_body"] = r["water_body_lat"] = r["water_body_lon"] = ""
        n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", n)


if __name__ == "__main__":
    main()
