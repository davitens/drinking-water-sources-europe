"""Tenth follow-up pass (ro31j): the last 87 rows of RO31 (Sud-Muntenia).

Sources read in this pass (each opened and read):
  * DSP Teleorman, «Raport județean calitatea apei potabile 2023» — one numbered block
    per supply zone with a non-conformity, named by locality and with «Sursa de apă:
    adâncime» (deep groundwater). Read for Magura, Purani, Crangeni, Dracea and Nanov.
  * DSP Teleorman, «Raport județean calitatea apei potabile 2024» (zone codes only) read
    together with the DSP's own «10_ZAP» reporting workbook for 2024, which maps every
    zone code to the localities it covers (ROTR_S_37 = «Sarbeni»).
  * DSP Teleorman, «Raport judetean al calitatii apei potabile anul 2021» — the small-zone
    chapter ends with «Listare ZAPm cu sursa de apa de suprafata: Nu e cazul» and lists the
    systems of the county's small zones by commune/operator («SC AQUA STOROBANEASA SRL»).
  * Agenția pentru Protecția Mediului Teleorman, «Autorizația de mediu nr. 76 din
    13.05.2024» for the Serviciul Public Apa-Canal Comuna Botoroaga: «Sursa de apa o
    constituie subteranul de mare adancime prin 3 puturi forate» (scan, OCR text layer).
  * A.D.I. Apa Dâmbovița, «Master Plan», capitolul 0 «Sumar executiv» — the list of the
    county's 70 supply zones with the source of each («Valeni Dambovita – 1 foraj»,
    «Corbii Mari – foraje in derulare», «Ungureni-1 foraj», «Vadu Stanchi -1 foraj») and
    the table of the population served today («Valeni Dambovita 2754 / 2095»).
  * Consiliul Județean Dâmbovița, «Proiect regional ... județul Dâmbovița 2014-2020 —
    Studiu de fezabilitate», volumul I, capitolul 1, §4.1 ("Sistemul de alimentare cu apa
    Mogosani ... are ca sursa foraje subterane").

Every entry is keyed by lau_id and never overwrites an existing `found` row.
Run: python3 data/search/RO_RO31/apply_ro31j.py
"""
import csv

CSV = "data/search/RO_RO31.csv"

DSP23 = "Direcția de Sănătate Publică Teleorman, «Raport județean calitatea apei potabile 2023»"
URL23 = "https://www.dsptr.ro/doc/rapoarte-apa/2023/raport-judetean-al-calitatii-apei-potabile-2023-TR.pdf"

DSP24 = "Direcția de Sănătate Publică Teleorman, «Raport județean calitatea apei potabile 2024»"
URL24 = "https://dsptr.ro/doc/rapoarte-apa/2025/raport-judetean-calitatea-apei-potabile-teleorman-2024.pdf"
ZAP24 = ("https://www.dsptr.ro/doc/rapoarte-apa/2025/"
         "macheta-supravegherea-si-raportarea-calitatii-apei-potabile-furnizate-in-sistem-centralizat-in-zap-tr.xlsx")

DSP21 = "Direcția de Sănătate Publică Teleorman, «Raport judetean al calitatii apei potabile anul 2021»"
URL21 = "https://www.dsptr.ro/doc/rapoarte-apa/2021/raport-judetean-al-calitatii-apei-potabile-2021.pdf"

APMTR = ("Agenția pentru Protecția Mediului Teleorman, «Autorizația de mediu nr. 76 din 13.05.2024», "
         "titular Serviciul Public Apa-Canal Comuna Botoroaga")
URLAPM = "https://anmap.gov.ro/documents/27905/69636602/TR_AM_76_2024.pdf"

ADI = ("A.D.I. Apa Dâmbovița, «Master Plan — Extinderea și reabilitarea sistemelor de apă și apă uzată», "
       "capitolul 0 „Sumar executiv” (2017)")
URLADI = "https://www.adiapadb.ro/public/upload/manager/files/Proiecte/Master-plan1.pdf"

DBFS = ("Consiliul Județean Dâmbovița / Compania de Apă Târgoviște-Dâmbovița, «Proiect regional de "
        "dezvoltare a infrastructurii de apă și apă uzată din județul Dâmbovița, în perioada 2014-2020 — "
        "Studiu de fezabilitate», volumul I, capitolul 1 (Consorțiul TADECO–RSC–FWT)")
URLDBFS = ("https://www.pmtgv.ro/MonitorPMT/Hotarari/Anexe%20PDF161221/Anexe%20HCL%20375/Anexa%201/"
           "01.FS_DB_Capitolul%201_rev.9.pdf")

DEEP = ("The report's block for this zone reads «Zap afectat: {z} / - Sursa de apă: adâncime / - Nr. total "
        "consumatori afectaţi: {n}». «Adâncime» is the report's own word for a deep (drilled) groundwater "
        "source, as opposed to «suprafață», so the zone the report names after the commune is borehole-fed.")


def row(lau, cat, conf, ev, notes, src, url, year):
    return dict(lau_id=lau, cat=cat, conf=conf, ev=ev, notes=notes, src=src, url=url, year=year)


ROWS = [
    # ===== Teleorman: the DSP 2023 report, per-zone blocks named by locality =====
    row("153240", "Groundwater", "high",
        DEEP.format(z="Magura", n="2000"),
        "Replaces a time-box gap. The zone named in the report is the commune's own supply zone "
        "(«Magura»); the 2024 edition of the same report lists it as «Magura, Guruieni» with "
        "«Sursa de apă: profunzime» (zone ROTR_S_18), so the reading holds for both years. The "
        "non-conformity was ammonia.",
        DSP23, URL23, "2023"),
    row("155136", "Groundwater", "high",
        DEEP.format(z="Purani", n="1350"),
        "Replaces a time-box gap. The 2024 edition lists the same zone as «Purani, Puranii de Sus» "
        "(ROTR_S_40) with «Sursa de apă: profunzime». The non-conformity was ammonia.",
        DSP23, URL23, "2023"),
    row("152617", "Groundwater", "high",
        DEEP.format(z="Crangeni", n="2300"),
        "Replaces a time-box gap. Distinct from the neighbouring commune Crângu (already typed from "
        "the same report); this block names «Crangeni». The 2024 edition repeats the zone "
        "(ROTR_S_28) as «profunzime». The non-conformity was enterococci and free residual chlorine.",
        DSP23, URL23, "2023"),
    row("155109", "Groundwater", "high",
        DEEP.format(z="Dracea", n="1450"),
        "Replaces a time-box gap. The 2024 edition repeats the same zone (ROTR_S_30) as "
        "«profunzime». The non-conformity was E. coli and free residual chlorine.",
        DSP23, URL23, "2023"),
    row("151816", "Groundwater", "high",
        DEEP.format(z="Nanov", n="1500"),
        "Replaces a time-box gap. The commune runs its own service («Consiliul Local Nanov - "
        "Serviciul apa canal» appears among the county's small supply zones in the DSP 2021 report). "
        "The 2024 zone list does not include Nanov, so the 2023 block is the latest typed statement. "
        "The non-conformity was ammonia.",
        DSP23, URL23, "2023"),
    # ===== Teleorman: 2024 report, zone code resolved with the DSP's 10_ZAP workbook =====
    row("154308", "Groundwater", "high",
        "The report's block reads «ZAP afectat: ROTR_S_37 / Sursa de apă: profunzime / Numărul "
        "consumatorilor posibil afectați: 1250», and the DSP's own reporting workbook for the same "
        "year gives zone ROTR_S_37 as «Sarbeni».",
        "Replaces a time-box gap. The zone code carries no locality name in the report, so it was "
        "resolved with the DSP's «10_ZAP» sheet published next to the report: " + ZAP24 +
        ". «Profunzime» = deep groundwater. The non-conformity was free residual chlorine.",
        DSP24, URL24, "2024"),
    # ===== Teleorman: 2021 report, small zones have no surface source =====
    row("154497", "Groundwater", "medium",
        "The county report's small-zone chapter lists the systems of the county's small supply zones "
        "«care nu detin ASF», among them «SC AQUA STOROBANEASA SRL», and closes the whole small-zone "
        "chapter with «Listare ZAPm cu sursa de apa de suprafata: Nu e cazul» — in 2021 no small "
        "supply zone of Teleorman drew on a surface source.",
        "Replaces a time-box gap. The statement is the county's own categorical one about all its "
        "small zones (52 of them in 2021), and it names this commune's operator; the commune is not "
        "among the six large zones, so its only supply is a small zone. No later Teleorman report "
        "names Ștorobăneasa's zone, so this is the most recent statement found.",
        DSP21, URL21, "2021"),
    # ===== Teleorman: environmental permit of the commune's own service =====
    dict(lau_id="152172", cat="Groundwater", conf="high", src=APMTR, url=URLAPM, year="2024",
         ev="The permit's «Dotări» block describes the commune's water system: «Sursa de apa o constituie "
            "subteranul de mare adancime prin 3 puturi forate», followed by the three boreholes «F1 … cu H= "
            "100 m … Qexpt=4,5 l/s», «F2 … cu H=100 m … Qexpt=4,2 l/s», «F3 … cu H= 100 m … QexPt=4,5 l/s».",
         notes="Replaces a time-box gap. The permit (no. 76 of 13.05.2024) is issued to the Serviciul "
               "Public Apa-Canal Comuna Botoroaga for the commune's water and sewerage service, so it "
               "describes the built system, not a project. The PDF is a scan with a garbled OCR text "
               "layer («subteranut» for «subteranul», «astfe(» for «astfel»); the words were read from "
               "that layer. A 2016 environmental impact study for the same investment said the two "
               "villages had no centralised system and drew on shallow dug wells — the permit is the "
               "later, current description."),
    # ===== Dâmbovița: ADI master plan, zone list with the source of each zone =====
    row("69303", "Groundwater", "high",
        "The master plan's §2.10.1.43 «Zona de alimentare cu apa Valeni Dambovita» states «Numarul de "
        "locuitori ce pot fi deserviti este de 2,095 reprezentand 76.1 % din totalul populatiei. Sursa "
        "de apa este constituita dintr-un foraj avad capacitatea de 10 l/s», and the zone list reads "
        "«34. Zone de alimentare cu apa Valeni Dambovita – 1 foraj» — a single drilled well in service.",
        "Replaces a time-box gap. §2.10.1.43.2 adds «Tratarea apei se realizeaza cu hipoclorit de "
        "sodiu» and §2.10.1.43.5 describes 36.8 km of distribution network in good condition, so the "
        "zone works; the 2,095 served of 2,754 match the present-operation-area table. The master plan "
        "is the ADI's 2017 edition (data of the ISPA era).",
        ADI, URLADI, "2017"),
    row("66857", "Groundwater", "low",
        "The master plan's list of the county's 70 supply zones groups the commune's zones as «Zone de "
        "alimentare cu apa Corbii Mari – foraje dupa cum urmeaza; 59. … Corbii Mari – foraje in "
        "derulare; 60. … Ungureni-1 foraj; 61. … Vadu Stanchi -1 foraj», and its table «Lista sistemelor "
        "de alimentare cu apa prezente si viitoare» gives the commune three systems — Corbii Mari "
        "(3,684 inhabitants), Ungureni (2,709) and Vadu Stanchii (1,922) — two of which are one "
        "borehole each.",
        "Replaces a time-box gap, at village level (`low`): two of the commune's three water systems "
        "(Ungureni, Vadu Stanchii) are given as «1 foraj» without «in derulare», i.e. in service; the "
        "commune-level Corbii Mari boreholes were «in derulare» (being drilled) when the plan was "
        "written, and the plan's own sheet for that zone only says «Nu exista investitii in sistemul de "
        "alimentare cu apa». The 2022 Euro Apavol study lists «Sistem de alimentare cu apă în comuna "
        "Corbii Mari … Nefinalizat». Every source named is a borehole, so the kind is not in doubt; the "
        "extent of the network is.",
        ADI, URLADI, "2017"),
    row("68128", "Groundwater", "medium",
        "The county feasibility study's §4.1 states «Sistemul de alimentare cu apa Mogosani asigura "
        "alimentarea cu apa a localitatilor Mogosani Chirca, Meri si Zavoiu. Sistemul de alimentare cu "
        "apa Mogosani in prezent nu detine infrastructura de apa. … Sistemul de alimentare cu apa "
        "Mogosani are ca sursa foraje subterane», and the ADI master plan lists its zone as «39. Zone "
        "de alimentare cu apa Mogosani – foraje in derulare».",
        "Resolves a row the ninth pass left alone on purpose: the same study both says the commune has "
        "no water infrastructure and that its system «are ca sursa foraje subterane». The two readings "
        "give the same kind — the study's own «Masuri» table proposes «Conectare la aductiunea "
        "Hulubeste – Poroinica - Visina», and both the Hulubești and the Poroinica systems are typed "
        "«foraje subterane» in the same chapter. The ADI master plan's sheet for the zone agrees on the "
        "kind from the other side: «In prezent alimentarea cu apa se face prin fantani de tip rural … "
        "Nu exista un sistem de alimentare cu apa». `medium` because of the internal contradiction.",
        DBFS, URLDBFS, "undated"),
    row("66955", "Groundwater", "medium",
        "The master plan's sheet for the commune states «Comuna Cornatelu … nu dispune de un sistem "
        "centralizat de alimentare cu apa. In prezent alimentarea cu apa se face prin fantani de tip "
        "rural» — no centralised system, households on their own rural wells.",
        "Replaces the earlier documented negative (which said only that the ADI plan lists the commune "
        "among the 11 UATs without a centralised system) with a groundwater row, following the rule "
        "already applied to Ciocănești, Văcărești and Butimanu in the ninth pass and to the twelve "
        "Prahova UATs supplied only from wells: a commune whose only drinking-water source is wells is "
        "a groundwater row. The same sheet adds that the phreatic layer above 30 m is contaminated and "
        "that a feasibility study for the village Bolovani was being prepared — a project, not a "
        "source.",
        ADI, URLADI, "2017"),
]

# Rows that could not be typed, but where a document was opened and read in this pass: the
# status stays `no source found` and `notes` records what the document says, so the next
# pass does not repeat the search.
NOTES_ONLY = {
    "105534": ("Documented search: the ADI Apa Dâmbovița master plan's sheet for the commune (§2.10.1.49 "
               "«Zona de alimentare cu apa Tartasesti») contradicts the same plan's list of UATs without a "
               "system — it reads «Comuna Tartasesti existra un sistem centralizat de alimentare cu apa» with "
               "«5,225» inhabitants who can be served (100 %), but it states neither the intake nor its kind, "
               "and the zone does not appear in the present-operation-area table. The county feasibility "
               "study does not cover the commune. No public source names its water source."),
    "68716": ("Documented search: the ADI master plan's sheet §2.10.1.54 reads «Nu exista un sistem de "
              "alimentare cu apa centralizat in localitatea Runcu» and lists the works under way («1 foraj "
              "H=100 m si Q=3 l/s in executie; Conducta de aductiune … in executie; Retea de distributie 29.70 "
              "km in executie») — a borehole **project**, not an existing source, and the sheet does not say "
              "what the households use meanwhile. Left as a gap on purpose."),
    "67121": ("Documented search: the ADI master plan's sheet §2.10.1.55 reads «In prezent localitatea "
              "Costestii din Vale nu dispune de un sistem centralizat de alimentare cu apa» and lists the "
              "HG 577/1997 works: «4 foraje – Q=2 l/s, H=100 m … (2 foraje executate)», still unfinished when "
              "the plan was written. A project is not an existing source; the sheet does not say what the "
              "households use."),
    "68565": ("Documented search: the ADI master plan's sheet §2.10.1.61 reads «Nu exista un sistem de "
              "alimentare cu apa centralizat in localitatea Pucheni»; the works under way are a water house "
              "and a 31.21 km network, with no intake named. The county feasibility study does not cover the "
              "commune (the «Pucheni» it names is a village of Moroeni, served by the Moroeni–Pietroșița "
              "system). A project is not an existing source."),
    "66223": ("Documented search: the ADI master plan's sheet §2.10.1.68 reads «Nu exista investitii in "
              "sistemul de alimentare cu apa» and lists works under way («Foraje: 3 foraje de mica adncime H= "
              "9 m si Q= 6 l/s», adduction from Malu cu Flori) — a shallow-borehole project, not an existing "
              "source. The county feasibility study does not cover the commune."),
    "68976": ("Documented search: the ADI master plan's sheet §2.10.1.69 reads «Nu exista investitii in "
              "sistemul de alimentare cu apa finalizate» and lists «2 foraje» at the tendering stage; the ABA "
              "Argeș-Vedea permit list carries an `aviz` 2024 for a Uliești network with «curs de apă: izvor», "
              "but that column cannot be told apart from the discharge receiver and a project is not an "
              "existing source. Left as a gap."),
    "179908": ("Documented search: the ADI master plan's sheet §2.10.1.82 «Zona de alimentare cu apa Pietrari» "
               "reads only «Nu exista investitii in sistemul de alimentare cu apa» — nothing on the existing "
               "supply — and the commune appears in the plan's list of 11 UATs without a centralised system. "
               "No public source names its water source."),
    "179711": ("Documented search: the ADI master plan's sheet §2.10.1.87 «Zona de alimentare cu apa Vladeni» "
               "reads only «Nu exista investitii in sisteme de alimentare cu apa finalizate si puse in "
               "functiune», and the commune appears in the plan's list of 11 UATs without a centralised "
               "system. No public source names its water source."),
    "180064": ("Documented negative: the 2023 county master plan says the commune has no drinking-water "
               "infrastructure. The commune's «Realizare tetele edilitare (apă și canal)» file in the DJM "
               "Ialomița media library OCRs only to «Reteaua de alimentare cu apa nu va avea sursa de apa "
               "proprie» — the network would be fed from elsewhere — and names no source."),
    "153437": ("Documented search: the commune's 2025 «Memoriu tehnic» for «Extindere rețea de alimentare cu "
               "apă în comuna Necșești» (DJM Teleorman) states «Comuna Necșești dispune în prezent de un sistem "
               "centralizat de alimentare cu apă, dar care nu deservește întreaga populație» and that the "
               "households outside it use their own wells («fântâni construite în cadrul gospodăriilor»), but "
               "it never names the source of the centralised system. So the commune has a system whose intake "
               "is still unpublished — a gap, not a documented negative."),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    fields = list(rows[0].keys())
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
        r["found_category"] = spec["cat"]
        r["confidence"] = spec["conf"]
        r["evidence"] = spec["ev"]
        r["source_name"] = spec["src"]
        r["source_url"] = spec["url"]
        r["year"] = spec["year"]
        r["status"] = "found"
        r["notes"] = spec["notes"]
        r["water_body"] = ""
        r["water_body_lat"] = ""
        r["water_body_lon"] = ""
        changed.append((r["municipality"], r["population"]))
    for lau, note in NOTES_ONLY.items():
        r = index.get(lau)
        if r is None or r["status"] == "found":
            skipped.append((lau, "no such lau_id or already found"))
            continue
        r["notes"] = note
        noted.append(r["municipality"])
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("changed:", len(changed))
    tot = 0
    for name, pop in changed:
        print("  ", name, pop)
        tot += int(float(pop or 0))
    print("people:", tot)
    print("notes updated:", noted)
    print("skipped:", skipped)


if __name__ == "__main__":
    main()
