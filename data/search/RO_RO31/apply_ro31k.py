"""Eleventh follow-up pass (ro31k): the last 75 rows of RO31 (Sud-Muntenia).

Sources read in this pass (each opened and read):

  * Direcția Județeană de Mediu Teleorman, «Autorizația de mediu nr. 29 din 24.04.2026»
    for the comunei Tătărăștii de Sus water service (CAEN 3600) — the «Dotări» block
    describes the capture front of three boreholes.
  * Agenția pentru Protecția Mediului Teleorman document store
    (anmap.gov.ro/documents/27905/…) — the «memoriu de prezentare» / «decizia etapei de
    încadrare» of each commune's water project, read through the project pages of
    djmtr.anmap.gov.ro, which link them: Călmățuiu, Călmățuiu de Sus, Vitănești, Didești
    and Olteni.
  * Direcția de Sănătate Publică Teleorman, «Raport județean al calității apei potabile
    2022» — its small-zone chapter ends with «Listare ZAPm cu sursa de apa de suprafata:
    Nu e cazul» and lists the systems of the county's small zones («UAT Calmatuiul»).
  * A.D.I. Apa Dâmbovița, «Caiet de sarcini actualizat al serviciului de alimentare cu
    apă și de canalizare județul Dâmbovița» (annex to HC 429/26.10.2023) — ART. 9 lists
    the 67 localities the county systems serve and «Tabelul nr. 1 Inventarul puțurilor în
    adâncime» gives the wells, depths and status of each system.

Every entry is keyed by lau_id and never overwrites an existing `found` row.
Run: python3 data/search/RO_RO31/apply_ro31k.py
"""
import csv

CSV = "data/search/RO_RO31.csv"

DJMTR_AM29 = ("Direcția Județeană de Mediu Teleorman (ANMAP), «Autorizația de mediu nr. 29 "
              "din 24.04.2026», titular Comuna Tătărăștii de Sus")
URL_AM29 = ("https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/06/"
            "29-AM-Com-Tatatarstii-de-Sus_24.04.2026.pdf")

APMTR_DEI_CALMATUIU = ("Agenția pentru Protecția Mediului Teleorman, «Decizia etapei de încadrare» "
                       "pentru «Sistem de alimentare cu apă și branșamente la gospodăriile individuale "
                       "în comuna Călmățuiu»")
URL_DEI_CALMATUIU = "https://anmap.gov.ro/documents/27905/79212303/dei%20apa%20Calmatuiu.pdf"

APMTR_MP_CALMATUIU_SUS = ("Agenția pentru Protecția Mediului Teleorman, «Memoriu de prezentare» "
                          "pentru «Extindere rețele de alimentare cu apă și canalizare menajeră, "
                          "comuna Călmățuiu de Sus»")
URL_MP_CALMATUIU_SUS = "https://anmap.gov.ro/documents/27905/81471225/memoriu%20de%20prezentare%20mediu.pdf"

APMTR_DEI_VITANESTI = ("Agenția pentru Protecția Mediului Teleorman, «Decizia etapei de încadrare» "
                       "pentru «Extindere rețea de distribuție apă potabilă în satul Schitu-Poenari, "
                       "comuna Vitănești»")
URL_DEI_VITANESTI = "https://anmap.gov.ro/documents/27905/70546196/dei%20apa%20Poenari.pdf"

APMTR_RIM_OLTENI = ("S.C. COMIS EXPEDITION S.R.L. pentru Comuna Olteni, «Raport la studiul de evaluare "
                    "a impactului asupra mediului — Înființare rețea de canalizare și stație de epurare "
                    "în comuna Olteni» (2023)")
URL_RIM_OLTENI = ("https://anmap.gov.ro/documents/27905/79111548/"
                  "RIM%20canalizare%20OLTENI-%20TR.pdf")

APMTR_DEI_DIDESTI = ("Agenția pentru Protecția Mediului Teleorman, «Decizia etapei de încadrare» "
                     "pentru «Rețea de alimentare cu apă, stație de pompare, stație de tratare, "
                     "comuna Didești» (2017)")
URL_DEI_DIDESTI = "https://anmap.gov.ro/documents/27905/40117264/dei%20Didesti.pdf"

DSP22 = "Direcția de Sănătate Publică Teleorman, «Raport județean al calității apei potabile 2022»"
URL22 = "https://dsptr.ro/doc/rapoarte-apa/2022/raport-judetean-al-calitatii-apei-potabile-2022.pdf"

DSP23 = "Direcția de Sănătate Publică Teleorman, «Raport județean calitatea apei potabile 2023»"
URL23 = ("https://www.dsptr.ro/doc/rapoarte-apa/2023/"
         "raport-judetean-al-calitatii-apei-potabile-2023-TR.pdf")

ADI_CS = ("A.D.I. Apa Dâmbovița, «Caiet de sarcini actualizat al serviciului de alimentare cu apă și de "
          "canalizare județul Dâmbovița» (anexă la Hotărârea nr. 429/26.10.2023)")
URL_ADI_CS = "https://www.adiapadb.ro/public/upload/manager/files/Hotarare%20nr_%20429%20din%2026_10_2023.pdf"

NO_SURF = ("The county report's small-zone chapter lists the systems of the county's small supply zones and "
           "closes with «Listare ZAPm cu sursa de apa de suprafata: Nu e cazul» — no small supply zone of "
           "Teleorman drew on surface water that year.")


def row(lau, cat, conf, ev, notes, src, url, year):
    return dict(lau_id=lau, cat=cat, conf=conf, ev=ev, notes=notes, src=src, url=url, year=year)


ROWS = [
    # ===== Teleorman: environmental permit of the commune's own water service =====
    row("154665", "Groundwater", "medium",
        "The permit authorises «cod CAEN 3600 - Captarea, tratarea și distribuția apei» and its «Dotări» "
        "block describes the capture: «captarea apei din foraje se face cu trei electropompe submersibile "
        "cu Qp = 11,70 mc/h, Hp = 60 mcA. Nivelul hidrostatic în foraje se află la 36,94 m/39,17 m față de "
        "cotele forajelor», with «aducțiunea apei de la cele trei foraje» and «gospodăria de apă și frontul "
        "de captare» in the north-east of the locality. Three boreholes = Groundwater.",
        "Replaces a time-box gap. The permit is a scan whose OCR text layer substitutes letters "
        "(«submersibite» for submersibile, «gi» for și, «forajut» for forajul); the three boreholes, their "
        "pumps and the capture front are legible. The earlier permit 205/15.12.2025 in the same library is "
        "a CAEN 3700 wastewater permit, not this one.",
        DJMTR_AM29, URL_AM29, "2026"),
    # ===== Teleorman: the commune's own water-system file names the wells =====
    row("152412", "Groundwater", "medium",
        "The screening decision for the commune's water system gives the source: «Sursa de apa - apa "
        "subterana din stratele de Fratesti captata prin 3 puturi (P1,P2,P3)», whose water «va ajunge prin "
        "intermediul unei conducte de legatura» to the reservoir; the abstracted flow is 5,22 l/s. Three "
        "boreholes in the Frătești layers = Groundwater.",
        "Replaces a time-box gap. Corroborated by the DSP Teleorman 2022 report, which lists the commune's "
        "system among the county's small supply zones («UAT Calmatuiul», «UAT Calmatuiul - sat Balosesti») "
        "and closes that chapter with «Listare ZAPm cu sursa de apa de suprafata: Nu e cazul»: " + URL22 +
        ". The commune is not one of the county's six large zones, so its only zone is a small, "
        "non-surface one.",
        APMTR_DEI_CALMATUIU, URL_DEI_CALMATUIU, "2023"),
    row("152467", "Groundwater", "high",
        "The memoriu describes both existing systems of the commune and the source of each: «Sistemul de "
        "alimentare cu apa existent sat Calmatuiu de Sus si Ionascu … Sursa de apa – apa subterana din "
        "stratele de Fratesti captata printr-un put forat, cu Hput = 105 m», and for Băcălești «Sursa de "
        "apa asigurata de 1 put forat hidraulic la o adancime de H put = 110 m» with a capacity of 3,2 l/s. "
        "Single deep boreholes = Groundwater.",
        "Replaces a time-box gap. Both systems are described as existing («existent»); the Băcălești one was "
        "in conservation only because the household connections were not eligible under sub-measure 7.2, not "
        "because the well stopped being the source.",
        APMTR_MP_CALMATUIU_SUS, URL_MP_CALMATUIU_SUS, "2026"),
    row("153776", "Groundwater", "medium",
        "The screening decision of the commune's water-network extension states that the commune already has "
        "a centralised supply and names where its water comes from: «In prezent in comuna Vitanesti exista un "
        "sistem centralizat de alimentare cu apa … Sursa de apa - Gospodaria de apa existenta Laceni: Statie "
        "de pompare SPAP Laceni», with the adduction «Laceni - Magura - Vitanesti».",
        "Replaces a time-box gap. Two documents joined: the commune's file gives the served system (the "
        "existing Lăceni water station of the county operator), and the DSP Teleorman 2023 report types that "
        "zone as groundwater — its block «Zap afectat: Alexandria - Laceni / Sursa de apă: adâncime» is the "
        "ROTR_L_01 zone, which the DSP's own 10_ZAP workbook gives as «Alexandria - Laceni»: " + URL23 +
        ". The commune buys treated water from that well-field system, so the kind follows the system.",
        APMTR_DEI_VITANESTI, URL_DEI_VITANESTI, "2024"),
    row("153473", "Groundwater", "low",
        "The environmental impact report for the commune's sewerage project describes the water system that "
        "serves it: «În comuna Olteni, respectiv în satele Olteni și Perii Broșteni există un sistem "
        "centralizat de alimentare cu apă potabilă, cu distribuția apei prin cișmele stradale și cămine de "
        "branșament», with a 500 m³ reservoir, a «stație de tratare prin hipoclorit de sodiu» and PEID "
        "distribution mains. " + NO_SURF,
        "region-wide: DSP Teleorman 2022 small-zone statement. Replaces a time-box gap. The report proves the "
        "commune has a public system but does not name its intake, so the kind comes from the county "
        "report's categorical sentence about all its small zones (" + URL22 + "); Olteni is not one of the "
        "six large zones, one of which is the Danube plant at Turnu Măgurele. Utility-level and therefore "
        "low. Source of the system description: " + URL_RIM_OLTENI + ".",
        DSP22, URL22, "2022"),
    row("152724", "Groundwater", "low",
        "The screening decision for the commune's water system gives the source of the system it built: "
        "«sursa de apa - o constituie subteranul freatic de medie adâncime, prin captarea orizonturilor "
        "acvifere superioare ale complexului acvifer de tip Frățești, exploatat prin intermediul a doua "
        "foraje (F1 si F2)», and «Captarea apei va fi asigurata din sursa subterana, prin intermediul a 2 "
        "puțuri forate la adâncimea H = 70 m fiecare». Two 70 m boreholes = Groundwater.",
        "Replaces a time-box gap. The document is the design of the commune's first centralised system (it "
        "states that the households then used «fântâni săpate sau puțuri forate manual»); the commune's 2026 "
        "sewerage memoriu (DJM Teleorman) confirms that a centralised water system now exists and does not "
        "cover the whole commune. Low because the source statement is the project design, not an operating "
        "record.",
        APMTR_DEI_DIDESTI, URL_DEI_DIDESTI, "2017"),
    # ===== Dâmbovița: the operator's register of its wells =====
    row("66223", "Groundwater", "high",
        "The operator's cahier de sarcini reproduces its «Tabelul nr. 1 Inventarul puțurilor în adâncime»: "
        "system no. 61 «BĂRBULEŢU», located on «malul stâng al râului Dâmboviţa, com. Bărbuleţu», has three "
        "wells F1–F3 of «tuburi din beton», 3.000 mm diameter, 9 m deep, 4 mc/h each, all recorded as "
        "«exploatare» (in service); ART. 9 of the same document lists «Comuna Bărbuleţu» among the 67 "
        "localities the county's water systems serve.",
        "region-wide: ADI Apa Dâmbovița caiet de sarcini 2023 (Tabelul nr. 1). Replaces a documented "
        "negative: the 2017 master plan's sheet said «Nu exista investitii in sistemul de alimentare cu "
        "apa» while listing the shallow-borehole works then under way («Foraje: 3 foraje de mica adancime "
        "H= 9 m si Q= 6 l/s», adduction from Malu cu Flori); the association's 2023 register of its own "
        "wells records the same three wells as «exploatare» (in service). They are large-diameter shallow "
        "wells in the Dâmbovița meadow — groundwater, not a surface intake.",
        ADI_CS, URL_ADI_CS, "2023"),
    row("67121", "Groundwater", "high",
        "The operator's cahier de sarcini lists the county's supply systems with their wells: «Tabelul nr. 1 "
        "Inventarul puțurilor în adâncime» gives system no. 63 «COSTEŞTII DIN VALE» four boreholes F1–F4 in "
        "«com. Costeştii din Vale», cased in steel, 100–102 m deep, 4,32–10,8 mc/h, all in «exploatare»; "
        "ART. 9 lists «Comuna Costeştii din Vale» among the 67 localities «deservite» by the county's water "
        "systems. Four deep boreholes = Groundwater.",
        "region-wide: ADI Apa Dâmbovița caiet de sarcini 2023 (Tabelul nr. 1). Replaces a documented "
        "negative: the 2017 master plan's sheet said «In prezent localitatea Costestii din Vale nu dispune "
        "de un sistem centralizat de alimentare cu apa» and listed the HG 577/1997 works then under way "
        "(«4 foraje – Q=2 l/s, H=100 m … (2 foraje executate)»); the association's 2023 register of its own "
        "wells records the four boreholes as «exploatare» (in service), so the system was completed.",
        ADI_CS, URL_ADI_CS, "2023"),
]

NOTES_ONLY = {
    # Giurgiu: the commune's water service is the subject of a 2021 concession; the future supply is
    # surface water from the Arcuda plant, the existing one boreholes, and the notice gives no share.
    "103997": ("Documented search, still a gap: the 2021 concession notice for the commune's water service "
               "(eReps/e-licitație SCN, 16.08.2021) says the service will be fed «cu apă tratată preluată prin "
               "intermediul unei stații de pompare din Stația de Tratare Arcuda, proprietate ANB», that the "
               "successful bidder must build the transport main from Arcuda to the commune's water house, and "
               "that the existing boreholes are to be «conservate». The intake it names is therefore a "
               "project-level connection to a surface plant, not a source in service, and the notice gives no "
               "share between the two; left as a gap. https://www.licitatii-publice.ro/licitatie/PC1001687-"
               "delegarea-gestiunii-concesiune-serviciului-public-alimentare-apa"),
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
