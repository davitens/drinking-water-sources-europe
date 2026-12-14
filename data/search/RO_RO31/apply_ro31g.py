"""Seventh follow-up pass (ro31g): county-wide documents read for whole counties.

Sources added in this pass (all opened and read in full for the county):
  * Consiliul Județean Călărași, county utilities strategy 2014-2020, annex 2
    «Situație alimentare cu apă existent mediu rural» - one row per commune/village
    with the intake of the built system («N puturi forate») or, where there is no
    system, the wells/springs of the uncovered area.
  * Consiliul Județean Giurgiu, feasibility study of the county regional water
    project (HC 208/2023), vol. I cap. 1 §4 - one section per supply system with
    «Descrierea infrastructurii existente» and the source of each.
  * S.C. EURO APAVOL S.A., «Studiu de evaluare adecvată» (2022) for the Ilfov /
    Ialomița / Giurgiu regional project - existing system of every zonal system,
    with the UATs each one serves.
  * DSP Prahova 2019 report, narrative list of the 12 UATs supplied exclusively
    from local sources (public and individual wells, hand pumps).

Each entry is keyed by lau_id and never overwrites an existing `found` row.
`documented=True` rewrites a `no source found` row's notes with a real finding
(no centralised system / no intake in the county inventory) but keeps the status.
Run: python3 data/search/RO_RO31/apply_ro31g.py
"""
import csv

CSV = "data/search/RO_RO31.csv"

CL = ("Consiliul Județean Călărași, «Strategia județeană privind accelerarea dezvoltării serviciilor "
      "comunitare de utilități publice pentru județul Călărași 2014-2020», anexa nr. 2 «Situație "
      "alimentare cu apă existent mediu rural»")
CL_URL = "https://www.calarasi.ro/wp-content/uploads/2020/07/Strategia-judeteana-privind-accelerarea-dezvoltarii-scup-14-20.pdf"

GJ = ("Consiliul Județean Giurgiu, «Proiect regional de dezvoltare a infrastructurii de apă și apă uzată "
      "în județul Giurgiu, în perioada 2014-2020 — Studiu de fezabilitate», volumul I, capitolul 1, §4 "
      "(anexă la HC 208/27.07.2023)")
GJ_URL = "https://cjgiurgiu.ro/wp-content/uploads/2020/11/hotararea-nr.208-din-27.07.2023-cu-anexe.pdf"

EA = ("S.C. EURO APAVOL S.A., «Studiu de evaluare adecvată» pentru proiectul regional de dezvoltare a "
      "infrastructurii de apă și apă uzată în județele Ilfov, Ialomița și Giurgiu (2022)")
EA_URL = "https://apavol.ro/wp-content/uploads/2022/09/STUDIU-DE-EVALUARE.pdf"

PH = ("Direcția de Sănătate Publică Prahova, «Raport județean privind calitatea apei potabile 2019» "
      "(narrative summary of the units supplied from local sources)")
PH_URL = "https://www.dspph.ro/wp-content/uploads/2015/12/RAPORT-JUDETEAN-APA-2019.pdf"


def cl_row(lau, ev, notes, cat="Groundwater", conf="high", year="2014"):
    return dict(lau_id=lau, cat=cat, conf=conf, year=year, ev=ev, src=CL, url=CL_URL, notes=notes)


ROWS = [
    # ================= Călărași: county utilities strategy, annex 2 =================
    cl_row("92587",
           "The county strategy's rural water annex records the existing system of Modelu commune: "
           "«4 puturi forate, 1 statie clorinare, 1 castel de apa, 21,2 km retea, 1838 abonati» (four "
           "drilled wells, a chlorination station, a water tower, 21.2 km of network, 1,838 subscribers); "
           "the villages Radu Negru and Tonea each have «1 put forat» of their own.",
           "Annex 2 «Situație alimentare cu apă existent mediu rural» of the 2014-2020 county utilities "
           "strategy; the annex gives the commune's system 90% coverage of the population. Drilled wells = "
           "Groundwater. The data are the county's 2013-2014 inventory, so a system rebuilt under PNDL/POIM "
           "since then may differ."),
    cl_row("93487",
           "The annex records Dragalina's system as «5 puturi forate, 1 statie clorinare, 52,4 km retea, "
           "2504 abonati» (five drilled wells, a chlorination station, 52.4 km of network, 2,504 "
           "subscribers) and gives the commune 100% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). Five drilled wells = "
           "Groundwater."),
    cl_row("92961",
           "The annex records Borcea's system as «5 puturi forate, 46 km retea, 2670 abonati, operator "
           "S.C. RAJA Constanta» (five drilled wells, 46 km of network, 2,670 subscribers, run by RAJA "
           "Constanța) with 95% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory); the operator named is "
           "S.C. RAJA Constanța. Drilled wells = Groundwater."),
    cl_row("102419",
           "The annex records Curcani's system as «3 puturi forate, 1 statie de clorinare, 16 km retea, "
           "305 abonati» (three drilled wells, a chlorination station, 16 km of network, 305 subscribers) "
           "with 60% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). Three drilled wells = "
           "Groundwater."),
    cl_row("104181",
           "The annex records Mânăstirea's system as «4 puturi forate, 1 statie clorinare, 18 km retea, "
           "1020 abonati» (four drilled wells, a chlorination station, 18 km of network, 1,020 "
           "subscribers); the villages Coconi and Sultana have one drilled well each.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory), 80% coverage of the "
           "commune. Drilled wells = Groundwater."),
    cl_row("94223",
           "The annex records Perișoru's system as «7 puturi forate, 23 km retea, 1100 abonati» (seven "
           "drilled wells, 23 km of network, 1,100 subscribers); the village T. Vladimirescu has «3 puturi "
           "forate» of its own.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory), 90% coverage. Seven "
           "drilled wells = Groundwater."),
    cl_row("93664",
           "The annex records Grădiștea's system as «4 puturi forate, tratare cu Javel, 13,085 km retea, "
           "727 abonati» (four drilled wells, Javel disinfection, 13.1 km of network, 727 subscribers); the "
           "villages Bogata, Cunești and Rasa have two or three drilled wells each.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory), 89-93% coverage. The "
           "annex's quality column records the water as «Nepotabila» (not potable) in 2013-2014. Drilled "
           "wells = Groundwater."),
    cl_row("103014",
           "The annex records Fundeni's system as «1 put forat, 5 km retea, 390 abonati» (one drilled well, "
           "5 km of network, 390 subscribers) with 30% coverage of the commune.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). One drilled well = "
           "Groundwater."),
    cl_row("93815",
           "The annex records Jegălia's system as «3 puturi forate, 1 statie pompare, 1 statie clorinare, "
           "14,9 km retea» (three drilled wells, a pumping station, a chlorination station, 14.9 km of "
           "network); the villages Gâldău and Iezeru have two drilled wells each.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory); the annex leaves the "
           "coverage percentage blank. Drilled wells = Groundwater."),
    cl_row("93085",
           "The annex records Ciocănești's system as «7 puturi forate, 40 km retea, 1420 abonati, nu există "
           "staţie de tratare a apei» (seven drilled wells, 40 km of network, 1,420 subscribers, no "
           "treatment plant) with 100% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). This is the Călărași "
           "county Ciocănești (the Dâmbovița commune of the same name is a separate LAU). Seven drilled "
           "wells = Groundwater."),
    cl_row("104751",
           "The commune has no centralised water system in the county inventory: the annex's existing-system "
           "columns are blank for Radovanu and Valea Popii, and the supply of the uncovered area is recorded "
           "as «16 izvoare naturale» (Radovanu) and «1 izvor natural» (Valea Popii) — sixteen natural "
           "springs and one more in the hamlet.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). The annex records no "
           "system and no drilled well for the commune: the population draws on natural springs, which this "
           "dataset counts as Groundwater. Confidence medium because the springs are named as the "
           "alternative source of an uncovered area, not as a treated supply.",
           cat="Groundwater", conf="medium"),
    cl_row("179962",
           "The annex records Gălbinași's system as «2 puturi forate, 1 statie clorinare, retea 10,4 km, 16 "
           "abonati» (two drilled wells, a chlorination station, 10.4 km of network, 16 subscribers) with "
           "60% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). Two drilled wells = "
           "Groundwater."),
    cl_row("94562",
           "The annex records Ștefan cel Mare's system as «5 puțuri forate, 19 km rețea» (five drilled "
           "wells, 19 km of network) with 100% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). Five drilled wells = "
           "Groundwater."),
    cl_row("104886",
           "The annex records Sărulești's system as «1 put forat, 1 statie de desulfurare, 1 statie "
           "clorinare, 1 rezervor de inmagazinare apa, rețea 9,84 km reţea, 220 abonați» (one drilled well, "
           "a desulphurisation plant, a chlorination station, a storage tank, 9.84 km of network, 220 "
           "subscribers); Sărulești-Gară has three drilled wells.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory), 76% coverage. Drilled "
           "wells = Groundwater."),
    cl_row("93539",
           "The annex records Dragoș Vodă's system as «2 puturi forate, 2 bazine captare apa 200 mc, 29 km "
           "retea, 350 abonati» (two drilled wells, two 200 m³ capture basins, 29 km of network, 350 "
           "subscribers) with 100% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). Two drilled wells = "
           "Groundwater."),
    cl_row("94651",
           "The annex records Unirea's system as «5 puțuri forate, 31 km rețea, 920 abonați» (five drilled "
           "wells, 31 km of network, 920 subscribers); the village Oltina has two drilled wells of its own.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory), 99% coverage. Drilled "
           "wells = Groundwater."),
    cl_row("94125",
           "The annex records Alexandru Odobescu's system as «3 puturi forate, 1 statie potabilizare, 68 km "
           "retea, 410 abonati» (three drilled wells, a drinking-water treatment plant, 68 km of network, "
           "410 subscribers); the village Nicolae Bălcescu has three drilled wells and Gălățui two.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory), 80% coverage. Drilled "
           "wells = Groundwater."),
    cl_row("105222",
           "The annex records Sohatu's system as «2 puțuri forate, 4 km rețea, 1 stație dedurizare, 134 "
           "abonați» (two drilled wells, 4 km of network, a softening plant, 134 subscribers) with 30% "
           "coverage of the commune.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory); the annex records 950 "
           "wells in the 70% of the commune the system does not cover. Drilled wells = Groundwater.",
           conf="medium"),
    cl_row("105455",
           "The annex records Tămădău Mare's system as «2 puțuri forate, rețea 4,5 km» (two drilled wells, "
           "4.5 km of network) with 80% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory); the other hamlets of "
           "the commune are recorded with wells only. Two drilled wells = Groundwater."),
    cl_row("94768",
           "The annex records Vlad Țepeș's system as «4 puturi forate, 1 statie de dedurizare, 20,550 km "
           "retea, 573 abonati» (four drilled wells, a softening plant, 20.55 km of network, 573 "
           "subscribers); the village Mihai Viteazul has three drilled wells.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory), 100% coverage. "
           "Drilled wells = Groundwater."),
    cl_row("93325",
           "The annex records Dichiseni's system as «1 puț forat, 2 km rețea, 178 abonați» (one drilled "
           "well, 2 km of network, 178 subscribers); Coslogeni has two drilled wells and Satnoieni one, all "
           "with 100% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). Drilled wells = "
           "Groundwater."),
    cl_row("101724",
           "The annex records Căscioarele's system as «1 captare izvoare de suprafaţă, 1 stație pompare, 1 "
           "stație clorinare, 7 km rețea, 360 abonați» (one capture of surface springs, a pumping station, a "
           "chlorination station, 7 km of network, 360 subscribers) with 60% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). The intake is a "
           "captured spring; springs count as Groundwater in this dataset (the same reading as the Argeș "
           "annex 2.10.1 rows). Confidence medium because the annex calls them «surface springs» without "
           "giving their depth.",
           conf="medium"),
    cl_row("102838",
           "The annex records Frăsinet's system as «2 puțuri forate, 4 km rețea, 116 abonați» (two drilled "
           "wells, 4 km of network, 116 subscribers), Frăsinetul de Jos with «1 puț forat, 6 km rețea, 1 "
           "stație clorinare, 187 abonați», all at 100% coverage.",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory). Drilled wells = "
           "Groundwater."),
    cl_row("103568",
           "The annex records Gurbănești's system as «1 puț forat, 6,9 km rețea» (one drilled well, 6.9 km "
           "of network).",
           "Annex 2 of the 2014-2020 county utilities strategy (2013-2014 inventory); the annex leaves the "
           "coverage percentage blank. One drilled well = Groundwater.", conf="medium"),

    dict(lau_id="93281", needs_check=True, year="2014",
         ev="The annex gives Cuza Vodă commune only a network («18 km rețea, 960 abonați», 95% coverage) "
            "and no intake of its own; the intakes it records belong to the villages: Ceacu «2 puțuri "
            "forate, 13 km rețea» and Călărașii Vechi «3 puțuri forate, dezinfecție cu Javel».",
         src=CL, url=CL_URL,
         notes="Needs check: the county inventory does not say which intake feeds the commune-level network "
               "of Cuza Vodă. Its two village systems are drilled wells, so the water is probably "
               "groundwater, but the document gives no commune statement (annex 2)."),

    # ================= Giurgiu: county regional project feasibility study =================
    dict(lau_id="105874", cat="Groundwater", conf="medium", year="2023",
         ev="The feasibility study describes the commune's system: «Sistemul de alimentare cu apa Varasti "
            "deserveste numai localitatea Varasti … Sursa sistemului este constituita din foraje subterane "
            "cu un debit total de 10 l/s si 150 m adancime» (the system serves Vărăști village only; its "
            "source is underground boreholes, 10 l/s in total, 150 m deep).",
         src=GJ, url=GJ_URL,
         notes="Existing situation of 2019 (vol. I cap. 1 §4). The study adds that the system is still "
               "being built and that the works were suspended for financial reasons, so the commune's "
               "households may not all be connected. Boreholes = Groundwater."),
    dict(lau_id="102348", cat="Groundwater", conf="high", year="2023",
         ev="The feasibility study states: «Sursa sistemului de alimentare cu apa Crevedia Mare este "
            "asigurata de frontul de captare Crevedia Mica alcatuit din doua puturi forate amplasate in "
            "nordul satului Crevedia Mica, avand Qtotal = 5 l/s si H=100 m» (the source is the Crevedia Mică "
            "capture front of two drilled wells, 5 l/s, 100 m deep), serving Crevedia Mare and Crevedia Mică.",
         src=GJ, url=GJ_URL,
         notes="Existing situation of 2019. The system covers Crevedia Mare and Crevedia Mică; the hamlet "
               "Sfântu Gheorghe is listed as having no system. Boreholes = Groundwater."),
    dict(lau_id="105972", cat="Groundwater", conf="high", year="2023",
         ev="The feasibility study states: «Sursa sistemului de alimentare cu apa Vanatorii Mici-Izvoru "
            "este asigurata de frontul de captare subterana Vanatorii Mici, alcatuit din doua foraje, Qput "
            "= 3,3 l/s, H = 130 m» (the source of the Vânătorii Mici-Izvoru system is the underground "
            "capture front of two boreholes, 130 m deep), while the Vânătorii Mari-Cupele system «nu "
            "dispune de sistem centralizat de alimentare cu apa».",
         src=GJ, url=GJ_URL,
         notes="Existing situation of 2019. The commune's two systems are described separately: the "
               "Vânătorii Mici-Izvoru one is fed from two 130 m boreholes, the Vânătorii Mari-Cupele one "
               "had no centralised supply. Boreholes = Groundwater."),
    dict(lau_id="102071", cat="Groundwater", conf="high", year="2023",
         ev="The feasibility study states: «Sursa de apa pentru alimentarea satelor Colibasi si Campurelu o "
            "constituie 4 foraje amplasate in partea de sud-vest a satului Campurelu … Capcitatea actuala a "
            "sursei de apa este de 11,8 l/s» (the source for Colibași and Câmpurelu is four boreholes south-"
            "west of Câmpurelu, 11.8 l/s).",
         src=GJ, url=GJ_URL,
         notes="Existing situation of 2019. Both villages of the commune are served by the four-borehole "
               "field. Boreholes = Groundwater."),
    dict(lau_id="103372", cat="Groundwater", conf="high", year="2023",
         ev="The feasibility study states: «Sursa de apa este asigurata de 2 puturi forate Q=7,15 l/s, Hput "
            "= 60m» (the water source is two drilled wells, 7.15 l/s, 60 m deep) for the single-village "
            "system of Gostinari.",
         src=GJ, url=GJ_URL,
         notes="Existing situation of 2019. Two 60 m drilled wells = Groundwater."),
    dict(lau_id="103899", cat="Groundwater", conf="high", year="2023",
         ev="The feasibility study states: «Sursa sistemului de alimentare cu apa Izvoarele este asigurata "
            "de frontul de captare Chiriacu constituita dintr-un front de captare alcatuit din trei puturi, "
            "cu un debit total de apa captat de 40 mc/h» (three wells at Chiriacu, 40 m³/h), and for the "
            "hamlet Valea Bujorului «Sursa de apa subterana este alcatuita din 1 foraj … H=120 m».",
         src=GJ, url=GJ_URL,
         notes="Existing situation of 2019. Both intakes of the commune are underground (three wells at "
               "Chiriacu and a 120 m borehole at Valea Bujorului). Boreholes = Groundwater."),
    dict(lau_id="103639", cat="Groundwater", conf="high", year="2023",
         ev="The feasibility study states: «Sursa de apa care consta intr-un front de captare alcatuit din 4 "
            "puturi forate. Capacitatea actuala a sursei de apa este de 7,27 l/s» (the source is a capture "
            "front of four drilled wells, 7.27 l/s).",
         src=GJ, url=GJ_URL,
         notes="Existing situation of 2019 for Hotarele, a single-village system. Four drilled wells = "
               "Groundwater."),
    dict(lau_id="103087", cat="Groundwater", conf="high", year="2022",
         ev="The operator's environmental assessment describes the existing system: «Sistemul de alimentare "
            "cu apă Găiseni: Sursa de apă brută: front de captare apă brută subterană, 4 x 100 m, Q=20 l/"
            "s» (the raw-water source of the Găiseni system is an underground capture front of four 100 m "
            "boreholes, 20 l/s), and the same for the Florești system it supplies.",
         src=EA, url=EA_URL,
         notes="The zonal Găiseni system serves «UAT Găiseni (localitățile Găiseni, Căscioarele și "
               "Carpenișu)» and «UAT Florești (localitățile Florești, Stoienești și Palanca)». Boreholes = "
               "Groundwater."),
    dict(lau_id="102794", cat="Groundwater", conf="high", year="2022",
         ev="The operator's environmental assessment describes the existing Florești system: «Sursa de apă "
            "brută: front de captare apă brută subterană – 2 foraje, H=90 m, Q=10 l/s» (an underground "
            "capture front of two 90 m boreholes, 10 l/s), which the Găiseni zonal system supplies.",
         src=EA, url=EA_URL,
         notes="The assessment names «UAT Florești (localitățile Florești, Stoienești și Palanca)» as served "
               "by the Găiseni system, whose own intake is four 100 m boreholes. Boreholes = Groundwater."),
    dict(lau_id="104047", cat="Groundwater", conf="low", year="2022",
         ev="The operator's environmental assessment describes the Bulbucata zonal system, which «va "
            "deservi 7023 locuitori din trei UAT-uri … UAT Letca Nouă (localitățile Letca Nouă, Milcovăț și "
            "Letca Veche)», and its existing source: «Sursa de apă brută: front de captare apă brută "
            "subterană Bulbucata, 2 foraje Q=5,50 l/s».",
         src=EA, url=EA_URL,
         notes="Utility-level: the source statement belongs to the zonal Bulbucata system, which the "
               "assessment shows serving the whole UAT Letca Nouă; the commune has no intake statement of "
               "its own. Two 120 m boreholes = Groundwater."),
    dict(lau_id="103693", cat="Groundwater", conf="low", year="2022",
         ev="The operator's environmental assessment describes the Bulbucata zonal system, which «va "
            "deservi 7023 locuitori din trei UAT-uri … UAT Iepurești (localitățile Iepurești, Stâlpu și "
            "Gorneni)», and its existing source: «Sursa de apă brută: front de captare apă brută subterană "
            "Bulbucata, 2 foraje Q=5,50 l/s».",
         src=EA, url=EA_URL,
         notes="Utility-level: the source statement belongs to the zonal Bulbucata system, which the "
               "assessment shows serving the whole UAT Iepurești. Two 120 m boreholes = Groundwater."),
    dict(lau_id="154709", cat="Groundwater", conf="high", year="2023",
         ev="The feasibility study states: «Descrierea infrastructurii existente în comuna Toporu: Sursa de "
            "apă brută: front de captare apă brută subterană Toporu, 2 foraje Q=8 l/s» (existing "
            "infrastructure of Toporu commune: the raw-water source is the Toporu underground capture front "
            "of two boreholes, 8 l/s).",
         src=GJ, url=GJ_URL,
         notes="Existing situation of 2019; the Toporu system also supplies Răsuceni, which had no system of "
               "its own. Two boreholes = Groundwater."),

    # ---------------- Giurgiu: communes the county study shows with no system ----------------
    dict(lau_id="101662", documented=True, year="2023",
         ev="The feasibility study states: «Sistemul de alimentare cu apa Calugareni este format din "
            "localitatile componente Calugareni (reședința) si Branistari si nu dispune de sistem "
            "centralizat de alimentare cu apa» (the commune, made up of Călugăreni and Brăniștari, has no "
            "centralised water supply system).",
         src=GJ, url=GJ_URL,
         notes="Documented search, not a time-box gap: the county's 2019 inventory lists no water system for "
               "the commune, so there is no public intake to name. The regional project proposes one of the "
               "thirteen new systems for it."),
    dict(lau_id="105106", documented=True, year="2023",
         ev="The feasibility study states: «Sistemul de alimentare cu apa Singureni cuprinde localitatile "
            "componente Singureni (reședința) si Stejaru si nu dispune de sistem centralizat de alimentare "
            "cu apa».",
         src=GJ, url=GJ_URL,
         notes="Documented search: no centralised water system in the county's 2019 inventory, so no public "
               "intake to name; the regional project includes a new Singureni system."),
    dict(lau_id="105776", documented=True, year="2023",
         ev="The feasibility study states: «Sistemul de alimentare cu apa Valea Dragului cuprinde numai "
            "localitatea Valea Dragului. UAT Valea Dragului nu dispune de sistem centralizat de alimentare "
            "cu apa».",
         src=GJ, url=GJ_URL,
         notes="Documented search: no centralised water system in the county's 2019 inventory. The regional "
               "project proposes a Valea Dragului system fed from boreholes (a project, not an existing "
               "source)."),
    dict(lau_id="102446", documented=True, year="2023",
         ev="The feasibility study states: «Sistemul de alimentare cu apa Daia cuprinde satele Daia si "
            "Plopsoru din UAT Daia si nu dispune in prezent de un sistem centralizat de alimentare cu apa, "
            "sistemul se afla in implementare» (no centralised system at present; the system is being "
            "implemented, with works halted twice).",
         src=GJ, url=GJ_URL,
         notes="Documented search: the commune had no working centralised system in 2019 and the project "
               "that would build one (two 45 m boreholes) was suspended, so no existing public source can "
               "be named."),
    dict(lau_id="179748", documented=True, year="2023",
         ev="The feasibility study states: «Localitatea Cosoba nu dispune de sistem centralizat de "
            "alimentare cu apa» (Cosoba has no centralised water supply system).",
         src=GJ, url=GJ_URL,
         notes="Documented search: no centralised water system in the county's 2019 inventory; the regional "
               "project includes a new Cosoba system."),
    dict(lau_id="179775", documented=True, year="2023",
         ev="The feasibility study states: «Localitatea Sabareni nu dispune de sistem centralizat de "
            "alimentare cu apa» (Săbăreni has no centralised water supply system).",
         src=GJ, url=GJ_URL,
         notes="Documented search: no centralised water system in the county's 2019 inventory; the regional "
               "project includes a new Săbăreni system."),
    dict(lau_id="104788", documented=True, year="2023",
         ev="The feasibility study states: «Comuna Răsuceni nu dispune de sistem de distribuţie apă "
            "potabilă» (Răsuceni commune has no drinking-water distribution system); the zonal Toporu "
            "system is to be extended to it.",
         src=GJ, url=GJ_URL,
         notes="Documented search: the commune had no water system in 2019. The study plans an adduction "
               "from the Toporu underground capture (a project, not an existing source)."),
    dict(lau_id="105295", documented=True, year="2023",
         ev="The feasibility study states: «În prezent această localitate nu dispune de sistem de "
            "distribuţie şi alimentare cu apă potabilă» (at present this locality has no drinking-water "
            "distribution or supply system).",
         src=GJ, url=GJ_URL,
         notes="Documented search: Stănești, Ghizdaru, Oncești and Bălanu had no system in 2019; the "
               "project plans a single 300 m borehole for them (a project, not an existing source)."),
    dict(lau_id="179757", documented=True, year="2022",
         ev="The operator's environmental assessment states: «Comuna Herăști nu dispune în prezent de "
            "sistem de alimentare cu apă potabilă» (Herăști commune has no drinking-water supply system at "
            "present); the project would build four 60 m boreholes for it.",
         src=EA, url=EA_URL,
         notes="Documented search: no working system, so no existing source to name; the four boreholes are "
               "a proposed investment of the 2022 regional project."),

    # ================= Ialomița: Euro Apavol zonal systems =================
    dict(lau_id="105026", cat="Groundwater", conf="high", year="2022",
         ev="The operator's environmental assessment describes the existing Sinești zonal system: «Sistemul "
            "zonal de alimentare cu apă Sinești va deservi circa 5175 locuitori din comuna Sinești "
            "(localitățile Cătrunești, Lilieci, Sinești) și comuna Movilița (localitatea Movilița). "
            "Infrastructura existentă … Sursa de apă brută: front de captare apă brută subterană Sinești, 3 "
            "foraje Q=5,35 l/s».",
         src=EA, url=EA_URL,
         notes="The system's existing intake is three 80 m boreholes at Sinești serving the three villages of "
               "the commune; the project only rehabilitates and extends it. Boreholes = Groundwater."),
    dict(lau_id="104270", cat="Groundwater", conf="low", year="2022",
         ev="The operator's environmental assessment describes the Sinești zonal system, which it says "
            "serves «comuna Movilița (localitatea Movilița)», with the existing source «front de captare apă "
            "brută subterană Sinești, 3 foraje Q=5,35 l/s»; the project only adds the treated-water main to "
            "the Movilița waterworks.",
         src=EA, url=EA_URL,
         notes="Utility-level: the source statement belongs to the zonal Sinești system, which supplies the "
               "village of Movilița; the commune has no intake of its own. Three 80 m boreholes = "
               "Groundwater."),
    dict(lau_id="101056", documented=True, year="2022",
         ev="The operator's environmental assessment states: «În prezent Comuna Bărcănești nu dispune de "
            "sistem de alimentare cu apă potabilă» (Bărcănești commune has no drinking-water supply system "
            "at present); the project would build a six-borehole 100 m front.",
         src=EA, url=EA_URL,
         notes="Documented search: no public system, so no existing source to name; the six 100 m boreholes "
               "are a proposed investment. It agrees with the 2023 county master plan, which lists the "
               "Bărcănești system as still only proposed."),
    dict(lau_id="100870", documented=True, year="2022",
         ev="The operator's environmental assessment states: «În prezent în aceste localități nu există "
            "sisteme de alimentare şi nici investiții în derulare (faza de proiectare şi/sau execuție)» (at "
            "present these localities have no supply systems and no works under way); it proposes a five-"
            "borehole 100 m front for Armășești.",
         src=EA, url=EA_URL,
         notes="Documented search: no public system, so no existing source to name; the borehole front is a "
               "proposed investment."),
    dict(lau_id="103960", documented=True, year="2022",
         ev="The operator's environmental assessment states: «În prezent în aceste localități nu există "
            "sisteme de alimentare şi nici investiții în derulare (faza de proiectare şi/sau execuție)» (at "
            "present these localities have no supply systems and no works under way); Jilavele is to be fed "
            "from the proposed Armășești front.",
         src=EA, url=EA_URL,
         notes="Documented search: no public system, so no existing source to name; the connection to the "
               "proposed Armășești borehole front is a project."),

    # ================= Prahova: units supplied from local wells =================
    *[dict(lau_id=lau, cat="Groundwater", conf="medium", year="2019", src=PH, url=PH_URL,
           ev="The county drinking-water report counts the units «aprovizionate exclusiv din surse locale "
              "(fantani publice, individuale, pompe de mana)» — supplied exclusively from local sources: "
              "public wells, individual wells and hand pumps — and names "
              + name + " among the twelve.",
           notes="No centralised supply: the report's own list of the 12 units supplied only from local "
                 "wells and hand pumps (page 6), so every drinking-water point of the commune is a well. "
                 "Wells = Groundwater. Data year 2019.")
       for lau, name in [("136134", "Vărbilău"), ("135020", "Râfov"), ("133919", "Lapoș"),
                         ("135128", "Salcia"), ("134853", "Provița de Jos"),
                         ("134899", "Provița de Sus")]],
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
