"""Eighth follow-up pass (ro31h): county environment agencies re-checked and the
Ialomița master plan's "no system" sentences transcribed.

Sources used in this pass (each opened and read):
  * ANMAP — Direcția Județeană de Mediu Teleorman, media library
    (`/wp-json/wp/v2/media?search=<commune>`): the communes' environmental permits
    (CAEN 3600 «Captarea, tratarea și distribuția apei»), whose «Dotări» block names
    the capture works, and the «Memoriu de prezentare» of a commune water-network
    project, whose «Situația existentă» names the existing source.
  * Consiliul Județean Giurgiu, feasibility study of the county regional water
    project (HC 208/2023), vol. I cap. 1 §4 — §4.7.1.15 (Isvoarele) and §4.7.7.2.1
    (Ogrezeni) give the capture of two communes the earlier passes left empty.
  * Consiliul Județean Ialomița, «Actualizarea Master Planului apă-canal 2023-2052»
    — the «In prezent … nu deține infrastructura de apă potabilă» sentences for the
    seven communes the earlier passes had listed as time-box gaps.
  * Comuna Cobia, «Memoriu general PUG» (2026) — names both of the commune's sources
    without a share, so the row becomes `needs check` instead of `no source found`.

Every entry is keyed by lau_id and never overwrites an existing `found` row.
Run: python3 data/search/RO_RO31/apply_ro31h.py
"""
import csv

CSV = "data/search/RO_RO31.csv"

DJMTR = "Direcția Județeană de Mediu Teleorman (ANMAP), environmental permit of the commune's water service"
DJMTR_MP = ("Comuna Plosca, «Memoriu de prezentare» for «Extinderea rețelei de alimentare cu apă și "
            "canalizare ape uzate menajere în comuna Plosca, județul Teleorman» (D.T.A.C., 2026), filed "
            "with the Direcția Județeană de Mediu Teleorman")
DJMDB = "Comuna Cobia, «Memoriu general PUG» (2026), filed with the Direcția Județeană de Mediu Dâmbovița"

GJ = ("Consiliul Județean Giurgiu, «Proiect regional de dezvoltare a infrastructurii de apă și apă uzată "
      "în județul Giurgiu, în perioada 2014-2020 — Studiu de fezabilitate», volumul I, capitolul 1, §4 "
      "(anexă la HC 208/27.07.2023)")
GJ_URL = "https://cjgiurgiu.ro/wp-content/uploads/2020/11/hotararea-nr.208-din-27.07.2023-cu-anexe.pdf"

IL = ("Consiliul Județean Ialomița, «Actualizarea Master Planului apă-canal 2023-2052» "
      "(hotărâre de aprobare)")
IL_URL = "https://cjialomita.ro/wp-content/uploads/2023/06/pr.-hot-aprobare-master-plan-apa-canal-2023-2052.pdf"


def row(lau, cat, conf, year, ev, src, url, notes):
    return dict(lau_id=lau, cat=cat, conf=conf, year=year, ev=ev, src=src, url=url, notes=notes)


ROWS = [
    # ================= Teleorman: DJM media library =================
    row("153605", "Groundwater", "high", "2026",
        "The memoriu of the commune's water-network project describes the existing system: «Sistemul de "
        "alimentare cu apă al comunei Plosca își are ca sursă de apă 3 puțuri forate de adâncime medie, "
        "fiind capabile să acopere necesarul de apă de 13,5 l/s» — the commune's water supply has as its "
        "source three drilled wells of medium depth, able to cover the 13.5 l/s requirement (Q F1 = 4.7 l/s, "
        "F2 = 4 l/s, F3 = 4.7 l/s), with two 500 m³ reservoirs.",
        DJMTR_MP,
        "https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/11/MP-Plosca.pdf",
        "Chapter «Situația existentă în amplasament» of the memoriu; three drilled wells = Groundwater. "
        "The document is the D.T.A.C. for extending the existing network, so it describes the built system, "
        "not a proposal."),
    row("152332", "Groundwater", "high", "2025",
        "Environmental permit no. 92/16.06.2025 of the commune's water service, «Dotări» block: «Captarea "
        "apei din subteran este asigurată prin intermediul a trei foraje: P1, P2, P3» — the water is "
        "captured from underground through three boreholes, P1 being 35 m deep at 3.0 l/s, joined by a "
        "458 m PEID adduction to a 400 m³ reservoir.",
        DJMTR,
        "https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2025/07/92-AM-Apa-si-Canal-Buzescu_16.06.2025.pdf",
        "Permit for CAEN 3600 (capture, treatment and distribution of water) issued to the commune of "
        "Buzescu; three boreholes = Groundwater. The PDF has a broken font encoding («asiguratl prin "
        "intermediuI» = «asigurată prin intermediul»)."),
    row("153589", "Groundwater", "high", "2025",
        "Environmental permit no. 174/16.10.2025 of «Serv Alim Apă Pietroșani»: «Captarea apei este "
        "asigurată prin intermediul a 3 foraje. Frontul de captare și gospodăria de apă sunt amplasate în "
        "partea central nordică a comunei Pietroșani» — three boreholes (F1 60 m, F3 90 m, F4 93 m) form "
        "the commune's capture front.",
        DJMTR,
        "https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2025/12/174-AM-Serv-Alim-apa-Pietrosani_16.10.2025.pdf",
        "Replaces the earlier documented negative for this commune: the county master plan of 2010 has no "
        "section for Pietroșani, but the 2025 permit describes its working system. Three boreholes = "
        "Groundwater. The permit records 850 people connected of 7,470 residents, so the network covers "
        "part of the commune."),

    # ================= Giurgiu: county feasibility study =================
    row("104485", "Groundwater", "high", "2019",
        "The feasibility study's system sheet for Ogrezeni (§4.7.7) lists the system's components as "
        "«Sursa de apa subterana; Aductiune; Statia de tratare; Rezervoare; Statie de pompare; Retea de "
        "distributie», and §4.7.7.2.1 «Captarea apei» states: «Sursa sistemului de alimentare cu apa "
        "Ogrezeni este reprezentata de sursa subterana constituita dintr-un front de captare alcatuit din "
        "4 foraje avand capacitatea totala de 13,7 l/s» — the source is underground, a capture front of "
        "four boreholes with a total capacity of 13.7 l/s.",
        GJ,
        GJ_URL,
        "§4.7.7.2.1 «Captarea apei» of the county feasibility study; the system serves Ogrezeni and "
        "Hobaia. Four boreholes = Groundwater. The system was built under the «Înființare sistem de "
        "alimentare cu apă comuna Ogrezeni» contract and was physically complete but not yet received "
        "when the study was written (existing situation of 2019)."),
    row("179766", "Groundwater", "high", "2019",
        "The feasibility study's system sheet for Isvoarele (§4.7.1.15) describes the capture: «Sistemul "
        "de alimentare cu apa Isvoarele este format din localitatile Isvoarele si Teiusu. Frontul de "
        "captare este format din 2 puturi forate cu adancimea de 60 m» — two drilled wells 60 m deep, "
        "each equipped with a submersible pump Qp = 3.7 l/s.",
        GJ,
        GJ_URL,
        "§4.7.1.15.2 «Descrierea infrastructurii curente» of the county feasibility study. Two 60 m "
        "boreholes = Groundwater. The study records the system as «in prezent in executie», designed for "
        "Isvoarele and Teiușu with completion then estimated for 2023; the network covered 0% of the "
        "population in 2019."),

    # ================= Dâmbovița: Cobia PUG -> needs check =================
    dict(lau_id="66580", needs_check=True, year="2026",
         ev="The commune's PUG states: «Localitățile comunei COBIA beneficiază de alimentare cu apă "
            "potabilă din sistem centralizat, atât din sursa proprie constituită din 3 puțuri de mare "
            "adâncime situate pe raza localităților Frasin Deal și Blidari, cât și din sursa de apă "
            "potabilă de la Hulubești» — the villages are supplied both from the commune's own three deep "
            "wells (H = 200 m, Q = 3.5 l/s) and from the Hulubești source.",
         src=DJMDB,
         url="https://djmdb.anmap.gov.ro/wp-content/uploads/sites/30/2026/03/Memoriu-general-PUG-COBIA.pdf",
         notes="needs check: the PUG names two sources — the commune's own 3 × 200 m boreholes (groundwater) "
               "and an adduction from Hulubești — and gives no share for either, so no kind reaches a known "
               "majority. The earlier pass had this row as `no source found`; the PUG sentence is a source "
               "but not a majority statement."),

    # ================= Ialomița: master plan "no system" sentences =================
    dict(lau_id="100923", documented=True, year="2023",
         ev="The county master plan's system sheet for Axintele states: «În prezent, comuna Axintele nu "
            "deține infrastructura de apă potabilă» — at present the commune has no drinking-water "
            "infrastructure. The proposed Axintele system would serve Axintele, Bărbătești and Horia.",
         src=IL, url=IL_URL,
         notes="Documented negative: the 2023 county master plan says the commune has no drinking-water "
               "infrastructure, so there is no public intake to name; the system it lists is a proposal."),
    dict(lau_id="180064", documented=True, year="2023",
         ev="The county master plan's system sheet for Bărbulești states: «În prezent, comuna Bărbulești nu "
            "deține infrastructura de apă potabilă» — at present the commune has no drinking-water "
            "infrastructure.",
         src=IL, url=IL_URL,
         notes="Documented negative: the 2023 county master plan says the commune has no drinking-water "
               "infrastructure. The commune's 2026 environmental file for the water and sewer networks "
               "confirms that the new network «nu va avea sursă de apă proprie» (will have no water source "
               "of its own) — djmil.anmap.gov.ro, «Realizare tetele edilitare (apă și canal)», read by OCR."),
    dict(lau_id="100754", documented=True, year="2023",
         ev="The county master plan's system sheet for Adâncata states: «În prezent, niciunul din cele "
            "două sate nu dețin infrastructura de apă potabilă. Sistemul de alimentare în derulare va "
            "deservi satul Adâncata» — neither of the two villages has drinking-water infrastructure; the "
            "system under construction will serve the village of Adâncata.",
         src=IL, url=IL_URL,
         notes="Documented negative: no drinking-water infrastructure in either village when the 2023 "
               "master plan was written; the network was under construction, so there was no existing "
               "public intake to name."),
    dict(lau_id="92872", documented=True, year="2023",
         ev="The county master plan's system sheet for Andrășești states: «În prezent, niciunul din cele "
            "două sate nu dețin infrastructura de apă potabilă. Sistemul de alimentare în derulare va "
            "deservi satul Andrășești» — neither village has drinking-water infrastructure; the system "
            "under construction will serve the village of Andrășești.",
         src=IL, url=IL_URL,
         notes="Documented negative: no drinking-water infrastructure in either village when the 2023 "
               "master plan was written; the network was under construction, so there was no existing "
               "public intake to name."),
    dict(lau_id="180000", documented=True, year="2023",
         ev="The county master plan's system sheet for Platonești states: «În prezent localitățile "
            "Platonești și Lăcusteni nu dispun de un sistem centralizat de alimentare cu apă» — neither "
            "village has a centralised water supply. The PNDL project under way («Înființare gospodărie "
            "de apă și rețea de distribuție sat Lăcusteni») comprises two 60 m boreholes.",
         src=IL, url=IL_URL,
         notes="Documented negative: no centralised system when the 2023 master plan was written. The "
               "Lăcusteni borehole project would make the commune groundwater once it is in service, but a "
               "project is not an existing source."),
    dict(lau_id="102641", documented=True, year="2023",
         ev="The county master plan's system sheet for Drăgoești states: «În prezent, satele din comuna "
            "Drăgoești nu dețin infrastructura de apă potabilă. Proiecte în derulare: - Nu există proiecte "
            "în derulare» — the villages of the commune have no drinking-water infrastructure and no "
            "project is under way.",
         src=IL, url=IL_URL,
         notes="Documented negative: the 2023 county master plan says the commune has no drinking-water "
               "infrastructure and no works under way, so there is no public intake to name."),
    dict(lau_id="100709", documented=True, year="2023",
         ev="The county master plan's system sheet for Ciocârlia states: «În prezent această comună nu "
            "dispune de sistem de alimentare cu apă potabilă și nici investiții în derulare (fază de "
            "proiectare și/sau execuție)» — the commune has no drinking-water system and no investment "
            "under way, neither in design nor in execution.",
         src=IL, url=IL_URL,
         notes="Documented negative: the 2023 county master plan says the commune has neither a system nor "
               "works under way, so there is no public intake to name."),
]


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    fields = list(rows[0].keys())
    index = {r["lau_id"]: r for r in rows}
    changed, skipped = [], []
    for spec in ROWS:
        r = index.get(spec["lau_id"])
        if r is None:
            skipped.append((spec["lau_id"], "no such lau_id"))
            continue
        if r["status"] == "found":
            skipped.append((r["municipality"], "already found"))
            continue
        if spec.get("documented"):
            r["status"] = "no source found"
            r["found_category"] = ""
            r["confidence"] = ""
            r["evidence"] = spec["ev"]
            r["source_name"] = spec["src"]
            r["source_url"] = spec["url"]
            r["year"] = spec["year"]
            r["notes"] = spec["notes"]
            changed.append(r["municipality"] + " (documented negative)")
            continue
        if spec.get("needs_check"):
            r["status"] = "needs check"
            r["found_category"] = ""
            r["confidence"] = ""
            r["evidence"] = spec["ev"]
            r["source_name"] = spec["src"]
            r["source_url"] = spec["url"]
            r["year"] = spec["year"]
            r["notes"] = spec["notes"]
            changed.append(r["municipality"] + " (needs check)")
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
        changed.append(r["municipality"])
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("changed:", len(changed))
    for c in changed:
        print("  ", c)
    print("skipped:", skipped)


if __name__ == "__main__":
    main()
