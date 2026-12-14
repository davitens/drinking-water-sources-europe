#!/usr/bin/env python3
"""Fourth pass, Suceava part: the 2025 ACET study's commune sheets for UATs that
the earlier passes left empty (Adancata, Crucea, Dragoiesti, Galanesti, Marginea,
Rasca, Sucevita). Only `no source found` rows are touched.

    python data/search/RO_RO21/apply_followup3e.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)
URL = "https://campulungmoldovenesc.ro/files/infoPHCL/Anexa_2025-11-17-091156_qvts.pdf"
NAME = ("Studiu de specialitate – serviciul de alimentare cu apă și canalizare "
        "(ACET Suceava, update 2025)")

ROWS = {
    # Marginea: no system yet; the POIM project's capture is 11 boreholes.
    "149290": dict(
        found_category="Groundwater", confidence="low",
        evidence=("The 2025 ACET study records that Marginea is not connected to any water system "
                  "(source text: \"Aceasta comuna nu este conectata la un sistem de alimentare cu apa "
                  "existent\") and that the project under implementation takes the water from 11 "
                  "boreholes in the phreatic aquifer (\"sursa de apa va fi alcatuita din 11 foraje, "
                  "cu un debit de 2,31 l/s si o adancime de 10 m pentru fiecare foraj\")."),
        source_name=NAME, source_url=URL, year="2025", status="found",
        notes=("no operating public system at the time of the study; the only capture named for the "
               "commune is a borehole field (groundwater), so households draw on wells until it is "
               "commissioned. Not a per-commune operating intake.")),
    # Sucevita: system under execution, horizontal drain.
    "150418": dict(
        found_category="Groundwater", confidence="low",
        evidence=("The 2025 ACET study records that no locality of Sucevița is connected to an "
                  "existing water system and that the system under execution abstracts water through "
                  "a horizontal drain (source text: \"Apa bruta este captata dintr-un dren orizontal "
                  "din tuburi PE, DN 300 cu o lungime totala de 120 m\")."),
        source_name=NAME, source_url=URL, year="2025", status="found",
        notes=("system under execution (HG 577/1997); a drainage gallery is groundwater. Households "
               "used wells before it.")),
    # Galanesti: old 1987 system, water non-potable; PNDL project = 4 shallow wells.
    "148872": dict(
        found_category="Groundwater", confidence="low",
        evidence=("The 2025 ACET study records an old 1987 system whose water is considered non-"
                  "potable and the project under way with a groundwater capture (source text: \"Apa "
                  "distribuita in prezent este considerata nepotabila ... Alimentarea cu apa a "
                  "comunei Galanesti va fi asigurata dintr-o captare subterana formata din 4 puturi "
                  "cu adancimea de 10-15 m\")."),
        source_name=NAME, source_url=URL, year="2025", status="found",
        notes=("the existing system is supplied by shallow wells; the new capture is also "
               "groundwater. Village-level.")),
    # Rasca: no system; planned phreatic front.
    "150114": dict(
        found_category="Groundwater", confidence="low",
        evidence=("The 2025 ACET study records that no locality of Râșca is connected to a water "
                  "system and that the planned source is the phreatic aquifer (source text: \"a fost "
                  "identificat un amplasament pe care poate fi realizat un front de captare, "
                  "utilizand apele subterane freatice din ROSI03 – Lunca Siretului\")."),
        source_name=NAME, source_url=URL, year="2025", status="found",
        notes=("no operating system; the capture is a planned well field on the Siret floodplain. "
               "Two-step reading: households use wells.")),
    # Adancata: not connected; future supply from the Suceava system.
    "146799": dict(
        found_category="", confidence="",
        evidence=("The 2025 ACET study records that Adâncata is not connected to any water system "
                  "(source text: \"Comuna Adâncata nu este conectată la niciun sistem existent de "
                  "alimentare cu apă\") and that the planned supply will come from the Suceava "
                  "system (\"Sursa de apa va fi asigurata din sistemul de alimentare cu apa al "
                  "municipiul Suceava\")."),
        source_name=NAME, source_url=URL, year="2025", status="needs check",
        notes=("no source of its own; the future adduction is from Suceava, whose main source is the "
               "Berchișești well field but which also has the Mihoveni surface intake. Wait for the "
               "connection or a commune statement.")),
    # Crucea: centralised system of the uranium company, source not stated.
    "147884": dict(
        found_category="", confidence="",
        evidence=("The 2025 ACET study records that Crucea is connected to a centralised system "
                  "owned by the National Uranium Company, in service since 1983, and names no "
                  "intake (source text: \"Localitatea Crucea este conectata la un sistem de "
                  "alimentare cu apa centralizat existent care este in proprietatea Companiei "
                  "Nationale a Uraniului\")."),
        source_name=NAME, source_url=URL, year="2025", status="needs check",
        notes="the study describes the network but not where the water is abstracted."),
    # Dragoiesti: no system, no project.
    "148328": dict(
        found_category="", confidence="",
        evidence=("The 2025 ACET study records that no locality of Drăgoiești is connected to a "
                  "water system and names no project or capture (source text: \"Niciuna dintre "
                  "localitățile comunei Drăgoiești nu sunt conectate la un sistem de alimentare cu "
                  "apă\")."),
        source_name=NAME, source_url=URL, year="2025", status="no source found",
        notes=("the operator's study documents the absence of a system but gives no intake; the "
               "commune's own site and the county master plan were not reachable (cjsuceava.ro "
               "serves a WAF challenge).")),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        new = ROWS.get(r["lau_id"])
        if not new:
            continue
        if r["status"] != "no source found":
            raise SystemExit(f"refusing to overwrite {r['municipality']} ({r['status']})")
        for k, v in new.items():
            r[k] = v
        r["water_body"] = r["water_body_lat"] = r["water_body_lon"] = ""
        n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", n)


if __name__ == "__main__":
    main()
