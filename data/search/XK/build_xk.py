#!/usr/bin/env python3
"""Build data/search/XK/municipalities.csv and data/search/XK.csv for Kosovo (XK).

Kosovo is not in the GISCO LAU 2021 list, so the municipality list comes from
geoBoundaries gbOpen XKX ADM2 (38 municipalities, boundaryID XKX-ADM2-46174442,
build 2026-11-02, licence CC BY-SA 2.0, source OpenStreetMap/Wambacher):
    https://www.geoboundaries.org/api/current/gbOpen/XKX/ADM2/
`lau_id` is the geoBoundaries `shapeID` verbatim; the shapeName is kept in
municipalities.csv and repeated in each row's notes so the polygons can be joined.

Population is the Kosovo Agency of Statistics 2024 census (CeKos 2024, first final
results, Table 4.4 "Population by ethnic background, sex and municipality"),
https://askapi.rks-gov.net/Custom/525e04d7-4fcf-406c-81b0-ae57721ab464.pdf

No manual edits to XK.csv: edit ROWS below and re-run `python data/search/XK/build_xk.py`.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]          # data/search
HERE = Path(__file__).resolve().parent              # data/search/XK
LIST_SRC = ("List source: geoBoundaries gbOpen XKX ADM2 (shapeID {sid}, shapeName '{sname}'). "
            "lau_id = geoBoundaries shapeID.")
ASK = "Kosovo Agency of Statistics (2024 census)"

HISTORIKU = "https://kruhidrodrini.com/historiku"
AMMK = ("http://ammk-rks.net/assets/cms/uploads/files/ANGLISHT_WEB_uji(1).pdf")
HRJ = "https://hidroregjioni-jugor.com/wp-content/uploads/2025/07/Raport-vjetor-2022.pdf"
HRJ_BP = "https://hidroregjioni-jugor.com/wp-content/uploads/2025/11/Planbiznesi-2026-2028_final.pdf"
BIF_BP = ("https://me.rks-gov.net/njpmnp/wp-content/uploads/sites/3/2026/08/"
          "Rishikimi-i-Planit-te-Biznesit-2026-2028.pdf")
HIDROMORAVA_FS = ("https://documents1.worldbank.org/curated/en/099010625064541600/pdf/"
                  "P169150-8d090258-c9b2-4ba1-ae8c-4a0c7781f34e.pdf")
HIDROMORAVA_AR = ("https://me.rks-gov.net/njpmnp/wp-content/uploads/sites/3/2026/01/"
                  "Raporti_vjetor_2022-2.pdf")
GJAKOVA = "https://kru-gjakova.com/prodhimi-i-ujit/"
MITROVICA = "https://www.kru-mitrovica.com/about/"
MITROVICA_NOTICE = ("https://www.arbresh.info/lajmet/pas-permbytjes-ne-vendpunishten-e-ures-kru-"
                    "mitrovica-paralajmeron-mungese-uji-per-shkak-te-uljes-se-nivelit-ne-iber-lepenc")
KPRISHTINA = "https://kru-prishtina.com/"
EKONOMIA = ("https://ekonomiaonline.com/vazhdojne-reduktimet-e-ujit-ne-fushe-kosove-drenas-e-obiliq")
KALLXO = ("https://kallxo.com/lajm/kru-prishtina-tri-qytete-dhe-nje-pjese-e-prishtines-mbesin-pa-uje-"
          "shkak-punimet-ne-iber-lepenc")
MMPHI = "https://mmphi.rks-gov.net/MMPHIFolder/OtherDocuments/SHQIP_Raporti_SWMI_9-Mars-2026.pdf"
KAMENICA = ("https://kamenice.rks-gov.net/wp-content/uploads/2024/11/"
            "Projekt-PLANI-ZHVILLIMOR-KOMUNAL-2024-2032.pdf")
KACANIK = "https://kacanik.rks-gov.net/wp-content/uploads/2023/12/draft_pvm-komunakacanik.pdf"
MDPI = "https://www.mdpi.com/2071-1050/15/21/15554"
UP_PRISHTINA = "https://fin.uni-pr.edu/desk/inc/media/8CD08B63-A1BB-4D05-9F13-65381C40ECAE.pdf"
UP_ISTOG = ("https://fin.uni-pr.edu/desk/inc/media/DFBB38BF-24D6-4FE8-A1BA-81085CE84A27.pdf")

# municipality, shapeID, shapeName, population, category, confidence, evidence, source_name,
# source_url, year, status, notes, water_body
ROWS = [
    ("Prishtinë", "46174442B58319520988808", "Municipality of Pristina", 227466,
     "Surface water", "medium",
     "The study states that Pristina is supplied from surface water: \"Prishtina is supplied from "
     "surface water the artificial Lake Batllava with a total installed capacity of 1000 l/s; Badovc "
     "Lake ... with a total installed capacity of 520 l/s; the surface water, artificial Lake Ujman "
     "with a total capacity of 700 l/s\", and that \"the main sources of drinking water remain the "
     "accumulation lakes of Ujmani, Batllava, and Badovci\".",
     "University of Prishtina, Faculty of Civil Engineering (study on the Prishtina river)",
     UP_PRISHTINA, "undated", "found",
     "Reservoirs and the Ibër-Lepenc canal (Ujman) are surface water; the utility also mentions "
     "groundwater sources for drought management (KRU Prishtina notice, 2021), not quantified. "
     "Installed capacities, not delivered shares.",
     "Lake Batllava; Badovc Lake; Lake Ujman (Ibër-Lepenc canal)", "", ""),

    ("Prizren", "46174442B10291705743842", "Municipality of Prizren", 147246,
     "Groundwater", "medium",
     "KRU Hidroregjioni Jugor names the springs that supply the town: a capital project for "
     "\"furnizim me ujë të pijes për Prizrenin nga burimet Vërmica, Poslishti dhe Sozi – Nashec\" "
     "(drinking-water supply for Prizren from the Vërmica, Poslisht and Sozi–Nashec springs), and "
     "reports rehabilitation of the capture \"Sozi\" and of the chlorination station at "
     "\"40 Burime\" (forty springs).",
     "KRU Hidroregjioni Jugor (annual report 2022)", HRJ, "2022", "found",
     "utility-level: the operator's own list is springs plus Karst well fields (the AMMK register, "
     f"{AMMK}, lists 'Bunarllyk 1,2 and wells 1,2,3' and '40 Wells at the bridge' for Prizren); "
     "springs and wells are both Groundwater. No published share.",
     "", "", ""),

    ("Ferizaj", "46174442B50504664179898", "Municipality of Ferizaj", 109255,
     "Surface water", "low",
     "KRU Bifurkacioni states that \"Fabrika ekzistuese e Përpunimit të Ujit në Pleshinë është objekti "
     "kryesor për trajtimin e ujit të pijshëm për zonën e shërbimit të kompanisë\" (the existing "
     "water-processing plant in Pleshinë is the main object for treating drinking water for the "
     "company's service area) and plans its modernisation and enlargement.",
     "KRU Bifurkacioni (business plan 2026–2028)", BIF_BP, "2026", "found",
     "utility-level. The raw water of the Pleshinë plant is not named in any document found. "
     "Supporting: MMPHI's 2026 report lists Ferizaj's three designated drinking-water protection "
     f"sources as the streams 'Përroi i Sylës', 'Përroi i Pukës' and 'Lumi i Vogël' ({MMPHI}), i.e. "
     "surface intakes; villages also use wells. No water body named for the plant, so left blank.",
     "", "", ""),

    ("Gjilan", "46174442B68038755437200", "Municipality of Gjilan", 82980,
     "Surface water", "medium",
     "The audited financial statements of the company state: \"60% të zonés sé shérbimit furnizohet "
     "nga Penda e Pérlepnieës ndërsa pjesa tjetér nga burimet e tjera\" (60% of the service area is "
     "supplied from the Përlepnica dam, the rest from other sources; the PDF's OCR text layer prints "
     "'Pérlepnieës').",
     "KRU Hidromorava (audited financial statements 2023)", HIDROMORAVA_FS, "2023", "found",
     "utility-level: the share is for the whole service area (Gjilan, Kamenicë, Viti and the small "
     "Gjilan-region municipalities), not for Gjilan town alone; the other sources are springs "
     "(Guri i Hoxhës, Baja, Velekinca). Kamenicë and Viti are typed separately from their own sources.",
     "Përlepnica reservoir (Penda e Përlepnicës)", "", ""),

    ("Pejë", "46174442B68655904469874", "Municipality of Peja", 82745,
     "Groundwater", "high",
     "KRU Hidrodrini's description of its Peja operational unit: \"Kemi dy objekte prodhuese kryesore, "
     "Uji i Zi me dy sisteme të pompimit dhe të gravitet dhe Drini i Bardhë me gravitet\" (we have two "
     "main production facilities, Uji i Zi with pumping and gravity systems and Drini i Bardhë by "
     "gravity). Both are karst springs; the AMMK register declares the sanitary protection zones of "
     "\"Uji i Zi, Uji i Bardhë, Galerija and Drenazha\".",
     "KRU Hidrodrini (company history page)", HISTORIKU, "undated", "found",
     "utility-level: statement covers the Peja operational unit (Peja town and about 46 villages). "
     f"AMMK register: {AMMK}. No surface intake named.",
     "", "", ""),

    ("Gjakovë", "46174442B79854187042416", "Municipality of Gjakova", 78699,
     "Surface water", "high",
     "KRU Gjakova's water-production page describes the process: \"Uji i papërpunuar merret nga "
     "akumulimi i ujit Radoniqi nëpërmes pirgut-nivelmarrësit\" (the raw water is taken from the "
     "Radoniq water accumulation through the intake tower) and is then filtered and distributed "
     "through the \"Hidrosistemin 'Radoniqi' për ujë të pijshëm\".",
     "KRU Gjakova (water production page)", GJAKOVA, "undated", "found",
     "Surface reservoir, treated at the filtration station. The company history page says the "
     "Radoniq system's first phase covered Gjakova, Rahovec and 36 villages; Rahovec is typed "
     "separately from the ministry's statement.",
     "Radoniq reservoir (akumulimi i ujit Radoniqi)", "", ""),

    ("Podujevë", "46174442B63721873911771", "Municipality of Podujeva", 70975,
     "Surface water", "medium",
     "The environment agency's reservoir table lists the Batllava accumulation with its users and "
     "purposes: reservoir \"Batllava\", river Batllava, users \"Prishtina, Podujeva\", drinking water "
     "\"Yes\" (the table's columns are irrigation / drinking water / industry).",
     "Kosovo Environmental Protection Agency (AMMK), Status Report of Water in Kosovo 2020",
     AMMK, "2020", "found",
     "Reservoir-user table, i.e. the reservoir that supplies the municipality, not a delivered "
     "share. The AMMK register also declares the Batllava accumulation's sanitary zone \"Municipality "
     "of Podujeva\". KRU Prishtina lists Podujevë among the municipalities it serves.",
     "Batllava reservoir", "", ""),

    ("Mitrovicë", "46174442B38204246469907", "Municipality of Mitrovica", 64742,
     "Surface water", "low",
     "KRU Mitrovica's notice, quoted by the news site: \"nga kompania 'Ibër-Lepenc' jemi informuar se "
     "gjatë ditës së sotme do të ketë zvoglim të nivelit të ujit në kanalin kryesior 'Ibër-Lepenc'. Si "
     "pasojë e kësaj, Impiantet për Trajtimin e Ujit në Shipol dhe Balinc do të punojnë me kapacitet të "
     "reduktuar të prodhimit\" (the water treatment plants in Shipol and Balinc will work at reduced "
     "capacity because the level in the Ibër-Lepenc canal drops).",
     "KRU Mitrovica (service notice, published by Arbresh.info)", MITROVICA_NOTICE, "2025", "found",
     "utility-level: the operator's two plants treat Ibër-Lepenc canal water (Ujman reservoir); the "
     "company history page adds that the first plant took raw water from the Ibër river. No share "
     "published. Service area from the company site (Mitrovicë, Vushtrri, Skenderaj, Zveçan, "
     "Mitrovicë e Veriut).",
     "Ibër-Lepenc canal", "", ""),

    ("Fushë Kosovë", "46174442B39074565189275", "Municipality of Fushë Kosovë", 63949,
     "Surface water", "low",
     "The regional utility's notice, reported by the news site, says treatment is limited by canal "
     "turbidity: customers in \"Fushë-Kosovë, Drenas, Obiliq dhe në lagjen Kalabria në Prishtinë\" are "
     "warned that \"impianti i trajtimit të ujit në Shkabaj\" is treating water at minimum capacity "
     "\"ngase niveli i turbullirës në kanalin e Ibër Lepencit\" is high (because of the turbidity in "
     "the Ibër-Lepenc canal).",
     "Ekonomia Online (KRU Prishtina notice)", EKONOMIA, "2023", "found",
     "utility-level: the Shkabaj plant treats Ibër-Lepenc canal water; KRU Prishtina lists Fushë "
     f"Kosovë among its eight municipalities. A second report names the plant and its towns: {KALLXO}. "
     "No share published.",
     "Ibër-Lepenc canal", "", ""),

    ("Vushtrri", "46174442B77057321033628", "Municipality of Vushtrri", 61528,
     "Surface water", "low",
     "KRU Mitrovica's notice states that both of its water treatment plants, \"Shipol dhe Balinc\", "
     "will work at reduced production because of a fall in the level of the \"kanalin kryesor "
     "'Ibër-Lepenc'\"; the company's site describes the Balincë plant as \"Impianti për trajtim të "
     "ujit për regjionin e Vushtrris\" (the water treatment plant for the Vushtrri region).",
     "KRU Mitrovica (service notice, published by Arbresh.info)", MITROVICA_NOTICE, "2025", "found",
     "utility-level: the plant's raw water is the Ibër-Lepenc canal; no share published and no "
     "separate statement for Vushtrri town.",
     "Ibër-Lepenc canal", "", ""),

    ("Lipjan", "46174442B17657766994727", "Municipality of Lipjan", 55044,
     "Surface water", "low",
     "KRU Prishtina lists the municipalities it serves: \"Rrjeti i shërbimit: 8 komuna — Prishtinë, "
     "Fushë Kosovë, Obiliq, Graçanicë, Shtime, Lipjan, Podujevë, Drenas\" (service network: 8 "
     "municipalities), and describes its supply as coming \"nga liqenet dhe burimet natyrore\" (from "
     "the lakes and natural springs), treated in its plants.",
     "KRU Prishtina (website)", KPRISHTINA, "2026", "found",
     "utility-level: the share of lake/canal water for Lipjan is not published. Supporting: MMPHI's "
     f"2026 report says \"rezervuarët (ponds) e Lipjanit ... furnizojnë vendbanimet përreth\" ({MMPHI}).",
     "", "", ""),

    ("Drenas", "46174442B74420704895761", "Municipality of Drenas", 48079,
     "Surface water", "low",
     "The regional utility's notice, reported by the news site, says customers in \"Fushë-Kosovë, "
     "Drenas, Obiliq dhe në lagjen Kalabria\" are supplied from the Shkabaj plant, which was treating "
     "water at minimum capacity because of high turbidity \"në kanalin e Ibër Lepencit\"; the Drenas "
     "plant was working \"me kapacitet të reduktuar prej 40%\" for the same reason.",
     "Ekonomia Online (KRU Prishtina notice)", EKONOMIA, "2023", "found",
     "utility-level: both plants named treat Ibër-Lepenc canal water. KRU Prishtina lists Drenas "
     "among its eight municipalities; the two town-plant links are also named in "
     f"{KALLXO}. No share published.",
     "Ibër-Lepenc canal", "", ""),

    ("Suharekë", "46174442B35648466163459", "Municipality of Suhareka", 45749,
     "Groundwater", "medium",
     "The environment agency's register of sanitary protection zones lists, for Suhareka, only "
     "springs and well fields: \"Wells 1,2,3 in Fidanishte and 1,2,3 in Topallnica\", \"Pusi i Atit "
     "1,2,3,4,5 në Malsi të re (Shpenadi)\", \"Vrella in Semetisht\", \"Vrella in Reshtan\", \"Wells "
     "and captures Sallagrazhd\", \"Vrella in Studençan\", \"Vrella Mushitisht\" and \"Pusi Juglindor "
     "in Savrove\".",
     "Kosovo Environmental Protection Agency (AMMK), Status Report of Water in Kosovo 2020",
     AMMK, "2020", "found",
     "The register declares zones \"used and to be used for the water supply of the population\"; it "
     "names sources, not delivered shares. Corroborated by the operator (KRU Hidroregjioni Jugor), "
     "which supplies Suhareka from own springs and wells and rehabilitated the Reshtan spring "
     f"({HRJ}). Springs and wells are both Groundwater.",
     "", "", ""),

    ("Malishevë", "46174442B79482708656316", "Municipality of Malisheva", 43888,
     "Groundwater", "medium",
     "For Malisheva the register lists \"Source of 'Shkoze', Municipality of Malisheva\" and \"Wells "
     "1,2,3 in Banja-Malisheva, Municipality of Malisheva\" as sanitary protection zones for public "
     "drinking-water supply.",
     "Kosovo Environmental Protection Agency (AMMK), Status Report of Water in Kosovo 2020",
     AMMK, "2020", "found",
     "Source names, not shares. Corroborated by KRU Hidroregjioni Jugor, whose business plan budgets "
     "\"Rehabilitimi dhe zëvendësimi i gypit transportues nga burimi i Banjës në qytetin e "
     f"Malishevës\" (the pipeline from the Banja spring to Malisheva town) ({HRJ_BP}).",
     "", "", ""),

    ("Rahovec", "46174442B52143291436714", "Municipality of Rahovec", 41799,
     "Surface water", "medium",
     "The ministry's water-management report states: \"Janë përcaktuar disa zona, duke përfshirë "
     "mbrojtjen shumëzonale të Rezervuarit të Radoniqit, një burim kryesor i ujit të pijshëm për "
     "Gjakovën dhe Rahovecin\" (the multi-zone protection of the Radoniq reservoir has been "
     "established, a main source of drinking water for Gjakova and Rahovec).",
     "Ministry of Environment, Spatial Planning and Infrastructure (water management issues report)",
     MMPHI, "2026", "found",
     "The ministry names Radoniq as a main drinking-water source for Rahovec; no share published. "
     "KRU Gjakova operates the Radoniq system (see the Gjakovë row).",
     "Radoniq reservoir", "", ""),

    ("Skenderaj", "46174442B53191794193872", "Municipality of Skenderaj", 40664,
     "Surface water", "low",
     "KRU Mitrovica states that its Shipol treatment plant is \"Impianti për trajtim të ujit për "
     "regjionin e Mitrovicës dhe Skenderajit\" (the water treatment plant for the Mitrovica and "
     "Skenderaj region) and that both plants run on Ibër-Lepenc canal water.",
     "KRU Mitrovica (service notice, published by Arbresh.info)", MITROVICA_NOTICE, "2025", "found",
     "utility-level; the plant link is from the company site "
     f"({MITROVICA}). No separate statement or share for Skenderaj.",
     "Ibër-Lepenc canal", "", ""),

    ("Viti", "46174442B41940277354720", "Municipality of Viti", 35566,
     "Groundwater", "medium",
     "KRU Hidromorava's annual report describes the Viti unit's source: \"në burimin e ujit në "
     "Letnicë ... pamundësisë së trajtimit të ujit në FPU-Letnicë\" (at the water source in Letnica "
     "... the impossibility of treating the water at the Letnica plant), and the AMMK register "
     "declares \"Source of 'LETNICË', Municipality of Vitia\" a sanitary protection zone.",
     "KRU Hidromorava (annual report 2022)", HIDROMORAVA_AR, "2022", "found",
     "utility-level: the Letnica spring is the named source of the Viti unit; the treatment plant is "
     f"for turbidity after rain. AMMK register: {AMMK}.",
     "", "", ""),

    ("Istog", "46174442B18766315017705", "Municipality of Istog", 33008,
     "Groundwater", "high",
     "The study of the Istog spring states: \"Qëllimi kryesor i furnizimit me ujë të pijshëm nga "
     "Burimi i Istogut është përmbushja e nevojave të popullsisë ... të Komunës së Istogut\" (the main "
     "purpose of the drinking-water supply from the Istog spring is to meet the needs of the "
     "population of Istog municipality) and that the KRU Hidrodrini system covers over 85% of residents.",
     "University of Prishtina, Faculty of Civil Engineering (study on the Istog spring)",
     UP_ISTOG, "undated", "found",
     "Karst spring, one source for the municipality. The AMMK register lists \"Source of 'ISTOG'\" "
     f"and \"Source of 'Vrelle'\" as protection zones ({AMMK}).",
     "", "", ""),

    ("Klinë", "46174442B8604696050492", "Municipality of Klina", 30503,
     "Groundwater", "medium",
     "KRU Hidrodrini on its Klina unit: \"Burimi i ujit 'Jarinë' furnizon me ujë qytetin e Klinës dhe "
     "disa fshatra\" (the Jarina water source supplies Klina town and several villages), where "
     "\"uji që vie nga puset është në një sasi më të vogël\" (water from the wells is a smaller "
     "quantity) and an open basin fed by the Drini i Bardhë river adds high-turbidity water.",
     "KRU Hidrodrini (company history page)", HISTORIKU, "undated", "found",
     "utility-level: the named main source (Jarina spring) and the wells are Groundwater; the plant "
     "also takes some river water (Drini i Bardhë) but no shares are published, so the category rests "
     f"on the source the operator calls the supplier of the town. AMMK register ({AMMK}) names the "
     "Jarina wells and a capture on the Drini i Bardhë in Klina.",
     "", "", ""),

    ("Dragash", "46174442B18151583601453", "Municipality of Dragash", 28896,
     "Surface water", "medium",
     "KRU Hidroregjioni Jugor reports capital works on \"Rehabilitimi i njësisë së koagulimit e "
     "filtrimit dhe burimit Radesha në Dragash\" (rehabilitation of the coagulation and filtration "
     "unit and of the Radesha source in Dragash); the AMMK register lists the intake as \"Capture on "
     "the river Radeshe, Municipality of Dragash\".",
     "KRU Hidroregjioni Jugor (annual report 2022)", HRJ, "2022", "found",
     "utility-level: a river capture with a coagulation/filtration plant, i.e. Surface water. The "
     f"AMMK entry ({AMMK}) names the same intake as a capture on the river.",
     "Radesha river (kaptazha Radeshë)", "", ""),

    ("Deçan", "46174442B68032008118658", "Municipality of Deçan", 27775,
     "Groundwater", "high",
     "The ministry's water-management report names the declared protection zones of the basin, "
     "including \"komplekset e burimeve në Junik dhe Deçan, si dhe burimet e ujit të pijshëm në Deçan\" "
     "(the spring complexes in Junik and Deçan, and the drinking-water springs in Deçan). KRU "
     "Hidrodrini describes the Deçan unit as gravity-fed from springs (main system, Strellc, Isniq "
     "and six-village systems).",
     "Ministry of Environment, Spatial Planning and Infrastructure (water management issues report)",
     MMPHI, "2026", "found",
     "utility-level: the operator's unit is gravity-fed from springs, and the ministry names Deçan's "
     f"drinking-water springs as protected sources. Second source: {HISTORIKU}.",
     "", "", ""),

    ("Kaçanik", "46174442B60774703759595", "Municipality of Kaçanik", 27716,
     "Groundwater", "high",
     "The municipal development plan lists the natural springs used by the shared water systems: "
     "\"volumi i ujit të burimeve natyrore që merren në shfrytëzim për nevoja të sistemeve të "
     "përbashkëta të ujësjellësit brenda Komunës së Kaçanikut\" (the volume of water from natural "
     "springs used for the shared water-supply systems), naming 24 springs (Uji i Bardhë, Reka e "
     "Kafexhisë, Burimi i Shtrazës, Kepi i Tushës 1–4 ...) totalling 112.8–121.8 l/s.",
     "Municipality of Kaçanik, Municipal Development Plan 2024–2029", KACANIK, "2023", "found",
     "Springs only; the plan adds that the municipality has no groundwater data and that surface "
     "streams are used for irrigation, not supply. 18 settlements are served by KRU Bifurkacioni's "
     "Kaçanik unit from these springs.",
     "", "", ""),

    ("Kamenicë", "46174442B30806718241347", "Municipality of Kamenica", 22868,
     "Groundwater", "high",
     "The municipal development plan states: \"Komuna e Kamenicës furnizohet me ujë të pijes nga "
     "burimet nëntokësore të cilat shfrytëzohen përmes puseve me anë të pompave\" (the municipality of "
     "Kamenica is supplied with drinking water from groundwater sources exploited through wells by "
     "means of pumps), and lists 11 well stations.",
     "Municipality of Kamenica, Municipal Development Plan 2024–2032", KAMENICA, "2024", "found",
     "Wells only. The plan adds that the largest volume comes from a drainage system under the bed "
     "of the Kriva Reka river (four open and three drilled wells); the document calls it groundwater, "
     "so no Bank filtration. Rural settlements use individual springs and wells.",
     "", "", ""),

    ("Obiliq", "46174442B49644513889020", "Municipality of Obiliq", 22815,
     "Surface water", "low",
     "The regional utility's notice, reported by the news site, names the customers supplied from the "
     "Shkabaj plant — \"Fushë-Kosovë, Drenas, Obiliq dhe në lagjen Kalabria në Prishtinë\" — which was "
     "treating water at minimum capacity because of turbidity \"në kanalin e Ibër Lepencit\".",
     "Ekonomia Online (KRU Prishtina notice)", EKONOMIA, "2023", "found",
     f"utility-level: plant-to-town link also stated in {KALLXO}. No share published.",
     "Ibër-Lepenc canal", "", ""),

    ("Graçanicë", "46174442B17013957884184", "Municipality of Gracanica", 18486,
     "Surface water", "medium",
     "The peer-reviewed case study states: \"The potable water treatment plant (PWTP) Badovc provides "
     "the city's water supply, which takes water from Badovc Lake (also known as Gracanica Lake)\".",
     "MDPI Sustainability (case study on pressure management in the Kosovo water utility sector)",
     MDPI, "2023", "found",
     "Lake water, treated at the Badovc plant; the same paper notes an auxiliary pumping station "
     "used in summer. KRU Prishtina lists Graçanicë among its eight municipalities.",
     "Badovc Lake (Graçanica Lake)", "", ""),

    ("Mamushë", "46174442B12156416037672", "Municipality of Mamusha", 5607,
     "Groundwater", "medium",
     "KRU Hidroregjioni Jugor's annual report records \"Punime në Novak shpimi i pusit për Mamushë\" "
     "(works at Novak: drilling of the well for Mamusha) and later work on the quality of water "
     "\"nga Pusi i ri në Novak\" (from the new well at Novak); its business plan lists Mamusha among "
     "the municipalities served.",
     "KRU Hidroregjioni Jugor (annual report 2022)", HRJ, "2022", "found",
     "utility-level: a drilled well is the named source (Groundwater). MMPHI's water strategy budget "
     "line 'rritjen e kapacitetit të burimeve të ujit në komunën e Mamushës' points the same way.",
     "", "", ""),

    ("Junik", "46174442B81410971708141", "Municipality of Junik", 3943,
     "Groundwater", "high",
     "KRU Hidrodrini on its Junik unit: \"Sistemi i furnizimit me ujë është sistem me gravitet, ka një "
     "burim me kapacitet (30-45) l/s\" (the supply system is a gravity system, with one spring of "
     "30–45 l/s). The ministry's report names the spring complexes of Junik among the declared "
     "protection zones.",
     "KRU Hidrodrini (company history page)", HISTORIKU, "undated", "found",
     "utility-level: a single gravity spring supplies the municipality. Second source for the spring "
     f"complex: {MMPHI}.",
     "", "", ""),

    ("Zveçan", "46174442B40636953799227", "Municipality of Zvecan", 434,
     "Surface water", "low",
     "KRU Mitrovica states that it supplies drinking water \"me shumice\" (in bulk) to North "
     "Mitrovica and Zveçan, and that both of its treatment plants (Shipol and Balinc) run on "
     "Ibër-Lepenc canal water.",
     "KRU Mitrovica (company history page and service notice)", MITROVICA, "2026", "found",
     "utility-level: bulk supply only, no statement for Zveçan itself; the census count (434) is the "
     f"boycotted headcount, ASK estimates about 2,900. Canal statement: {MITROVICA_NOTICE}.",
     "Ibër-Lepenc canal", "", ""),

    ("Mitrovica e Veriut", "46174442B17373685864447", "Municipality of North Mitrovica", 2326,
     "Surface water", "low",
     "KRU Mitrovica states that North Mitrovica and Zveçan \"janë të furnizuar me ujë të pijes (me "
     "shumice)\" (are supplied with drinking water in bulk) and that both of its treatment plants "
     "run on Ibër-Lepenc canal water.",
     "KRU Mitrovica (company history page and service notice)", MITROVICA, "2026", "found",
     "utility-level: bulk supply, no statement for the municipality itself. Census count 2,326; the "
     f"northern municipalities partly boycotted the census. Canal statement: {MITROVICA_NOTICE}.",
     "Ibër-Lepenc canal", "", ""),

    # --- needs check ---
    ("Shtime", "46174442B54761887147398", "Municipality of Shtime", 24308,
     "", "", "KRU Prishtina lists Shtime among the eight municipalities it serves, but no document "
     "found says how Shtime town or its villages are supplied, and the share of lake/canal water is "
     "not published.", "KRU Prishtina (website)", KPRISHTINA, "2026", "needs check",
     "Service area only; no source type. Could be lake/canal water like the rest of the utility's "
     "area, or local wells.", "", "", ""),

    ("Hani i Elezit", "46174442B95232969697987", "Municipality of Han i Elezit", 8533,
     "", "", "KRU Bifurkacioni names Ferizaj, Kaçanik and Hani i Elezit as its service area, and the "
     "Pleshinë plant as its main treatment object, but nothing found states which intake supplies "
     "Hani i Elezit.", "KRU Bifurkacioni (business plan 2026–2028)", BIF_BP, "2026", "needs check",
     "Service area only. The municipality sits on the Lepenc and the Kaçanik plan lists springs for "
     "Kaçanik, not for Hani i Elezit.", "", "", ""),

    ("Novobërdë", "46174442B8169694097975", "Municipality of Novo Brdo", 4493,
     "", "", "The Kamenica environmental plan states that KRU Hidromorava's Gjilan unit serves the "
     "municipalities of Gjilan, Ranillug, Novobërdë and Partesh, but no document found names the "
     "source that supplies Novobërdë.", "Municipality of Kamenica (FLOWS environmental plan)",
     "https://kamenice.rks-gov.net/wp-content/uploads/2025/03/draft-PMMS_Kamenice.pdf", "2025",
     "needs check", "Operator service area only, no source type.", "", "", ""),

    ("Ranillug", "46174442B71313445631408", "Municipality of Ranillug", 2481,
     "", "", "The Kamenica environmental plan states that KRU Hidromorava's Gjilan unit serves the "
     "municipalities of Gjilan, Ranillug, Novobërdë and Partesh; no document found names the source "
     "supplying Ranillug.", "Municipality of Kamenica (FLOWS environmental plan)",
     "https://kamenice.rks-gov.net/wp-content/uploads/2025/03/draft-PMMS_Kamenice.pdf", "2025",
     "needs check", "Operator service area only, no source type.", "", "", ""),

    ("Partesh", "46174442B23291947139751", "Municipality of Partesh", 3240,
     "", "", "The Kamenica environmental plan states that KRU Hidromorava's Gjilan unit serves the "
     "municipalities of Gjilan, Ranillug, Novobërdë and Partesh; no document found names the source "
     "supplying Partesh.", "Municipality of Kamenica (FLOWS environmental plan)",
     "https://kamenice.rks-gov.net/wp-content/uploads/2025/03/draft-PMMS_Kamenice.pdf", "2025",
     "needs check", "Operator service area only, no source type.", "", "", ""),

    # --- not reached ---
    ("Shtërpcë", "46174442B24119781461305", "Municipality of Shtërpcë", 10771,
     "", "", "", "", "", "", "no source found", "not searched (time box)", "", "", ""),
    ("Leposaviq", "46174442B64591312141190", "Municipality of Leposaviq", 3185,
     "", "", "", "", "", "", "no source found",
     "not searched (time box). Census count 3,185 (boycott); ASK estimates about 9,500.", "", "", ""),
    ("Kllokot", "46174442B65389559568884", "Municipality of Kllokot", 3041,
     "", "", "", "", "", "", "no source found", "not searched (time box)", "", "", ""),
    ("Zubin Potok", "46174442B95673189518219", "Municipality of Zubin Potok", 763,
     "", "", "", "", "", "", "no source found",
     "not searched (time box). Census count 763 (boycott); ASK estimates about 3,400.", "", "", ""),
]

HEADER = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
          "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
          "notes", "water_body", "water_body_lat", "water_body_lon"]


def main():
    rows = []
    for (mun, sid, sname, pop, cat, conf, ev, src, url, year, status, notes, wb, lat, lon) in ROWS:
        rows.append({
            "country": "XK", "lau_id": sid, "municipality": mun, "population": pop,
            "current_category": "", "current_value_type": "", "found_category": cat,
            "confidence": conf, "evidence": ev, "source_name": src, "source_url": url,
            "year": year, "status": status,
            "notes": (LIST_SRC.format(sid=sid, sname=sname) + (" " + notes if notes else "")),
            "water_body": wb, "water_body_lat": lat, "water_body_lon": lon,
        })
    rows.sort(key=lambda r: -r["population"])
    with (BASE / "XK.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=HEADER)
        w.writeheader()
        w.writerows(rows)
    with (HERE / "municipalities.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["lau_id", "municipality", "geo_shapeName", "population_2024", "population_source"])
        for (mun, sid, sname, pop, *_rest) in sorted(ROWS, key=lambda r: r[3], reverse=True):
            w.writerow([sid, mun, sname, pop, ASK])
    print(f"wrote {len(rows)} rows to {BASE / 'XK.csv'}")
    print(f"wrote {len(ROWS)} rows to {HERE / 'municipalities.csv'}")
    print("population total:", sum(r["population"] for r in rows))


if __name__ == "__main__":
    main()
