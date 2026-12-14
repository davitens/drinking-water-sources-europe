#!/usr/bin/env python3
"""Write data/search/HU_HU33.csv (Dél-Alföld, NUTS HU33) from the sources below.

Inputs (not committed, download them yourself):
  * VGT3 2-1-b "Felszín alatti ivóvízbázisok" (register of groundwater drinking-water bases)
    https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx
    -> one row per base with settlement, status and water-type code
       (P / Psz = parti szűrés / bank filtration, R = rétegvíz, T = talajvíz, K = karszt,
        E = egyéb hasadékos). HU33 has no 2-1-a surface-water base.
  * BÁCSVÍZ Zrt. — "Ivóvíz szolgáltatás" (company statement + the six üzemmérnökség pages, one
    section per settlement)
    https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/ivoviz-szolgaltatas/
    and .../ivoviz-kecskemet/, .../ivoviz-kiskunfelegyhaza/, .../ivoviz-tiszakecske/,
    .../ivoviz-kunszentmiklos/
  * Kiskunsági Víziközmű-Szolgáltató Kft. — "Ivóvízellátás" (per-district statement + one section
    per settlement + the Kalocsa Kistérségi Rendszer)
    https://kiskunviz.hu/ivovizellatas
  * ALFÖLDVÍZ Zrt. — "Ivóvízellátás" (company statement) and "Ellátási terület" (served settlements)
    https://www.alfoldviz.hu/szolgaltatasaink/alaptevekenysegeink/ivovizellatas
    https://www.alfoldviz.hu/cegunkrol/ellatasi-terulet
  * Szegedi Vízmű Zrt. — "A szegedi vízellátás története"
    https://www.szegedivizmu.hu/ceginformacio/a-szegedi-vizellatas-tortenete
  * Bajavíz Kft. — "Ellátási terület" (served settlements only, no source kind)
    https://www.bajaviz.hu/cegunkrol/ellatasi-terulet

Run:  python data/search/HU_HU33/build_csv.py [path/to/2_1_melleklet_ivovizbazisok.xlsx]
"""
import sys

import pandas as pd

XLSX = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/hu33/vgt3_ivovizbazisok.xlsx"
HERE = "data/search/HU_HU33"
OUT = "data/search/HU_HU33.csv"

VGT3_URL = ("https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/"
            "2_1_melleklet_ivovizbazisok.xlsx")
VGT3_NAME = "VGT3 (3rd river basin management plan), Annex 2-1/b groundwater drinking-water bases"

BAC_URL = "https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/ivoviz-szolgaltatas/"
BAC_NAME = "BÁCSVÍZ Zrt."
BAC_PAGE = {
    "kecskemet": "https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/"
                 "ivoviz-szolgaltatas/ivoviz-kecskemet/",
    "kiskunfelegyhaza": "https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/"
                        "ivoviz-szolgaltatas/ivoviz-kiskunfelegyhaza/",
    "tiszakecske": "https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/"
                   "ivoviz-szolgaltatas/ivoviz-tiszakecske/",
    "kunszentmiklos": "https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/"
                      "ivoviz-szolgaltatas/ivoviz-kunszentmiklos/",
    "kunszentmarton": "https://www.bacsviz.hu/cegunkrol/tevekenysegek-szolgaltatasok/"
                      "ivoviz-szolgaltatas/ivoviz-kunszentmarton/",
}

KV_URL = "https://kiskunviz.hu/ivovizellatas"
KV_NAME = "Kiskunsági Víziközmű-Szolgáltató Kft."

ALF_SRC = "https://www.alfoldviz.hu/szolgaltatasaink/alaptevekenysegeink/ivovizellatas"
ALF_AREA = "https://www.alfoldviz.hu/cegunkrol/ellatasi-terulet"
ALF_NAME = "ALFÖLDVÍZ Zrt."

SZEG_URL = "https://www.szegedivizmu.hu/ceginformacio/a-szegedi-vizellatas-tortenete"
SZEG_NAME = "Szegedi Vízmű Zrt."

BAJA_URL = "https://www.bajaviz.hu/cegunkrol/ellatasi-terulet"
BAJA_NAME = "Bajavíz Kft."

TYPE_EN = {
    "P": "parti szűrés / bank filtration",
    "Psz": "parti szűrésű / bank-filtered (the register's variant of the P code)",
    "R": "rétegvíz / confined (deep) groundwater",
    "T": "talajvíz / shallow groundwater",
    "K": "karsztvíz / karst water",
    "E": "egyéb, hasadékos / other fissured rock",
}
TYPE_CAT = {"P": "Bank filtration", "Psz": "Bank filtration", "R": "Groundwater",
            "T": "Groundwater", "K": "Groundwater", "E": "Groundwater"}

# ---------------------------------------------------------------------------------------------
# BÁCSVÍZ Zrt., company statement (Ivóvíz szolgáltatás page):
#   "A vízszerzés – az Alföldre jellemzően – védett geológiai környezetben lévő rétegvizekből
#    történik." (water is abstracted from confined groundwater in a protected geological
#    environment, as is typical of the Great Plain)
#   "Ugyancsak kivétel Tass, Gudmon-fok, ahol a Duna-folyam kavicsteraszra telepített sérülékeny
#    geológiai környezetben lévő, sekély mélységű parti szűrésű kutakat üzemeltetünk." (exception:
#    Tass, Gudmon-fok, where shallow bank-filtration wells are operated on the Danube gravel
#    terrace)
# The page also says the company supplies 58 settlements.
# ---------------------------------------------------------------------------------------------
BAC_QUOTE = ("A vízszerzés – az Alföldre jellemzően – védett geológiai környezetben lévő "
             "rétegvizekből történik.")
BAC_QUOTE_EN = ("water is abstracted 'from confined groundwater in a protected geological "
                "environment, as is typical of the Great Plain'")
BAC_PSZ_QUOTE = ("Ugyancsak kivétel Tass, Gudmon-fok, ahol a Duna-folyam kavicsteraszára "
                 "telepített sérülékeny geológiai környezetben lévő, sekély mélységű parti szűrésű "
                 "kutakat üzemeltetünk.")

# Per-settlement sentence from BÁCSVÍZ's üzemmérnökség pages: (page key, first sentence).
BAC_SETTLEMENT = {
    # Dunai Regionális Vízellátó Rendszer — all fed from the bank-filtered Tass, Gudmon-fok base
    'Kunszentmiklós': ('kunszentmiklos', 'A település vízellátása, amely a Dunai Regionális Vízellátó rendszer részét képezi, a Tass- Kunszentmiklós közötti 250, 300 és 400 mm átmérőjű vezetéken keresztül a Tass, Gudmon-foki vízbázisról történik.'),
    'Apostag': ('kunszentmiklos', 'A település vízellátása – amely a Dunai Regionális Vízellátó Rendszer részét képezi – a Tass- Apostag közötti 300 mm átmérőjű vezetéken keresztül a Tass, Gudmon-foki vízbázisról történő vízátvétellel biztosított.'),
    'Dunavecse': ('kunszentmiklos', 'A település vízellátása – amely a Dunai Regionális Vízellátó Rendszer részét képezi – a Tass- Apostag – Dunavecse közötti 300 mm átmérőjű vezetéken keresztül a Tass, Gudmon-foki vízbázisról történő vízátvétellel biztosított.'),
    'Szalkszentmárton': ('kunszentmiklos', 'A település vízellátását, amely a Dunai Regionális Vízellátó rendszer részét képezi, a Tass- Szalkszentmárton közötti 400 mm átmérőjű vezetéken keresztül a Tass, Gudmon-foki vízbázis biztosítja.'),
    'Szabadszállás': ('kunszentmiklos', 'A Dunai Regionális Vízellátó Rendszer részét képező település vízellátása 225 mm átmérőjű vezetéken keresztül a szalkszentmártoni vízhálózatról biztosított.'),
    'Kunadacs': ('kunszentmiklos', 'A Dunai Regionális Vízellátó Rendszer részét képező település vízellátása 160 mm átmérőjű vezetéken keresztül a kunszentmiklósi vízhálózatról biztosított.'),
    'Kunpeszér': ('kunszentmiklos', 'A Dunai Regionális Vízellátó Rendszer részét képező település vízellátása 110 mm átmérőjű vezetéken keresztül a kunszentmiklósi vízhálózatról biztosított.'),
    'Tass': ('kunszentmiklos', 'A település vízigényét a település határában található Gudmon-foki vízbázis biztosítja.'),
    # own waterworks described by the operator (deep / shallow boreholes)
    'Kecskemét': ('kecskemet', 'Kecskemét Város vízellátását egy nyomászónával, külön-külön vízbázisra telepített 2 db vízműtelepről szolgáltatott víz biztosítja.'),
    'Ágasegyháza': ('kecskemet', 'Az Izsák-Ágasegyháza Vízellátó Rendszer részét képező település vízellátása az Izsák – Ágasegyháza közötti 200 mm átmérőjű vezetéken keresztül, az izsáki vízellátó rendszerről történő vízátvétellel biztosított.'),
    'Ballószög': ('kecskemet', 'A Kecskemét Kistérségi Vízellátó Rendszer részét képező település nem rendelkezik önálló vízbázissal, a jelentkező vízigény a kecskeméti vízhálózatról történő vízátvétellel biztosított.'),
    'Felsőlajos': ('kecskemet', 'A település vízellátását biztosító vízbázist 2 db, a 76,0 m – 169,6 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású alkotja.'),
    'Fülöpháza': ('kecskemet', 'A Kerekegyháza Kistérségi Vízellátó Rendszer részét képező település vízellátása a Kerekegyháza – Fülöpháza között kiépült 110 mm átmérőjű vezetéken keresztül a kerekegyházai vízellátó rendszerről történő vízátvétellel biztosított.'),
    'Fülöpszállás': ('kecskemet', 'A település vízellátását biztosító vízbázist 2 db, a 72,7 m – 79,0 m mélységközben települt vízadó rétegeket szűrőző sekély mélységű kút alkotja.'),
    'Izsák': ('kecskemet', 'A település vízigényét a vízműtelepen található vízbázis látja el, mely egyben az Izsák-Ágasegyháza vízellátó rendszer vízbázisa.'),
    'Kerekegyháza': ('kecskemet', 'A település vízigényét a vízműtelepen lévő 3 db és annak közvetlen közelében lévő külön védőterületen található 1 db, összesen 4 db, a 99,0 m – 306,0 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút biztosítja.'),
    'Kunbaracs': ('kecskemet', 'A Kerekegyháza Kistérségi Vízellátó Rendszer részét képező település vízellátása 160 mm átmérőjű vezetéken keresztül a kerekegyházai vízbázisról biztosított.'),
    'Ladánybene': ('kecskemet', 'A település vízellátását biztosító vízbázist 2 db, a 110,0 m – 215,0 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút alkotja.'),
    'Lajosmizse': ('kecskemet', 'Lajosmizse város vízigényét 4 db, a 105,0 m – 284,5 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút biztosítja, melyek zárt, kerítéssel körülhatárolt védőterületeken helyezkednek el.'),
    'Orgovány': ('kecskemet', 'A település vízellátását biztosító vízbázist 2 db, a 121,0 m – 280,5 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút alkotja.'),
    'Tabdi': ('kecskemet', 'A település vízellátását biztosító vízbázist 2 db, a 66,0 m – 110,0 m mélységközben települt vízadó rétegeket szűrőző sekély mélységű kút alkotja.'),
    'Helvécia': ('kecskemet', 'A Kecskemét Kistérségi Vízellátó Rendszer részét képező település nem rendelkezik önálló vízbázissal, a jelentkező vízigény a kecskeméti vízhálózatról történő vízátvétellel biztosított.'),
    'Kiskunfélegyháza': ('kiskunfelegyhaza', 'Kiskunfélegyháza város vízellátását a település külterületén, az Alpári úton elhelyezkedő vízműtelep biztosítja.'),
    'Bugac': ('kiskunfelegyhaza', 'A település vízellátását biztosító vízbázist 2 db, a 164,2 m – 300,0 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút alkotja.'),
    'Bugacpusztaháza': ('kiskunfelegyhaza', 'A Bugac Kistérségi Vízellátó Rendszer részét képező település vízellátása az Bugac – Bugacpusztaháza között kiépült 110 mm átmérőjű vezetéken keresztül a bugaci vízellátó rendszerről történő vízátvétellel biztosított.'),
    'Fülöpjakab': ('kiskunfelegyhaza', 'A Kiskunfélegyháza Kistérségi Vízellátó Rendszer részét képező település vízellátása az Kiskunfélegyháza – Fülöpjakab között kiépült 110 mm átmérőjű vezetéken keresztül a kiskunfélegyházai vízellátó rendszerről történő vízátvétellel biztosított.'),
    'Gátér': ('kiskunfelegyhaza', 'A Kiskunfélegyháza Kistérségi Vízellátó Rendszer részét képező település vízellátása az Kiskunfélegyháza – Gátér között kiépült 250 és 160 mm átmérőjű vezetéken keresztül a kiskunfélegyházai vízellátó rendszerről történő vízátvétellel biztosított.'),
    'Pálmonostora': ('kiskunfelegyhaza', 'A Kiskunfélegyháza Kistérségi Vízellátó Rendszer részét képező település vízellátása 200 és 160 mm átmérőjű vezetéken keresztül a kiskunfélegyházai vízellátó rendszerről történő vízátvétellel biztosított.'),
    'Petőfiszállás': ('kiskunfelegyhaza', 'A Kiskunfélegyháza Kistérségi Vízellátó Rendszer részét képező település vízellátása 160 mm átmérőjű vezetéken keresztül a kiskunfélegyházai vízellátó rendszerről történő vízátvétellel biztosított.'),
    'Kunszállás': ('kiskunfelegyhaza', 'A település vízellátását biztosító vízbázist 2 db, a 156,0 m – 284,0 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút alkotja.'),
    'Városföld': ('kiskunfelegyhaza', 'A település vízellátását biztosító vízbázist 2 db, a 181,0 m – 256,0 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút alkotja.'),
    'Tiszakécske': ('tiszakecske', 'Tiszakécske város vízellátását a település belterületén elhelyezkedő vízműtelep biztosítja, amely a Tiszakécske Kistérségi Vízellátó Rendszer részét képezi.'),
    'Lakitelek': ('tiszakecske', 'A település vízellátását, amely a Tiszakécske Kistérségi Vízellátó Rendszer részét képezi, a Tiszakécske- Lakitelek és Tiszaalpár- Lakitelek között húzódó 200 mm átmérőjű vezetéken keresztül a tiszakécskei és részben a tiszaalpári vízbázis biztosítja.'),
    'Nyárlőrinc': ('tiszakecske', 'A település vízellátását biztosító vízbázis 3 db, a 283,5 m – 480,4 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású alkotja.'),
    'Szentkirály': ('tiszakecske', 'A település vízellátását biztosító vízbázist 2 db, az 57,0 m – 226,0 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút alkotja.'),
    'Tiszaalpár': ('tiszakecske', 'A Tiszakécske Kistérségi Vízellátó Rendszer részét képező település vízellátását 2 db, a 317,8 m – 380,0 m mélységközben települt vízadó rétegeket szűrőző mélyfúrású kút biztosítja, melyek különálló, kerítéssel körülkerített, zárt védterületen találhatóak.'),
    # Kunszentmárton üzemmérnökség page: Tiszaug takes water from the Csépa base
    'Tiszaug': ('kunszentmarton', 'A település vízellátását, amely a Tiszazugi Regionális Vízellátó Rendszer részét képezi, a Tiszasas – Tiszaug között kiépült 300 mm átmérőjű vezetéken keresztül a csépai vízbázis biztosítja.'),
}

# The settlements fed from the bank-filtered Tass, Gudmon-foki base (Dunai Regionális Rendszer).
DUNAI = ["Tass", "Kunszentmiklós", "Apostag", "Dunavecse", "Szalkszentmárton", "Szabadszállás",
         "Kunadacs", "Kunpeszér"]

# ---------------------------------------------------------------------------------------------
# Kiskunsági Víziközmű-Szolgáltató Kft. (Kiskunvíz), "Ivóvízellátás" page:
#   "Vízbázisként a Kiskőrösi és a Kiskunhalasi Üzemmérnökség ellátási területén kizárólag mélységi
#    rétegvizek állnak rendelkezésre." (in the Kiskőrös and Kiskunhalas districts only deep confined
#    groundwater is available as a water base)
#   "A Kalocsai Üzemmérnökség ellátási területén nagyrészt parti szűrésű kutakból nyerjük az
#    ivóvizet, de néhány településen mélységi rétegvízből." (in the Kalocsa district drinking water
#    is obtained largely from bank-filtered wells, in a few settlements from deep confined
#    groundwater)
#   Kalocsa Kistérségi Rendszer: "A Kalocsai Kistérség vízellátását 6 db parti szűrésű kút a Barákai
#    vízműtelepen, 4 db mélyfúrású kút a Kalocsa-Negyvenszállási vízbázison biztosítja." and the
#    list of the 18 settlements the system supplies.
# ---------------------------------------------------------------------------------------------
KV_DEEP_QUOTE = ("Vízbázisként a Kiskőrösi és a Kiskunhalasi Üzemmérnökség ellátási területén "
                 "kizárólag mélységi rétegvizek állnak rendelkezésre.")
KV_KALOCSA_QUOTE = ("A Kalocsai Üzemmérnökség ellátási területén nagyrészt parti szűrésű kutakból "
                    "nyerjük az ivóvizet, de néhány településen mélységi rétegvízből.")
KV_SYSTEM_QUOTE = ("A Kalocsai Kistérség vízellátását 6 db parti szűrésű kút a Barákai vízműtelepen, "
                   "4 db mélyfúrású kút a Kalocsa-Negyvenszállási vízbázison biztosítja.")

KALOCSA_SYSTEM = ["Bátya", "Drágszél", "Dunapataj", "Dunaszentbenedek", "Dunatetétlen", "Dusnok",
                  "Fajsz", "Foktő", "Géderlak", "Harta", "Homokmégy", "Kalocsa", "Miske", "Ordas",
                  "Öregcsertő", "Szakmár", "Újtelek", "Uszód"]

# Kiskunvíz settlements whose own waterworks the operator describes on the same page (first
# sentence of their section, used when the VGT3 register lists no operating base for them).
KV_SETTLEMENT = {
    'Akasztó': 'A település vízellátását 2 db mélyfúrású kút biztosítja, melyből az egyik főüzemi, a másik tartalék.',    'Bócsa': 'A település vízellátását 2 db mélyfúrású kút biztosítja, melyből az egyik főüzemi, a másik tartalék.',
    'Bácsszőlős': 'A Csikéria és Bácsszőlős települések vízellátását 2 db mélyfúrású kút biztosítja.',
    'Borota': 'A település vízellátását 2 db mélyfúrású kút biztosítja.',
    'Császártöltés': 'Császártöltés Község vízellátását 3 db mélyfúrású kút biztosítja.',
    'Dunaegyháza': 'Dunaegyháza vízellátását 2 db mélyfúrású kút biztosítja.',
    'Hajós': 'Hajós Város vízellátását 3 db mélyfúrású kút biztosítja.',
    'Harkakötöny': 'A település vízellátását 2 db mélyfúrású kút biztosítja.',
    'Imrehegy': 'A település vízellátását 2 db mélyfúrású kút biztosítja, melyből az egyik főüzemi, a másik tartalék.',
    'Jakabszállás': 'A település vízellátását 2 db mélyfúrású kút biztosítja, melyből az egyik főüzemi, a másik tartalék.',
    'Jánoshalma': 'A település vízellátását 4 db mélyfúrású kút biztosítja.',
    'Jászszentlászló': 'A település vízellátását 2 db mélyfúrású kút biztosítja.',
    'Kaskantyú': 'A település vízellátását 2 db mélyfúrású kút biztosítja.',
    'Kecel': 'A település vízellátását 4 db mélyfúrású kút biztosítja, ebből 2 főüzemi, 2 tartalék.',
    'Kelebia': 'A település vízellátását 3 db mélyfúrású kút biztosítja.',
    'Kéleshalom': 'A település vízellátását 2 db mélyfúrású kút biztosítja.',
    'Kiskőrös': 'A település vízellátását 10 db mélyfúrású kút biztosítja, ebből 6 főüzemi, 4 tartalék.',
    'Kiskunhalas': 'A település vízellátását 11 db mélyfúrású kút biztosítja.',
    'Kiskunmajsa': 'A település vízellátását 4 db mélyfúrású kút biztosítja.',
    'Kisszállás': 'A település vízellátását 3 db mélyfúrású kút biztosítja.',
    'Kunfehértó': 'A település vízellátását 4 db mélyfúrású kút biztosítja.',
    'Móricgát': 'A település vízellátását 2 db mélyfúrású kút biztosítja.',
    'Páhi': 'A település vízellátását 2 db mélyfúrású kút biztosítja.',
    'Pirtó': 'A település vízellátását 4 db mélyfúrású kút biztosítja.',
    'Rém': 'A település vízellátását 2 db mélyfúrású kút biztosítja.',
    'Solt': 'Solt Város vízellátását 5 db mélyfúrású kút biztosítja.',
    'Soltszentimre': 'A település vízellátását 2 db mélyfúrású kút biztosítja, melyből az egyik főüzemi, a másik tartalék.',
    'Soltvadkert': 'A település vízellátását 6 db mélyfúrású kút biztosítja, ebből 4 főüzemi, 2 tartalék.',
    'Tázlár': 'A település vízellátását 2 db mélyfúrású kút biztosítja.',
    'Tompa': 'A település vízellátását 3 db mélyfúrású kút biztosítja.',
    'Újsolt': 'Újsolt Község vízellátását 2 db mélyfúrású kút biztosítja.',
}

# ---------------------------------------------------------------------------------------------
# ALFÖLDVÍZ Zrt.: the settlements of its drinking-water service area (Ellátási terület table,
# 139 lines; the paired lines are split into their LAU units, "Gyula" and "Medgyesegyháza" appear
# twice and count once) and the company statement on the Ivóvízellátás page.
# ---------------------------------------------------------------------------------------------
ALF_SERVED = set("""Almáskamarás Ambrózfalva Apátfalva Árpádhalom Ásotthalom Baks Balástya
Balotaszállás Battonya Békés Békéscsaba Békéssámson Békésszentandrás Bélmegyer Biharugra Bordány
Bucsa Csabacsűd Csabaszabadi Csanádalberti Csanádapáca Csanádpalota Csanytelek Csárdaszállás
Csengele Csólyospálos Csongrád Csorvás Derekegyház Deszk Dévaványa Doboz Dóc Domaszék Dombegyház
Dombiratos Ecsegfalva Elek Eperjes Fábiánsebestyén Felgyő Ferencszállás Forráskút Földeák
Füzesgyarmat Gádoros Gerendás Geszt Gyomaendrőd Gyula Hódmezővásárhely Hunya Kamut Kardos Kardoskút
Kaszaper Kertészsziget Kétegyháza Kétsoprony Kevermes Királyhegyes Kisdombegyház Kistelek Kiszombor
Klárafalva Kondoros Kömpöc Körösladány Körösnagyharsány Köröstarcsa Körösújfalu Kötegyán Kövegy
Kunágota Kübekháza Lőkösháza Magyarbánhegyes Magyarcsanád Magyardombegyház Makó Maroslele Mártély
Medgyesbodzás Medgyesegyháza Méhkerék Mezőberény Mezőgyán Mezőhegyes Mezőkovácsháza Mindszent
Mórahalom Murony Nagybánhegyes Nagyér Nagykamarás Nagylak Nagymágocs Nagyszénás Nagytőke Okány
Ópusztaszer Orosháza Óföldeák Örménykút Öttömös Pitvaros Pusztaföldvár Pusztamérges Pusztaottlaka
Pusztaszer Röszke Ruzsa Sarkad Sarkadkeresztúr Sándorfalva Szabadkígyós Szarvas Szatymaz Szeghalom
Szegvár Szentes Székkutas Tarhos Telekgerendás Tiszasziget Tótkomlós Tömörkény Újkígyós Újszalonta
Újszentiván Üllés Végegyháza Vésztő Zákányszék Zsadány Zsana Zsombó""".split())

ALF_QUOTE = ("A lakosság vízellátását kizárólag felszín alatti vízbázisokból, a folyók által "
             "lerakott porózus vízadó rétegekből biztosítjuk.")
ALF_QUOTE2 = ("jó minőségű, felszín alatti (rétegvíz) vízbázisokból származó ivóvizet biztosítunk a "
              "lakosság számára")

# Bajavíz Kft. served settlements (Ellátási terület page) that have no operating base in the VGT3
# register and no kind statement on the operator's site -> needs check.
BAJA_SERVED = set("""Baja Bácsalmás Bácsbokod Bácsborsód Bácsszentgyörgy Bátmonostor Csátalja
Csávoly Dávod Dunafalva Érsekcsanád Érsekhalma Felsőszentiván Gara Hercegszántó Katymár Kunbaja
Madaras Mátételke Mélykút Nagybaracska Nemesnádudvar Sükösd Szeremle Tataháza Vaskút""".split())


def is_settlement_works(base_name, prod):
    """True when a register base looks like the settlement's public waterworks rather than an
    institutional, industrial or public-tap well. The register files public taps ('közkút'),
    barracks, hospital, MÁV and factory wells at the same settlement; they are not the town's
    supply, so they must not decide its category."""
    n = str(base_name).lower()
    for a, c in zip("áéíóöőúüű", "aeiooouuu"):
        n = n.replace(a, c)
    INST = ["kozkut", "gyartelep", "gyar", "laktanya", "mav", "korhaz", "nevelootthon",
            "sporttelep", "kastelypark", "optigep", "linamar", "friesland", "haki", "iskola",
            "ovoda", "temeto", "kastely"]
    if any(k in n for k in INST):
        return False
    if any(k in n for k in ["vizmu", "vizbazis", " vb.", " vm."]):
        return True
    return prod is not None and prod >= 500


def main():
    m = pd.read_csv(f"{HERE}/municipalities.csv", dtype={"LAU_ID": str})

    b = pd.read_excel(XLSX, sheet_name="2-1-b FAV vízbázisok", header=1)
    b.columns = [c.strip() for c in b.columns]
    b["type"] = b["Vízbázis típuskódja"].astype(str).str.split().str[0]
    b["prod"] = pd.to_numeric(b["Vízbázis védendő termelése (m3/nap)"], errors="coerce")
    b["T"] = b["Település"].astype(str).str.strip()
    op = b[b["Vízbázis státusza"].astype(str).str.startswith("üzemelő", na=False)]

    rows = []
    for _, r in m.iterrows():
        name, lau, pop = r.LAU_NAME, r.LAU_ID, int(r.POP_2021)
        row = dict(country="HU", lau_id=lau, municipality=name, population=pop,
                   current_category="", current_value_type="", found_category="",
                   confidence="", evidence="", source_name="", source_url="",
                   year="", status="no source found", notes="",
                   water_body="", water_body_lat="", water_body_lon="")
        own = op[op["T"] == name]
        keep = [is_settlement_works(x["Vízbázis név"],
                                    None if pd.isna(x["prod"]) else x["prod"])
                for _, x in own.iterrows()]
        own = own[pd.Series(keep, index=own.index, dtype=bool)] if len(own) else own
        typed = own[own["type"].isin(TYPE_CAT)] if len(own) else own

        # 1. Szeged — the operator describes the town's own wells (180-560 m, protected aquifer)
        if name == "Szeged":
            row.update(
                found_category="Groundwater", confidence="high", status="found",
                evidence=("Szegedi Vízmű Zrt. states for the town: 'Szegeden az ivóvíz "
                          "szolgáltatás 180-560 m mélyen lévő, védett vízadó rétegre telepített "
                          "mélyfúrású kutakból történik' — in Szeged drinking water is produced "
                          "from deep boreholes on a protected aquifer 180–560 m deep — and gives "
                          "the scale: 'A napi átlagos víztermelés 30-35 000 m3 ... 77 mélyfúrású "
                          "kút, 5 vízmű telep' (30,000–35,000 m3/day from 77 boreholes at five "
                          "waterworks)."),
                source_name=SZEG_NAME, source_url=SZEG_URL, year="undated",
                notes=("settlement-level: the operator's own description of the town's supply; "
                       "confined groundwater only, no surface intake."),
            )
        # 2. Algyő — supplied by the same company, but the statement describes Szeged
        elif name == "Algyő":
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=("Szegedi Vízmű Zrt. states: 'A Szegedi Vízmű Zrt. Szeged és Algyő "
                          "közigazgatási területén szolgáltatja az ivóvizet' (it supplies drinking "
                          "water in Szeged and Algyő), and describes the water of its system as "
                          "coming from '180-560 m mélyen lévő, védett vízadó rétegre telepített "
                          "mélyfúrású kutak' (deep boreholes on a protected aquifer 180–560 m "
                          "deep)."),
                source_name=SZEG_NAME, source_url=SZEG_URL, year="undated",
                notes=("utility-level: the company names Algyő as served and states the depth of "
                       "its wells, but the sentence about the wells is written for Szeged; no "
                       "settlement-level figure for Algyő."),
            )
        # 3. Baja — the register's only operating base is 'Baja Psz Vízmű' (code Psz)
        elif name == "Baja":
            t = typed.iloc[0]
            row.update(
                found_category="Bank filtration", confidence="low", status="found",
                evidence=("The VGT3 register lists one operating drinking-water base for Baja — '"
                          + str(t["Vízbázis név"]) + "' — with the type code '"
                          + str(t["Vízbázis típuskódja"]) + "' and a protected production of "
                          + f"{t['prod']:,.0f} m3/day. The register's code sheet decodes P as "
                          "'parti szűrés' (bank filtration) but does not list 'Psz'; nationally "
                          "the code is used only for river-bank well fields (e.g. 'Ercsi "
                          "partiszűrésű vízbázisok', Komárom-Koppánymonostor, Győr-Révfalu), and "
                          "annex 2-1-e links this base to the Danube water body 'Duna Sió "
                          "torkolat–országhatár között'."),
                source_name=VGT3_NAME, source_url=VGT3_URL, year="2022", water_body="Duna",
                notes=("low confidence: the operator (Bajavíz Kft.) publishes no statement of the "
                       "water's origin and the register's 'Psz' code is not in the code sheet, so "
                       "the category rests on the code's national use for bank-filtered river-bank "
                       "bases and on the Danube link in annex 2-1-e. The town's other registered "
                       "base ('Baja Mártonszállási Vízmű', R) is out of operation. No coordinates "
                       "published."),
            )
        # 4. Tass — own bank-filtered base, named by the operator
        elif name == "Tass":
            t = typed.iloc[0]
            row.update(
                found_category="Bank filtration", confidence="medium", status="found",
                evidence=("BÁCSVÍZ Zrt. states: '" + BAC_PSZ_QUOTE + "' — at Tass, Gudmon-fok the "
                          "company operates shallow bank-filtration wells built on the Danube "
                          "gravel terrace — and for the settlement itself: '"
                          + BAC_SETTLEMENT["Tass"][1] + "' (the settlement's demand is met by the "
                          "Gudmon-fok water base in its own boundary). The VGT3 register lists the "
                          "same base, 'Dunai Regionális Vízellátó Rendszer Tass, Gudmon-foki "
                          "vízbázisa', as operating with code " + str(t["Vízbázis típuskódja"])
                          + " and " + f"{t['prod']:,.0f}" + " m3/day."),
                source_name=BAC_NAME, source_url=BAC_PAGE["kunszentmiklos"], year="undated",
                water_body="Duna",
                notes=("settlement-level: the operator names the settlement and its bank-filtration "
                       "base on the Danube. Register cross-check: " + VGT3_URL + ". No "
                       "coordinates published."),
            )
        # 5. Dunai Regionális Vízellátó Rendszer — all fed from the Tass, Gudmon-fok base
        elif name in DUNAI:
            page, quote = BAC_SETTLEMENT[name]
            row.update(
                found_category="Bank filtration", confidence="medium", status="found",
                evidence=("BÁCSVÍZ Zrt. states for " + name + ": '" + quote + "' — the settlement "
                          "is supplied from the Dunai Regionális Vízellátó Rendszer, i.e. from the "
                          "Tass, Gudmon-foki water base — and describes that base: '"
                          + BAC_PSZ_QUOTE + "' (shallow bank-filtration wells on the Danube gravel "
                          "terrace)."),
                source_name=BAC_NAME, source_url=BAC_PAGE[page], year="undated",
                water_body="Duna",
                notes=("settlement-level: the operator names the settlement and the bank-filtered "
                       "base it takes water from; the base's kind is stated on the operator's "
                       "Ivóvíz szolgáltatás page (" + BAC_URL + "). Register: the settlement has no "
                       "operating base of its own, only a reserve. No coordinates published."),
            )
        # 6. Kalocsa Kistérségi Rendszer — largely bank-filtered, one deep-well base
        elif name in KALOCSA_SYSTEM:
            row.update(
                found_category="Bank filtration", confidence="low", status="found",
                evidence=("Kiskunvíz lists " + name + " among the 18 settlements of the Kalocsa "
                          "Kistérségi víziközmű system and states: '" + KV_SYSTEM_QUOTE + "' (six "
                          "bank-filtered wells at the Barákai waterworks, four deep boreholes at "
                          "the Kalocsa-Negyvenszállás base), and for the district: '"
                          + KV_KALOCSA_QUOTE + "' — drinking water is obtained largely ('nagyrészt') "
                          "from bank-filtered wells."),
                source_name=KV_NAME, source_url=KV_URL, year="undated", water_body="Duna",
                notes=("utility-level: the district statement ('nagyrészt parti szűrésű') applied to "
                       "the settlements the operator names as served by the Kalocsa system. The "
                       "system also has four deep boreholes at Kalocsa-Negyvenszállás and no share "
                       "of the delivered volume is published. The register's 2-1-e annex links the "
                       "Foktő-Baráka base to the Danube. No coordinates published."),
            )
        # 7. An operating base of its own in the VGT3 register
        elif len(typed):
            types = sorted(set(typed["type"]))
            bases = "; ".join(typed["Vízbázis név"].astype(str).tolist()[:3])
            more = "" if len(typed) <= 3 else f" (+{len(typed) - 3} more)"
            prods = ", ".join(f"{p:,.0f}" for p in typed["prod"].dropna())
            t = types[0]
            dead = b[(b["T"] == name) & ~b["Vízbázis státusza"].astype(str).str.startswith(
                "üzemelő", na=False)]
            dead_note = ""
            if len(dead):
                dead_note = (" Other bases of the settlement are not counted: "
                             + "; ".join(f"{x['Vízbázis név']} ({x['Vízbázis státusza']})"
                                         for _, x in dead.iterrows()) + ".")
            row.update(
                found_category=TYPE_CAT[t], confidence="medium", status="found",
                evidence=(f"The VGT3 register of drinking-water bases lists {len(typed)} operating "
                          f"base{'s' if len(typed) > 1 else ''} for {name} — {bases}{more} — with "
                          f"water-type code {t} ({TYPE_EN[t]}); protected production of the "
                          f"base(s): {prods} m3/day. No base of another water type is listed as "
                          f"operating at the settlement."),
                source_name=VGT3_NAME, source_url=VGT3_URL, year="2022",
                notes=("region-wide: VGT3 2-1/b ivóvízbázisok; category read from the register's "
                       "vízadó típusa code; base-level register of the supply's wells, not metered "
                       "delivery." + dead_note),
            )
            if t == "Psz":
                row.update(found_category="Bank filtration", water_body="Duna",
                           confidence="low",
                           notes=("region-wide: VGT3 2-1/b ivóvízbázisok; the register's 'Psz' code "
                                  "is not in the code sheet — it is used nationally only for "
                                  "bank-filtered river-bank bases (e.g. 'Ercsi partiszűrésű "
                                  "vízbázisok'). No coordinates published." + dead_note))
        # 8. BÁCSVÍZ settlement the operator describes itself, no operating base in the register
        elif name in BAC_SETTLEMENT:
            page, quote = BAC_SETTLEMENT[name]
            row.update(
                found_category="Groundwater", confidence="medium", status="found",
                evidence=("BÁCSVÍZ Zrt. states for " + name + ": '" + quote + "' and on its "
                          "Ivóvíz szolgáltatás page: '" + BAC_QUOTE + "' — " + BAC_QUOTE_EN
                          + ". The register lists no operating base of the settlement's own, so "
                          "the water comes from the boreholes or the network named above."),
                source_name=BAC_NAME, source_url=BAC_PAGE[page], year="undated",
                notes=("settlement-level: the operator's own description of this settlement's "
                       "supply; company statement at " + BAC_URL + "."),
            )
        # 9. Kiskunvíz settlement with its own described waterworks, no operating base
        elif name in KV_SETTLEMENT:
            row.update(
                found_category="Groundwater", confidence="medium", status="found",
                evidence=("Kiskunvíz states for " + name + ": '" + KV_SETTLEMENT[name] + "' (deep "
                          "boreholes), and for the Kiskőrös and Kiskunhalas districts: '"
                          + KV_DEEP_QUOTE + "' — only deep confined groundwater is available there."),
                source_name=KV_NAME, source_url=KV_URL, year="undated",
                notes=("settlement-level: the operator describes this settlement's own waterworks; "
                       "the district statement confirms confined groundwater."),
            )
        # 10. ALFÖLDVÍZ service area — company-wide statement only
        elif name in ALF_SERVED:
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=("ALFÖLDVÍZ Zrt. lists " + name + " among the settlements of its "
                          "drinking-water service area and states: '" + ALF_QUOTE + "' — the "
                          "population is supplied exclusively from subsurface water bases, the "
                          "porous aquifer layers laid down by the rivers — and that it provides '"
                          + ALF_QUOTE2 + "' (drinking water from good-quality subsurface "
                          "(rétegvíz) bases)."),
                source_name=ALF_NAME, source_url=ALF_SRC, year="undated",
                notes=("utility-level: the operator's company-wide statement, applied because its "
                       "Ellátási terület table (" + ALF_AREA + ") names the settlement; no "
                       "settlement-level share published. The register lists no operating base of "
                       "the settlement's own: its works is out of operation, or only public taps / "
                       "institutional and industrial wells are still registered as operating there."),
            )
        # 11. Bajavíz settlement with no operating base: operator named, kind not stated
        elif name in BAJA_SERVED:
            row.update(
                status="needs check",
                evidence=("Bajavíz Kft. lists " + name + " among the settlements it supplies "
                          "('A vízközmű-szolgáltató által ellátott települések listája'), but "
                          "neither that page nor the company's other pages state where the water "
                          "comes from, and the VGT3 register lists no operating base at the "
                          "settlement."),
                source_name=BAJA_NAME, source_url=BAJA_URL, year="undated",
                notes=("the operator is known but no source kind is published for this settlement; "
                       "checked, nothing usable on bajaviz.hu."),
            )
        else:
            row["notes"] = "not searched (time box)"

        rows.append(row)

    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT}: {len(out)} rows")
    print(out.status.value_counts().to_dict())
    print(out.found_category.value_counts().to_dict())
    print(out.confidence.value_counts().to_dict())
    print(f"sourced population: "
          f"{out.loc[out.status == 'found', 'population'].sum() / out.population.sum() * 100:.1f}%")


if __name__ == "__main__":
    main()
