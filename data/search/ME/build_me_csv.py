import csv, os

STUDY = "https://wapi.gov.me/download/35228998-60ae-481a-a8f3-e2fd1925e5d3?version=1.0"
REG = "https://wapi.gov.me/download/a666511b-5489-4968-ba24-461d292e951f?version=1.0"
STUDY_NAME = ("Ministarstvo održivog razvoja i turizma / AMPLITUDO — Revizija i ažuriranje "
              "'Projekcije dugoročnog snabdijevanja vodom Crne Gore', knjiga 1")

rows = [
 dict(lau_id="ME-01", municipality="Andrijevica", population=3910,
  found_category="Groundwater", confidence="high",
  evidence=("The town is supplied only from the Krkori spring: 'Gradski dio područja Andrijevice "
            "snabdijeva se vodom sa izvorišta Krkori koji je kaptiran 1984. godine'; the study adds "
            "'Voda je izvorskog tipa' and that the spring drains a karst aquifer."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Single public-supply source in the national register (Krkori). Study §1.1.3. "
         "Village water comes from 9 small spring-fed rural systems. "
         "List ID: ISO 3166-2:ME (geoBoundaries shapeID 59799669B93063361678836). "
         "Register: " + REG)),

 dict(lau_id="ME-02", municipality="Bar", population=45812,
  found_category="Groundwater", confidence="high",
  evidence=("The Bar system 'čija je izgradnja započela 1929. kaptažom izvora Sustaš' consists of "
            "11 intakes with 19 abstraction structures, all springs and wells (Zaljevo, Kajnak, Brca, "
            "Sustaš, Turčini, Vrelo-Čanj, wells BN1/BN2, Velje oko, Orahovsko polje). Bar also takes "
            "water from the regional system, which is fed by the Bolje sestre karst spring."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.2.3.1. No surface intake listed for Bar in the register. "
         "List ID: ISO 3166-2:ME (59799669B22511566400758). Register: " + REG)),

 dict(lau_id="ME-03", municipality="Berane", population=24645,
  found_category="Groundwater", confidence="high",
  evidence=("'Stanovništvo opštine Berane snabdijeva se vodom sa više izvorišta': Manastirsko vrelo "
            "85 l/s, Merića vrelo 200 l/s and Dapsićko vrelo 45–100 l/s — all three are springs, "
            "and water is delivered by gravity."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.3.3.1. Register lists the same three springs. "
         "List ID: ISO 3166-2:ME (59799669B93779420845023). Register: " + REG)),

 dict(lau_id="ME-04", municipality="Bijelo Polje", population=38662,
  found_category="Groundwater", confidence="high",
  evidence=("'Cjelokupno područje se snabdijeva vodom iz izvora rijeke Bistrice, koji se nalazi 8 km "
            "južno od grada' — the intake is the spring (vrelo) at the head of the Bistrica, captured "
            "and delivered by gravity."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.4.3.1; the register names a single source, 'Vrelo Bistrice'. "
         "List ID: ISO 3166-2:ME (59799669B20349667855259). Register: " + REG)),

 dict(lau_id="ME-05", municipality="Budva", population=27445,
  found_category="Groundwater", confidence="medium",
  evidence=("'Snabdjevanje pitkom vodom se prevashodno obezbjeđuje iz izvorišta Rijeka Reževići'; "
            "despite the name this is a karst spring (minimum 50–60 l/s, 400 l/s in the wet season) "
            "captured by a 347 m adit, and the other local intakes (Podgorska vrela, Buljarica "
            "borehole, Piratac, Loznica) are springs or wells. The regional system it supplements is "
            "fed by the Bolje sestre karst spring."),
  source_name="DOO Vodovod i kanalizacija Budva — Istorijat; Plan zaštite i spašavanja opštine Budva (2021)",
  source_url="https://vodovodbudva.me/home-1/istorijat/", year="2021", status="found",
  notes=("Utility statement plus municipal plan (Tabela 2: Reževići 50–60 l/s min). Seasonal: in "
         "summer 150–200 l/s of ~360 l/s comes from the regional system, but that system is also a "
         "karst spring, so the category does not change. Study §1.5.3.1. No published annual split. "
         "List ID: ISO 3166-2:ME (59799669B20110685483927). Register: " + REG)),

 dict(lau_id="ME-06", municipality="Cetinje", population=14494,
  found_category="Groundwater", confidence="high",
  evidence=("'Sastavni dio vodovodnog sistema Cetinja su tri izvorišta: Podgorska vrela, Uganjska "
            "vrela i Obzovica', with the karst spring Podgorska vrela as the main source (150 l/s "
            "installed, 180 l/s minimum yield). The separate Rijeka Crnojevića system taps the "
            "springs Struge/Studenac and Brijest."),
  source_name="Prijestonica Cetinje — Lokalni energetski plan 2024–2033",
  source_url="https://www.cetinje.me/cetinje/cms/public/image/dokumenta/cf2f25a75cc7bed11386b40f38074b4b.pdf",
  year="2023", status="found",
  notes=("Plan §3.2.4; also Local environmental plan 2025–2028 (three systems: city, Rijeka "
         "Crnojevića, Njeguši). All intakes are springs. Study §1.20.3.1. "
         "List ID: ISO 3166-2:ME (59799669B91583747266461). Register: " + REG)),

 dict(lau_id="ME-07", municipality="Danilovgrad", population=18617,
  found_category="Groundwater", confidence="high",
  evidence=("The system was built on the Slatina springs ('Sa slatinskog izvora Bistrige'; later "
            "'Slatinski izvori Žedanj i Godavac'), and 'vodoizvorište Oraška jama … postalo "
            "najvažnije vodoizvorište u Danilovgradu danas', with Mareza, Žarića jama, Milojevića "
            "vrelo and Vučiji studenac as the remaining intakes — all springs or spring-fed wells."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.7.3.1. Register lists Oraška jama, Slatinski izvori, Brajovića jama, Žarića jama, "
         "Milojevića vrelo, Viško vrelo, Mareza, Vučiji studenac. "
         "List ID: ISO 3166-2:ME (59799669B12564288388297). Register: " + REG)),

 dict(lau_id="ME-08", municipality="Herceg Novi", population=30824,
  found_category="Surface water", confidence="medium",
  evidence=("'Vodovodni sistem se napaja iz dva izvorišta: 1. Akumulacija na rijeci Trebišnjici "
            "(Bilećko jezero) … 2. Opačica'. The reservoir delivers 'stabilan dotok od 350–400 l/s "
            "tokom cijele godine' and alone covers the whole system for 6–7 months, while the "
            "Opačica spring (max 160 l/s) is only a supplement."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.19.3.1. Surface share inferred from the two stated capacities; no annual volume "
         "split published, hence medium confidence. Opačica is pumped from four wells in a spring "
         "cave. List ID: ISO 3166-2:ME (59799669B9703090978387). Register: " + REG)),

 dict(lau_id="ME-09", municipality="Kolašin", population=6700,
  found_category="Groundwater", confidence="high",
  evidence=("Supply comes from 'grupacija od šest kaptažnih objekata na vrelu Mušovića rijeke', a "
            "group of springs captured frontally between 1947 and 1984 and delivered by gravity."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.9.3.1. Register names a single source, 'Mušovića vrelo'. "
         "List ID: ISO 3166-2:ME (59799669B48420505719641). Register: " + REG)),

 dict(lau_id="ME-10", municipality="Kotor", population=22746,
  found_category="Groundwater", confidence="high",
  evidence=("'Za javno vodosnabdijevanje naselja u Opštini Kotor voda se zahvata iz sledećih "
            "izvorišta: izvorište Škurda u Tabačini, Orahovačka izvorišta, izvorište u tunelu Vrmac, "
            "Gornjegrbaljskih izvorišta, izvorišta Simiš, izvorište Spila u Risnu, kao i voda iz "
            "sistema Regionalnog vodovoda' — all springs, plus the Bolje sestre spring."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.10.3.1. Škurda is the winter base source, Orahovac (≈200 l/s) the summer one; "
         "the regional system is itself a karst spring. "
         "List ID: ISO 3166-2:ME (59799669B80293643035426). Register: " + REG)),

 dict(lau_id="ME-11", municipality="Mojkovac", population=6728,
  found_category="Groundwater", confidence="high",
  evidence=("'Kaptaža vodovoda nalazi se u mjestu Gojakovići'; the Gojakovići springs issue at the "
            "contact of Triassic limestone and impermeable marls and were captured in 1963/64."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.11.3.1–1.11.3.2. Register: 'Gojakovića izvori'. "
         "List ID: ISO 3166-2:ME (59799669B74362705567987). Register: " + REG)),

 dict(lau_id="ME-12", municipality="Nikšić", population=65705,
  found_category="Groundwater", confidence="high",
  evidence=("'Izvorišta sa kojih se snabdijevaju grad i prigradska naselja su: Gornji Vidrovan, Donji "
            "Vidrovan, Poklonci i bunari na Donjem Vidrovanu B1 i B2' — two captured karst springs "
            "(≈350 and ≈300 l/s), five wells at Poklonci and two wells at Donji Vidrovan. Only the "
            "small Grahovo village system uses a reservoir."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.12.3.1. Grahovo (≈125,000 m3/yr, 5 l/s plant) is the only surface source and "
         "serves one village. List ID: ISO 3166-2:ME (59799669B66678983232609). Register: " + REG)),

 dict(lau_id="ME-13", municipality="Plav", population=9050,
  found_category="Groundwater", confidence="medium",
  evidence=("Of the three intakes, 'Jasenica-Lugovi (dva bunara + sabirni bunar) 44 l/s' and "
            "'Kaptaža Pusta vrata 27 l/s' feed the town, and 'Plav se snabdijeva vodom iz izvora "
            "Jasenica'. The small Murino system takes water from the Murinska rijeka, a stream."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.6.3.1.1. Town = wells + spring (71 l/s) vs a stream for the Murino hamlet; no "
         "volumes published for Murino, so the town's supply is typed. Medium confidence. "
         "List ID: ISO 3166-2:ME (59799669B59523358081802). Register: " + REG)),

 dict(lau_id="ME-14", municipality="Pljevlja", population=24134,
  found_category="Mixed", confidence="low",
  evidence=("'Pljevlja se snadbijevaju vodom iz sistema: izvorišta iz pravca Odžaka (Zmajevac, "
            "Bezarska vrela i Mandojevac), iz izvorišta Jugoštica, iz izvorišta Breznica i dijelom iz "
            "akumulacije Otilovići'. Karst springs and a reservoir on the Ćehotina both feed the "
            "Pliješ plant, which supplies 'više od 80% vode koju koriste Pljevlja', but no split is "
            "published; in dry summers the reservoir carries the city."),
  source_name="DOO Vodovod Pljevlja — Program rada za 2018; Objekti i postrojenja",
  source_url="https://www.vodovodpljevlja.com/about-us/buildings-and-facilities", year="2018",
  status="needs check",
  notes=("Seasonal: springs dominate in wet years, Otilovići in dry ones (Vodovod statements 2019, "
         "2020). Mixed is the best reading while the share is unpublished; low confidence. "
         "Study §1.14.3.1. List ID: ISO 3166-2:ME (59799669B58100018961631). Register: " + REG)),

 dict(lau_id="ME-15", municipality="Plužine", population=2177,
  found_category="Groundwater", confidence="high",
  evidence=("'Grad Plužine se snabdjeva vodom zahvaćenom na vrelu Sutulija, vrelu rječice Vrbnice', a "
            "karst spring at 960 m a.s.l. with minimum yield 50–60 l/s; 'Plužine se snabdijevaju sa "
            "jednog izvorišta – Sutulije'."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.13.3.1–2. Register: 'Sutulija'. The nearby Piva reservoir is not used for supply. "
         "List ID: ISO 3166-2:ME (59799669B28207041867492). Register: " + REG)),

 dict(lau_id="ME-16", municipality="Podgorica", population=179505,
  found_category="Groundwater", confidence="high",
  evidence=("'U sistemu vodosnabdijevanja nalazi se šest glavnih vodoizvorišta: Mareza, Zagorič, "
            "Ćemovsko polje, Vuksanlekići, Milješ i Dinoša' (plus Konik and Bioče wells). Mareza is a "
            "karst spring (470 + 1600 l/s pumping stations), Zagorič and Ćemovsko polje are well "
            "fields; total installed capacity 2,300 l/s."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.15.3.1; city EIA 2022 confirms the three main intakes Mareza, Zagorič, Ćemovsko "
         "polje (wells 50–75 m deep). The Ćemovsko polje and Mareza wells sit in the Morača alluvium "
         "and may include bank filtration. List ID: ISO 3166-2:ME (59799669B20319020653405). "
         "Register: " + REG)),

 dict(lau_id="ME-17", municipality="Rožaje", population=23184,
  found_category="Groundwater", confidence="high",
  evidence=("'Vodosnabdijevanje se vrši i iz izvorišta Vrelo Ibra i izvora Grlja, s tim što oko 90% "
            "vode dotiče u distribucioni sistem iz Vrela Ibra' — the Ibar spring provides about 90% "
            "and the Grlja spring the rest."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.16.3.1. Register: 'izvorište Ibra, izvorište Grlja'. "
         "List ID: ISO 3166-2:ME (59799669B88193558767116). Register: " + REG)),

 dict(lau_id="ME-18", municipality="Šavnik", population=1569,
  found_category="Groundwater", confidence="high",
  evidence=("'Snabdjevanje gradskog dijela vodom riješeno je zahvatanjem sa izvorišta Glava Šavnika'; "
            "the study describes 'Izvor Šavnička Glava' as a spring fed by a Lower Cretaceous karst "
            "aquifer."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.21.3.1–2. Register: 'Šavnička glava'. Village systems are also spring-fed. "
         "List ID: ISO 3166-2:ME (59799669B79583520985931). Register: " + REG)),

 dict(lau_id="ME-19", municipality="Tivat", population=16338,
  found_category="Groundwater", confidence="medium",
  evidence=("The system is split between the Plavda and Topliš intakes: 'Oba izvorišta, Plavda i "
            "Topliš, koji se javljaju u karstifikovanoj sredini, blizu mora' — coastal karst springs "
            "and wells, supplemented by the regional system. The utility says that in summer "
            "'iz Regionalnog vodovoda preuzimamo 90 odsto od ukupno distribuirane vode', and that "
            "system is fed by the Bolje sestre karst spring."),
  source_name=STUDY_NAME + "; Portal Analitika (Vodovod Tivat statement)", source_url=STUDY,
  year="2016", status="found",
  notes=("Summer supply is ~90% regional water, but the regional source (Bolje sestre) is a karst "
         "spring, so the category holds. Utility statement: "
         "https://www.portalanalitika.me/clanak/ne-zavise-sve-opstine-od-vode-iz-regionalnog-sistema "
         "(2022). List ID: ISO 3166-2:ME (59799669B7591395216485). Register: " + REG)),

 dict(lau_id="ME-20", municipality="Ulcinj", population=20507,
  found_category="Groundwater", confidence="high",
  evidence=("'U toku zimskog režima rada potrebu u vodi … pokrivaju izvori koji se nalaze na području "
            "Ulcinjske opštine: Brajše, Mide, Kaliman, Klezna i Salč', and in summer the Lisna Bori "
            "well field on the Bojana is added; 'Grad se snabdijeva vodom iz vodonosnog sloja rijeke "
            "Bojane'."),
  source_name="DOO Vodovod i kanalizacija Ulcinj — Vodovodni sistem",
  source_url="https://vik-ulcinj.me/vodovodni-sistem/", year="undated", status="found",
  notes=("All intakes are karst springs or wells (Lisna Bori = five drilled wells, 200 l/s). The "
         "Bojana well field may function partly as bank filtration. Utility also takes 15–60 l/s "
         "from the regional (spring) system. Study §1.18.3.1. "
         "List ID: ISO 3166-2:ME (59799669B84579627936880). Register: " + REG)),

 dict(lau_id="ME-21", municipality="Žabljak", population=2941,
  found_category="Groundwater", confidence="high",
  evidence=("'JP Vodovod Žabljak upravljalo samo sa Žabljačkim sistemom (koji se snabdijeva sa "
            "izvorišta Oko i Mlinski Potok)'. The register names 'Oko ispod Crvene grede (Zminje "
            "jezero)' and 'bunari u slivu Mlinskog potoka (Crno jezero)' — a spring and wells, not "
            "the lakes themselves."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.8.3.1. Wells are in the Mlinski potok catchment below Crno jezero; the lakes are "
         "not tapped directly. List ID: ISO 3166-2:ME (59799669B41052051546873). Register: " + REG)),

 dict(lau_id="ME-22", municipality="Gusinje", population=3933,
  found_category="Groundwater", confidence="high",
  evidence=("'Godine 1978. je samodoprinosom urađena vodovodna mreža od vodoizvorišta Vrelo Bajrovića "
            "do glavnog bazena na Kačniku' — a captured spring delivered by gravity. The register "
            "adds Alipašini izvori as the second source."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.6.3.1.2. Register: 'Vrelo Bajrovića, Alipašini izvori'. "
         "List ID: ISO 3166-2:ME (59799669B75560777931070). Register: " + REG)),

 dict(lau_id="ME-23", municipality="Petnjica", population=4957,
  found_category="Groundwater", confidence="high",
  evidence=("The municipality's public systems are spring-fed: the Popča captage supplies the centre "
            "and 'Samo izvorište Popča ima izdašnost veću od potreba', with the Misinje Laze, "
            "Murovsko vrelo and Agovsko vrelo springs serving the villages."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.3.6.1 and §2.1.2.10. Register: 'Popča, Murovsko vrelo, Laze, Agovsko vrelo'. "
         "List ID: ISO 3166-2:ME (59799669B78864851615199). Register: " + REG)),

 dict(lau_id="ME-24", municipality="Tuzi", population=12979,
  found_category="Groundwater", confidence="high",
  evidence=("'Vodovodni sistem Tuzi … Vodu koristi iz bunara: PS Tuzi 12 l/s, PS Milješ 78 l/s, "
            "PS Vuksanlekići 130 l/s', and the Dinoša system 'Vodu koristi iz bunarskog izvorišta' "
            "(28 l/s, upgraded to 60–70 l/s). Every intake is a well."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.15.3.1 (systems II and III under Podgorica, when Tuzi was a city municipality). "
         "Register: 'Tuzi, Dinoša, Milješ, Vuksanlekići'. Municipality created in 2018; absent from "
         "geoBoundaries 2017. List ID: ISO 3166-2:ME. Register: " + REG)),

 dict(lau_id="ME-25", municipality="Zeta", population=16071,
  found_category="Groundwater", confidence="medium",
  evidence=("Water for the Golubovci area (today's Zeta municipality) comes 'iz dva pravca: iz pravca "
            "Glavnog grada, cjevovodom DN 450 mm' and 'iz pravca Vuksanlekića', where "
            "'Bunar u Vuksanlekićima … služi za vodosnabdijevanje Zete'. Both directions carry "
            "groundwater — Mareza/Ćemovsko polje springs and wells, and the Vuksanlekići well field."),
  source_name=STUDY_NAME, source_url=STUDY, year="2016", status="found",
  notes=("Study §1.15.3.1 ('Vodovodni sistem Zete'). Municipality created in 2022, after both the "
         "2016 study and the 2021 source register, so no post-2022 municipal document was found; "
         "medium confidence. List ID: ISO 3166-2:ME. Register: " + REG)),
]

header = ["country","lau_id","municipality","population","current_category","current_value_type",
          "found_category","confidence","evidence","source_name","source_url","year","status","notes"]

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ME.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
    w.writerow(header)
    for r in rows:
        w.writerow(["ME", r["lau_id"], r["municipality"], r["population"], "", "",
                    r["found_category"], r["confidence"], r["evidence"], r["source_name"],
                    r["source_url"], r["year"], r["status"], r["notes"]])

print("rows:", len(rows))
