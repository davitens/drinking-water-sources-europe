#!/usr/bin/env python3
"""Fifth pass (search/ro-ro31e): Arges rural water systems from the county master plan.

Never overwrites a row whose status is already `found`; every other row it
touches is replaced. Run from the repository root:

    python data/search/RO_RO31/apply_ro31e.py

Source (opened by hand, see data/search/RO/leads.md):
  MPAG = S.C. APA CANAL 2000 S.A. Pitesti, "Master Plan apa si apa uzata
         revizuit 2017" for Arges county (archive published on the operator's
         Master Plan page). Inside the archive:
           - "Capitol 2 - Analiza situatiei curente_rev. iunie 2014.pdf"
           - "Anexe/Anexe Capitol  2/Anexa 2.10.1 - Situatia actuala rural - apa.pdf",
             one row per rural locality/zone with the capture ("Captare: Foraj"
             column: H in m, Q in l/s, number of boreholes) or the text
             "captari izvoare de suprafata", "puturi sapate", "drenuri".
  The plan states (cap. 2): "alimentarea cu apa a populatiei din zonele rurale
  este asigurata din surse subterane (prin sisteme centralizate pentru un numar
  de 76 comune ...) si din izvoare de suprafata in sistem centralizat (32
  localitati)" - rural supply is from underground sources and captured springs,
  both of which are Groundwater in this dataset.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CSV = BASE / "RO_RO31.csv"

MPAG = ("S.C. APA CANAL 2000 S.A. Pitești, «Master Plan apă și apă uzată, "
        "județul Argeș», varianta revizuită 2017, cap. 2 și anexa 2.10.1 "
        "«Situația actuală rural — apă»")
MPAG_URL = ("https://www.apacanal2000.ro/attach/mp_arges/Master%20Plan%20apa%20si%20apa%20uzata%20revizuit%202017.jj5mbg7e80.rar")

ROWS = {}


def add(lau, cat, conf, ev, notes, status="found"):
    assert lau not in ROWS, lau
    ROWS[lau] = dict(category=cat, confidence=conf, evidence=ev,
                     source_name=MPAG, source_url=MPAG_URL, year="2017",
                     notes=notes, water_body="", water_body_lat="",
                     water_body_lon="", status=status)


def bore(lau, capture, extra=""):
    """A commune whose annex row lists boreholes/dug wells/drains/springs."""
    ev = (f"The county master plan's annex 2.10.1, which inventories the rural water "
          f"systems one locality at a time, gives this commune's capture as {capture}. "
          f"The plan states that «alimentarea cu apă a populației din zonele rurale "
          f"este asigurată din surse subterane … și din izvoare de suprafață» (rural "
          f"supply comes from underground sources and from captured springs). "
          f"Boreholes, dug wells, drains and captured springs are groundwater.")
    add(lau, "Groundwater", "medium", ev,
        "region-wide: Argeș county master plan, annex 2.10.1 (rural water systems). "
        "The annex describes the systems as they stood in 2012 and the 2017 "
        "revision reuses that inventory, so a rebuilt rural system may differ."
        + (" " + extra if extra else ""))


def check(lau, ev, note):
    add(lau, "", "low", ev,
        "needs check: " + note, status="needs check")


# ------------------------------------------------- rural borehole systems
bore("14272", "one 200 m borehole («Bălilești … H=200 m, Q=5,93 l/s»)")
bore("14352", "three boreholes 200–250 m deep («Beleți-Negrești … 250 m … 200 m … "
              "200 m», 3 foraje)")
bore("14584", "three boreholes 200–300 m deep («Bogați … H=200 m … 250 m … 300 m», "
              "3 foraje)")
bore("14726", "boreholes 200 m and 255 m deep («Boțești … 255 m … 200 m»)")
bore("15108", "three boreholes 130–150 m deep («Călinești … 130÷150 m, Q=8 l/s»)")
bore("15554", "one 150 m borehole («Ciomăgești … H=150 m, Q=1,1 l/s»)")
bore("15901", "five boreholes 57–150 m deep («Coșești … 57-150 m, Q=5,5-12,8 l/s»)")
bore("15983", "one 350 m borehole («Cotmeana … H=350 m, Q=1,87 l/s»)")
bore("16132", "two boreholes 80–150 m deep («Cuca … 80-150 m, Q=7 l/s»)")
bore("16365", "three boreholes 80–150 m deep («Dârmănești … 80 m … 100 m … 150 m»)")
bore("16285", "two boreholes 200–250 m deep («Davidești … H=250 m … 200 m, "
              "Q=5,53 l/s»)")
bore("16427", "two boreholes 160 m and 200 m deep («Dobrești … H=160 m, Q=2 l/s … "
              "200 m, Q=5,53 l/s»)")
bore("16506", "three boreholes 180–200 m deep («Drăganu … 180 m, Q=3,2 l/s … 200 m, "
              "Q=2,2 l/s»)")
bore("16659", "one 200 m borehole («Hârtiești … H=200 m, Q=5 l/s»)")
bore("16757", "four boreholes 140 m deep («Leordeni … H=140 m, Q=4,17 l/s»)")
bore("17049", "five boreholes 100 m deep («Mălureni … H=100 m, Q=4 l/s»)")
bore("17209", "three boreholes 60–100 m deep («Micești … 100 m, Q=1,5 l/s … 60 m»)",
     "One of the three intakes is a 60 m borehole of the Micești system; the "
     "commune also has five chlorination stations.")
bore("18242", "two 200 m boreholes («Priboieni … H=200 m, Q=1,5÷4,78 l/s»)")
bore("18331", "three boreholes 250–350 m deep («Rătești … 250÷350 m, Q=2,2 l/s»)")
bore("18581", "three boreholes 185–265 m deep («Săpata … 185-265 m, Q=2,2-3,2 l/s»)")
bore("18778", "four boreholes 125–180 m deep («Stâlpeni … 125-180 m, Q=1,25-1,85 l/s»)")
bore("19793", "seven boreholes 220–300 m deep («Vedea … 220-300 m, Q=1,2-7 l/s»)")
bore("20055", "two 150 m boreholes («Vulturești … H=150 m, Q=0,25 l/s»)")
bore("17619", "two 20 m boreholes («Mușătești … H=20 m, Q=7 l/s»)")
bore("17851", "nine boreholes 10–32 m deep («Pietroșani … 9 foraje, H=10-32 m, "
              "Q=42,34 l/s»)")
bore("17913", "two boreholes 150–200 m deep («Poienarii de Argeș … 150÷200 m, "
              "Q=5 l/s»)")
bore("19141", "five boreholes 120–250 m deep («Șuici … 120÷250 m, Q=0,8÷2 l/s»)")
bore("19249", "five boreholes 60–204 m deep («Tigveni … 60÷204 m, Q=1,5-8 l/s»)")
bore("19999", "three boreholes 180–200 m deep («Vlădești … 180-200 m, Q=5 l/s»)")
bore("15064", "two 200 m boreholes and dug wells («Căldăraru … H=200 m, Q=1,2÷2 l/s», "
              "plus «puțuri»)")
bore("16613", "two dug wells 15 m deep («Hârsești … puțuri săpate H=15 m, Q=2,24 l/s»)")
bore("16739", "three boreholes 60–180 m deep («Izvoru … 60÷180 m, Q=2,5÷5 l/s»)")
bore("17398", "two 140 m boreholes («Miroși … H=140 m, Q=11,4 l/s»)")
bore("17575", "six boreholes 76–105 m deep («Mozăceni … 76÷105 m, Q=4,5÷5,6 l/s»)")
bore("17726", "five boreholes 80–100 m deep («Negrași … 80÷100 m, Q=3÷5,7 l/s»)")
bore("18162", "two boreholes 125–140 m deep («Popești … 125÷140 m, Q=2,5÷4 l/s»)")
bore("18411", "four 150 m boreholes («Recea … H=150 m, Q=3,8÷4,3 l/s»)")
bore("18475", "four 250 m boreholes («Rociu … H=250 m, Q=9,9 l/s»)")
bore("19114", "three 100 m boreholes («Ștefan cel Mare … H=100 m, Q=2,8÷4,2 l/s»)")
bore("19007", "five boreholes 80–120 m deep («Suseni … 80÷120 m, Q=2÷4,7 l/s»)")

# ------------------------------------- captured springs, dug wells, drains
bore("13891", "four captured surface springs 9 m deep and 3 m wide («4 izvoare de "
              "suprafață: H=9 m, D=3 m»)")
bore("13999", "one dug well 12,5 m deep («1 puț săpat: H=12,5 m, D=3 m»)")
bore("14405", "three dug wells 15 m deep («3 puțuri săpate: H=15 m»)")
bore("14673", "two 120 m boreholes and two dug wells 3,5–9 m deep («H=120 m, "
              "Q=2,2÷5 l/s» and «2 puțuri săpate: H=3,5÷9 m»)")
bore("15402", "two dug wells 3,5–9 m deep («2 puțuri săpate: H=3,5÷9 m, Q=10 l/s»)")
bore("16329", "four captured surface springs and three drains («4 captări izvoare de "
              "suprafață … 3 drenuri»)")
bore("16472", "two captured surface springs and a drain («2 captări izvoare de "
              "suprafață, 1 dren; Q=7 l/s»)")
bore("16551", "one 150 m borehole and a 32 m drain («H=150 m, Q=2,7 l/s» "
              "and «1 dren, L=32 m»)")
bore("17334", "two dug wells 7 m deep and a drain («2 puțuri săpate: H=7 m, "
              "Q=1 l/s», «1 dren»)")
bore("17968", "one dug well 12,5 m deep («puț săpat: H=12,5 m»)")
bore("14049", "captured surface springs and a sulphur borehole («captări izvoare de "
              "suprafață … Q=2,5 l/s» and «1 foraj apă sulfuroasă»)",
     "The sulphur borehole serves the sanatorium complex; the springs supply the "
     "commune.")
bore("14753", "a sulphur borehole 25 m deep for the sanatorium complex («1 foraj apă "
              "sulfuroasă (pt. complex sanatorial)»)")
bore("15313", "one 100 m borehole and captured springs («H=100 m, Q=4 l/s» "
              "and «captări»)")
bore("15448", "three captured surface springs («captări izvoare de suprafață, "
              "Q=1,5÷2,5 l/s, 3»)")
bore("15493", "four boreholes 96–150 m deep and ten 5 m dug wells («96÷150 m, "
              "Q=1÷3 l/s» and «10 puțuri: H=5 m, D=3 m, Q=10 l/s»)")
bore("15741", "ten 5 m dug wells, a drain and the Oești hydropower tailrace («10 "
              "puțuri: H=5 m, D=3 m, Q=10 l/s», «1 dren; Q=6,35 l/s», «1 captare "
              "canal fugă CHE Oești»)",
     "Ten of the twelve intakes are dug wells and a drain; one is the tailrace of "
     "the Oești hydropower plant, which is surface water.")
bore("15830", "two dug wells 5–8 m deep («2 puțuri săpate: H=5÷8 m; Q=1÷5 l/s»)")
bore("18554", "two captured surface springs («captări izvoare de suprafață, "
              "Q=5,79 l/s, 2»)")
bore("17423", "five captured springs («5 captări de izvoare»)")
bore("18858", "seven dug wells and three captured surface springs («7 puțuri săpate: "
              "Q=1÷5 l/s, 3 captări izvoare de suprafață: Q=12 l/s»)")

# ------------------------------------------------------------- needs check
check("18527",
      "The annex lists the commune's intakes as «3 captări drenuri, 2 captări izvoare "
      "de suprafață, 2 captări de mal» (three drains, two captured surface springs, "
      "two bank intakes) without shares or a main one.",
      "the intake list mixes drains and springs with two bank intakes, and the "
      "plan calls none of them the main source (p. 2.10.1, annex 2.10.1).")
check("16454",
      "The annex gives the commune «1 captare izvoare de suprafață» and a long "
      "adduction, but records no population served («Populația deservită 2012: -»), "
      "while the plan says only two localities have no centralised system.",
      "the annex's served-population column is empty, so it is unclear whether the "
      "commune has a working centralised system (annex 2.10.1).")
check("17771",
      "The annex gives the commune «2 captări izvoare de suprafață» and a dug well, "
      "but records no population served («Populația deservită 2012: -»).",
      "the annex's served-population column is empty, so it is unclear whether the "
      "commune has a working centralised system (annex 2.10.1).")

def main():
    rows = list(csv.DictReader(CSV.open(encoding="utf-8")))
    fields = list(rows[0].keys())
    changed = 0
    for r in rows:
        new = ROWS.get(r["lau_id"])
        if not new or r["status"] == "found":
            continue
        r["found_category"] = new["category"]
        r["confidence"] = new["confidence"]
        r["evidence"] = new["evidence"]
        r["source_name"] = new["source_name"]
        r["source_url"] = new["source_url"]
        r["year"] = new["year"]
        r["status"] = new["status"]
        r["notes"] = new["notes"]
        r["water_body"] = new["water_body"]
        r["water_body_lat"] = new["water_body_lat"]
        r["water_body_lon"] = new["water_body_lon"]
        changed += 1
    with CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"rows changed: {changed} of {len(ROWS)} prepared")


if __name__ == "__main__":
    main()
