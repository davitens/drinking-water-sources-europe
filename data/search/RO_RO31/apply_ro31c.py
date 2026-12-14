#!/usr/bin/env python3
"""Third pass (search/ro-ro31c): add sourced rows for Sud-Muntenia.

Never overwrites a row whose status is already `found`; every other row it
touches is replaced. Run from the repository root:

    python data/search/RO_RO31/apply_ro31c.py

Sources (all opened by hand, see data/search/RO/leads.md):
  PH  = DSP Prahova, "Macheta raportare ZAP mari 2019" (xlsx, per large zone:
        localities, operator and the raw-water source of the zone).
  TR  = S.C. APA SERV S.A., "Raport privind impactul asupra mediului" for the
        Teleorman regional water project, 2024 (per county system: source and
        the localities each system serves).
  IL  = Consiliul Judetean Ialomita, "Actualizarea Master Planului - Extinderea
        si Reabilitarea Sistemelor de Apa si Apa Uzata in judetul Ialomita",
        2023-2052 (one sheet per system with a "Surse" paragraph).
  CL  = Primaria Oltenita, "Studiu de fezabilitate - proiectul regional de
        dezvoltare a infrastructurii de apa si apa uzata", 2022 (per locality:
        "Captarea apei").
  GR  = S.C. APA SERVICE S.A. Giurgiu, "Master Plan revizuit pentru
        infrastructura de apa si canalizare in judetul Giurgiu", cap. 2
        (per locality: "Captarea").
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CSV = BASE / "RO_RO31.csv"

PH = ("Direcția de Sănătate Publică Prahova, «Macheta raportare ZAP mari 2019» "
      "(per-zone localities, operator and raw-water source)")
PH_URL = "https://www.dspph.ro/wp-content/uploads/2015/12/PRAHOVA-MACHETA-2019-ZAP-Mari.xlsx"

TR = ("S.C. APA SERV S.A., «Raport privind impactul asupra mediului» pentru "
      "Proiectul regional de dezvoltare a infrastructurii de apă și apă uzată "
      "în județul Teleorman (2024)")
TR_URL = "https://anmap.gov.ro/documents/27905/82765218/RIM+Apa+serv++30.09.2024.pdf"

IL = ("Consiliul Județean Ialomița, «Actualizarea Master Planului — Extinderea și "
      "Reabilitarea Sistemelor de Apă și Apă Uzată în județul Ialomița» (2023)")
IL_URL = ("https://cjialomita.ro/wp-content/uploads/2023/06/"
          "pr.-hot-aprobare-master-plan-apa-canal-2023-2052.pdf")

CL = ("Primăria Oltenița, «Studiu de fezabilitate pentru Proiectul regional de "
      "dezvoltare a infrastructurii de apă și apă uzată» (2022)")
CL_URL = ("https://primariaoltenita.ro/storage/2022/03/4Proiect-de-hotarare-"
          "privind-aprobarea-Studiului-de-Fezabilitate-pentru-Proiectul-regional-"
          "de-dezvoltare-a-infrastructurii-de-apa-si-apa-uzata-pentru-aria-de-"
          "operare-a-Operatorului-Reg.pdf")

GR = ("S.C. APA SERVICE S.A. Giurgiu, «Master Plan revizuit pentru infrastructura "
      "de apă și canalizare în județul Giurgiu», cap. 2 „Analiza situației existente”")
GR_URL = ("https://apagiurgiu.ro/wp-content/uploads/2022/05/"
          "03102016-Cap.2-Analiza-situatiei-existente1.pdf")

ROWS = {}


def add(lau, cat, conf, ev, src, url, year, notes, wb="", lat="", lon="",
        status="found"):
    assert lau not in ROWS, lau
    ROWS[lau] = dict(category=cat, confidence=conf, evidence=ev, source_name=src,
                     source_url=url, year=year, notes=notes, water_body=wb,
                     water_body_lat=lat, water_body_lon=lon, status=status)


# ---------------------------------------------------------------- Prahova 2019
add("131103", "Surface water", "medium",
    "For the town's Nistorești supply zone the county public-health reporting "
    "sheet gives «Breaza-Nistoresti (ZAA-NISTOR) … Sursa de apa supusa "
    "potabilizarii: priza rau Doftana» (raw water taken at the Doftana river "
    "intake); the zone supplies 9,314 of the town's 15,847 residents.",
    PH, PH_URL, "2019",
    "Zone-level: the sheet types the Breaza-Nistorești large zone (9,314 of "
    "15,847 residents, 59% of the town); other small zones of the town are not "
    "listed.", "Doftana")

add("131540", "Surface water", "medium",
    "Both of the town's large zones take surface water: «Sinaia-Oppler "
    "(ZAA-OPPLER) … priza parau Valea Rea(ocazional rau Azuga)» and "
    "«Sinaia-Valea Dorului (ZAA-VALDOR) … priza parau Valea Dorului ;si paraul "
    "Mara;si izvor captat Cuibul Dorului» (stream intakes on Valea Rea and Valea "
    "Dorului/Mara, plus one captured spring); the two zones supply 6,103 of "
    "10,824 residents.",
    PH, PH_URL, "2019",
    "Zone-level: the two large zones (6,103 of 10,824 residents) are surface "
    "intakes; the Valea Dorului zone also has one captured spring, so the "
    "surface share of the town is not stated.",
    "Valea Rea (occasionally the Azuga); Valea Dorului; Mara")

add("130954", "Surface water", "medium",
    "«Azuga (ZAA-AZUGA) … Sursa de apa supusa potabilizarii: priza parau Azuga» "
    "— the town's large zone takes raw water at the Azuga stream intake; the "
    "zone supplies 4,384 of 4,569 residents.",
    PH, PH_URL, "2019",
    "Zone-level: the only large zone of the town (4,384 of 4,569 residents); "
    "small zones are not listed.", "Azuga")

add("132805", "Surface water", "medium",
    "«Cornu (ZAA-CORNU) … Sursa de apa supusa potabilizarii: priza rau Doftana» "
    "— the commune's zone takes raw water at the Doftana river intake; the zone "
    "supplies 5,637 of 5,933 residents.",
    PH, PH_URL, "2019",
    "Zone-level: the commune's only large zone (5,637 of 5,933 residents).",
    "Doftana")

add("133214", "Groundwater", "medium",
    "«Filipestii de Targ (ZAA-FDT) … Sursa de apa supusa potabilizarii: forajele "
    "7+8+9 Filipestii de Targ» — the town is supplied from boreholes 7, 8 and 9; "
    "the zone covers all 8,422 residents.",
    PH, PH_URL, "2019",
    "Zone-level: the town's only large zone, supplied from three boreholes "
    "(8,422 residents).")

add("130981", "Surface water", "medium",
    "Both large zones of the town take surface water: «Baicoi-Paltinu "
    "(ZAA-BAIP) … priza rau Doftana» (11,115 residents) and «Baicoi-Valeni "
    "(ZAA-BAIV) … priza rau Teleajen» (5,687 residents), 16,802 of the town's "
    "18,589 residents.",
    PH, PH_URL, "2019",
    "Zone-level: the two large zones (16,802 of 18,589 residents, 90%) are "
    "surface intakes on the Doftana and the Teleajen. A 2015 town strategy also "
    "mentions «captările subterane PETROSERV» for Băicoi, which this zone table "
    "does not list; treat the row as contestable.",
    "Doftana; Teleajen")

# -------------------------------------------------------------- Teleorman 2024
add("151683", "Surface water", "high",
    "The county project lists the town under «Apa de suprafata»: «SAA Turnu "
    "Magurele … se construieste o Statie noua de pompare plutitoare din fluviul "
    "Dunarea» (a new floating pumping station on the Danube) feeding the "
    "«uzina de apa „Dunarea”».",
    TR, TR_URL, "2024",
    "System-level: the project's SAA Turnu Măgurele, whose only source is the "
    "Danube.", "Danube")

add("151870", "Groundwater", "high",
    "«SAA Rosiorii de Vede- SE VA REABILITATA … frontului de captare „Vedea” "
    "din incinta Uzinei de Apa: P2, P3, P4, P5, P7, P8 si P9 (7 puturi)» — the "
    "town is supplied from the Vedea well field inside the waterworks.",
    TR, TR_URL, "2024",
    "System-level: the project's SAA Roșiorii de Vede; the sheet counts the "
    "town's source as «o Sursa (7 foraje)».")

add("151978", "Groundwater", "high",
    "«SAA Zimnicea … 2(două) fronturi de captare din surse de apă subterană … "
    "Frontul de captare „Lunca”, cu adâncimi de 35 m, si Frontul de captare "
    "”Caravanta” cu adâncimi de 27-31 m» — two well fields in the Danube "
    "terrace aquifer.",
    TR, TR_URL, "2024",
    "System-level: the project's SAA Zimnicea.")

add("151905", "Groundwater", "high",
    "«SAA Videle … doua fronturi de captare Frontul Oraș format din 5 puțuri … "
    "si Frontul Parisesti format din 10 puțuri … sursa subterana fiind corpul "
    "de apa RoAg12 – stratele Fratesti».",
    TR, TR_URL, "2024",
    "System-level: the project's SAA Videle, two well fields (15 boreholes).")

add("154184", "Groundwater", "high",
    "«SAA Segarcea- … Sursa este formata din 4 puturi cu adancimea H=100m» — "
    "the commune's system (Segarcea-Vale and Olteanca) is four 100 m boreholes.",
    TR, TR_URL, "2024",
    "System-level: the project's SAA Segarcea, serving Segarcea-Vale and "
    "Olteanca.")

add("153507", "Groundwater", "low",
    "The Alexandria system «(orasul Alexandria si localitatile Orbeasca de Sus, "
    "Orbeasca de Jos, Laceni)» is listed under «Apa subterana» with «4 fronturi "
    "de captare: Plosca, Peretu, Orbeasca si Laceni» — four well fields, one of "
    "them at Orbeasca.",
    TR, TR_URL, "2024",
    "utility-level: the county project's SAA Alexandria, which serves the "
    "commune's villages Orbeasca de Sus and Orbeasca de Jos; the source given "
    "is the project's well-field list.")

for lau, name in (("151763", "Lita"), ("151709", "Ciuperceni"),
                  ("154736", "Traian"), ("154139", "Seaca")):
    add(lau, "Surface water", "low",
        "The county project lists «SAA Turnu Magurele (municipiul Turnu Magurele "
        "si localitatile Lita, Ciuperceni, Poiana, Traian, Seaca si Navodari)» "
        "under «Apa de suprafata», its raw water being the Danube "
        "(«Statie noua de pompare plutitoare din fluviul Dunarea»).",
        TR, TR_URL, "2024",
        "utility-level: the commune is named as a locality of the SAA Turnu "
        "Măgurele; the Danube statement belongs to that system, not to the "
        "commune's own installations.", "Danube")

# ------------------------------------------------------------------ Ialomița
IL_NOTE = ("region-wide: Actualizarea Master Planului Ialomița 2023 (fișele SAA, "
           "cap. 2.10.1); system-level: the county plan describes the source of "
           "the SAA that serves this locality.")


def il(lau, sysname, serves, ev, n=None, conf="medium"):
    add(lau, "Groundwater", conf, ev, IL, IL_URL, "2023",
        IL_NOTE + f" SAA {sysname} serves {serves}." + (f" {n}" if n else ""))


il("92701", "Fetești", "Fetești (Fetești-Orăș, Fetești-Gară, Vlasca, Buliga)",
   "«Alimentarea cu apa a Municipiului Fetesti este realizata dintr-o sursa de "
   "apa subterana care capteaza orizontul acvifer cantonat in Stratele de "
   "Fratesti, compusa din doua fronturi de captare, din foraje cu adancimi "
   "cuprinse intre 80-100m» (two well fields of 12 + 12 boreholes).",
   "Both fronts are borehole fields (80–104 m).")

il("92765", "Țăndărei", "Țăndărei",
   "«Localitatea Tandarei dispune de 3 fronturi de captare: Frontul 1 este "
   "format din 23 foraje … cu adâncimi cuprinse intre 80 si 91 m».",
   "Three borehole fronts.")

il("100683", "Urziceni", "Urziceni and, through its adductions, Manasia and Alexeni",
   "«Sursa subterana constituia din 30 foraje amplasate in 4 zone, realizate la "
   "adancimi 30-40 m (debit total 141,60 l/s)» — the town's water comes from 30 "
   "boreholes in four well fields (Alexeni, south and north of the railway, "
   "zone 4).",
   "The Alexeni front (14 boreholes) is the most used.")

il("100736", "Urziceni", "Manasia and Alexeni",
   "«Alimentarea cu apa a comunelor Manasia si Alexeni se realizeaza prin doua "
   "conducte din PEID … legate in caminul de vane nr.1 de la iesirea din statia "
   "de tratare a municipiului Urziceni» — the commune is supplied from the "
   "Urziceni plant, whose raw water is 30 boreholes.",
   "", "low")

il("100852", "Urziceni", "Manasia and Alexeni",
   "«Alimentarea cu apa a comunelor Manasia si Alexeni se realizeaza prin doua "
   "conducte din PEID … legate in caminul de vane nr.1 de la iesirea din statia "
   "de tratare a municipiului Urziceni» — the commune is supplied from the "
   "Urziceni plant, whose raw water is 30 boreholes.",
   "", "low")

il("92836", "Amara", "Amara and Amara Nouă",
   "«Alimentarea cu apa a orasului Amara se realizeza cu ajutorul a 9 foraje de "
   "adancime (in prezent 5 functionale)».")

il("93575", "Făcăeni", "Făcăeni",
   "«Sursa subterana, constituita dintr-un front de captare compus din 9 foraje "
   "de adancime» (part of them in conservation or reserve).")

il("92989", "Bordușani", "Bordușani and Cegani",
   "«Sursa subterana, constituita dintr-un front de captare compus din 8 foraje "
   "de adancime».")

il("102749", "Fierbinți-Târg", "Fierbinți-Târg, Fierbinții de Jos, Fierbinții de Sus, Grecii de Jos",
   "«Sursa de apa a orasului Fierbinti Targ este reprezentata de un front de "
   "captare amplasat in localitatea Greci care capteaza acviferul de medie "
   "adancime (60-70 m). Frontul de captare este format din 3 puturi forate».")

il("94161", "Perieți", "Perieți, Paltinișu, Stejaru; separately Misleanu and Fundata",
   "«Sursa subterana, constituita dintr-un front de captare compus din 3 foraje "
   "de adancime» for Perieți, plus the Misleanu (2 boreholes) and Fundata "
   "(1 borehole) systems of the same commune.")

il("93067", "Căzănești", "Căzănești",
   "«Sursa subterana constituita dintr-un front de captare compus din 4 foraje "
   "de adancime» (30, 30, 75 and 115 m).")

il("94376", "Săveni", "Săveni",
   "«Sursa de apa este formata dintr-un front de captare alcatuit din trei "
   "foraje cu adancimile H1=65m, H2=55m, H3=45m».")

il("94107", "Munteni-Buzău", "Munteni-Buzău",
   "«Sursa subterana, constituita dintr-un front de captare compus din 3 foraje "
   "de mica adancime … H= 35m … In anul 2021 s-au mai executat 2 foraje».")

il("93995", "Mihail Kogălniceanu", "Mihail Kogălniceanu",
   "«Sursa subterana, constituita dintr-un front de captare compus din 3 foraje "
   "din care doar 2 foraje sunt exploatate».")

il("179702", "Traian", "Traian",
   "«Sursa de apa este alcatuita din 5 puturi forate cu adancimea de aproximativ "
   "40 m».")

il("93735", "Grivița", "Grivița",
   "«Sursa subterana, constituita dintr-un front de captare compus din 3 foraje "
   "de mica adancime … H= 50 m».")

il("102703", "Dridu", "Dridu",
   "«Sursa de apa a localitatii Dridu este proprie, subterana … capteaza "
   "acviferul de medie adancime (70-78 m) … un front captare format din 5 puturi "
   "forate».")

il("93101", "Ciochina", "Ciochina, Bordușelu, Orezu, Piersica",
   "«Sursa subterana, constituita dintr-un front de captare compus din 4 foraje "
   "de adancime» (110–120 m).")

il("179819", "Ograda", "Ograda",
   "«Sursa subterana, constituita dintr-un front de captare compus din 2 foraje "
   "de adancine H=75m».")

il("93600", "Gheorghe Doja", "Gheorghe Doja",
   "«Sursa subterana, constituita dintr-un front de captare compus din 3 foraje "
   "de adancime H=140m … si un foraj de mica adancime H=50m».")

il("179784", "Borănești", "Borănești and Sintești",
   "«Sursa de apa este formata din 2 foraje ce au adancimea de 100 m».")

il("180046", "Gura Ialomiței", "Gura Ialomiței and Luciu",
   "«Sursa este alcatuita din doua foraje cu adancimea de 110 m, respectiv 100m».")

il("93021", "Bucu", "Bucu",
   "«Sursa este formata din 3 foraje de cca 80 m adancime».")

il("94045", "Miloșești", "Miloșești; separately Nicolesti and Tovărășia",
   "«Sursa subterana, constituita dintr-un front de captare compus din 3 foraje "
   "de adancime … H= 80÷81m»; the commune's Nicolesti (2 boreholes) and "
   "Tovarasia (1 borehole, 150 m) systems are also boreholes.")

il("93628", "Gheorghe Lazăr", "Gheorghe Lazăr",
   "«Sursa subterana este constituita dintr-un front de captare compus din 3 "
   "foraje».")

il("94330", "Sălcioara", "Sălcioara; separately Rași",
   "«Sursa de apa este formata din 2 foraje cu adancimea de 130 m» (the "
   "commune's Rași system is also two 130 m boreholes).")

il("94795", "Vlădeni", "Vlădeni",
   "«Sursa de apa este alcatuita din 4 puturi forate cu adancimea de 80-100 m, "
   "amplasate pe cuprinsul localitatii».")

il("93209", "Cocora", "Cocora",
   "«Sursa subterana este constituita dintr-un front de captare compus din 4 "
   "foraje».")

il("94081", "Movila", "Movila; separately Mărculeni",
   "«Sursa de apa este formata dintr-un front de captare compus din 3 puturi "
   "forate»; the commune's Mărculeni system is two boreholes.")

il("94456", "Sfântu Gheorghe", "Sfântu Gheorghe, Butoiu, Malu",
   "«Sursa de apa este alcatuita din 2 puturi forate cu adancimea de 100 m … "
   "amplasate in localitatea Butoiu».")

il("94492", "Stelnica", "Stelnica and Maltezi",
   "«Sursa de apa este formata din 3 puturi forate cu adancimea de 100 m».")

il("94688", "Valea Ciorii", "Valea Ciorii, Bucșa, Dumitrești, Murgeanca",
   "«Sursa de apa este alcatuita din 4 puturi forate cu adancimea de 100 m».")

il("105794", "Valea Măcrișului", "Valea Măcrișului and Grindași",
   "«Sursa de apa este formata dintr-un front de captare alcatuit din 4 puturi "
   "forate cu adancimea de 45 m».")

il("179800", "Maia", "Maia",
   "«Sursa subterana, este constituita dintr-un front de captare compus din 4 "
   "foraje. In functiune sunt doar 2 foraje».")

il("92907", "Balaciu", "Balaciu, Copuzu, Crăsanii de Jos, Crăsanii de Sus",
   "«Sursa subterana este constituita din 3 foraje de 35m adancime».")

il("93646", "Giurgeni", "Giurgeni",
   "«Sursa subterana, constituita dintr-un front de captare compus din 2 foraje "
   "de mica adancime H=82m».")

il("92783", "Albești", "Albești; separately Marsilieni",
   "«Sursa subterana, constituita dintr-un foraj» for Albești, and one borehole "
   "for Marsilieni.")

il("180019", "Sărățeni", "Sărățeni",
   "«Sursa de apa este formata din 4 foraje din care doar 3 sunt functionale» "
   "(35 and 50 m).")

il("101243", "Rădulești", "Rădulești, Movileanca, Răsimnicea",
   "«Sursa este formata din doua foraje de 120 m adancime».")

il("179971", "Colelia", "Colelia",
   "«Sursa subterana, constituita dintr-un front de captare compus din 2 foraje "
   "de adancime» (100 m).")

il("179793", "Buești", "Buești",
   "«Localitatea dispune de un sistem centralizat de alimentare cu apa din "
   "sursa subterana prin 2 puturi forate la circa 100 m adancime».")

il("103862", "Ion Roată", "Ion Roată",
   "«Sursa subterana constituia din 3 foraje, realizate la adancimi 30-100 m».")

il("179828", "Roșiori", "Roșiori",
   "«Sursa existenta de apa bruta aferenta comunei Rosiori este asigurata din "
   "sursa subterana, frontul de captare fiind alcatuit din doua foraje, H=280m "
   "fiecare».")

il("94535", "Sudiți", "Sudiți and Gura Vaii",
   "«Alimentarea cu apa a localitatilor este asigurata din sursa subterana, "
   "respectiv 4 foraje».")

il("179999", "Moldoveni", "Moldoveni",
   "«Sursa subterana constituia din 2 foraje, realizate la adancimi 80 m».")

# ------------------------------------------------------------------- Călărași
CL_NOTE = ("System-level: the feasibility study's existing-infrastructure sheet "
           "for the locality named in evidence.")


def cl(lau, ev, note=CL_NOTE, conf="high", wb=""):
    add(lau, "Groundwater", conf, ev, CL, CL_URL, "2022", note, wb)


cl("93888", "«În prezent, orașul Lehliu Gară … dispune de un sistem centralizat "
   "de alimentare cu apă potabilă deservit de 3 foraje de exploatare cu adâncimi "
   "H = 135 m, care captează acviferul de medie adâncime cantonat în Stratele de "
   "Frătești».")

cl("93370", "«Alimentarea cu apa a localitatii Dor Mărunt este asigurata din "
   "sursa subterana locala, formata dintr-un foraj».")

cl("102945", "«comuna Frumușani … dispune de un sistem centralizat de alimentare "
   "cu apă potabilă deservit de 4 foraje de exploatare cu adâncimi H = 65 … 75 m».")

cl("94606", "«Sursa de apa pentru localitatea Ulmu este reprezentata de sursa "
   "subterană Ulmu … Cele 2 foraje sunt situate în partea centrală a localității».")

cl("104323", "«Apa furnizata localitatii Nana provine din sursa subterana, "
   "alcatuita din 2 foraje … au adancimea H=100m».")

cl("104083", "«debitul necesar alimentarii cu apa a localitatii Luica este "
   "asigurat dintr-o sursa subterana compusă din 2 foraje de 50m adâncime».")

cl("101822", "«Localitatea Chiselet dispune de un câmp de foraje compus din 9 "
   "puțuri, dar sistemul de distribuție al apei este alimentat doar din 7 surse "
   "subterane».")

cl("101804", "«Investiții: captare 2 foraje (Q1foraj=0,9l/s) si un izvor "
   "(Q=1,4l/s)», «Proiectul a fost finalizat in anul 2013», «Sistemul este "
   "operational» — the commune's public supply is two boreholes and one spring.",
   "System-level: the completed PNDL project for Chirnogi; wells and a spring are "
   "both groundwater.")

cl("93771", "«Sursa de apa pentru localitatea Independența este sursa subterana "
   "Independența … constituita dintr-un numar de 2 foraje forate la adancimi de "
   "55 m».")

# ------------------------------------------- Ialomița UATs of the ECOAQUA area
cl("102240", "«comuna Coșereni, județul Ialomița dispune de un sistem centralizat "
   "de alimentare cu apă potabilă deservit de 2 foraje de exploatare» (2007 and "
   "2011).", "System-level: the feasibility study's sheet for Coșereni (Ialomița), "
   "one of the ECOAQUA UATs.")

cl("103283", "«comuna Gârbovi, județul Ialomița dispune de un sistem centralizat "
   "de alimentare cu apă potabilă deservit de 4 foraje de exploatare amplasate în "
   "zona de nord a intavilanului comunei».", "System-level: the feasibility "
   "study's sheet for Gârbovi (Ialomița), one of the ECOAQUA UATs.")

cl("93717", "«Alimentarea cu apa a localitatii este asigurata din sursa subterana, "
   "respectiv 3 foraje» (Grindu).", "System-level: the feasibility study's sheet "
   "for Grindu (Ialomița), one of the ECOAQUA UATs.")

cl("94269", "«Alimentarea cu apa potabila a localitatii Reviga este asigurata din "
   "sursa subterana locala formata din 3 puturi: P1, P2 si P3».", "System-level: "
   "the feasibility study's sheet for Reviga (Ialomița), one of the ECOAQUA UATs.")

# ----------------------------------------------------------------- Dâmbovița
DB = ("A.D.I. Apa Dâmbovița, «Master Plan — Extinderea și reabilitarea sistemelor "
      "de apă și apă uzată», capitolul 0 „Sumar executiv” (2017)")
DB_URL = "https://www.adiapadb.ro/public/upload/manager/files/Proiecte/Master-plan1.pdf"

DB_NOTE = ("Zone-level: the county master plan's list of the 70 supply zones and 14 "
           "subsystems, with the source of each zone.")


def db(lau, ev, note=DB_NOTE, cat="Groundwater", conf="medium",
       status="found"):
    add(lau, cat, conf, ev, DB, DB_URL, "2017", note, status=status)


db("67407", "«Zone de alimentare cu apa Targoviste inclusiv Dragomiresti – 109 "
   "foraje» — the commune is supplied from the Târgoviște system's borehole "
   "fields (Mănești, Dragomirești Nord/Sud, Hulubești, Lazuri).")

db("65431", "«Subsistemul Razvad (fara Gorgota acesta avand sistem independent)» "
   "is one of the subsystems supplied from the Târgoviște system, whose «109 "
   "foraje» are its source.")

db("67595", "«Subsistemul Gura Ocnitei» is supplied from the Târgoviște system "
   "(«109 foraje»).")

db("65477", "«Subsistemul Sotanga» is supplied from the Târgoviște system "
   "(«109 foraje»).")

db("65379", "«Subsistemul Aninoasa» is supplied from the Târgoviște system "
   "(«109 foraje»).")

db("65413", "«Subsistemul Doicesti» is supplied from the Târgoviște system "
   "(«109 foraje»).")

db("65501", "«Subsistemul Ulmi (o parte)» is supplied from the Târgoviște system; "
   "the county's own Ulmi zone is also a borehole system.")

db("65609", "«Zone de alimentare cu apa Fieni – 1 foraj aflat intre Galma-Rateiu "
   "si captarea cu drenul orizontal Valea Caselor localizat pe malul drept al "
   "raului Ialomita» — one borehole and a horizontal drain (groundwater).")

db("67522", "«Zone de alimentare cu apa Glodeni – 4 foraje».")

db("67648", "«Zone de alimentare cu apa Gura Sutii –3 foraje».")

db("67675", "«Zone de alimentare cu apa Hulubesti –2 foraje».")

db("67737", "«Zone de alimentare cu apa I.L. Caragiale –1 foraj».")

db("67256", "«Zone de alimentare cu apa Darmanesti – foraje».")

db("102286", "«Zone de alimentare cu apa Crevedia – 6 foraje».")

db("69526", "«Zone de alimentare cu apa Voinesti – 4 foraje».")

db("66731", "«Zone de alimentare cu apa Comisani –1 foraj».")

db("69170", "«Zone de alimentare cu apa Valea Mare – 3 foraje».")

db("179917", "«Zone de alimentare cu apa Rau Alb – foraje».")

db("179640", "«Urmatoarele subsisteme se alimentaeaza de la sistemul de alimentare "
   "cu apa Pucioasa: … Subsistemul Vulcana Pandele»; the Pucioasa system's source "
   "is «priza de suprafata din Acumularea Pucioasa».",
   DB_NOTE + " The commune is a subsystem of the Pucioasa system, so the surface "
   "intake applies through that system (utility-level).",
   cat="Surface water", conf="low")

db("69615", "«Urmatoarele subsisteme se alimentaeaza de la sistemul de alimentare "
   "cu apa Pucioasa: … Subsistemul Vulcana Bai»; the Pucioasa system's source is "
   "«priza de suprafata din Acumularea Pucioasa».",
   DB_NOTE + " The commune is a subsystem of the Pucioasa system, so the surface "
   "intake applies through that system (utility-level).",
   cat="Surface water", conf="low")

db("68182", "«Subsistemul Moroeni– Sursa de apa Galma» — the commune is a "
   "subsystem of the Fieni system and its source is named only as «Galma».",
   "Zone-level: the master plan names the «Galma» source without saying whether "
   "it is a stream intake or a captured spring; no share is given.",
   cat="", conf="", status="needs check")

db("68404", "«Subsistemul Pietrosita– Sursa de apa Galma» — the commune is a "
   "subsystem of the Fieni system and its source is named only as «Galma».",
   "Zone-level: the master plan names the «Galma» source without saying whether "
   "it is a stream intake or a captured spring; no share is given.",
   cat="", conf="", status="needs check")

db("66438", "«Subsistemul Buciumeni – Sursa de apa Galma» — the commune is a "
   "subsystem of the Fieni system and its source is named only as «Galma».",
   "Zone-level: the master plan names the «Galma» source without saying whether "
   "it is a stream intake or a captured spring; no share is given.",
   cat="", conf="", status="needs check")

db("65645", "«Subsistemul Motaieni– Sursa de apa Galma» — the commune is a "
   "subsystem of the Fieni system and its source is named only as «Galma».",
   "Zone-level: the master plan names the «Galma» source without saying whether "
   "it is a stream intake or a captured spring; no share is given.",
   cat="", conf="", status="needs check")

# -------------------------------------------------------------------- Giurgiu
GR_NOTE = ("System-level: the county master plan's sheet for the commune, "
           "section «Captarea».")


def gr(lau, ev, conf="high"):
    add(lau, "Groundwater", conf, ev, GR, GR_URL, "undated", GR_NOTE)


gr("101190", "«Sursa de apă a localităţii Bolintin Vale este formată din 6 puţuri "
   "de medie adâncime – 2 vechi (forajele P1 şi P2) şi 4 foraje noi».")

gr("104136", "«Sursa de apă a localităţii Mihăileşti este formată din 7 foraje de "
   "medie adâncime – 3 vechi … şi 4 foraje noi de mare adâncime».")

gr("104831", "«Captarea este formată din 2 foraje (F1, şi F2) … 2 foraje de 260 m "
   "adâncime».")

gr("100781", "«Captarea este formată din patru foraje – P1, P2, P3 şi P4 - "
   "amplasate pe teritoriul localităţii Varlaam» (the commune's well field).")

gr("103238", "«Alimentarea cu apă a localităţii Ghimpaţi se face din sursă "
   "subterană prin 2 foraje … Alimentarea cu apă a localităţilor Copaciu şi Naipu "
   "se face din sursă subterană prin 3 foraje».")

gr("102909", "«Captarea este formată din trei foraje (W 1, W 2, şi W 3 ) … 3 "
   "foraje de 180 m adâncime».")

gr("102106", "«Captarea este formată din patru foraje (W 1, W 2, W 3 şi W 4) – "
   "amplasate în liziera de pădure situată la este de satul Comana».")

gr("104680", "«Captarea este formată din 1 foraj … 1 foraj de mare adâncime "
   "(H=200 m)».")

gr("101617", "«Captarea este formată din două foraje (W 1 şi W 2) … 2 foraje de "
   "234 m adâncime».")

gr("104519", "«Captarea este formată din 3 foraje (W 1, W 2, şi W 3) … 3 foraje "
   "de 150 m adâncime».")

gr("103407", "«Captarea este formată din patru foraje (W 1, W 2, W 3 şi W 4) – "
   "amplasate pe un teren din proprietatea primăriei Grădinari».")

gr("104225", "«Captarea este formată din trei foraje (W 1, W 2 şi W 3) … 3 foraje "
   "de 216 m adâncime».")

gr("179739", "«Captarea este formată din 4 foraje (W 1, W 2, W 3, şi W 4) … 4 "
   "foraje de 87,5 m adâncime».")

gr("105909", "«Captarea este formată din 4 foraje (W 1, W 2, W 3, şi W 4) … 4 "
   "foraje de 87,5 m adâncime» (the commune's own well field).")

gr("101519", "«Captarea este formată din două foraje, amplasate în partea de sud "
   "a localităţii Bulbucata … 2 foraje de 120 m adâncime».")

gr("103309", "«Captarea este formată dintr-un foraj … 1 foraj de 420 m adâncime».")


def main():
    with CSV.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
        fields = list(rows[0].keys())
    seen = set()
    touched = 0
    for r in rows:
        new = ROWS.get(r["lau_id"])
        if not new:
            continue
        seen.add(r["lau_id"])
        if r["status"] == "found":
            print("SKIP (already found):", r["lau_id"], r["municipality"])
            continue
        r["found_category"] = new["category"]
        r["confidence"] = new["confidence"]
        r["evidence"] = new["evidence"]
        r["source_name"] = new["source_name"]
        r["source_url"] = new["source_url"]
        r["year"] = new["year"]
        r["status"] = new["status"]
        r["notes"] = new["notes"]
        r["water_body"] = new["water_body"]
        r["water_body_lat"] = new["water_body_lat"]
        r["water_body_lon"] = new["water_body_lon"]
        touched += 1
    missing = set(ROWS) - seen
    if missing:
        raise SystemExit(f"LAU ids not in CSV: {sorted(missing)}")
    with CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"rows updated: {touched}; rows offered: {len(ROWS)}")


if __name__ == "__main__":
    main()
