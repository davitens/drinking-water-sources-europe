#!/usr/bin/env python3
"""Twelfth pass: the last 94 open rows of Nord-Est, searched in commune documents.

New document types read in this pass (all opened):

  * **DSP Neamț on its new domain `sant.ro`** (the old `dspneamt.ro`, recorded as unreachable
    in the sixth and ninth passes, no longer resolves): the county drinking-water report 2022
    lists the county's 21 small supply zones that have a deep source by name, and the library
    publishes the **water-safety plans (PSA)** of 18 Neamț systems, written by APA SERV;
  * the communes' own **water-network project files** published on `anmap.gov.ro` (the
    memorii de prezentare and the SEA studies of the PNDL/Anghel Saligny works) and the
    **town-hall decisions** indexed on `hotarari.ro`, whose investment objectives name the
    source kind („Sursă de apă de suprafață”);
  * the commune **monographs and annual reports** (Pângărați, Poiana Teiului) and local press
    that quotes the mayor on the commune's supply (Crăcăoani, Drânceni).

Result: 6 `no source found` rows and 1 `needs check` row became `found`; Păstrăveni keeps
`needs check` but now quotes the PSA of its own system, which confirms it is fed from the
Timișești–Iași main (the unpublished blend).

    python data/search/RO_RO21/apply_followup12.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)

PANG = ("Primăria Comunei Pângărați, „Monografia comunei”",
        "https://pangarati.ro/comuna-pangarati/monografia-comunei/")
POIANA = ("Primăria Comunei Poiana Teiului, „Raport privind starea economico-socială și de "
          "mediu a comunei Poiana Teiului în anul 2012”",
          "https://poianateiului.ro/wp-content/uploads/2025/01/Raport_2012.pdf")
TIBU = ("Compania Județeană APA SERV S.A., „Plan de siguranță a apei — sistemul Tibucani” "
        "(published by DSP Neamț)",
        "https://sant.ro/sites/default/files/2026-09/Plan%20de%20siguranta%20a%20apei%20Tibucani.pdf")
UDESTI = ("Primăria Comunei Udești, „Memoriu de prezentare — Extindere rețea de alimentare cu "
          "apă și canalizare în comuna Udești” (Anexa 5, Ord. 292/2018), published by ANMAP",
          "https://anmap.gov.ro/documents/27459/66984079/Memoriu%20prezentare-Comuna%20Udesti-"
          "Extindere%20retea%20de%20alimentare%20cu%20apa%20si%20canalizare%20in%20sat%20Udesti.pdf")
CASIN = ("Consiliul Local Mănăstirea Cașin, Hotărârea nr. 76 din 19.08.2026",
         "https://hotarari.ro/manastirea-casin/hcl-76-2026")
CRAC = ("Ziarul Atitudinea de Neamț, interview with the mayor of Crăcăoani (13.07.2022); "
        "Ziar Neamț, prefect's control at Crăcăoani (12.06.2026)",
        "https://ziarulatitudineadeneamt.ro/2022/07/13/cracaoani-10-proiecte-demarate-si-doua-in-curs-"
        "de-deblocare-dupa-8-ani-de-abandon/")
DRANC = ("Primăria Comunei Drânceni — drinking-water project of the villages Ghermănești and "
         "Râșești (BZV, 26.05.2025); Consiliul Local Drânceni, HCL 46/2026",
         "https://bzv.ro/a-inceput-proiectul-de-alimentare-cu-apa-in-satele-ghermanesti-si-rasesti-"
         "comuna-dranceni-foto-2/")

ROWS = {
    # ---- found -------------------------------------------------------------
    "150588": (  # Udești
        "Groundwater", "high",
        "The commune's own project file describes the operating centralised system and its "
        "source: „În prezent, comuna Udesti dispune de un sistem centralizat de alimentare cu apă "
        "potabilă”, and, under „Sursa de alimentare cu apă”, „Debit prelevat din 6 puţuri forate cu "
        "pompe submersibile: Qp = 0,50 l/s, Hp=330mcA”. The same file places the six-well capture "
        "front on the right bank of the Suceava, in the north of Udești, with the aquifer at about "
        "110 m.",
        UDESTI[0], UDESTI[1], "2022",
        "commune-level: the memoriu was written for the commune's network extension under the "
        "2022 urbanism certificate and describes the system already built under the 2018 "
        "technical project. It supersedes the county master plan's «no system» sheet (2014 base "
        "year), which is why the row was open. The file's quotes keep the document's ASCII "
        "spelling of the diacritics.",
        ""),
    "23449": (  # Mănăstirea Cașin
        "Surface water", "medium",
        "The commune's 2026 decision on the finished works names the investment and therefore its "
        "source kind: „Alimentare cu apă a localităților aparținătoare comunei Mănăstirea Cașin, "
        "județul Bacău — Sursă de apă de suprafață, aducțiune și stație de tratare”, and approves "
        "the updated cost at „finalizarea lucrărilor de execuție”, on the basis of „Procesul-Verbal "
        "nr. 7181/11.08.2025 privind recepția finală”. The works were financed through the Anghel "
        "Saligny programme.",
        CASIN[0], CASIN[1], "2026",
        "zone-level: the source kind comes from the official name of the completed objective "
        "(„Sursă de apă de suprafață”), not from a description of the intake; the final reception "
        "of 11.08.2025 is what makes it the operating source, superseding the 2012 master plan's "
        "«under construction» note. The water bodies are those the master plan names for the same "
        "system (Cașin river, Ghioina stream); the 2026 documents read here do not repeat them.",
        "râul Cașin; pârâul Ghioina"),
    "124803": (  # Tibucani
        "Groundwater", "high",
        "The water-safety plan of the commune's own system, written by the operator, gives the "
        "capture: „Comuna Tibucani se alimenteaza dintr-un front de captare situat pe malul stâng "
        "al râului Umbrări, construit din 5 puţuri forate”, with a total yield of 16.2 l/s and "
        "depths of 50 m (F1) and 31 m (F5). The system serves the villages Tibucani, Tibucanii de "
        "Jos and Davideni.",
        TIBU[0], TIBU[1], "2024",
        "operator-level: APA SERV's own plan for the commune's system, published in the DSP Neamț "
        "library; read by OCR (the PDF is a scan) and the quotes have the diacritics restored. The "
        "2022 county report also lists ZAP Tibucani among the 21 small zones with a deep source.",
        ""),
    "123601": (  # Pângărați
        "Groundwater", "low",
        "The commune's monograph states the kind of the supply: „Principala sursă de alimentare cu "
        "apă este pânza freatică subterană.” The same page describes the commune's five small local "
        "systems, which the mayor described in 2021 as fed from springs captured on ROMSILVA land "
        "(„Dacă vom capta câte două izvoare, vom rezolva problema într-un sat”).",
        PANG[0], PANG[1], "undated",
        "commune-level: a sentence of the commune's own monograph (hydrography section), not a "
        "per-intake document; no operator serves the commune (the local systems are run by the "
        "town hall). Captured springs count as groundwater under the project's category rule.",
        ""),
    "123790": (  # Poiana Teiului
        "Groundwater", "low",
        "The commune's annual report describes the supply: „Alimentarea cu apa a localitatii Poiana "
        "Teiului se realizeaza in momentul de fata prin 8 retele centralizate avind ca sursa "
        "captarea unor izvoare de suprafata.” The same report adds a drilled well for Poiana "
        "Lărgului („s-a realizat un put forat cu rezervor de inmagazinare de 20 m.c.”) and an "
        "inverted-filter drain for Poiana Teiului and Topoliceni, and calls the supply sources "
        "underground: „la sursele subterane de apa din care se realizeaza alimentarea cu apa a "
        "cetatenilor nu s-au semnalat modificari ale parametrilor de potabilitate”.",
        POIANA[0], POIANA[1], "2012",
        "commune-level, two-step: the report calls the captures „izvoare de suprafață” (springs "
        "emerging at the surface) and its own next paragraph calls them the underground sources of "
        "the supply; captured springs count as groundwater under the project's category rule. The "
        "data year is 2012, so a network may have been extended since; the 11th pass's 2022 "
        "flood-defence plan records no intake for the commune.",
        ""),
    "163618": (  # Drânceni
        "Groundwater", "low",
        "The commune's water project, started in May 2025, lists its works: „forarea a 4 puţuri de "
        "mare adâncime pentru asigurarea unei surse sigure de apă potabilă”, „montarea unui rezervor "
        "de captare şi a unei staţii de tratare a apei”. The 2026 decision of the commune approves "
        "the feasibility study for „Lucrări de extindere în vederea punerii în funcţiune a reţelei "
        "de apă din comuna Drânceni”, i.e. the network is being commissioned.",
        DRANC[0], DRANC[1], "2026",
        "project-level: the four deep wells are the source of the network being put into service "
        "in 2025-2026, not of a network already in operation; the commune's earlier supply was from "
        "local wells. The DGASPC borehole at Râșești in the DJM Vaslui files serves a residential "
        "centre, not the commune, and was not used.",
        ""),
    "122187": (  # Crăcăoani
        "Groundwater", "low",
        "The commune's mayor stated in 2022 that the commune has no public water service: „Nu avem "
        "nicăieri. Oamenii s-au grupat, au săpat fântâni în locuri mai înalte şi s-au racordat câte "
        "10-20 de familii. Unii au apă prin cădere, alţii au hidrofor”. The prefect's 2026 control "
        "confirms the household supply: the school's water comes from „un puţ forat amplasat pe "
        "terenul primăriei”, and the two public sources analysed in 2025 (a public well and spring "
        "no. 58) were both non-potable.",
        CRAC[0], CRAC[1], "2026",
        "commune-level, two-step: the commune's population is supplied from dug wells and captured "
        "springs; the EU-funded network built for Magazia (2010) is executed but was never "
        "commissioned (the 2022 interview and the 2019 press describe the blocked transfer to APA "
        "SERV), and its own capture is a well field in the Cracăul Alb riverbed. Confidence low.",
        ""),
}

# needs check kept, but now with the water-safety plan of the commune's own system
NEEDS = {
    "123371": (  # Păstrăveni
        "The water-safety plan of the commune's system, written by APA SERV, shows where the water "
        "enters the commune: „Alimentarea cu apă a comunei Păstrăveni se realizează prin branşament "
        "racord din conducta de aducţiune PREMO Dn 1000 Timişeşti, de alimentare cu apă a judeţului "
        "Iaşi”, and „Captarea apei se realizează prin branşament din conducta PREMO Dn 1000 mm "
        "Timişeşti - Iaşi … încheiat între SC APA VITAL SA Iaşi şi CJ APA SERV SA Piatra Neamţ”. "
        "That is the Timișești groundwater/Moldova river blend whose share is not published.",
        "Compania Județeană APA SERV S.A., „Plan de siguranță a apei — sistemul Păstrăveni” "
        "(published by DSP Neamț)",
        "https://sant.ro/sites/default/files/2026-09/Plan%20de%20siguranta%20a%20apei%20Pastraveni.pdf",
        "2024",
        "zone-level: the PSA settles which source network the commune is on (the Timișești–Iași "
        "main, not the Prut zone as the first pass assumed) but gives no share between the "
        "Timișești aquifer and the Moldova river intake, so no category is written. The 2022 DSP "
        "Neamț report files ZAP Păstrăveni as a small zone «de adâncime», which describes the "
        "Timișești aquifer side of the same blend, not a split. Read by OCR (scan); diacritics "
        "restored."),
}


def main():
    rows = list(csv.DictReader(open(CSV)))
    seen = set()
    for r in rows:
        if r["lau_id"] in ROWS:
            cat, conf, ev, sn, su, yr, notes, wb = ROWS[r["lau_id"]]
            assert r["status"] in ("no source found", "needs check"), (r["lau_id"], r["status"])
            r.update(found_category=cat, confidence=conf, evidence=ev, source_name=sn,
                     source_url=su, year=yr, status="found", notes=notes,
                     water_body=wb, water_body_lat="", water_body_lon="")
            seen.add(r["lau_id"])
        elif r["lau_id"] in NEEDS:
            ev, sn2, su, yr, notes = NEEDS[r["lau_id"]]
            assert r["status"] == "needs check", (r["lau_id"], r["status"])
            r.update(found_category="", confidence="", evidence=ev,
                     source_name=sn2, source_url=su, year=yr, status="needs check",
                     notes=notes, water_body="", water_body_lat="", water_body_lon="")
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
