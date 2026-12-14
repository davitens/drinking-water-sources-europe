#!/usr/bin/env python3
"""Build data/search/RO_RO21.csv from the evidence collected for Nord-Est (RO21).

Every entry below comes from a document that was downloaded and read in full; the
quote is the source's own wording (English translation, short Romanian original in
brackets). Places not listed stay status="no source found", notes="not searched
(time box)".

    python data/search/RO_RO21/build_csv.py
"""
import csv
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parents[3]
OUT = BASE / "data/search/RO_RO21.csv"
POP = BASE / "data/search/RO_RO21/municipalities.csv"

APAVITAL = "https://www.apavital.ro/uploads/pages/438089/BROSURA%20APAVITAL.pdf"
BACAU_MP = "https://adibacau.ro/wp-content/uploads/bsk-pdf-manager/2022/03/Cap_2_Rev1.pdf"
BACAU_DSP = "https://www.aspjbacau.ro/index.php?option=com_content&view=article&id=418"
NEAMT_MP = "https://www.adiaquaneamt.ro/wp-content/uploads/2014/07/REV.-Cap-2-Analiza-situatiei-existente.pdf"
VASLUI_RIM = ("https://anmap.gov.ro/documents/29689/71289772/"
              "RIM%20AQUAVAS%20SA%20-%20modificar%20rev.%201.pdf")
BOTOSANI_MP = ("https://www.apabotosani.ro/documente/masterplan/"
               "Cap%202%20-%20Analiza%20situatiei%20existente_febr%202016.pdf")
SV_DSP = ("https://www.dspsv.ro/uploads/Rapoarte%20apa%202024/"
          "Raport%20judetean%20calitatea%20apei%20potabile%202024.pdf")
SV_SIDU = ("https://www.comunamoara.ro/wp-content/uploads/2021/07/"
           "2.6.-Echiparea-Tehnico-Edilitara_SIDU-Suceava.pdf")
VICOV = "https://primaria-vicovudesus.ro/comunitate/prezentare-generala/"
SV_CAMP = "https://campulungmoldovenesc.ro/files/infoHCL/anexa-3_2023-12-07-110644_mvfy.pdf"

ROWS = []
CUR = {"county": "Iaşi"}


def add(name, category, confidence, evidence, source_name, url, year, notes):
    ROWS.append(dict(name=name, category=category, confidence=confidence,
                     evidence=evidence, source_name=source_name, url=url,
                     year=year, notes=notes, county=CUR["county"]))


# --- Iasi county: APAVITAL (the regional operator) lists, for each source, the
# communes it supplies. Surface sources -------------------------------------------------
APAV = "APAVITAL S.A. (Iasi regional water operator), water sources booklet"
for name, quote in [
    ("Hârlău", "Parcovaci reservoir supplies Hârlău town, Pârcovaci and the communes Deleni, Scobinți, Ceplenița and Cotnari"),
    ("Deleni", "Parcovaci reservoir supplies Hârlău town, Pârcovaci and the communes Deleni, Scobinți, Ceplenița and Cotnari"),
    ("Scobinţi", "Parcovaci reservoir supplies Hârlău town, Pârcovaci and the communes Deleni, Scobinți, Ceplenița and Cotnari"),
    ("Cepleniţa", "Parcovaci reservoir supplies Hârlău town, Pârcovaci and the communes Deleni, Scobinți, Ceplenița and Cotnari"),
    ("Cotnari", "Parcovaci reservoir supplies Hârlău town, Pârcovaci and the communes Deleni, Scobinți, Ceplenița and Cotnari"),
]:
    add(name, "Surface water", "medium",
        f"{quote} (source text: \"Lac de acumulare Parcovaci - ... deservește orașul Hârlău, localitatea Pârcovaci, comunele Deleni, Scobinți, Ceplenița și Cotnari\").",
        APAV, APAVITAL, "undated",
        "Lake-reservoir source named for the commune by the operator; the communе is fed through the Hârlău treatment plant.")

for name in ["Belceşti", "Coarnele Caprei", "Focuri", "Gropniţa"]:
    add(name, "Surface water", "medium",
        "Tansa reservoir feeds the Belcești treatment plant and supplies the communes Belcești, Coarnele Caprei, Focuri and Gropnița (source text: \"Lac de acumulare Tansa ... deservește comunele Belcești, Coarnele Caprei, Focuri și Gropnița\").",
        APAV, APAVITAL, "undated", "Lake-reservoir source named for the commune by the operator.")

for name in ["Ţibăneşti", "Tansa", "Ipatele", "Dagâţa", "Mironeasa"]:
    add(name, "Surface water", "medium",
        "Tungujei reservoir feeds the Țibănești treatment plant and supplies the communes Țibănești, Tansa, Ipatele, Dagâța and Mironeasa (source text: \"Lac de acumulare Tungujei ... deservește comunele: Țibănești, Tansa, Ipatele, Dagâța și Mironeasa\").",
        APAV, APAVITAL, "undated", "Lake-reservoir source named for the commune by the operator.")

for name in ["Gorban", "Moşna", "Răducăneni"]:
    add(name, "Surface water", "low",
        "A caisson intake in the Prut at Gorban supplies the communes Gorban, Moșna and Răducăneni (source text: \"Cheson Prut Gorban - asigură un debit de 30 litri/secundă și deservește comunele Gorban, Moșna și Răducăneni\").",
        APAV, APAVITAL, "undated",
        "Utility-level: river-bank caisson in the Prut, named for the three communes.")

for name in ["Victoria", "Probota", "Golăieşti"]:
    add(name, "Surface water", "low",
        "A caisson intake in the Prut at Sculeni supplies the communes Victoria, Probota and Golăești (source text: \"Cheson Prut Sculeni - ... deservește comunele Victoria, Probota și Golăești\").",
        APAV, APAVITAL, "undated",
        "Utility-level: river-bank caisson in the Prut, named for the three communes.")

add("Vlădeni", "Surface water", "medium",
    "Hălceni reservoir feeds the Vlădeni treatment plant and supplies Vlădeni and the neighbouring villages (source text: \"Lac de acumulare Hălceni - asigură un debit de 30 litri/secundă în S.T.A.P. Vlădeni și deservește localitățile Vlădeni, Borșa, Iacobeni, Alexandru Cel Bun, Broșteni și Vâlcele\"). The county public-health report gives the same source for the Vlădeni-Victoria supply zone: \"Sursa de suprafață râul Prut în amestec cu Sursa de suprafață Acumulare Hălceni\".",
    "APAVITAL S.A.; Direcția de Sănătate Publică Iași, county drinking-water report 2024",
    APAVITAL, "undated",
    "Reservoir source. The same page also lists the Prut intake; both are surface water.")

# --- Iasi county: groundwater sources ------------------------------------------------
TIM = ("The Timișești source (two drainage galleries in the Moldova-Ozana terrace, plus the Zvorănești, "
       "Mișlovoști/Verșeni and Moțca well fields) is groundwater and supplies the city of Iași and the communes "
       "Răchiteni, Miroslovești, Ciohorăni, Mogoșești-Siret, Hălăucești, Mircești, Butea, Strunga, Târgu Frumos, "
       "Bălțați, Podu Iloaiei, Erbiceni, Lețcani, Dumești and Valea Lupului (source text: \"constă într-o captare a "
       "stratului acvifer ... realizând, prin Drenul Vechi și Drenul Nou, alimentarea cu apă potabilă a municipiului "
       "Iași, precum și a comunelor Răchiteni, Miroslovești, Ciohăreni, Mogoșești-Siret, Hălăucești, Mircești, Butea, "
       "Strunga, Târgu Frumos, Bălțați, Podu Iloaiei, Erbiceni, Lețcani, Dumești și Valea Lupului\").")
for name in ["Răchiteni", "Mirosloveşti", "Ciohorăni", "Mogoşeşti-Siret",
             "Hălăuceşti", "Mirceşti", "Butea", "Strunga", "Bălţaţi", "Erbiceni",
             "Leţcani", "Dumeşti", "Valea Lupului", "Târgu Frumos", "Podu Iloaiei"]:
    add(name, "Groundwater", "medium", TIM, APAV, APAVITAL, "undated",
        "Drainage-gallery / well-field source named for the commune by the operator.")

add("Paşcani", "Groundwater", "medium",
    "Pașcani is supplied from the Verșeni and Moțca well fields (source text: \"Front puțuri captare Verșeni - asigură un debit de circa 130 litri/secundă și deservește municipiul Iași și orașul Pașcani. Front puțuri captare Moțca - ... deservește orașul Pașcani\").",
    APAV, APAVITAL, "undated", "Both sources for Pașcani are well fields.")

add("Cristeşti", "Groundwater", "medium",
    "Cristești is supplied from the Cristești well field (source text: \"Front puțuri captare Cristești - asigură un debit de circa 10 litri/secundă și deservește comuna Cristești\").",
    APAV, APAVITAL, "undated", "Well field named for the commune.")

add("Iaşi", "Surface water", "medium",
    "The Iași system takes 5,000 l/s from the Prut at Țuțora and 1,150 l/s from the Chirița reservoir, against 635–1,500 l/s from the Timișești drainage galleries, so surface water is the larger part (source text: \"Priza Prut Țuțora - asigură un debit de 5.000 litri/secundă ... deservește municipiul Iași\"; \"Lac Chirița - asigură un debit de 1.150 litri/secundă ... municipiul Iași\"; \"Dren Vechi Timișești ... 185-300 litri/secundă\"; \"Dren Nou Timișești ... 450-1.200 litri/secundă\").",
    APAV, APAVITAL, "undated",
    "Share read from the intake capacities published by the operator, not from a stated percentage.")

# --- Bacau county -------------------------------------------------------------------
CUR["county"] = "Bacău"
BAC_TOWNS = ("The county master plan names the main sources: the Uz river through the Poiana Uzului reservoir for "
             "Bacău and the Trotuș valley towns (Moinești, Dărmănești, Târgu Ocna, Onești), the Ciobănuș stream for "
             "Comănești, the Gherăiești and Mărgineni well fields for Bacău, and the Poiana Morii well field for "
             "Buhuși (source text: \"Principalele surse de alimentare cu apă sunt râul Uz, prin Lacul Poiana Uzului, "
             "pentru oraşul Bacău şi pentru oraşele din valea Trotuşului (Moineşti, Dărmăneşti, Tg. Ocna, Oneşti), "
             "Râul Ciobănuş pentru oraşul Comăneşti, fronturile de captare Gherăieşti şi Mărgineni pentru oraşul "
             "Bacău şi frontul de captare Poiana Morii pentru oraşul Buhuşi\").")
for name in ["Oneşti", "Moineşti", "Dărmăneşti", "Târgu Ocna"]:
    add(name, "Surface water", "medium", BAC_TOWNS,
        "Actualizare Master Plan, județul Bacău, cap. 2", BACAU_MP, "2017",
        "Reservoir (Poiana Uzului) source named for the town.")
add("Comăneşti", "Surface water", "medium", BAC_TOWNS,
    "Actualizare Master Plan, județul Bacău, cap. 2", BACAU_MP, "2017",
    "Stream intake (Ciobănuș) named for the town.")
add("Buhuşi", "Groundwater", "medium", BAC_TOWNS,
    "Actualizare Master Plan, județul Bacău, cap. 2", BACAU_MP, "2017",
    "Well field (Poiana Morii) named for the town.")

add("Bacău", "Surface water", "medium",
    "The county public-health report states that surface water is 80% and deep groundwater 20% of the supply of the "
    "central water plants serving the county's main towns, and names the Uz reservoir as the surface source for "
    "Bacău (source text: \"Procentual, apa de suprafata reprezinta 80%, iar apele de profunzime 20% din sursele de "
    "alimentare cu apa pentru instalatiile centrale de apa ce alimenteaza principalele localitati ale judetului "
    "Bacau\"; \"lacul Uz ... furnizeaza apa pentru loc. Bacau, Onesti, Moinesti, Darmanesti, Dofteana, Tg.Ocna, "
    "Tg. Trotus, com Pirgaresti\").",
    "Direcția de Sănătate Publică Bacău, county water-supply report", BACAU_DSP, "2013",
    "Share is the county figure for the central plants; Bacău also has the Gherăiești/Mărgineni well fields (20%).")

for name in ["Dofteana", "Târgu Trotuş", "Pârgăreşti"]:
    add(name, "Surface water", "low",
        "The county public-health report lists the locality among those served from the Uz reservoir through the "
        "Dărmănești and Bacău rapid-filter plants (source text: \"lacul Uz ... furnizeaza apa pentru loc. Bacau, "
        "Onesti, Moinesti, Darmanesti, Dofteana, Tg.Ocna, Tg. Trotus, com Pirgaresti\").",
        "Direcția de Sănătate Publică Bacău, county water-supply report", BACAU_DSP, "2013",
        "Utility-level: locality named in the Uz reservoir supply list.")

add("Slănic Moldova", "Groundwater", "medium",
    "The town is supplied from a drainage gallery next to the Slănic stream (source text: \"dren Slanic cu un debit de "
    "700 m.c./zi ce furnizeaza apa pentru loc. Slanic Moldova\"; the master plan lists it as \"Dren pârâu Slănic ... "
    "Zonă de alimentare: Slănic Moldova\").",
    "Direcția de Sănătate Publică Bacău; Actualizare Master Plan județul Bacău", BACAU_DSP, "2013",
    "Drainage gallery in the stream bank (groundwater), not a surface intake.")

BAC_GW = ("The county master plan's table of groundwater capture fronts gives this commune as the supply zone "
          "(\"Zonă de alimentare\") of a borehole/drain front (source text: \"Capacităţile fronturilor de captare apă "
          "subterană ... Front {front} | {tip} | {cap} | {zone}\").")
for name, front, tip, cap, zone in [
    ("Căiuţi", "Căiuţi", "Foraje", "6", "Căiuţi"),
    ("Cleja", "Cleja", "Foraje", "0.7", "Cleja"),
    ("Coloneşti", "Coloneşti", "Drenuri", "10", "Coloneşti"),
    ("Coţofăneşti", "Coţofăneşti", "Foraje", "7", "Coţofăneşti"),
    ("Dealu Morii", "Dealu Morii", "Foraje", "18", "Dealu Morii"),
    ("Faraoani", "Fărăoani", "Foraje", "4.7", "Fărăoani"),
    ("Filipeşti", "Filipeşti", "Foraje", "21.5", "Filipeşti"),
    ("Găiceana", "Găiceana", "Foraje", "8.5", "Găiceana"),
    ("Gioseni", "Gioseni", "Foraje", "1.3", "Gioseni"),
    ("Helegiu", "Helegiu", "Foraje", "19.7", "Helegiu"),
    ("Hemeiuş", "Hemeiuş", "Foraje", "10", "Hemeiuş"),
    ("Huruieşti", "Huruieşti", "Foraje", "5", "Huruieşti"),
    ("Iteşti", "Iţeşti", "Foraje", "5", "Iţeşti"),
    ("Izvoru Berheciului", "Izvoru Berheciului", "Foraje", "11", "Izvoru Berheciului"),
    ("Lipova", "Lipova", "Foraje", "5", "UAT Lipova"),
    ("Luizi-Călugăra", "Luizi Călugăra", "Foraje", "7", "UAT Luizi Călugăra"),
    ("Măgura", "Măgura", "Foraje", "5.6", "UAT Măgura"),
    ("Motoşeni", "Motoşeni", "Foraje", "3", "UAT Motoşeni"),
    ("Negri", "Negri", "Foraje", "5", "UAT Negri"),
    ("Nicolae Bălcescu", "Nicolae Balcescu", "Foraje", "27", "UAT Nicolae Bălcescu"),
    ("Orbeni", "Orbeni", "Foraje", "25", "UAT Orbeni"),
    ("Palanca", "Palanca", "Foraje", "1.7", "UAT Palanca"),
    ("Pânceşti", "Pînceşti", "Foraje", "10", "UAT Pînceşti"),
    ("Parava", "Parava", "Foraje", "38", "UAT Parava"),
    ("Podu Turcului", "Podu Turcului", "Foraje", "18", "UAT Podu Turcului"),
    ("Prăjeşti", "Prăjeşti", "Foraje", "7.8", "UAT Prăjeşti"),
    ("Răcăciuni", "Răcăciuni", "Foraje", "25", "UAT Răcăciuni"),
    ("Răchitoasa", "Răchitoasa", "Foraje", "1", "UAT Răchitoasa"),
    ("Sănduleni", "Sănduleni", "Foraje", "5", "UAT Sănduleni"),
    ("Sărata", "Sărata", "Foraje", "1.7", "UAT Sărata"),
    ("Sascut", "Sascut", "Foraje şi drenuri", "37.4", "UAT Sascut"),
    ("Săuceşti", "Săuceşti", "Foraje", "21.5", "UAT Săuceşti"),
    ("Scorţeni", "Scorţeni", "Foraje", "11", "UAT Scorţeni"),
    ("Ştefan cel Mare", "Ştefan cel Mare", "Drenuri", "5.2", "UAT Ştefan cel Mare"),
    ("Tătărăşti", "Cornii de sus", "Foraje", "3.5", "UAT Tătărăşti"),
    ("Traian", "Traian", "Foraje", "65.4", "UAT Traian"),
    ("Valea Seacă", "Valea Seaca", "Foraje", "3.2", "UAT Valea Seaca"),
]:
    add(name, "Groundwater", "medium",
        BAC_GW.format(front=front, tip=tip, cap=cap, zone=zone),
        "Actualizare Master Plan, județul Bacău, cap. 2", BACAU_MP, "2017",
        f"Borehole/drain front of {cap} l/s. The table is the operator's list of capture fronts by supply zone.")

# --- Neamt county -------------------------------------------------------------------
CUR["county"] = "Neamţ"
NEAMT_SYS = ("The county master plan's table of main drinking-water sources gives the capacity and the supply zone of "
             "each source (source text: \"Judetul Neamt - Principalele surse de apa potabila ... Front de captare "
             "Vaduri | 678 | Piatra Neamt + imprejurimi\"; \"Front de captare Simionesti | 540 | Roman\"; \"Front de "
             "captare Lunca | 58 | Targu Neamt + imprejurimi\"; \"Lac Batca Doamnei + UTA | 185 | Piatra Neamt + "
             "imprejurimi\").")
add("Piatra Neamţ", "Groundwater", "medium", NEAMT_SYS,
    "Master Plan județul Neamț, cap. 2 (analiza situației existente)", NEAMT_MP, "2014",
    "The Vaduri well field (64 boreholes, 678 l/s) is about 4 times the Bâtca Doamnei lake intake (185 l/s); the "
    "kind is read from the capacities in the same table, not from a stated percentage.")
add("Roman", "Groundwater", "medium", NEAMT_SYS,
    "Master Plan județul Neamț, cap. 2 (analiza situației existente)", NEAMT_MP, "2014",
    "Simionești front: 101 boreholes plus a drain, 540 l/s (source text: \"Front captare Simionesti | 101 foraje + "
    "dren | 540 | W03 - Roman\").")
add("Târgu Neamţ", "Groundwater", "medium", NEAMT_SYS,
    "Master Plan județul Neamț, cap. 2 (analiza situației existente)", NEAMT_MP, "2014",
    "Lunca front: 19 boreholes, 58 l/s; Preutești drain is the emergency source.")

NEAMT_PN = ("The commune is supplied from the Piatra Neamț system, whose sources are the Vaduri groundwater front and "
            "the Bâtca Doamnei lake (source text: \"Sistemul de alimentare cu apa al oraşului Piatra Neamţ alimenteaza "
            "şi comuna {name}\").")
for name in ["Alexandru cel Bun", "Dumbrava Roşie", "Gârcina", "Girov", "Roznov",
             "Săvineşti", "Zăneşti", "Podoleni"]:
    add(name, "Groundwater", "low", NEAMT_PN.format(name=name),
        "Master Plan județul Neamț, cap. 2 (analiza situației existente)", NEAMT_MP, "2014",
        "Utility-level: supplied by the Piatra Neamț system (Vaduri well field about 4 times the lake intake).")

NEAMT_TN = ("The commune is supplied from the Târgu Neamț system, whose source is the Lunca groundwater front "
            "(source text: \"Sistemul alimentează oraşul Târgu Neamţ şi comunele conectate Agapia, Băltăteşti, "
            "Grumăzeşti, Răuceşti, Timişeşti şi Vânători Neamţ\").")
for name in ["Agapia", "Bălţăteşti", "Grumăzeşti", "Răuceşti", "Timişeşti", "Vânători-Neamţ"]:
    add(name, "Groundwater", "low", NEAMT_TN,
        "Master Plan județul Neamț, cap. 2 (analiza situației existente)", NEAMT_MP, "2014",
        "Utility-level: supplied by the Târgu Neamț system (Lunca well field). Agapia also has one hamlet on a "
        "surface source and one on groundwater.")

# --- Vaslui county ------------------------------------------------------------------
CUR["county"] = "Vaslui"
add("Vaslui", "Surface water", "medium",
    "The regional project's environmental report states that 80% of the water distributed in Vaslui comes from the "
    "Solești reservoir and the rest from the Bârlad river and the Pușcași reservoir (source text: \"statia de tratare "
    "Delea ... sunt tratate apele proveniente de la sursa principala, acumularea Solesti (cca. 80% din volumul total "
    "de apa distribuita), restul de 20% fiind asigurat din r. Barlad si acumularea Puscasi\").",
    "Raport privind impactul asupra mediului, AQUAVAS S.A. Vaslui", VASLUI_RIM, "undated",
    "80/20 surface/other; the underground sources of the system are in conservation.")
add("Muntenii de Jos", "Surface water", "low",
    "Muntenii de Jos is connected to the Vaslui town network, which is 80% supplied from the Solești reservoir "
    "(source text: \"Alimentarea cu apa a localitatii Muntenii de Jos, comuna Muntenii de Jos se realizeaza prin "
    "intermediul unui bransament la reteaua de distributie a apei din municipiul Vaslui\").",
    "Raport privind impactul asupra mediului, AQUAVAS S.A. Vaslui", VASLUI_RIM, "undated",
    "Utility-level: fed from the Vaslui system.")

for name, src in [("Bârlad", "Cuibul Vulturilor"), ("Huşi", "the Prut at Pogănești"),
                  ("Negreşti", "the Cazănești reservoir")]:
    add(name, "Surface water", "medium",
        f"The town is supplied from {src} (source text for Bârlad: \"surse de suprafata: acumularea Cuibul "
        f"Vulturilor\"; Huși: \"Statia de pompare apa bruta de la captarea Poganesti Prut\"; Negrești: \"sursa de apa "
        f"o reprezinta acumularea Cazanesti\").",
        "Raport privind impactul asupra mediului, AQUAVAS S.A. Vaslui", VASLUI_RIM, "undated",
        "Reservoir or river intake named for the town.")

# --- Botosani county ----------------------------------------------------------------
CUR["county"] = "Botoşani"
BOT = "Actualizare Master Plan, județul Botoșani, cap. 2"
add("Botoşani", "Surface water", "medium",
    "The city system is fed from the Bucecea reservoir on the Siret (source text: \"Sistemul de alimentare cu apa "
    "Botoșani este alimentat din acumularea Bucecea, realizată pe râul Siret\").",
    BOT, BOTOSANI_MP, "2016", "Reservoir source; the town also has a bank-filtration gallery of 20-25 l/s in Bucecea.")
add("Darabani", "Surface water", "medium",
    "Darabani is supplied through a bank intake in the Prut (source text: \"Priza de mal in râul Prut pentru "
    "alimentarea statiei de tratare Darabani\").",
    BOT, BOTOSANI_MP, "2016", "River bank intake.")
add("Dorohoi", "Surface water", "medium",
    "Dorohoi is supplied from the Bucecea reservoir: the master plan's system table gives \"Captare (tip, "
    "capacitate): Acumularea Bucecea\" and states that the water distributed in Dorohoi comes from the Bucecea "
    "treatment plant (source text: \"Apa distribuită în Dorohoi provine de la Stația de tratare a apei potabile "
    "Bucecea\").",
    BOT, BOTOSANI_MP, "2016", "Reservoir source shared with Botoșani city.")

add("Săveni", "Groundwater", "medium",
    "Săveni is supplied from boreholes in the Bășeu floodplain (source text: \"La Săveni există altă captare a "
    "freaticului din lunca râului Bășeu, prin foraje cu adâncimi de 5,5 - 12 m\").",
    BOT, BOTOSANI_MP, "2016", "Shallow boreholes in the river floodplain.")
add("Ştefăneşti", "Groundwater", "medium",
    "Ștefănești draws from 11 boreholes in the Bășeu floodplain (source text: \"La Ștefănești există captarea "
    "freaticului din lunca râului Bășeu s-a realizat prin 11 foraje\").",
    BOT, BOTOSANI_MP, "2016", "Boreholes; the plan notes a future bank-infiltration variant.")

# --- Suceava county -----------------------------------------------------------------
CUR["county"] = "Suceava"
add("Suceava", "Groundwater", "medium",
    "The urban strategy states that the Berchișești groundwater source (75 wells) is the main source and Mihoveni "
    "(Suceava river) the second (source text: \"Sursa Berchișești (apă subterană) - sursa principală, prezintă 75 de "
    "puțuri de colectare\"; \"Sursa Mihoveni (apă de suprafață) tratează apa captată din râul Suceava\").",
    "Strategia integrată de dezvoltare urbană a zonei urbane Suceava", SV_SIDU, "2021",
    "Two sources; the document calls the well field the main one. A 2023 study of the same system says the "
    "Mihoveni surface intake and its treatment plant are now in conservation (\"În prezent, sursa de apă de "
    "suprafață Mihoveni se află în stadiu de conservare\"), so the city runs on groundwater.")
add("Vicovu de Sus", "Groundwater", "medium",
    "The town's main source is groundwater from four boreholes (source text: \"În orașul Vicovu de Sus, principala "
    "sursă de apă o constituie apa subterană, alimentarea cu apă realizându-se prin extragerea din puțuri forate\").",
    "Primăria orașului Vicovu de Sus", VICOV, "undated", "Municipal page.")

SV_ZAP = ("The county drinking-water report gives the source of this supply zone as deep groundwater (source text: "
          "\"ZAP afectat {zap} - Sursa de apă sursa de profunzime\").")
for name, zap in [("Dolhasca", "DOLHASCA"), ("Bogdăneşti", "BOGDĂNEȘTI"), ("Forăşti", "FORĂȘTI"),
                  ("Siminicea", "SIMINICEA"), ("Cacica", "CACICA"), ("Vereşti", "VEREȘTI"),
                  ("Salcea", "SALCEA")]:
    add(name, "Groundwater", "medium", SV_ZAP.format(zap=zap),
        "Direcția de Sănătate Publică Suceava, county drinking-water report 2024", SV_DSP, "2024",
        "Supply-zone (ZAP) name matched to the commune; the report names deep groundwater as the zone's source.")
add("Solca", "Surface water", "medium",
    "The Solca supply zone is fed from the Solcuța reservoir (source text: \"ZAP afectat SOLCA - Sursa de apă: "
    "suprafață, acumularea Solcuța\").",
    "Direcția de Sănătate Publică Suceava, county drinking-water report 2024", SV_DSP, "2024",
    "Reservoir source in the town's supply zone.")


SV_STRAT = ("Studiu de specialitate - serviciul de alimentare cu apă și canalizare, "
            "municipiul Câmpulung Moldovenesc (ACET Suceava service area)")
for name, quote, cat, note in [
    ("Câmpulung Moldovenesc",
     "raw water is taken from the Sadova and Aeroport well fields (source text: \"Pentru alimentarea cu apa a "
     "orașului Câmpulung Moldovenesc, apa bruta se captează din câmpurile de puțuri Sadova și Aeroport\")",
     "Groundwater", "Two well fields only; no surface intake."),
    ("Fălticeni",
     "the system has three sources, two of them groundwater (Baia 1 and Baia 2) and one surface intake on the "
     "Moldova river (Baia 3); the Baia 3 treatment plant is in conservation and the two well fields cover the "
     "demand (source text: \"Sistemul Fălticeni este alimentat cu apa din trei surse: 2 surse subterane Baia 1 și "
     "Baia 2 și o sursa de suprafața Baia 3\"; \"Stația de tratare se afla in prezent in conservare, debitul "
     "furnizat de câmpurile Baia I și II fiind suficient\")",
     "Groundwater", "Two of three sources are wells and the surface plant is in conservation."),
    ("Rădăuți",
     "raw water comes from the Măneuți well field of 36 wells along the Suceava river (source text: \"Apa bruta "
     "este captata din sursa subterana situata de-a lungul Râului Suceava de la Câmpul de puțuri Măneuți\"; "
     "\"Câmpul de puțuri Măneuți este format din 36 de puțuri\")",
     "Groundwater", "Well field only."),
    ("Vatra Dornei",
     "raw water is taken from the Dorna river, the town's main resource, at 285 l/s (source text: \"Apa brută "
     "este captată din râul Dorna (resursa de apă de suprafață) ... Cu o capacitate estimată de 285 l/s, priza de "
     "captare la râul Dorna este principala resursa de apă a orașului Vatra Dornei\")",
     "Surface water", "River intake; no backup resource."),
    ("Gura Humorului",
     "raw water is taken only from the Voroneț well field (source text: \"Apa bruta este captata exclusiv din "
     "sursa de apa subterana situata de-a lungul râului Moldova, din Câmpul de puțuri Voroneț, ce consta din 8 "
     "puțuri de medie adâncime ... capacitate combinata proiectata de 80 l/s\")",
     "Groundwater", "Well field only."),
    ("Liteni",
     "the town is supplied from two groundwater sources, a six-well field on the Suceava and a borehole on the "
     "Siret (source text: \"Alimentarea cu apa a orașului Liteni este asigurata din doua surse de apa subterane\")",
     "Groundwater", "Wells only."),
    ("Broşteni",
     "the town is supplied from groundwater, a drainage gallery in the Neagra stream bed (source text: \"Orașul "
     "Broșteni este alimentat cu apa din sursa subterana. Sursa de captare a fost executata în albia dreapta a "
     "pârâului Neagra ... prin intermediul a 5 ramuri de dren\")",
     "Groundwater", "Drainage gallery in the stream bed."),
    ("Siret",
     "the town's main source is the Austriac well, a dug well of 9-11 l/s (source text: \"Puțul Austriac "
     "reprezintă principala sursa de apa a orașului Siret\")",
     "Groundwater", "Dug well; the town also has other wells."),
]:
    add(name, cat, "medium", quote, SV_STRAT, SV_CAMP, "2023", note)


def key(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower().replace("ş", "s").replace("ţ", "t").replace("ă", "a").replace("â", "a").replace("î", "i")
    for p in ("municipiul ", "orasul ", "oras ", "comuna ", "com. "):
        if s.startswith(p):
            s = s[len(p):]
    return "".join(c for c in s if c.isalnum())


municipalities = list(csv.DictReader((BASE / "data/search/RO_RO21/municipalities.csv").open()))
by_key = {}
for m in municipalities:
    by_key.setdefault(key(m["LAU_NAME"]), []).append(m)

matched, unmatched = {}, []
for r in ROWS:
    hits = [h for h in by_key.get(key(r["name"]), [])
            if r["county"] is None or key(h["county"]) == key(r["county"])]
    if len(hits) != 1:
        unmatched.append((r["name"], r["county"], len(hits)))
        continue
    matched[hits[0]["LAU_ID"]] = (r, hits[0])

print("unmatched evidence names:", unmatched)
print("matched LAU rows:", len(matched), "of", len(municipalities))

def pop(m):
    try:
        return str(int(float(m["POP_2021"])))
    except (TypeError, ValueError):
        return ""


HEADER = ["country", "lau_id", "municipality", "population", "current_category",
          "current_value_type", "found_category", "confidence", "evidence",
          "source_name", "source_url", "year", "status", "notes"]

with OUT.open("w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    for m in municipalities:
        r = matched.get(m["LAU_ID"])
        if r:
            e = r[0]
            w.writerow(["RO", m["LAU_ID"], m["LAU_NAME"], pop(m), "", "",
                        e["category"], e["confidence"], e["evidence"], e["source_name"],
                        e["url"], e["year"], "found", e["notes"]])
        else:
            w.writerow(["RO", m["LAU_ID"], m["LAU_NAME"], pop(m), "", "", "", "",
                        "", "", "", "", "no source found", "not searched (time box)"])
print("wrote", OUT)
