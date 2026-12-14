#!/usr/bin/env python3
"""Eighth pass: the remaining Nord-Est communes, from 2025-2026 permits and project files.

Sources read in this pass (all opened):
  * the five county environment agencies' media libraries (WordPress REST index, see
    `RO_RO21/djm_index.py`), including the regional operators' own environmental
    permits (APASERV Neamț AM 35/2026, AM 86/2026; APAVITAL Iași AM 12 and AM 44/2026)
    and the communes' water-project decisions;
  * the Bacău county master plan, cap. 2 (capture-front tables 2.7-7 and 2.7-8);
  * the Prut-Bârlad basin synthesis 2024, cap. G (surface potabilisation sections);
  * the APAVITAL sources booklet and its „Istoria apei la Iași” page.

Quotes from scanned documents are given with the diacritics restored; where the PDF's
font encoding is broken (Vaslui screening decisions) the same words are given in normal
spelling and the note says so.

    python data/search/RO_RO21/apply_followup8.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)

BC = ("Actualizare Master Plan, județul Bacău, cap. 2",
      "https://adibacau.ro/wp-content/uploads/bsk-pdf-manager/2022/03/Cap_2_Rev1.pdf")
DJMI = ("Direcția Județeană de Mediu Iași (ANMAP), autorizații și proiecte de mediu ale comunelor",
        "https://djmis.anmap.gov.ro/")
DJMV = ("Direcția Județeană de Mediu Vaslui (ANMAP), autorizații și proiecte de mediu ale comunelor",
        "https://djmvs.anmap.gov.ro/")
DJMS = ("Direcția Județeană de Mediu Suceava (ANMAP), autorizații și proiecte de mediu ale comunelor",
        "https://djmsv.anmap.gov.ro/")
APASERV = ("Compania Județeană APA SERV S.A. (Neamț regional water operator), "
           "environmental permit of the commune's water system (published by DJM Neamț)",
           "https://djmnt.anmap.gov.ro/")
DRAGUSENI = ("Primăria comunei Drăgușeni (Iași), Plan urbanistic general — raport de mediu "
             "(published by DJM Iași)", "https://djmis.anmap.gov.ro/")

ROWS = {
    # ---- Bacău -------------------------------------------------------------
    "20466": (  # Mărgineni
        "Groundwater", "medium",
        "The county master plan puts the commune among the microsystems of the Bacău system "
        "(„Din sistemul de alimentare Bacău este alimentat oraşul Bacău şi microsistemele limitrofe "
        "(Mărgineni, Hemeiuş, Letea Veche)”), and ties the Mărgineni microsystem to the two "
        "Mărgineni well fields, both listed as „Subterană” („Front de captare Mărgineni II – "
        "Subterană – 16 puţuri – 33 l/s”; „Front de captare Mărgineni I – Subterană – 28 puţuri – "
        "29 l/s”), with the statement that „Staţia de pompare de la Mărgineni transportă apa captată "
        "de la fronturile Margineni I, Hemeiuş I şi Hemeiuş II către rezervoarele de la Mărgineni” "
        "(the Mărgineni pumping station carries the water captured at the Mărgineni I, Hemeiuș I and "
        "Hemeiuș II fronts to the Mărgineni reservoirs) — all three fronts are borehole fields.",
        BC[0], BC[1], "2017",
        "system-level: the commune is one microsystem of the zonal Bacău system, whose city plants "
        "are surface (Lake Poiana Uzului/Barați, 800 l/s); the microsystem's own three capture "
        "fronts are boreholes. Corroborated by the commune's 2025 adduction memorandum, which fills "
        "the deficit from the Măgura grouping station, itself fed by one deep borehole („Captarea "
        "apei se realizează prin intermediul unui foraj de mare adâncime cu capacitatea de 20 m3/h”): "
        "https://djmbc.anmap.gov.ro/wp-content/uploads/sites/14/2025/07/"
        "Memoriu-de-prezentare-conducta-aductiune-Margineni-CRAB.pdf. Resolves the earlier "
        "needs-check, which could not say which of the two (Bacău network or the Mărgineni well "
        "field) supplied the commune.",
        ""),
    "25692": (  # Tamași
        "Groundwater", "medium",
        "The master plan states that the Gioseni system serves both Gioseni and Tamași („Sistemul de "
        "alimentare Gioseni … deserveşte comuna Gioseni şi comuna Tamaşi”), and describes its source "
        "as three captures („Sursă este reprezentată de către 3 captări (Q1=0.5l/s, Q2=0.3l/s, "
        "Q3=0.5l/s)”); the same plan's capture-front inventory types that source as a borehole "
        "front („Front Gioseni – Foraje – 1.3 l/s”), and 1.3 l/s is exactly the sum of the three "
        "captures' yields.",
        BC[0], BC[1], "2017",
        "system-level: the commune has no water house of its own and is supplied by the Gioseni "
        "system („În cadrul comunei Tamaşi nu sunt prevăzute gospodării de apă”); the kind comes from "
        "the plan's own capture-front table (tip „Foraje”), which resolves the earlier needs-check "
        "(the system's paragraph gave the yields but not the kind). The plan also records very high "
        "nitrate concentrations in the raw water, consistent with a shallow aquifer.",
        ""),
    # ---- Iași --------------------------------------------------------------
    "100086": (  # Vânători
        "Groundwater", "low",
        "The commune's 2026 project memorandum for the new Crivești water system gives the capture as "
        "„3 foraje de mare cu adâncimea de 200 m” (three deep boreholes, 200 m) and lists the "
        "components: „front de captare apă brută, rețea aducțiune, gospodărie apă (stație de tratare "
        "și …)” — a borehole capture, a treatment and storage unit and a distribution network for the "
        "village of Crivești.",
        DJMI[0], "https://djmis.anmap.gov.ro/wp-content/uploads/sites/42/2025/07/"
                 "04-Memoriu-prezentare-comuna-Vanatori.pdf", "2026",
        "project-level: this is the system being built in 2026 for the village of Crivești; the "
        "memorandum says the village currently has no centralised supply („lipsa unui sistem de "
        "alimentare cu apă”). Neither the commune's other villages nor an operating intake are "
        "described, hence low confidence.",
        ""),
    "100308": (  # Drăgușeni
        "Surface water", "low",
        "The commune's PUG environmental report gives the source as a connection to the neighbouring "
        "commune's network („În vederea alimentării cu apă a comunei Dragușeni s-a executat un "
        "branșament la rețeaua de distribuție existentă pe raza comunei Ipatele, localitatea Ipatele, "
        "în dreptul rezervorului de înmagazinare existent”). Ipatele is supplied from the Tungujei "
        "reservoir: the operator's booklet says „Lac de acumulare Tungujei – asigură un debit de 30 "
        "litri/secundă în S.T.A.P. Țibănești, deservește comunele: Țibănești, Tansa, Ipatele, "
        "Dagâța și Mironeasa”.",
        DRAGUSENI[0], "https://djmis.anmap.gov.ro/wp-content/uploads/sites/42/2025/07/"
                      "20260303_RM_PUG-Draguseni-IS.pdf", "2026",
        "utility-level, two-step: the PUG report names the network the commune is connected to "
        "(Ipatele) but not its source; the source comes from the operator's own list of the communes "
        "served by the Tungujei reservoir (https://www.apavital.ro/uploads/pages/438089/"
        "BROSURA%20APAVITAL.pdf), already the basis of the Ipatele row. The branch is taken at a "
        "distribution reservoir, not at the treatment plant.",
        ""),
    # ---- Neamț -------------------------------------------------------------
    "124849": (  # Urecheni
        "Groundwater", "high",
        "The operator's environmental permit for the Urecheni and Ingărești system (AM 35/2026) "
        "describes the source as a dug well beside the Topolița: „a fost executat un puț cu adâncimea "
        "de 6,30 m și cu un diametru de 3,00 m, în extremitatea de N-ES a localității Urecheni, pe "
        "malul drept al Râului Topolița, prevăzut cu barbacane” (a well 6.30 m deep and 3.00 m across, "
        "at the north-eastern edge of Urecheni, on the right bank of the Topolița, fitted with "
        "barbacanes), and states that „alimentarea cu apă se realizează din frontul de captare "
        "subteran, din râul Topolița” (the supply comes from the underground capture front at the "
        "Topolița).",
        APASERV[0], "https://djmnt.anmap.gov.ro/wp-content/uploads/sites/67/2026/05/"
                    "AM-35-COMPANIA-JUDETEANA-APA-SERV-SA.pdf", "2026",
        "permit-level: one dug well in the river bank, called „front de captare subteran” by the "
        "permit; it has barbacanes but no infiltration works, so it is counted as groundwater and not "
        "as bank filtration, as for Frumosu (Suceava). Authorised volume 203.82 thousand m³/year "
        "(water-management permit 7/04.02.2026, ABA Siret). Resolves the earlier no-source row and "
        "the PUG's ambiguous „modernizare captare apă existentă” plus „captare de suprafață” list.",
        ""),
    "121466": (  # Bârgăuani
        "Groundwater", "high",
        "The operator's environmental permit for the Bârgăuani system (AM 86/2026) states that "
        "„Captarea apei pentru sistemul de alimentare cu apa Bârgăuani se realizeaza din sursa "
        "subterana: put forat de mare adancime” (the water for the Bârgăuani system is captured from "
        "the underground source: a deep drilled well) and that „Sursa de alimentare cu apă a "
        "sistemului este reprezentată de un puț forat, situat în satul Breaza … Puţul are adâncimea "
        "H = 150,00 m” (the system's source is a drilled well in the village of Breaza, 150 m deep), "
        "with an available yield of 4.5 l/s.",
        APASERV[0], "https://djmnt.anmap.gov.ro/wp-content/uploads/sites/67/2026/11/"
                    "AM-86-COMPANIA-JUDETEANA-APASERV-SA.pdf", "2026",
        "permit-level: one 150 m borehole in Breaza serving the commune's system; a single source, "
        "no surface intake named.",
        ""),
    # ---- Suceava -----------------------------------------------------------
    "149539": (  # Moldovița
        "Groundwater", "low",
        "The screening decision for the commune's new water and sewerage system (2023) gives the "
        "source as the phreatic aquifer of the Moldovița's left-bank terrace: „Se va capta apa din "
        "acviferul freatic din terasa de pe malul stâng al râului Moldoviţa, prin intermediul a două "
        "chesoane (C1 și C2), cu diametrul interior Di=3.00 m și adâncimea H=12.00 m” (water will be "
        "captured from the phreatic aquifer of the terrace on the left bank of the Moldovița through "
        "two caissons, 3.00 m across and 12.00 m deep), feeding a 5 l/s water house.",
        DJMS[0], "https://djmsv.anmap.gov.ro/wp-content/uploads/sites/59/2025/11/"
                 "DEI-192-din-01.09.2023-Com.-Moldovita-apa-canalizare.pdf", "2023",
        "project-level: the 2014 county master plan records no system in the commune, so this is the "
        "system built afterwards; the decision describes the capture being built, not an operating "
        "intake. Two shallow (12 m) caissons in the river terrace, counted as groundwater (the "
        "document calls the aquifer „acviferul freatic”, with no infiltration works). Read from the "
        "PDF's OCR text layer (the decision is a scan): the caisson labels come out as „cl şi C2”, "
        "the quote gives the same letter with normal spelling.",
        ""),
    # ---- Vaslui ------------------------------------------------------------
    "165899": (  # Solești
        "Groundwater", "low",
        "The screening decision for the Șerboșteni water system (52/07.07.2026) states that „Prin "
        "proiect se propune realizarea rețelelor de alimentare cu apă în localitatea Șerboșteni, com. "
        "Solești … Execuția a două foraje cu adâncimea de cca. 200 m” (the project builds the water "
        "networks of Șerboșteni, Solești commune, with two boreholes about 200 m deep), the water "
        "being for drinking use.",
        DJMV[0], "https://djmvs.anmap.gov.ro/wp-content/uploads/sites/63/2026/01/"
                 "decizia-de-incadrare-nr.52-din-07.07.2026-COMUNA-SOLESTI-Alimentare-cu-apa-"
                 "Serbotesti.pdf", "2026",
        "project-level: two ~200 m boreholes for the village of Șerboșteni, which had no network; the "
        "commune's other villages are not described, hence low confidence. Read by OCR (the decision "
        "is a scan with a broken font encoding: „Execulia a doui foraje cu ad6ncimea de cca.200m”), "
        "the quote is the same words in normal spelling; no figure taken from a doubtful token.",
        ""),
}

# Rows whose status changes from `needs check` to `found`, or whose evidence is refreshed
# without a category change.
UPDATES = {
    "121386": dict(  # Bîra (Neamț) — still needs check, but the permit names the source
        evidence="The operator's environmental permit for the Bîra system (AM 7/2025) names the "
                 "single source as the Timișești–Iași adduction („Sursa de apă — aducțiunea din sursa "
                 "Timișești-Iași aflată în administrarea SC APAVITAL SA Iași”), taken through a "
                 "branch on the DN 800 mm steel main in Oțeleni commune („apa este preluată printr-un "
                 "branşament din ţeavă OL Dn 100 mm … din conducta de tuburi OL Dn 800 mm, amplasată "
                 "în comuna Oţeleni”). That adduction carries the Timișești capture, which APAVITAL "
                 "itself describes as made of an underground capture (the old and new drains and the "
                 "well fields) and a surface capture (the Moldova river), with no share published: "
                 "„Captarea de apă Timișești … este compusă din captarea din sursa subterană și "
                 "captarea din sursa de suprafață”.",
        source_name=APASERV[0],
        source_url="https://djmnt.anmap.gov.ro/wp-content/uploads/sites/67/2025/08/"
                   "AM-7-COMPANIA-JUDETEANA-APA-SERVSA.pdf",
        year="2025",
        notes="still needs check: the permit settles WHICH source (the Timișești adduction, not the "
              "Prut zone as the earlier note assumed), but the Timișești capture itself blends the "
              "drains/well fields with the Moldova river intake and no flow share is published — see "
              "the Timișești rehabilitation file DEI 5396/2026, which lists both components "
              "(https://djmnt.anmap.gov.ro/). APAVITAL's booklet assigns the Moldova surface intake "
              "to Iași city and the aquifer source to the communes along the adduction, which would "
              "make the row groundwater, but it gives no flow share, so it was not typed. The Prut "
              "case is excluded: the booklet's „Priza Prut Țuțora … deservește municipiul Iași şi "
              "industria aferentă Zonei industriale”.",
    ),
}


def main():
    rows = list(csv.DictReader(open(CSV)))
    seen = set()
    for r in rows:
        if r["lau_id"] in ROWS:
            cat, conf, ev, sn, su, yr, notes, wb = ROWS[r["lau_id"]]
            assert r["status"] != "found", r["lau_id"]
            r.update(found_category=cat, confidence=conf, evidence=ev, source_name=sn,
                     source_url=su, year=yr, status="found", notes=notes,
                     water_body=wb, water_body_lat="", water_body_lon="")
            seen.add(r["lau_id"])
        elif r["lau_id"] in UPDATES:
            assert r["status"] == "needs check", r["lau_id"]
            r.update(UPDATES[r["lau_id"]])
            seen.add(r["lau_id"])
    missing = (set(ROWS) | set(UPDATES)) - seen
    assert not missing, missing
    with open(CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("wrote", len(rows), "rows")


if __name__ == "__main__":
    main()
