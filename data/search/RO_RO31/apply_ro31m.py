"""Thirteenth follow-up pass (ro31m): the last rows of RO31 (Sud-Muntenia).

Sources read in this pass (each opened and read):

  * Primăria Comunei Rucăr, «Memoriu general PUG comuna Rucăr, județul Argeș» (2025), §2.9.2
    «Alimentarea cu apa» — the communal system of the sat Rucăr and its «patru puncte de captare»
    in «subteranul de adâncime». The PUG is posted as one RAR archive in the media library of the
    Direcția Județeană de Mediu Argeș; the chapter is in the volume «Vol.1 - Memoriu PUG com.
    Rucar 2025.pdf» inside it.
  * Comuna Cuza Vodă (Călărași), «Memoriu de prezentare» for «Reabilitare rețea apă potabilă în sat
    Ceacu, sat Cuza Vodă, sat Călărașii Vechi» — the existing system's technological flow starts at
    «Foraje de alimentare cu apă» for both village systems. Read from the ANMAP document store copy
    linked by the Direcția Județeană de Mediu Călărași.
  * Comuna Ștefan Vodă (Călărași), «Proiect DEI» for «Reabilitare și modernizare sistem alimentare
    cu apă în comuna Ștefan Vodă» — «se vor reabilita doua dintre forajele existente».
  * Comuna Frumoasa (Teleorman), «Memoriu de prezentare» for «Extindere rețea de alimentare cu apă
    în comuna Frumoasa» (2023) — the source of the system that the commune's earlier project built,
    six 60 m drilled wells, «in curs de receptie a lucrarilor de executie».
  * The WordPress **posts** index of the five county environment agencies, queried commune by
    commune with the REST endpoint `/wp-json/wp/v2/posts?search=alimentare cu apa` (the media
    library sweep of the earlier passes misses the older files, which are linked to the national
    ANMAP store through `/documents/<folder>/<id>/<file>` on each DJM host). It gives the 2016–2026
    project memoranda and screening decisions of the communes, which is where the commune's own
    statement of its existing system is found (Cuza Vodă, Ștefan Vodă, Frumoasa, Rucăr's PUG).

Every entry is keyed by lau_id and never overwrites an existing `found` row.
Run: python3 data/search/RO_RO31/apply_ro31m.py
"""
import csv

CSV = "data/search/RO_RO31.csv"

RUCAR_PUG = ("Primăria Comunei Rucăr, «Memoriu general PUG comuna Rucăr, județul Argeș» (2025), "
             "cap. 2.9.2 «Alimentarea cu apa»")
URL_RUCAR_PUG = ("https://djmag.anmap.gov.ro/wp-content/uploads/sites/13/2025/11/doc-PUG-Rucar.rar")

CUZA_MEM = ("Comuna Cuza Vodă, «Memoriu de prezentare» pentru «Reabilitare rețea apă potabilă în sat "
            "Ceacu, sat Cuza Vodă, sat Călărașii Vechi, comuna Cuza Vodă, jud. Călărași» (DJM Călărași, "
            "ANMAP document store)")
URL_CUZA_MEM = ("https://djmcl.anmap.gov.ro/documents/16755/84681209/"
                "Memoriu+de+prezentare+-COMUNA+CUZA+VODA-REABILITARE+RETEA+APA+POTABILA.pdf")

STEFAN_DEI = ("Comuna Ștefan Vodă, «Proiect DEI — Reabilitare și modernizare sistem alimentare cu apă "
              "în comuna Ștefan Vodă, jud. Călărași» (DJM Călărași, ANMAP document store)")
URL_STEFAN_DEI = ("https://djmcl.anmap.gov.ro/documents/16755/67342463/"
                  "PROIECT+DEI-COMUNA+STEFAN+VODA-REABILITARE+SI+MODERNIZARE+SISTEM+ALIMENTARE+CU+APA+"
                  "IN+COMUNA+STEFAN+VODA%2C+JUD+CALARASI.pdf")

FRUMOASA_MEM = ("Comuna Frumoasa, «Memoriu de prezentare» pentru «Extindere rețea de alimentare cu apă "
                "în comuna Frumoasa, județul Teleorman» (DJM Teleorman, 2023)")
URL_FRUMOASA_MEM = ("https://djmtr.anmap.gov.ro/documents/27905/68212681/"
                    "Frumoasa_mediu_memoriu_prezentare+REV01.pdf")


def row(lau, cat, conf, ev, notes, src, url, year, status="found", wb=""):
    return dict(lau_id=lau, cat=cat, conf=conf, ev=ev, notes=notes, src=src, url=url,
                year=year, status=status, wb=wb)


ROWS = [
    # ===== Argeș: the 2025 PUG names the deep aquifer and the four capture points =====
    row("18527", "Groundwater", "high",
        "§2.9.2 «Alimentarea cu apa» of the commune's current PUG: «În prezent, Comuna dispune de "
        "alimentare cu apă în sistem centralizat doar în satul Rucăr, cu o lungime de 32 km. Sistemul "
        "de alimentare cu apă pentru satul Rucăr este administrat de Primăria comunei Rucăr. … "
        "Necesarul de apă este asigurat din subteranul de adâncime, exploatat prin patru puncte de "
        "captare, amplasate astfel: trei în partea de sud-est a intravilanului satului Rucăr și unul în "
        "partea de sud-vest al acestuia» (the centralised system serves the sat Rucăr only; its demand "
        "is met from the deep underground through four capture points). Deep groundwater = Groundwater.",
        "Resolves a `needs check` row: the 2017 county master plan's annex 2.10.1 listed «3 captări "
        "drenuri, 2 captări izvoare de suprafață, 2 captări de mal» with none called the main source. "
        "The 2025 PUG is eleven years younger and states the kind without ambiguity. The PUG is "
        "published as one RAR archive; the chapter is in «doc PUG Rucar/Vol.1 - Memoriu PUG com. "
        "Rucar 2025.pdf» inside it. The same PUG explains that the deep aquifers below 400 m are not "
        "potable (coal seams), so the four captures tap the deep phreatic layer.",
        RUCAR_PUG, URL_RUCAR_PUG, "2025"),
    # ===== Călărași: both village systems of the commune start at drilled wells =====
    row("93281", "Groundwater", "medium",
        "The commune's own memorandum for the rehabilitation of its network states «In prezent pe "
        "strazile localitatii exista un sistem centralizat de alimentare cu apa potabila» and gives the "
        "technological flow of both village systems: «Fluxul tehnologic al apei – sat Ceacu: Foraje de "
        "alimentare cu apă -> rețea de aducțiune -> Rezervoare apă din beton (Vt = 500 mc) -> Stație de "
        "pompare -> Rețea de distribuție -> Branşamente» and the same sequence for «sat Cuza Voda "
        "Calarasii Vechi» with a 300 mc reservoir. Both systems are fed from drilled wells = Groundwater.",
        "Resolves a `needs check` row: the county's 2013-2014 inventory (anexa 2 of the 2014-2020 "
        "utilities strategy) gives the commune a network but no intake, and the two village systems "
        "were known to be drilled wells without being tied to the commune network. This document ties "
        "them: each system starts at «foraje de alimentare cu apă». It gives no borehole count or "
        "depth, hence medium. The PDF is the copy in the ANMAP document store served by the DJM "
        "Călărași site.",
        CUZA_MEM, URL_CUZA_MEM, "2022"),
    # ===== Călărași: the commune's system has existing boreholes, two of them rehabilitated =====
    row("94580", "Groundwater", "medium",
        "The commune's DEI for «Reabilitare și modernizare sistem alimentare cu apă în comuna Ștefan "
        "Vodă» describes the capture it repairs: «Captare - Pentru a asigura debitul de apa necesar "
        "locuitorilor din comuna Stefan Voda se vor realiza doua foraje noi si se vor reabilita doua "
        "dintre forajele existente», and the two new boreholes «vor avea o adancime de executie "
        "prognozata de cca 100 m, cu un debit de 2.5 l/s fiecare». The commune's supply therefore rests "
        "on drilled wells, two of which already exist = Groundwater.",
        "Replaces a time-box gap. The document is the 2022 project decision for the commune's "
        "existing system: besides the capture it rehabilitates «conductele de apa existente, in lungime "
        "aproximativa de 4000 m». The county's 2013-2014 inventory gives the commune an 18.7 km "
        "network with no intake. The number of working wells beyond the two being rehabilitated is not "
        "stated, hence medium.",
        STEFAN_DEI, URL_STEFAN_DEI, "2022"),
    # ===== Teleorman: the system built by the commune's project is fed by six drilled wells =====
    row("152993", "Groundwater", "medium",
        "The commune's 2023 memorandum for the network extension states that the water system exists: "
        "«Primăria Comunei Frumoasa deţine aviz de gospodărire a apelor pentru infiintarea retelei de "
        "alimentare cu apa si este in curs de receptie a lucrarilor de executie», and describes its "
        "source: «Sursă de apă – 6 buc. puțuri forate având D=200mm și H=60,00 m amplasate 1 buc. în "
        "cadrul Gospodăriei de Apă și 5 buc. în zona limitrofă Gospodăriei de Apă», with «De la puțurile "
        "forate se pompează apa brută … către Gospodăria de apă». It adds «Nu se intervine asupra "
        "forajelor existente. Acestea asigura capacitatile necesare pentru extinderea retelei». Six "
        "60 m drilled wells = Groundwater.",
        "Replaces a time-box gap. The 2021 memoranda for the same system (objects «5 (cinci) puţuri "
        "apa; Staţie captare apa») are the project; this 2023 document is later and treats the wells "
        "and the water house as existing («forajele existente», works at reception). Six wells versus "
        "five in the 2021 file, hence medium rather than high. A DSP or APA SERV document would "
        "replace it.",
        FRUMOASA_MEM, URL_FRUMOASA_MEM, "2023"),
]

# Gaps whose notes are replaced: a documented search instead of the time-box label.
NOTES_REPLACE = {
    # Țițești (Argeș)
    "19338":
        "Documented search, still a gap: the commune runs a system in Bucșenești-Lotași whose source "
        "is being supplemented — the 2025 DEI «Suplimentare sursa de apa la sistemul de alimentare cu "
        "apa Bucsenesti-Lotasi» (https://djmag.anmap.gov.ro/proiect-dei-comuna-titesti-suplimentare-"
        "sursa-de-apa-la-sistemul-de-alimentare-cu-apa-bucsenesti-lotasi/) is a scan with no text "
        "layer, so it types nothing — and the commune's 2026 memorandum for a «Sursă de apă "
        "publică-stradală în satul Bucșenești Lotași» states «În satul Bucșenești-Lotași nu există în "
        "prezent surse publice de apă potabilă» and builds a new 85 m borehole for the village's public "
        "fountain (https://djmag.anmap.gov.ro/wp-content/uploads/sites/13/2026/10/"
        "Memoriu-de-prezentare_anexa-5E.pdf). A project is not an existing source, so the intake of "
        "the commune's working system stays unpublished.",
    # Greaca (Giurgiu)
    "103470":
        "Documented search, still a gap: the 2016 screening decision for «Comuna Greaca — sistem "
        "alimentare cu apă» describes the designed source as «sursă de apă din 5 foraje (F1÷ F5 "
        "conform planului de situație), cu H = 70 m, cu debite estimate Q = 3.0 l/s» for the villages "
        "Greaca, Zboiu and Puțu Greci "
        "(https://djmgr.anmap.gov.ro/documents/2082061/11051279/Comuna+Greaca+-+alimentare+cu+apa.doc). "
        "No later document found confirms the system was built, and a 2016 project is not an existing "
        "source.",
    # Schitu (Giurgiu)
    "104975":
        "Documented search, still a gap: the 2025 screening decision for «Comuna Schitu — sistem "
        "alimentare cu apă» builds the village's system from «Sursa de apă - puț forat cu H=120 m, "
        "Qexpl=3,0 l/s, coordonate Stereo 70: X=567644, Y= 293854» and records that «satele "
        "aparținătoare Bila, Cămineasca și Vlașin dispun de alimentare cu apă» "
        "(https://djmgr.anmap.gov.ro/wp-content/uploads/sites/36/2025/10/COMUNA-SCHITU-1.doc). The "
        "project is not yet an existing source.",
    # Bujoru (Teleorman)
    "152314":
        "Documented search, still a gap: the 2022 DEI for «Sistem de alimentare cu apa si bransamente la "
        "gospodariile individuale in comuna Bujoru» designs the supply as «Sursa de apa – apa subterana "
        "din stratele de Fratesti captata prin 2 puturi (P1,P2)», each «la o adancime de H put = 18-20 "
        "m» (https://djmtr.anmap.gov.ro/documents/27905/69205625/DEI+proiect+Bujoru.pdf). A project is "
        "not an existing source; the same file speaks once of the «Drumul de acces la Put P2 existent», "
        "which suggests one well predates it but does not type the commune's supply.",
    # Vârtoape (Teleorman)
    "154932":
        "Documented search, still a gap: the 2022 «Memoriu de prezentare» for the commune's supply "
        "states the demand of «57.31 mc / h» «din sursa centralizata, apartinand comunei VARTOAPE» and "
        "proposes «executarea a trei foraje (F1-F3), care se vor sapa la adancimea de 100.00 m» for the "
        "deep aquifer (https://djmtr.anmap.gov.ro/documents/27905/72409817/"
        "emoriu+prezentare+Vartoape.pdf). The existing centralised source is named but not typed, and a "
        "proposed well field is not an existing source.",
}


def main():
    with open(CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    index = {r["lau_id"]: r for r in rows}
    changed, skipped, noted = [], [], []
    for spec in ROWS:
        r = index.get(spec["lau_id"])
        if r is None:
            skipped.append((spec["lau_id"], "no such lau_id"))
            continue
        if r["status"] == "found":
            skipped.append((r["municipality"], "already found"))
            continue
        r["found_category"] = spec["cat"] or ""
        r["confidence"] = spec["conf"]
        r["evidence"] = spec["ev"]
        r["source_name"] = spec["src"]
        r["source_url"] = spec["url"]
        r["year"] = spec["year"]
        r["status"] = spec["status"]
        r["notes"] = spec["notes"]
        r["water_body"] = spec["wb"]
        r["water_body_lat"] = ""
        r["water_body_lon"] = ""
        changed.append((r["municipality"], r["population"], spec["status"]))
    for lau, note in NOTES_REPLACE.items():
        r = index.get(lau)
        if r is None or r["status"] == "found":
            skipped.append((lau, "no such lau_id or already found"))
            continue
        if note.strip() == (r["notes"] or "").strip():
            skipped.append((r["municipality"], "note already there"))
            continue
        r["notes"] = note
        noted.append(r["municipality"])
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("changed:", len(changed))
    tot = 0
    for name, pop, status in changed:
        print("  ", name, pop, status)
        tot += int(float(pop or 0))
    print("people:", tot)
    print("notes replaced:", noted)
    print("skipped:", skipped)


if __name__ == "__main__":
    main()
