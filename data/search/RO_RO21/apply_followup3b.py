#!/usr/bin/env python3
"""Third pass, part B: the Vaslui rows sourced from the 2024 feasibility study
(environmental volume, Annex 10) and the operator's infrastructure sheet.

    python data/search/RO_RO21/apply_followup3b.py
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parents[3]
CSV = BASE / "data/search/RO_RO21.csv"

SF = ("https://anmap.gov.ro/documents/29689/71289772/"
      "AQUAVAS%20SA%20-%20Anexa%2010_Descrierea%20detaliata%20a%20proiectului.pdf")
HCL = "https://cjvs.eu/wp-content/downloads/Hotarari/2023/HotarareaNr213_2023.pdf"

SF_NAME = ("Studiu de fezabilitate, Proiectul regional de dezvoltare a infrastructurii de apă "
           "și apă uzată din județul Vaslui (anexa 10, descrierea detaliată a proiectului)")
HCL_NAME = ("AQUAVAS S.A.; ADI-APC Vaslui, fișa infrastructurii sistemelor publice de "
            "alimentare cu apă (anexa la HCL 213/2023)")

NEW = {}


def add(lau, name, cat, conf, evidence, source_name, url, year, notes):
    NEW[lau] = dict(municipality=name, category=cat, confidence=conf, evidence=evidence,
                    source_name=source_name, url=url, year=year, notes=notes)


# Supply zones of the Vaslui system whose existing-situation table records a borehole.
# ZAA Muntenii de Sus, ZAA Văleni (Vaslui system); ZAA Epureni, ZAA Duda, ZAA Lunca
# Banului, ZAA Hoceni (Huși system).
for lau, name, zone, quote, extra in [
    ("167302", "Muntenii de Sus", "ZAA Muntenii de Sus",
     "captare subterana: 1 foraj", None),
    ("166636", "Văleni", "ZAA Valeni",
     "captare subterana: 1 foraj", None),
    ("163789", "Epureni", "ZAA Epureni",
     "captare subterana: 4 foraje", "H=150 m"),
    ("163681", "Duda-Epureni", "ZAA Duda",
     "captare subterana: 5 foraje", "H=180 m"),
    ("164749", "Lunca Banului", "ZAA Lunca Banului",
     "captare subterara: dren + 1 foraj", None),
    ("164197", "Hoceni", "ZAA Hoceni",
     "captare subterara: 3 foraje din care 1", "2 foraje colmatate"),
]:
    ev = ("The feasibility study's existing-situation table gives the source of every supply "
          f"zone of the Huși/Vaslui systems; for {zone} it records a groundwater capture (source "
          f"text: \"{quote}\"")
    ev += f"; \"{extra}\")." if extra else ")."
    add(lau, name, "Groundwater", "medium", ev, SF_NAME, SF, "2024",
        f"zone-level: the study's table for {zone}; boreholes and a drainage gallery are "
        "groundwater. The same study plans to abandon some of these small sources in favour of "
        "the zonal systems.")

add("164687", "Lipovăţ", "Surface water", "low",
    "The study records that the commune's supply zone is connected to the Vaslui distribution "
    "network (source text: \"sursa sistemului Vaslui, punct de conectare rețea distribuție "
    "Vaslui, zona industriala\"), and the operator's infrastructure sheet lists the Vaslui "
    "system's sources as surface water only (source text: \"Surse de apă: de suprafaţă - "
    "acumularea Soleşti(rau Vaslui) – priză tip sifon, amplasată în turnul de manevră al "
    "barajului\"; \"acumularea Puşcaşi (rau Racova)\"; \"râul Bârlad – priză de mal\").",
    HCL_NAME, HCL, "2023",
    "utility-level: the commune is a connection point on the Vaslui network, whose three "
    "documented sources are all surface water; no local capture is recorded for the commune.")


def main():
    rows = list(csv.DictReader(CSV.open(newline="")))
    fieldnames = list(rows[0].keys())
    seen = set()
    for r in rows:
        lau = r["lau_id"]
        if lau in NEW:
            if r["status"] == "found":
                raise SystemExit(f"refusing to overwrite found row {lau}")
            n = NEW[lau]
            r.update(found_category=n["category"], confidence=n["confidence"],
                     evidence=n["evidence"], source_name=n["source_name"],
                     source_url=n["url"], year=n["year"], status="found",
                     notes=n["notes"], water_body="", water_body_lat="",
                     water_body_lon="")
            seen.add(lau)
    missing = set(NEW) - seen
    if missing:
        raise SystemExit(f"lau_ids not in the file: {sorted(missing)}")
    with CSV.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"filled {len(seen)} rows")


if __name__ == "__main__":
    main()
