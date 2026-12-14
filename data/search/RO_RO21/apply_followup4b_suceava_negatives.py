#!/usr/bin/env python3
"""Fifth pass, Suceava part, second half: the county master plan's commune sheets
that record no centralised water system (and name no intake) stay
`no source found`, but with the documented negative instead of "not searched".

    python data/search/RO_RO21/apply_followup4b_suceava_negatives.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)
URL = ("http://www.cjsuceava.ro/documente-nou/MP%20Jud.%20Suceava/Parte%20scrisa/"
       "Capitolul%202/Capitolul%202-Analiza%20situatiei%20existente.pdf")
NAME = "Actualizare Master Plan apa-apa uzata judetul Suceava, cap. 2 (analiza situatiei existente)"
NOTHING = "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa."
NOTHING_E = "Nici una din localitatile comunei nu este in prezent conectata la un sistem de alimentare cu apa existent."

# lau_id -> (section, exact sentence of the plan)
IDS = {
    "150588": (104, NOTHING_E),
    "148667": (55, NOTHING),
    "147937": (44, NOTHING),
    "150258": (98, NOTHING_E),
    "151479": (64, "Aceasta localitate nu este conectata la un sistem de alimentare cu apa."),
    "149539": (77, NOTHING),
    "148453": (53, NOTHING),
    "150196": (94, NOTHING_E),
    "150980": (109, NOTHING_E),
    "149049": (62, NOTHING),
    "148729": (57, NOTHING),
    "150310": (100, NOTHING_E),
    "151460": (96, NOTHING_E),
    "146995": (23, "Nici una din aceste localitati nu este conectata la un sistem existent de alimentare cu apa."),
    "151246": (115, NOTHING_E),
    "148131": (46, NOTHING),
    "148916": (60, NOTHING),
    "150702": (105, NOTHING_E),
    "151585": (86, "Aceasta comuna nu este in prezent conectata la un sistem existent de alimentare cu apa."),
    "149183": (71, NOTHING),
    "149502": (76, "Primaria Comunei Moldova Sulita a informat ca nici una din localitatile acestei comune nu este in prezent conectata la un sistem de alimentare cu apa existent."),
    "147713": (38, NOTHING),
    "149584": (79, NOTHING),
    "147205": (30, NOTHING),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        if r["lau_id"] not in IDS:
            continue
        if r["status"] != "no source found":
            raise SystemExit(f"refusing to overwrite {r['municipality']} ({r['status']})")
        sec, sentence = IDS[r["lau_id"]]
        r["evidence"] = ("The county master plan's sheet for this commune records that no locality of it "
                         f"is connected to a drinking-water system and names no intake (source text: "
                         f"\"{sentence}\").")
        r["source_name"] = NAME
        r["source_url"] = URL
        r["year"] = "2015"
        r["notes"] = (f"documented negative: section 2.10.1.{sec} of the county master plan describes no "
                      "system and no capture for the commune (2013 base year). Its own site and later "
                      "PNDL/Anghel Saligny projects were not searched (time box), so the commune may have "
                      "been connected since.")
        n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", n)


if __name__ == "__main__":
    main()
