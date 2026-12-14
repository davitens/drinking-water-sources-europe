"""Fill Prahova rows of data/search/RO_RO31.csv from the sources listed in the README.

Re-run after editing ROWS.  Never overwrites an existing `found` row.
"""
import csv

PATH = "data/search/RO_RO31.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]

DSP = "Direcția de Sănătate Publică Prahova, Raportul județean al calității apei potabile"
U25 = "https://www.dspph.ro/wp-content/uploads/2026/06/Raport-jude_ean-calitate-apa-2025.docx"
U24 = "https://www.dspph.ro/wp-content/uploads/2025/04/Raport-judetean-calitate-apa-2024.pdf"
U23 = "https://www.dspph.ro/wp-content/uploads/2015/12/Raport-judetean-calitate-apa-2023-.pdf"
ANP = "Apa Nova Ploiești, «Producem apă potabilă» (Wayback capture of 2025-07-13)"
ANPU = ("http://web.archive.org/web/20250713212057/https://www.apanova-ploiesti.ro/"
        "despre-noi/cu-ce-ne-ocupam/producem-apa-potabila")
BAICOI = "Primăria Orașului Băicoi, Strategia de dezvoltare durabilă 2015-2020 (quoting PATJ Prahova)"
BAICOIU = "https://primariabaicoi.ro/wp-content/uploads/2026/08/strategia-orasului-Baicoi-1.pdf"
MP = "Master Plan județul Prahova (programul ISPA), Informații esențiale, 2008"
MPU = "https://cjph.ro/wp-content/uploads/2021/05/MASTER-PLAN-Descriere-generala.pdf"
CJ = "Consiliul Județean Prahova, Strategia de dezvoltare durabilă a județului Prahova 2021-2027"
CJU = "https://cjph.ro/wp-content/uploads/2025/12/SDD-Prahova-noi-2025.pdf"
WB = "water body and dam coordinates: " + CJU

# lau_id -> (category, confidence, evidence, source_name, source_url, year, notes, water_body, lat, lon)
ROWS = {}

def gw(lau, ev, notes, src=(DSP, U25, "2025"), conf="medium"):
    ROWS[lau] = ("Groundwater", conf, ev, src[0], src[1], src[2], notes, "", "", "")

def sw(lau, ev, notes, wb="", lat="", lon="", src=(DSP, U25, "2025"), conf="medium"):
    ROWS[lau] = ("Surface water", conf, ev, src[0], src[1], src[2], notes, wb, lat, lon)

# --- 2025 report: deep boreholes -------------------------------------------------
gw("131933", "The 2025 county report gives the source of the supply zone of Albești-Paleologu as "
   "«Sursa de apă: profunzime / foraj în sat Albești-Paleologu» (source: depth, borehole in Albești-Paleologu village).",
   "One supply zone, named after the commune; the report lists only zones that had a non-conformity in 2025.")
gw("132379", "Zone «ZAA-BOLD (sat Boldești)»: «Sursa de apă: profunzime / foraj în sat Boldești» "
   "(source: depth, borehole in Boldești village).",
   "One supply zone of the commune (Boldești-Grădiștea); report lists only zones with a non-conformity.")
gw("132459", "Zone «ZAA-CALU (sat Călugăreni)»: «profunzime / foraje în sat Valea-Scheilor» "
   "(source: depth, boreholes in Valea Scheilor, a village of the commune).",
   "Zone of Călugăreni commune; report lists only zones with a non-conformity.")
gw("132510", "Zones «ZAA-CEPTJ (Ceptura de Jos)» and «ZAA-CEPT (Rotari-Șoimești-Ceptura de Sus)» are both "
   "«profunzime / foraje» (depth, boreholes).",
   "Two zones, both boreholes (2025 report; the upper Ceptura zone also in the 2023 report).")
gw("132752", "Zone «ZAA-INOT (comuna Colceag)»: «profunzime / foraj în sat Inotești» "
   "(depth, borehole in Inotești village).",
   "Zone of Colceag commune; report lists only zones with a non-conformity.")
gw("133278", "Zone «ZAA-FINT (comuna Fântânele)»: «profunzime / foraje în sat Fântânele» "
   "(depth, boreholes in Fântânele village).", "Prahova commune (LAU 133278).")
gw("133394", "Zone «ZAA-FULG (comuna Fulga)»: «profunzime / foraje în sat Fulga de Sus» "
   "(depth, boreholes in Fulga de Sus).", "Report lists only zones with a non-conformity.")
gw("136269", "Zone «ZAA-VADU (comuna Vadu-Săpat)»: «profunzime / foraje în sat Fântânele» "
   "(depth, boreholes in Fântânele).", "Report lists only zones with a non-conformity.")
gw("135244", "Zones «ZAA-MIRE (Mireșu-Mare, Mireșu-Mic, Butuci)» and «ZAA-SANG (Sângeru, Tisa, Piatra Mică)»: "
   "both «profunzime / foraje» (boreholes).", "Two zones, both boreholes; report lists only zones with a non-conformity.")
gw("132271", "Zone «ZAA-BALT (Bălțești)»: «profunzime (foraje Bălțești)» (boreholes at Bălțești).",
   "Report lists only zones with a non-conformity.")
gw("133562", "Zone «ZAA-GON (Gornet)»: «profunzime (stația de apă Bălțești - foraje)» "
   "(boreholes of the Bălțești plant).", "Report lists only zones with a non-conformity.")
gw("132342", "Zone «ZAA-BERT (Bertea)»: «profunzime (puțuri forate în albia râului Bertea)» "
   "(drilled wells in the bed of the Bertea river).", "Wells in the river bed; the source calls them wells, not bank filtration.")
gw("134443", "Zone «ZAA-PODN (Podenii Noi)»: «profunzime (foraje Sfăcar)» (Sfăcar boreholes).",
   "Report lists only zones with a non-conformity.")
gw("135949", "Zones «ZAA-Valea Călugărească» (station Rachieri) and «ZAA-Valea Călugărească sat Pantazi»: "
   "both «profunzime» (boreholes).", "Two zones, both boreholes.")
gw("130785", "Zones «ZAA-Bucov Cartier 1 Mai» and «ZAA-Bucov Cartier Ricu»: both «profunzime – rețea» "
   "(groundwater) in the 2025 report; the 2023 report also has «Bucov sat Pleașa» as depth.",
   "Three zones, all groundwater.")
gw("130892", "Zones «ZAA-Târgșoru Vechi sat Stăncești» and «ZAA-Târgșoru Vechi Parc Industrial Strejnicu»: "
   "both «profunzime»; the 2023 report also lists Stăncești, Târgșoru Vechi and Strejnic as depth.",
   "All zones named for the commune are groundwater.")
gw("132486", "Zones «ZAA-CARB (Cărbunești)», «ZAA-SCM (Seciu Mic)» and «ZAA-GOGE (Gogeasca)»: all "
   "«profunzime (foraje Cărbunești)» (Cărbunești boreholes).", "Three zones, all boreholes.")
gw("135164", "Zones «ZAA-SCO (Scorțeni)» (four reports) and «ZAA-MIS (Mislea)»: «profunzime (foraj Scorțeni / foraj Mislea)»; "
   "the 2023 report also has «Bordenii Mari» as depth.", "All named zones of the commune are boreholes.")
gw("134050", "Zones «ZAA-Măgureni»: «profunzime (front de captare Măgureni)» (Măgureni well field).",
   "Report lists only zones with a non-conformity.")
gw("133161", "Zones «ZAA-Filipeștii de Pădure (rețea and ieșire stație)»: «profunzime (front de captare Măgureni)» "
   "(Măgureni well field).", "Report lists only zones with a non-conformity.")
gw("132226", "Zone «ZAA-Balta Doamnei»: «profunzime – stația de apă Balta Doamnei» (groundwater).",
   "Report lists only zones with a non-conformity.")
gw("132681", "Zone «ZAP Ciorani»: «profunzime – stația de apă Ciorani» (groundwater).", "")
gw("133018", "Zones «ZAP Drăgănești sat Draganesti», «sat Cornu de Jos» and «sat Băirătaru»: all «profunzime» "
   "(boreholes).", "Three zones of the commune, all groundwater.")
gw("133090", "Zones «ZAP Dumbrava sat Dumbrava», «sat Ciupelnița» and «sat Zănoaga»: all «profunzime» "
   "(boreholes).", "Three zones of the commune, all groundwater.")
gw("133429", "Zone «ZAP Gherghița»: «profunzime – stația de apă Gherghița» (groundwater).", "")
gw("134194", "Zone «ZAP Mănești»: «profunzime – stația de apă Mănești» (groundwater).", "")
gw("136250", "Zones «ZAP Olari sat Olari» and «Olarii Vechi»: both «profunzime» (boreholes).",
   "Two zones of the commune, both groundwater.")
gw("134559", "Zones «Poienarii Burchii», «Poienarii Rali» and «Ologeni»: all «profunzime» (boreholes).",
   "Three zones of the commune, all groundwater.")
gw("134390", "Zone «ZAP Plopu sat Plopu»: «profunzime – stația de apă Nisipoasa Plopu»; «sat Gâlmeia»: «profunzime – rețea».",
   "Two zones of the commune, both groundwater.")
gw("134942", "Zone «ZAP Puchenii Mari»: «profunzime – stația de apă Puchenii Mari» (groundwater).", "")
gw("135146", "Zone «ZAP Sălciile»: «profunzime – stația de apă Sălciile» (groundwater).", "")
gw("135431", "Zone «ZAP Șirna»: «profunzime – stația de apă Șirna» (groundwater).", "")
gw("132075", "Zone «ZAP Ariceștii Rahtivani sat Buda»: «profunzime – stația de apă Buda»; the commune's other zone, "
   "«Buda»/«Strejnic» in 2023, is also depth.", "Report lists only zones with a non-conformity.")
gw("136241", "Zone «ZAP Cocorăștii Colt»: «profunzime – stația de apă Cocorăștii Colt» (groundwater).", "")
gw("132716", "Zone «ZAP Cocorăștii Mislii»: «profunzime – stația de apă Cocorăștii Mislii» (groundwater).", "")
gw("133508", "Zone «ZAP Gorgota»: «profunzime – stația de apă Gorgota» (groundwater).", "")
gw("135850", "Zone «ZAP Tinosu»: «profunzime – stația de apă Tinosu» (groundwater).", "")
gw("131069", "The Băicoi strategy quotes the county plan for each town: «Orașul Boldești–Scăieni: Sursa de apă este "
   "subterană, captarea Recea – Lipănești și are 4 puțuri forate» (the source of water is underground: the Recea–Lipănești "
   "intake with 4 drilled wells).",
   "Town-level statement quoted from PATJ Prahova; 2025 county report also lists the Seciu zone as boreholes.",
   src=(BAICOI, BAICOIU, "2015"), conf="high")

# --- 2025/2024 report: surface water ---------------------------------------------
MNP = "Teleajen (Măneciu reservoir)"
MNLAT, MNLON = "45.3167", "25.9833"
TNOTE = ("Water body: the Măneciu dam on the Teleajen; dam coordinates " + MNLAT + " N " + MNLON +
         " E, both from the county strategy 2021-2027. " + WB)
sw("133330", "Zone «ZAP Florești (ZAA-FLO)»: «Sursa de apă: suprafață (priză râu Doftana-Paltinu)» "
   "(surface water, intake on the Doftana at Paltinu).", "Report lists only zones with a non-conformity.",
   wb="Doftana (Paltinu intake)")
sw("131988", "Zone «ZAP Aluniș (ZAA-ALU)»: «Sursa de apă: suprafață (stația de apă Paltinu)» "
   "(surface water, Paltinu water plant).",
   "Served from the Paltinu surface plant; the plant takes water from the Paltinu reservoir on the Doftana, "
   "but this row's source names only the plant, so no water body is written.")
for lau, zone in [("135315", "ZAA-STAR (Starchiojd)"), ("132574", "ZAA-CER (Cerașu)"),
                  ("136278", "ZAA-BATR (Bătrâni)")]:
    sw(lau, "Zone «" + zone + "»: «Sursa de apă: suprafață (stația de apă Măneciu)» "
       "(surface water from the Măneciu water plant).",
       "Served from the Măneciu surface plant. " + TNOTE, wb=MNP, lat=MNLAT, lon=MNLON)
sw("135404", "Zone «ZAA-SURANI»: «Sursa de apă: suprafață (stația de apă Vălenii de Munte)» "
   "(surface water from the Vălenii de Munte plant).",
   "Served from the Teleajen surface system. " + TNOTE, wb=MNP, lat=MNLAT, lon=MNLON)
sw("135618", "Zone «ZAA-STEF (Ștefești)»: «Sursa de apă: suprafață (stația Ștefești)» "
   "(surface water, Ștefești plant).",
   "The plant treats water from the Vărbilău intake «Vulpea», named in the county strategy; the report names only the plant.")
sw("131577", "Zones «SCEN (Slănic Centru)», «SGRO (Slănic Groșani)» and «SPRA (Slănic Prăjani)»: all "
   "«suprafață» (surface water).", "Three zones, all surface water; 2023 report.",
   src=(DSP, U23, "2023"))
sw("131817", "Zones «VMC (Vălenii de Munte Centru)» and «VCT (Vălenii de Munte Cismași-Traiștari)»: both "
   "«suprafață» (surface water).", "Two zones, both surface water; 2023 report. " + TNOTE,
   wb=MNP, lat=MNLAT, lon=MNLON, src=(DSP, U23, "2023"))
sw("135789", "Zone «Telega (ZAA-Șoseaua Nouă)»: «Sursa de apă: suprafață» (surface water).",
   "2023 report.", src=(DSP, U23, "2023"))
sw("134648", "Zone «POS (Posești)»: «Sursa de apă: suprafață» (surface water).", "2023 report.",
   src=(DSP, U23, "2023"))
sw("131256", "Zone «Câmpina (ZAA-CAMV)»: «Sursa de apă: suprafață (priză râu Doftana)» "
   "(surface water, intake on the Doftana river).", "2024 report; the 2023 report also gives surface.",
   wb="Doftana", src=(DSP, U24, "2024"))
sw("131835", "Zone «GUVI (Gura Vitioarei)»: «Sursa de apă: suprafață/adâncime: suprafață» (surface water).",
   "2024 report.", src=(DSP, U24, "2024"))
sw("131461", "Zone «Dumbrăvești»: «Sursa de apă: suprafață» (surface water).", "2024 report.",
   src=(DSP, U24, "2024"))
sw("135501", "Zone «SOIM (Șoimari)»: «Sursa de apă: suprafață (stația de apă Vălenii de Munte)» "
   "(surface water from the Vălenii de Munte plant).", "2024 report. " + TNOTE,
   wb=MNP, lat=MNLAT, lon=MNLON, src=(DSP, U24, "2024"))
sw("132137", "Zone «ARIZ (Ariceștii Zeletin)»: «Sursa de apă: suprafață (stația de apă Văleni)» "
   "(surface water from the Vălenii de Munte plant).", "2024 report. " + TNOTE,
   wb=MNP, lat=MNLAT, lon=MNLON, src=(DSP, U24, "2024"))
sw("130712", "Zone «ZAA-Brazi»: «Sursa de apă: suprafață – rețea» (surface water). "
   "The 2023 report gives the same for «Brazi – ZAA-BRA».", "Report lists only zones with a non-conformity.")
sw("130614", "Zone «Berceni – ZAA- Moara Nouă»: «Sursa de apă: suprafață» (surface water).",
   "2024 report; a single zone named for the commune.", src=(DSP, U24, "2024"))
sw("132841", "Zone «Cosminele sat Cosmina de Sus – ZAA- Cosmina de Sus»: «Sursa de apă: suprafață» (surface water).",
   "2024 report; village zone of the commune.", src=(DSP, U24, "2024"))

# --- Mixed / needs check ---------------------------------------------------------
ROWS["132896"] = ("Mixed", "medium",
    "Four zones of Drajna commune are «mixtă (stația de apă Măneciu amestec cu izvor captat)» (Măneciu surface water "
    "mixed with a captured spring) — Ogretin, Drajna de Sus, Poiana Mierlei and Cătunu — and one, Drajna de Jos, is "
    "«suprafață (stația Măneciu)».", DSP, U25, "2025",
    "The source itself calls four of the five zones mixed; no share is given, so the county's own category is used.",
    "", "", "")
ROWS["136107"] = ("Mixed", "low",
    "Zone «Valea Doftanei zaa traistieni 2»: «Sursa de apă: suprafață/adâncime: mixtă» (mixed).",
    DSP, U23, "2023", "One zone of the commune, described as mixed by the report; other zones are not described.",
    "", "", "")
ROWS["130981"] = ("", "", "The county plan, quoted in the Băicoi strategy, gives «Orașul Băicoi: Sursa de apă ac. Paltinu "
    "și captările subterane PETROSERV» (the Paltinu reservoir and the Petroserv underground intakes) — one surface and "
    "one groundwater source with no share; the 2024 county report separately gives the Băicoi-Tufeni zone as a borehole.",
    BAICOI, BAICOIU, "2015", "needs check: two kinds named, no share and no statement which is the main one.", "", "", "")
ROWS["135226"] = ("", "", "The 2025 county report gives «Secaria: suprafață (priză pârâu Valea Mierlelor)» (surface, "
    "Valea Mierlelor stream intake) while the 2024 report gives the same zone as «profunzime» (groundwater).",
    DSP, U25, "2025", "needs check: the two county reports contradict each other on this zone.", "", "", "")
ROWS["130678"] = ("", "", "The commune has a groundwater zone («Blejoi»: «profunzime – stația de apă GES Blejoi») and "
    "surface zones («Cartier Albert» in 2024, «sat Ploieștiori» in 2023: «suprafață»), with no share.",
    DSP, U25, "2025", "needs check: both kinds serve the commune and no source gives the majority.", "", "", "")
ROWS["133795"] = ("", "", "Zone «CERN (Cernești)» is «suprafață (stația de apă Măneciu)» in the 2025 report, but zone "
    "«HOM (Homorâciu)», another village of the commune, is «profunzime» in the 2023 report.",
    DSP, U25, "2025", "needs check: two kinds, no share.", "", "", "")
ROWS["134096"] = ("", "", "Zone «CHS (Cheia)» is «profunzime» (2023 report) while the commune's other localities are "
    "served from the Măneciu surface plant (the 2025 report gives Starchiojd and Cerașu, neighbouring communes, as "
    "«suprafață (stația Măneciu)»).", DSP, U23, "2023",
    "needs check: the commune has both a groundwater zone and surface supply, no share.", "", "", "")

# --- operator / master-plan statements -------------------------------------------
ROWS["130534"] = ("Groundwater", "high",
    "The operator states: «Sursele subterane au trei fronturi de captare cu un total de 40 de foraje ... Prin "
    "intermediul acestor surse, oferim apă potabilă pentru aproximativ 85% din populația orașului» and «Sursa de "
    "suprafață ... nodul hidrotehnic Movila Vulpii ... aproximativ 15% din populația municipiului» (three well fields "
    "with 40 boreholes supply about 85% of the city; the Movila Vulpii surface intake about 15%).",
    ANP, ANPU, "2025",
    "Operator statement for its whole service area (the city). The live page answers a Cloudflare challenge to "
    "non-browser clients; quoted from the Wayback capture of 2025-07-13. A 2008 county master plan still called "
    "Paltinu/Măneciu the city's most important sources; the operator's current figures are used.",
    "", "", "")
ROWS["131443"] = ("Surface water", "medium",
    "The Băicoi strategy quotes the county plan: «Orașul Plopeni: Sursa de apă este sistemul hidrotehnic Măneciu – "
    "Vălenii de Munte» (the source is the Măneciu–Vălenii de Munte hydrotechnical system).",
    BAICOI, BAICOIU, "2015",
    "Town-level statement quoted from PATJ Prahova; the system is the Teleajen reservoirs system. " + TNOTE,
    MNP, MNLAT, MNLON)
ROWS["131407"] = ("Groundwater", "low",
    "The county master plan states: «sistemul de captare din foraje zona Bălțești furnizează necesarul de apă pentru "
    "orașele Mizil și Urlați» (the Băltești borehole field supplies the water needs of Mizil and Urlați).",
    MP, MPU, "2008",
    "utility-level: a 2008 county master-plan statement for the Băltești well field; the 2025 county report still "
    "gives the neighbouring Gornet zone as «stația Bălțești - foraje». The field may since have been supplemented.",
    "", "", "")
ROWS["131620"] = ROWS["131407"]

# --- Curtea de Argeș and the communes of its water zone --------------------------
SIDU = "Primăria Municipiului Curtea de Argeș, Strategia integrată de dezvoltare urbană (2023)"
SIDUU = ("https://www.primariacurteadearges.ro/dm_ag_curteadearges/portalcda.nsf/AllByUNID/"
         "B03D55DC47BB7D5BC2258A310028B728/%24FILE/SIDU%20Curtea%20de%20Arges_actualizata%20-august%202023.pdf")
CDAWB = "Argeș (Căpățâneni canal, Cerbureni reservoir)"
ROWS["13622"] = ("Surface water", "high",
    "The strategy lists the town's sources: «Captarea Oești (1982) asigură un debit zilnic maxim de 250 l/s, fiind "
    "amplasată în canalul de fugă al CHE Căpățâneni» and «Captarea Cerbureni (1970) ... este în prezent nefuncțională "
    "din cauza colmatării» (the Oești intake, in the tailrace canal of the Căpățâneni hydro plant, is the working "
    "source; the Cerbureni reservoir intake is silted up), water treated at the Cerbureni plant on the Argeș.",
    SIDU, SIDUU, "2023",
    "Both intakes are surface water of the Argeș; the Cerbureni reservoir intake is out of service, so the Oești "
    "canal supplies the town. Resolves the earlier 'needs check'.", CDAWB, "", "")
ZONE = ("The strategy states that «Zona de alimentare cu apă Curtea de Argeș include localitățile Curtea de Argeș, "
        "Băiculești, Albeștii de Argeș» (the Curtea de Argeș water zone includes the communes of Băiculești and "
        "Albeștii de Argeș), supplied from the Oești intake on the Căpățâneni canal / the Cerbureni reservoir.")
for lau in ["14165", "13819", "19695", "19631"]:
    ROWS[lau] = ("Surface water", "low", ZONE, SIDU, SIDUU, "2023",
                 "utility-level: the commune is named as part of the Curtea de Argeș water zone, whose source is "
                 "surface water; no commune-specific intake is given.", CDAWB, "", "")


def main():
    with open(PATH, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        fields = rows[0].keys()
    for r in rows:
        for c in COLS:
            r.setdefault(c, "")
        lau = r["lau_id"]
        if lau not in ROWS:
            continue
        if r["status"] == "found":
            continue
        (cat, conf, ev, sn, su, yr, notes, wb, lat, lon) = ROWS[lau]
        r["found_category"] = cat
        r["confidence"] = conf
        r["evidence"] = ev
        r["source_name"] = sn
        r["source_url"] = su
        r["year"] = yr
        r["notes"] = notes
        r["water_body"] = wb
        r["water_body_lat"] = lat
        r["water_body_lon"] = lon
        r["status"] = "found" if cat else "needs check"
    with open(PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print("written", len(rows))


if __name__ == "__main__":
    main()
