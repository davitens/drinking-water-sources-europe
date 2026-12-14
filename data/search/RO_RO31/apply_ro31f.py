"""Fifth follow-up pass (ro31f): add rows from ANMAP/DJM environmental files.

Each entry is keyed by lau_id and never overwrites an existing `found` row.
Run: python3 data/search/RO_RO31/apply_ro31f.py
"""
import csv
import sys

CSV = "data/search/RO_RO31.csv"

ROWS = [
    # ---------------- Teleorman (DJM Teleorman files) ----------------
    dict(lau_id="154013", cat="Groundwater", conf="high", year="2026",
         ev="The commune's own water project describes the existing system: «The existing water supply system is made up of: water source – groundwater from the Frătești strata, captured by two drilled wells, H = 80 m each».",
         src="Direcția Județeană de Mediu Teleorman (ANMAP), «DEI – Comuna Scrioaștea, extindere rețea de alimentare cu apă» (2026)",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/05/79-DEI-Com-Scrioastea_15.05.2026.pdf",
         notes="Two 80 m boreholes in the Frătești aquifer for the three villages; project documentation filed with APM Teleorman. Boreholes = Groundwater."),
    dict(lau_id="152500", cat="Groundwater", conf="high", year="2026",
         ev="The environmental permit of the commune's water service states: «The drinking-water source is the deep aquifer, through 3 boreholes, each 45 m deep, which capture the aquifer of the deep groundwater body ROAG12».",
         src="Direcția Județeană de Mediu Teleorman (ANMAP), environmental permit (autorizație de mediu) of the Cervenia public water service, 2026",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/10/101-AM-SPAC-CERVENIA_01.10.2026.pdf",
         notes="Permit for CAEN 3600 (capture, treatment, distribution) of the commune's Serviciul Public de Alimentare cu Apă și Canalizare; the three boreholes are in the north-east of Cervenia village. Boreholes = Groundwater."),
    dict(lau_id="153400", cat="Groundwater", conf="medium", year="2026",
         ev="The commune's PUG states: «The water supply of Năsturelu commune is exclusively from the phreatic layer, the water being pumped into the locality's distribution network», and §2.9.1 adds that drinking water is taken «from wells and springs in the phreatic layer».",
         src="Comuna Năsturelu, «Memoriu general PUG» (2026), filed with APM Teleorman",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/09/Nasturelu_02_Memoriu_general_2026.pdf",
         notes="The PUG also says the commune had no centralised network when it was written and that households use dug wells/springs; the statements agree that the source is the phreatic aquifer. Shallow wells = Groundwater."),
    dict(lau_id="152564", cat="Groundwater", conf="high", year="2026",
         ev="The environmental permit of the commune's water service lists its installations: «Water source: 3 drilled wells, H = 70 m», each yielding 1.5–1.8 l/s.",
         src="Direcția Județeană de Mediu Teleorman (ANMAP), «AM – Comuna Conțești» (2026), permit for CAEN 3600",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/08/78-AM-Com-Contesti_03.08.2026_3600.pdf",
         notes="Permit describes capture, treatment and distribution of drinking water for the commune (three 70 m boreholes F1–F3). Boreholes = Groundwater."),
    dict(lau_id="154790", cat="Groundwater", conf="high", year="2025",
         ev="The environmental permit of the Troianul water service states: «Water source – underground capture through 2 drilled wells; technical characteristics: depth 52 m» (F1 4.4 l/s, F2 4.6 l/s).",
         src="Direcția Județeană de Mediu Teleorman (ANMAP), «AM – Serviciul de Alimentare cu Apă și Canalizare Troianul» (2025)",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2025/09/125-AM-Serv-Apa-Canal-Troianul_05.08.2025.pdf",
         notes="Permit for CAEN 3600 (capture, treatment, distribution) of the commune's water service. Two 52 m boreholes = Groundwater."),
    dict(lau_id="155154", cat="Groundwater", conf="high", year="2026",
         ev="The commune's project documentation states: «Water source – underground, deep aquifers, water body code IX-1.30 … The capture: there is a capture front made up of four deep drilled wells (two of which are in conservation)».",
         src="Comuna Uda-Clocociov, «Memoriu de prezentare» for the water and sewerage project, filed with APM Teleorman (2026)",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/08/rev_memoriu_-Uda-Clocociov-.pdf",
         notes="The memoriu quotes the water-management authorisation no. 019/24.03.2022 of the Argeș-Vedea basin administration for the commune's centralised supply. Deep boreholes = Groundwater."),
    dict(lau_id="153829", cat="Groundwater", conf="medium", year="2026",
         ev="The project for extending the commune's distribution network states: «The water source will be ensured from the existing drain», with a booster station on the route.",
         src="Direcția Județeană de Mediu Teleorman (ANMAP), «DEI – Comuna Putineiu, extindere rețea de alimentare cu apă» (2026)",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/09/152-DEI-Com-Putineiu_03.09.2026.pdf",
         notes="The commune's supply comes from a horizontal drain (dren); the document does not give its depth or yield. Drains = Groundwater."),
    dict(lau_id="152662", cat="Groundwater", conf="medium", year="2026",
         ev="The project documentation for the commune states: «the works proposed for modernising the drinking-water supply system consist in: extending the groundwater capture by building two new drains».",
         src="Direcția Județeană de Mediu Teleorman (ANMAP), «DEI – Comuna Crângu, modernizare sistem de alimentare cu apă potabilă» (2026)",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/08/DEI-Crangu-8375_07.08.2026.pdf",
         notes="Replaces an earlier documented negative (the 2010 county master plan had no data for Crângu). Drains on a groundwater capture = Groundwater."),
    dict(lau_id="154282", cat="Groundwater", conf="high", year="2025",
         ev="The commune's PUG, quoting the Argeș-Vedea water-management authorisation no. 25/14.08.2024, states: «The water source is the deep underground, groundwater body ROAG 12 – East of the Wallachian depression», and lists the three boreholes P1–P3 (H = 50 m) with their coordinates.",
         src="Comuna Siliștea-Gumești, «Plan urbanistic general – Memoriu general» (2025), filed with APM Teleorman",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2025/11/20250901-Memoriu-SILISTEA-GUMESTI.pdf",
         notes="Three 50 m boreholes with the sanitary protection zone. Boreholes = Groundwater."),
    dict(lau_id="154996", cat="Groundwater", conf="medium", year="2026",
         ev="The commune's PUG states that «the inhabitants of the two villages, Nenciulești and Păru Rotund, are supplied with drinking water in the traditional system, by the individual and unorganised capture of shallow groundwater (the phreatic aquifer) through wells/dig wells», and that the 2022 project «Înființare sistem integrat de alimentare cu apă» provides an underground capture of «two boreholes, each 55 m deep».",
         src="Comuna Nenciulești, «Memoriu PUG» (2026), filed with APM Teleorman",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/09/2026_Memoriu-PUG-NENCIULESTI_OGA.pdf",
         notes="Source is groundwater both before (household wells in the phreatic layer) and after the 2022 project (two 55 m boreholes). The PUG calls the network a project, so the served share is not stated."),
    dict(lau_id="152797", cat="Groundwater", conf="high", year="2026",
         ev="The project documentation states: «The existing system in Drăcșenei includes two deep boreholes of about 70 m, an intake main of PEHD De110 mm, a 250 m³ elevated metal tank, a chlorination station and a pumping station», and «the investment does not involve a new water capture».",
         src="Comuna Drăcșenei, «Memoriu de prezentare, anexa 5E» for the water-supply extension, filed with APM Teleorman (2026)",
         url="https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2026/09/Memoriu_de_prezentare_Dracsenei_Anexa_5E_REFACUT.pdf",
         notes="Two ~70 m boreholes supply the commune; the 2026 project only extends distribution. Boreholes = Groundwater."),

    # ---------------- Argeș (DJM Argeș files) ----------------
    dict(lau_id="17771", cat="Groundwater", conf="high", year="2026",
         ev="The commune's project inventory lists its four supply systems: «The public water supply system of Nucșoara commune is divided into 4 systems: system I – Nucșoara, the water demand is ensured from the phreatic groundwater … the capture is the Plaiul Strungii intake»; system II (Sboghițești) «the water source is also the Plaiul Strungii intake»; system III (Gruiu) «from the phreatic groundwater … through 2 springs in Gruiu village, Izlaz area»; system IV (Slatina) «through 2 springs with their own capture chambers».",
         src="Comuna Nucșoara, «Memoriu de prezentare» for the water-system project (2026), filed with APM Argeș",
         url="https://djmag.anmap.gov.ro/wp-content/uploads/sites/13/2026/07/Memoriu-de-prezentare-L292__Nucsoara.pdf",
         notes="Resolves a needs-check row: all four systems draw on the phreatic aquifer (one capture and four springs). Springs count as Groundwater."),

    dict(lau_id="14085", needs_check=True, year="2025",
         ev="The commune's project states: «The water supply of Băbana commune is ensured from three boreholes and from the water delivered by S.C. APA-CANAL 2000 S.A. Pitești», and that parts of Băbana village often have insufficient flow.",
         src="Comuna Băbana, «Memoriu de prezentare – foraj alimentare cu apă» (2025), filed with APM Argeș",
         url="https://djmag.anmap.gov.ro/wp-content/uploads/sites/13/2025/11/Memoriu-UAT-BABANA.pdf",
         notes="Needs check: the commune is fed by three own boreholes (groundwater) and by purchased water from APA CANAL 2000, whose source for this delivery is not stated, so no kind reaches a known majority."),
    # ---------------- Călărași (DJM Călărași files) ----------------
    dict(lau_id="94312", cat="Groundwater", conf="high", year="2026",
         ev="The commune's water project describes the existing system: «The raw-water source for the water supply of Roșeți commune is the deep aquifer (10 boreholes)», listing boreholes F2–F11 with their flows and coordinates.",
         src="Comuna Roșeți, «Memoriu 5E – extindere rețea de alimentare cu apă» (2026), filed with APM Călărași",
         url="https://djmcl.anmap.gov.ro/wp-content/uploads/sites/25/2026/03/MEMORIU-5E-COMUNA-ROSETI-EXTINDERE-RETEA-DE-ALIMENTARE-CU-APA.pdf",
         notes="The existing system serves 6,520 inhabitants from ten boreholes. Boreholes = Groundwater."),
    dict(lau_id="94731", cat="Groundwater", conf="high", year="2026",
         ev="The commune's project, quoting water-management authorisation no. 26/17.03.2026, describes the existing system: «The capture – made up of 2 boreholes 80 m deep (borehole F1 in the waterworks yard, F2 in the Floroaica forest about 200 m away), equipped with submersible pumps of 2.5 l/s».",
         src="Comuna Vâlcelele, «Memoriu 5E – extindere sistem de canalizare» (2026), filed with APM Călărași",
         url="https://djmcl.anmap.gov.ro/wp-content/uploads/sites/25/2026/11/MEMORIU-5E-COMUNA-VALCELELE-EXTINDERE-SISTEM-DE-CANALIZARE.pdf",
         notes="The centralised system serves 1,723 inhabitants; the same document describes the new well of the PNDL «Anghel Saligny» extension. Boreholes = Groundwater."),
    dict(lau_id="105712", cat="Groundwater", conf="high", year="2026",
         ev="The commune's project describes all three village systems: «The water supply system of Siliștea village comprises three deep drilled wells», «the capture is represented by three deep drilled wells» (95 m and 100 m), and «the water supply system of Valea Argovei and Vlădiceasca villages comprises three deep drilled wells».",
         src="Comuna Valea Argovei, «Memoriu de prezentare – înființare rețea de apă uzată în satul Siliștea» (2026), filed with APM Călărași",
         url="https://djmcl.anmap.gov.ro/wp-content/uploads/sites/25/2026/05/MEMORIU-5E-COMUNA-VALEA-ARGOVEI-INFIINTARE-RETEA-DE-APA-UZATA-IN-SATUL-SILISTEA.pdf",
         notes="Every village of the commune (Siliștea, Valea Argovei, Vlădiceasca) is supplied from its own deep-borehole field. Boreholes = Groundwater."),
    dict(lau_id="105605", cat="Groundwater", conf="medium", year="2025",
         ev="The project for modernising the commune's system states: «The solution proposed for extending the water supply system in Ulmeni commune is the construction of a drilled well 80 m deep for capturing groundwater, equipped with a submersible pump (Q = 3.2 l/s)», with the intake main to waterworks no. 1.",
         src="Comuna Ulmeni, «Memoriu 5E – extindere și modernizarea sistemului de alimentare cu apă» (D.T.A.C., 2025), filed with APM Călărași",
         url="https://djmcl.anmap.gov.ro/wp-content/uploads/sites/25/2025/09/MEMORIU-5E-COMUNA-ULMENI-EXTIDERE-SI-MODERNIZAREA-SISTEM-ALIMENTARE-CU-APA.pdf",
         notes="The document describes the new 80 m borehole of the extension, not an inventory of the existing intakes; the existing system is also fed from wells. Boreholes = Groundwater."),
    dict(lau_id="100638", cat="Groundwater", conf="medium", year="2025",
         ev="The commune's project is titled «Supplementing the water demand from its own underground source – construction of a drilled well»; it states that the council decided «to execute a borehole for the exploration/exploitation of deep groundwater» and that a well about 80 m deep «will supply the water and sewerage network already built».",
         src="Comuna Mitreni, «Memoriu 5E – suplimentarea necesarului de apă» (2025), filed with APM Călărași",
         url="https://djmcl.anmap.gov.ro/wp-content/uploads/sites/25/2025/09/MEMORIU-5E-COMUNA-MITRENI-SUPLIMENTARE-NECESAR-DE-APA.pdf",
         notes="The commune's network is fed from its own underground source, supplemented by a new ~80 m borehole. Boreholes = Groundwater."),

    # ---------------- Dâmbovița (DJM Dâmbovița files) ----------------
    dict(lau_id="67014", cat="Groundwater", conf="high", year="2026",
         ev="The operator's project states: «The existing water supply system of Cornești is made up of: 1. The water source. The source entered RAJA Constanța's records with 3 drilled wells 150 m deep and one drilled well 100 m deep. At present, for objective reasons (silting), 2 wells (P3 and P4) are exploited in the source».",
         src="S.C. RAJA S.A. (Constanța), «Memoriu de prezentare – realizare și echipare foraj în sursa de apă Cornești» (2026), filed with APM Dâmbovița",
         url="https://djmdb.anmap.gov.ro/wp-content/uploads/sites/30/2026/09/02_Memoriu-de-prezentare-Cornesti.pdf",
         notes="Operating company RAJA for the commune's source; a new 160 m borehole is proposed to bring the source to 10.8 l/s. Resolves a commune the 2017 ADI plan listed only as «foraje în derulare». Boreholes = Groundwater."),

    # ---------------- Giurgiu (DJM Giurgiu files) ----------------
    dict(lau_id="105623", cat="Groundwater", conf="high", year="2025",
         ev="The commune's PUG environmental report states: «The water source of Ulmi commune (8 villages) is the Ulmi underground capture front (6 boreholes, each 185 m deep and an estimated flow of 3.7 l/s)».",
         src="Comuna Ulmi, «Raport de mediu PUG» (2025), filed with APM Giurgiu",
         url="https://djmgr.anmap.gov.ro/wp-content/uploads/sites/36/2025/11/RAPORT-DE-MEDIU-PUG-Ulmi-GR.pdf",
         notes="The same PUG says the centralised system had been built (2015–2018) but not yet commissioned when the report was written; the source of the commune's system is the six-borehole field. Boreholes = Groundwater."),
    dict(lau_id="101163", cat="Groundwater", conf="high", year="2026",
         ev="The project documentation describes the existing system: «Water source: water captured from underground through 4 boreholes of depths between 150 and 180 m».",
         src="Comuna Bolintin-Deal, «Memoriu – extindere rețea apă-canal» (2026), filed with APM Giurgiu",
         url="https://djmgr.anmap.gov.ro/wp-content/uploads/sites/36/2026/03/memoriu-Extindere-retea-apa-canal-Bolintin-Deal.pdf",
         notes="The commune's system, built for the Bolintin-Deal locality; the boreholes are 150–180 m deep. Boreholes = Groundwater."),
    dict(lau_id="101001", cat="Groundwater", conf="medium", year="2026",
         ev="The commune's PUG states that «the water supply is made from own sources (drilled wells), many households still using wells for water: in 2011 only 40% of households had running water from own sources».",
         src="Comuna Băneasa, «Raport de mediu PUG» (2026), filed with APM Giurgiu",
         url="https://djmgr.anmap.gov.ro/wp-content/uploads/sites/36/2026/01/RM-PUG-baneasa-final.pdf",
         notes="The PUG describes household drilled wells and dug wells rather than a centralised system; the 40% figure is the PUG's own 2011 figure. Wells = Groundwater."),
    dict(lau_id="104118", cat="Groundwater", conf="high", year="2026",
         ev="The memoriu for the commune's water system states: «the water capture, made from an underground source through 4 boreholes, 75 m deep; the distance between boreholes is 200 m; the total flow of the boreholes is 12 l/s».",
         src="Comuna Mihai Bravu, «Memoriu de prezentare – sistem de alimentare cu apă» (2026), filed with APM Giurgiu",
         url="https://djmgr.anmap.gov.ro/wp-content/uploads/sites/36/2026/02/Memoriu-de-prezentare-Mihai-Bravu-alimentare-cu-apa.pdf",
         notes="Four 75 m boreholes, 12 l/s in total; the commune's sewerage memoriu describes the same plant as «three drilled wells 75 m deep», so the number of wells differs between the two documents. Boreholes = Groundwater."),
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
    print("changed:", len(changed), changed)
    print("skipped:", skipped)


if __name__ == "__main__":
    main()
