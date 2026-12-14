#!/usr/bin/env python3
"""Ninth pass: the last 101 open rows of Nord-Est, read again in 2025-2026 documents.

Sources read in this pass (all opened):
  * DSP Iași, county drinking-water reports 2021 and 2022 (docx): both editions carry the
    complete table of the 11 large supply zones (ZAP) with the communes and towns of each
    and the source statement of the zone — the 2024 and 2025 editions are summary-only;
  * DSP Iași, water-safety plan (PSA) summaries published by the operator APAVITAL for the
    county's systems, media index of dspiasi.ro (`?search=PSA`);
  * APA SERV Neamț, «Raportul de evaluare al directorilor anul 2025» (system list, served
    communes and volumes, no source kind — read by OCR);
  * ABA Prut-Bârlad, «Sinteza calității apelor» 2022 and 2024, cap. G (potabilisation
    sections with their served localities);
  * DSP Suceava, «Machetele de raportare ZAP mari» 2018-2024 (ZAP → localities, no source
    kind) and «Raportul privind calitatea apei din fântâni și izvoare captate» 2023;
  * DSP Vaslui, «Raportul stării de sănătate a comunității județului Vaslui» 2025 and the
    media index of dspvs.ro;
  * DSP Bacău, the county reports 2014-2024 and «Lista planurilor de siguranță a apei».

Only five rows changed: two `found` and three `no source found` → `needs check` (the Iași
communes the county report puts inside ZAP 1 Timișești, whose source is the Timișești
groundwater/Moldova river blend with no published share).

    python data/search/RO_RO21/apply_followup9.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)

DSPI = ("Direcția de Sănătate Publică Iași, county drinking-water report",
        "https://dspiasi.ro/wp-content/uploads/2023/03/Raport-judetean-apa-2022.docx")
PSA = ("Direcția de Sănătate Publică Iași, water-safety plan summaries (PSA)",
       "https://dspiasi.ro/wp-content/uploads/2025/03/REZUMAT-PSA-RUGINOASA-12-2024.pdf")

ROWS = {
    # ---- found -------------------------------------------------------------
    "97394": (  # Grozești
        "Surface water", "medium",
        "The county public-health report's zone table lists the commune inside ZAP 2 Prut "
        "(„ZAP nr.2 - Prut … Localitati incluse: Comunele Aroneanu, Golăiești, Grozești, Holboca, "
        "Prisacani, Tomești, Comarna, Țuțora, Ungheni şi oraşul Iaşi - zona alimentata din sursa "
        "Prut”), and gives the zone's source as „Sursa de suprafață râul Prut și sursa de suprafață "
        "Acumularea Chirița” (surface water: the Prut river and the Chirița reservoir).",
        DSPI[0], DSPI[1], "2022",
        "zone-level: the commune is named among the localities of ZAP Prut; both intakes of the "
        "zone are surface water, so no blend of kinds arises. The same zone list and source "
        "statement are in the 2021 edition of the report "
        "(https://dspiasi.ro/wp-content/uploads/2022/02/Raport-Judetean-apa-2021.docx).",
        "Prut; Acumularea Chirița"),
    "98774": (  # Ruginoasa
        "Groundwater", "high",
        "The water-safety plan summary of the commune's own system (APAVITAL, PSA Ruginoasa 2024) "
        "gives the source as a borehole field: „Sursa de apă/ captarea apei - frontul de captare "
        "Ruginoasa, alcatuit din 2 foraje” and „Pentru sistemul de alimentare cu apă al comunei "
        "Ruginoasa s-a realizat o captare subterana de apa ce cuprinde 2 foraje de adancime: "
        "captarea Puieşti şi captarea Bulhac”, with the final drilling depth of 180.00 m for both "
        "boreholes (F1 and F2). The quotes keep the document's mixed diacritics.",
        PSA[0], PSA[1], "2024",
        "operator-level: the PSA summary is APAVITAL's own description of the commune's system, "
        "published by DSP Iași. The network serves the villages Ruginoasa, Rediu and Dumbrăvița.",
        ""),
}

# no source found → needs check (a source is named, the share is not published)
NEEDS = {
    "95612": (  # Alexandru I. Cuza
        "The county public-health report's zone table lists the commune inside ZAP 1 Timișești "
        "(„ZAP nr.1 - Timișești … Localitati incluse: Comunele Alexandru Ioan Cuza, Balș, Bălțați, "
        "Brăești, Butea, Costești, Dumești, Erbiceni, Ion Neculce, Lețcani, Lungani, Movileni, "
        "Popricani, Răchiteni, Rediu, Românești, Oţeleni, Sineşti, Strunga și Valea Lupului”), and "
        "gives the zone's source as „Sursa subterană Timișești în amestec cu sursa de suprafață "
        "râu Moldova” (the Timișești groundwater blended with the Moldova river).",
        "This commune appears in the ZAP 1 Timișești list from the 2022 edition onwards; the 2021 "
        "edition's list does not name it."),
    "98300": (  # Oţeleni
        "The county public-health report's zone table lists the commune inside ZAP 1 Timișești "
        "(„ZAP nr.1 - Timișești … Localitati incluse: Comunele … Oţeleni …”), and gives the zone's "
        "source as „Sursa subterană Timișești în amestec cu sursa de suprafață râu Moldova” (the "
        "Timișești groundwater blended with the Moldova river).",
        "The same list is in the 2021 edition of the report."),
    "99058": (  # Sineşti
        "The county public-health report's zone table lists the commune inside ZAP 1 Timișești "
        "(„ZAP nr.1 - Timișești … Localitati incluse: Comunele … Sineşti …”), and gives the zone's "
        "source as „Sursa subterană Timișești în amestec cu sursa de suprafață râu Moldova” (the "
        "Timișești groundwater blended with the Moldova river).",
        "The same list is in the 2021 edition of the report."),
}

NOTE = ("zone-level, two-step: the commune is named among the localities of ZAP 1 Timișești in "
        "the DSP Iași 2022 zone table, whose source is the Timișești drains/well fields blended "
        "with the Moldova river intake. No document publishes the share between the two, so no "
        "category was written; the row joins the 15 Iași blends that wait for that share. {extra} "
        "This supersedes the earlier «no source found», which came from the DJM library sweep and "
        "had not read the DSP zone table.")


def main():
    rows = list(csv.DictReader(open(CSV)))
    seen = set()
    for r in rows:
        if r["lau_id"] in ROWS:
            cat, conf, ev, sn, su, yr, notes, wb = ROWS[r["lau_id"]]
            assert r["status"] == "no source found", (r["lau_id"], r["status"])
            r.update(found_category=cat, confidence=conf, evidence=ev, source_name=sn,
                     source_url=su, year=yr, status="found", notes=notes,
                     water_body=wb, water_body_lat="", water_body_lon="")
            seen.add(r["lau_id"])
        elif r["lau_id"] in NEEDS:
            ev, extra = NEEDS[r["lau_id"]]
            assert r["status"] == "no source found", (r["lau_id"], r["status"])
            r.update(found_category="", confidence="", evidence=ev,
                     source_name=DSPI[0], source_url=DSPI[1], year="2022",
                     status="needs check", notes=NOTE.format(extra=extra),
                     water_body="", water_body_lat="", water_body_lon="")
            seen.add(r["lau_id"])
    missing = (set(ROWS) | set(NEEDS)) - seen
    assert not missing, missing
    with open(CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("wrote", len(rows), "rows")


if __name__ == "__main__":
    main()
