#!/usr/bin/env python3
"""Build data/search/MK.csv (main drinking-water source per North Macedonian municipality).

Municipality list: GISCO LAU 2021 (CNTR_CODE == 'MK'), 80 units, written to
data/search/MK/municipalities.csv. Population is GISCO POP_2021; the seven
municipalities where GISCO stores 0 were filled from the 2021 census (T-01/T-02,
State Statistical Office).

Every category rests on one of the documents listed in SOURCES below. No value is
interpolated. Municipalities for which only a regional (water-management-division)
description exists are recorded as `needs check`, not as `found`.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]

WS = "https://faolex.fao.org/docs/pdf/mac201976.pdf"
MIRC = "https://eprints.ugd.edu.mk/4136/1/water_rasources_v.mircovski.pdf"
SKOPJE = ("https://vodovod-skopje.com.mk/mk-MK/article/"
          "SISTEMZAVODOSNABDUVANjENAGRADSKOPJE")
OHRID = "https://www.vodovod-ohrid.com.mk/info/Godi2024.pdf"
KOCANI = ("https://vodovodkocani.com.mk/wp-content/uploads/2025/10/"
          "Izvestaj-za-rabotewe-na-KJP-Vodovod-za-2023-1.pdf")
GIM = ("https://gim.mk/portfolio/%D0%B7%D0%B0%D1%88%D1%82%D0%B8%D1%82%D0%BD%D0%B8-"
       "%D0%B7%D0%BE%D0%BD%D0%B8-%D0%BD%D0%B0-%D0%B8%D0%B7%D0%B2%D0%BE%D1%80%D0%B8"
       "%D1%88%D1%82%D0%B0-%D0%B7%D0%B0-%D0%B2%D0%BE%D0%B4%D0%BE%D1%81%D0%BD%D0%B0")
WIKI_PLASNICA = ("https://mk.wikipedia.org/wiki/%D0%9E%D0%BF%D1%88%D1%82%D0%B8%D0%BD"
                 "%D0%B0_%D0%9F%D0%BB%D0%B0%D1%81%D0%BD%D0%B8%D1%86%D0%B0")
ERC = ("https://www.erc.org.mk/odluki/LISTA%20SO%20DAVATELI%20NA%20VODNI%20USLUGI%20"
       "VO%20RSM%20-%2026.09.2025.pdf")
MOEPP_BAROVO = "https://portal.mdt.gov.mk/post-body-files/voda-file-8yUi.pdf"

S_WS = "Water Strategy of the Republic of Macedonia (draft), MoEPP"
S_MIRC = "Mircovski & Spasovski, Water supply from the karst aquifers in the Republic of Macedonia (CVIJIC 2005)"
S_SKOPJE = "JP Vodovod i Kanalizacija Skopje"
S_OHRID = "JP Vodovod Ohrid, annual report 2024"
S_KOCANI = "KJP Vodovod Kočani, annual report 2023"
S_GIM = "Građevinski institut Makedonija (GIM), protection zones of public water-supply sources"
S_WIKI = "Macedonian Wikipedia, Opština Plasnica"
S_ERC = "Energy, Water Services and Municipal Waste Management Services Regulatory Commission (ERC), list of water service providers"
S_MOEPP = "MoEPP, water use permit application (Barovo, Demir Kapija)"

# ---------------------------------------------------------------------------
# Rows. Keys are GISCO LAU_IDs.
# ---------------------------------------------------------------------------
# helper shorthands for the recurring Water Strategy sentences
WS_SPRING = ("\"Larger cities, which are supplied with spring water, are: Skopje, Prilep, "
             "Kicevo, Makedonski Brod, Krusevo, Struga, Debar, Gostivar, Tetovo and Kriva "
             "Planka.\"")
WS_GROUND = ("\"Groundwater is used for supplying the cities: Skopje, Stip (with "
             "pretreatment), Veles, Kocani, Probistip, Gevgelija, Ohrid, Demir Hisar, "
             "Delcevo, and Radovis.\"")
WS_SURF = ("\"Surface water is used after treatment of the raw water for the cities: "
           "Bitola, Kumanovo, Strumica, Veles, Berovo, Vinica, Sv. Nikole and Kratovo.\"")
WS_COMB = ("\"Combined water supply with spring and surface water is used for Ohrid, "
           "Kavarci and Negotino, while groundwater and surface water is used for Delcevo "
           "and Vinica.\"").replace("Kavarci", "Kavadarci")

SKOPJE_EV = ("\"Потребите за вода за Град Скопје скоро во целост се обезбедуваат од "
             "изворот Рашче\" (two captages, 6 m3/s installed); the Nerezi (4 wells) and "
             "Lepenec (3 wells) well fields are activated in summer only.")

ROWS = {}

def add(lau, cat, conf, ev, sname, url, year, status, notes=""):
    ROWS[lau] = dict(found_category=cat, confidence=conf, evidence=ev,
                     source_name=sname, source_url=url, year=year,
                     status=status, notes=notes)

# ------------------------- Vardar (MK001) -------------------------
add("MK00101", "Mixed", "medium",
    "The 2009 Water Strategy lists Veles twice in the same paragraph: once under "
    "groundwater (\"Groundwater is used for supplying the cities: Skopje, Stip (with "
    "pretreatment), Veles, Kocani ...\") and once under treated surface water (\"Surface "
    "water is used after treatment of the raw water for the cities: Bitola, Kumanovo, "
    "Strumica, Veles ...\"). The same chapter describes the Vardar/Topolka alluvial "
    "sediments as \"also important for water supply for urban centre Veles\".",
    S_WS, WS, 2009, "found",
    "No published share. Two statements in the same section put Veles in both classes, "
    "so the majority rule cannot be applied; recorded as Mixed.")
add("MK00102", None, None,
    "No municipal, utility or national statement on the source type of Gradsko was found. "
    "The Water Strategy's Sreden Vardar division describes Quaternary alluvial wells "
    "(2-10 l/s) and karst springs (Lukar, Konjska, Babuna) as the area's supply sources, "
    "but it names no intake for Gradsko and gives no municipal figure.",
    S_WS, WS, 2009, "needs check",
    "Regional (water-management-division) description only; not attributed to the "
    "municipality.")
add("MK00103", None, None,
    "A MoEPP water-use permit names three springs (izvor 1-3) used to supply the village "
    "of Barovo in Demir Kapija, but no statement on the town's own supply was found.",
    S_MOEPP, MOEPP_BAROVO, 2019, "needs check",
    "Village-level permit only (Barovo). The permit shows springs are used in the "
    "municipality but does not type the municipal supply.")
add("MK00104", "Mixed", "medium",
    "Mircovski & Spasovski: \"The towns of Kavadarci and Negotino, and a number of "
    "settlements, receive water mainly by capture of the Lukar fractured karst Spring in "
    "the amount of 100 to 150 l/s.\" The 2009 Water Strategy, however, puts Kavadarci "
    "under \"combined water supply with spring and surface water\".",
    S_MIRC + "; " + S_WS, MIRC, 2005, "found",
    "The two sources disagree on whether surface water is a real second source: the "
    "hydrogeological paper says \"mainly\" Lukar spring, the strategy says combined. "
    "Recorded as Mixed because no share is published. Lukar is a karst spring "
    "(groundwater).",
    )
add("MK00105", "Groundwater", "medium",
    "The Water Strategy's Srednja/Dolna Bregalnica division describes the Pliocene "
    "confined aquifer of Ovče Pole: \"Well capacity is up to 10 l/sec (villages as Krupa, "
    "Durfulija, Lozovo, Erhelija and others)\". Lozovo is named as a well-supplied "
    "settlement.",
    S_WS, WS, 2009, "found",
    "Water-management-division text that names Lozovo itself; no share or volume for the "
    "municipality.")
add("MK00106", "Mixed", "medium",
    "Same Lukar karst spring system as Kavadarci: Mircovski & Spasovski list Negotino "
    "among the towns \"mainly\" supplied by the Lukar spring (100-150 l/s); the 2009 "
    "Water Strategy describes Negotino as \"combined water supply with spring and surface "
    "water\".",
    S_MIRC + "; " + S_WS, MIRC, 2005, "found",
    "No published share; the two sources disagree on the surface-water component.")
add("MK00107", None, None,
    "No municipal, utility or national statement on the source type of Rosoman was found. "
    "The Water Strategy's Sreden Vardar division describes alluvial wells and karst "
    "springs for the area without naming Rosoman.",
    S_WS, WS, 2009, "needs check",
    "Regional description only. The ERC list confirms a local provider exists but gives "
    "no source data: " + ERC)
add("MK00108", "Surface water", "medium",
    WS_SURF + " The Zletovica multi-purpose system (\"HS Zletovica - 1st stage water "
    "supply\", 4.8 bn MKD in the 2009-2011 investment programme) was built to supply "
    "Sveti Nikole, Probištip, Kratovo and Štip from surface water.",
    S_WS, WS, 2009, "found",
    "Local alluvial wells still supplement the system in dry periods; no share published.")
add("MK00109", None, None,
    "No municipal, utility or national statement on the source type of Čaška was found. "
    "The Water Strategy describes the Babuna karst sources (10-90 l/s) in the Sreden "
    "Vardar division but does not name Čaška as a user.",
    S_WS, WS, 2009, "no source found",
    "Documented negative: municipal site, ERC provider list and the national strategy "
    "carry no source-type statement for Čaška.")

# ------------------------- East (MK002) -------------------------
add("MK00201", "Surface water", "medium",
    WS_SURF + " Berovo is supplied from the Berovo (Ratevo) accumulation on the Bregalnica.",
    S_WS, WS, 2009, "found",
    "No share or volume for the municipality; local springs exist in the villages.")
add("MK00202", "Mixed", "medium",
    WS_COMB + " Vinica therefore uses both groundwater (Bregalnica alluvium wells) and "
    "treated surface water.",
    S_WS, WS, 2009, "found", "No published share.")
add("MK00203", "Mixed", "medium",
    WS_COMB + " The strategy's Gorna Bregalnica division also names the \"Samakot\" "
    "intake as a groundwater source for Delčevo.",
    S_WS, WS, 2009, "found", "No published share.")
add("MK00204", None, None,
    "No municipal, utility or national statement on the source type of Zrnovci was "
    "found. The Water Strategy describes the Bregalnica alluvium wells of the Srednja/"
    "Dolna Bregalnica division without naming Zrnovci.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00205", None, None,
    "No municipal, utility or national statement on the source type of Karbinci was "
    "found; only the regional Bregalnica alluvium/karst description applies.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00206", "Groundwater", "high",
    "KJP Vodovod Kočani: the town and nine settlements are supplied from a well field "
    "with 12 operating boreholes in Grdovski Orman (total capacity about 228 l/s) plus a "
    "water treatment plant; \"Системот за водоснабдување ... преставува збир од "
    "хидротехнички објекти (бунари, препумпни станици, собирни резервоари ...)\".",
    S_KOCANI, KOCANI, 2023, "found",
    "Utility statement for the town and nine named villages; the other villages of the "
    "municipality have their own local systems.")
add("MK00207", None, None,
    "No municipal, utility or national statement on the source type of Makedonska "
    "Kamenica was found.",
    "", "", "undated", "no source found",
    "Documented negative: municipal site, ERC provider list and the national strategy "
    "carry no source-type statement.")
add("MK00208", None, None,
    "No municipal, utility or national statement on the source type of Pehčevo was "
    "found.",
    "", "", "undated", "no source found", "Documented negative.")
add("MK00209", "Groundwater", "medium",
    WS_GROUND + " The Water Strategy's Bregalnica division also names Probištip among the "
    "towns supplied from the Bregalnica/Lakavica alluvium wells (10-60 l/s per well).",
    S_WS, WS, 2009, "found",
    "The Zletovica surface-water system was planned to take over part of the supply; no "
    "share published.")
add("MK00210", None, None,
    "No municipal, utility or national statement on the source type of Češinovo-Obleševo "
    "was found; only the regional Bregalnica alluvium description applies.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00211", "Groundwater", "medium",
    WS_GROUND + " The Bregalnica division text adds Štip to the towns supplied from the "
    "alluvial wells (\"Water is used for water supply for centres Vinica, Kocani, Stipe, "
    "Probistip ...\").",
    S_WS, WS, 2009, "found",
    "The Zletovica surface-water system is designed to supply Štip as well; mixing with "
    "the existing well field is not quantified.")

# ------------------------- Southwest (MK003) -------------------------
add("MK00301", "Groundwater", "medium",
    "Mircovski & Spasovski list the Vevcani karst spring (1.5 m3/s) among the springs of "
    "the Ohrid-Struga karst aquifer that \"is used for public water supply in Ohrid and "
    "Struga and individual water supply\"; the spring is in Vevcani municipality.",
    S_MIRC, MIRC, 2005, "found",
    "The spring is named and lies in the municipality, but the cited sentence describes "
    "delivery to Ohrid and Struga; Vevcani's own use is not quantified.")
add("MK00303", "Groundwater", "medium",
    "The Water Strategy's Debar division: \"Karst type is present at west slope of mountain "
    "Bistra and is drained by number of sources with capacity 0,1-2 m3/s. Source Rosoki is "
    "the main source for water supply of Debar. Other important sources are also "
    "Tresonecka, Jadovska and others along the river Radika.\"",
    S_WS, WS, 2009, "found",
    "Karst springs; a well field in the Debar alluvium (4-20 l/s) is described as a "
    "secondary source. No share or volume for the town.")
add("MK00304", None, None,
    "No municipal, utility or national statement on the source type of Debarca was found. "
    "The Ohrid-Struga division text describes karst springs (Sv. Naum, Biljanini Izvori, "
    "Bej Bunar) and alluvial wells for the area without naming Debarca.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00307", "Groundwater", "high",
    "The Water Strategy's Treska division: \"Main source is Studencica ... This source is "
    "the main source for water supply in Kicevo, Makedonski Brod, Krusevo, Prilep and "
    "other suburbs.\" Source capacity 0.905-2.77 m3/s.",
    S_WS, WS, 2009, "found",
    "Studenčica is a karst spring (groundwater). GIM reports that it supplies seven "
    "municipalities.")
add("MK00308", "Groundwater", "high",
    "The Water Strategy's Treska division names Makedonski Brod among the municipalities "
    "whose main source is the Studenčica karst spring (\"This source is the main source "
    "for water supply in Kicevo, Makedonski Brod, Krusevo, Prilep\").",
    S_WS, WS, 2009, "found", "No municipal share; regional system with several users.")
add("MK00310", "Groundwater", "high",
    "JP Vodovod Ohrid, annual report 2024: springs by gravity Letnica, Biglišta, Ponik and "
    "Sv. Ilija average 64 l/s; wells at Studenčišta and Biljanini Izvori 135 l/s; Orman "
    "wells 80 l/s (= 279 l/s groundwater) against Lake Ohrid water used \"only in summer\" "
    "(200 l/s installed, 4 l/s for Trpejca).",
    S_OHRID, OHRID, 2024, "found",
    "Groundwater is well above half of the annual supply, so the majority rule gives "
    "Groundwater even though the lake is used in the tourist season. Shares are annual "
    "averages from the utility, not metered volumes.")
add("MK00311", "Groundwater", "medium",
    "The Macedonian Wikipedia article on Opština Plasnica states: \"Како главен извор за "
    "снабдување со вода ... се користат водите од регионалниот водовод „Студенчица“.\" "
    "GIM confirms that the Studenčica spring supplies seven municipalities.",
    S_WIKI + "; " + S_GIM, WIKI_PLASNICA, 2022, "found",
    "Studenčica is a karst spring (groundwater). The statement is encyclopaedic, not a "
    "utility document, hence medium confidence.")
add("MK00312", "Groundwater", "medium",
    WS_SPRING + " The Ohrid-Struga division text adds: \"Karst formation ... is drained by "
    "numerous sources, the main are: Sv. Naum, Biljanini izvori, Bej Bunar, Vevcani, Sum, "
    "Beli Vodi. Groundwater is used for public water supply in Ohrid and Struga.\"",
    S_WS, WS, 2009, "found",
    "No volume or share for Struga; the lake is not named as a Struga supply source.")
add("MK00313", None, None,
    "No municipal, utility or national statement on the source type of Centar Župa was "
    "found; only the regional Debar division description (alluvial wells 4-20 l/s, karst "
    "springs of Bistra) applies.",
    S_WS, WS, 2009, "needs check", "Regional description only.")

# ------------------------- Southeast (MK004) -------------------------
add("MK00401", "Groundwater", "medium",
    "The Water Strategy's Dolen Vardar division lists the alluvial well systems used for "
    "supply in the area: \"Gevgelija (120 l/s), Bogdanci (40 l/s) ...\". GIM prepared the "
    "protection zones for Bogdanci's sources in 2022.",
    S_WS + "; " + S_GIM, WS, 2009, "found",
    "Wells in the Vardar/Dojran alluvium; no municipal share.")
add("MK00402", "Groundwater", "medium",
    "The Water Strategy's Strumica division: \"In the Pliocene-Quaternary sediments in the "
    "central part of the Struma valley (villages Sofilari, Murtino, Dabile, Bosilevo, "
    "etc.) compact type with water level under pressure is present (artesian well at depth "
    "180-160 m) ... Groundwater is used for water supply.\"",
    S_WS, WS, 2009, "found",
    "Bosilovo is named through the village Bosilevo in the artesian-well list; the town "
    "supply itself is not separately described.")
add("MK00403", "Groundwater", "medium",
    "Mircovski & Spasovski: \"Valandovo receives water from the karst aquifer developed in "
    "Early Paleozoic marbles north-west of Valandovo ... by partial capture of some "
    "springs the capacity of 20 l/s and exploitation wells in the karst the capacity of 40 "
    "l/s.\" The Water Strategy gives the same karst capture (about 20 l/s).",
    S_MIRC, MIRC, 2005, "found", "Springs and karst wells, both groundwater.")
add("MK00404", None, None,
    "No municipal statement on the source type of Vasilevo was found. Its provider (JP "
    "Turija) takes its name from the Turija dam on the Turija river, which suggests surface "
    "water, but no document states the source of the drinking-water supply.",
    S_ERC, ERC, 2025, "needs check",
    "The Strumica-valley artesian wells are the documented regional source; the Turija "
    "reservoir is an irrigation/tourism asset. Do not type from the utility name alone.")
add("MK00405", "Groundwater", "high",
    "The Water Strategy's Dolen Vardar division: groundwater in the Gevgelija area "
    "alluvium (up to 100 m thick) \"is used for irrigation of agricultural areas, water "
    "supply and industry: Gevgelija (120 l/s)\". Mircovski & Spasovski: \"the town of "
    "Gevgelija receives water for the water supply system from the ground water of the "
    "alluvion of the River Konska (120 l/s)\".",
    S_WS + "; " + S_MIRC, MIRC, 2005, "found",
    "Wells in the Konska Reka alluvium; single-source supply.")
add("MK00406", "Groundwater", "medium",
    "The Water Strategy's Dojran division: \"Karst formations ... are located at Star "
    "Dojran, Nov Dojran ... important source Deribas with capacity 5-25 l/s. Groundwater is "
    "used for water pupply of Dojran (well capacity is 10-20 l/s)\". The Dolen Vardar "
    "division also lists a \"well system Dojransko lake 1000 l/s\".",
    S_WS, WS, 2009, "found",
    "Wells and the Deribas spring, both groundwater; the lake is abstracted through wells "
    "in its shore, not as direct lake water.")
add("MK00407", None, None,
    "No municipal, utility or national statement on the source type of Konče was found.",
    "", "", "undated", "no source found",
    "Documented negative. The Strumica division describes the surrounding valley wells but "
    "does not name Konče.")
add("MK00408", None, None,
    "No municipal statement on the source type of Novo Selo was found; the Strumica-valley "
    "artesian wells are described only at regional level.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00409", "Groundwater", "high",
    "The Water Strategy's Strumica division: \"Groundwater is used for water supply for "
    "Radovis (105 l/s) and industry\" and \"Groundwater is used for water supply of centre "
    "Radovis (30 l/s)\" from the Radoviš-Strumica karst fringe.",
    S_WS, WS, 2009, "found", "Wells and karst-fissure sources, both groundwater.")
add("MK00410", "Surface water", "medium",
    WS_SURF + " Strumica's supply is the Turija accumulation on the Turija river.",
    S_WS, WS, 2009, "found",
    "The town also has alluvial wells; no share published.")

# ------------------------- Pelagonia (MK005) -------------------------
add("MK00501", "Surface water", "medium",
    WS_SURF + " The intake is the Streževo system on the Šemnica: a 72-76 m dam with a "
    "112-117 million m3 accumulation in Bitola municipality, so the water is stored "
    "surface water.",
    S_WS, WS, 2009, "found",
    "The Streževo reservoir is fed by karst springs along the Šemnica; classified Surface "
    "water following the strategy and the dam/accumulation, not the spring origin.")
add("MK00502", "Groundwater", "medium",
    WS_GROUND + " The Pelagonia division adds the Crna Reka alluvium as a reserve source "
    "for Demir Hisar (48 l/s).",
    S_WS, WS, 2009, "found", "Wells in the Crna Reka/Semnica alluvium.")
add("MK00503", None, None,
    "No municipal statement on the source type of Dolneni was found. The Pelagonia "
    "division describes alluvial wells along the Crna Reka (15-40 l/s) and karst springs "
    "without naming Dolneni.",
    S_WS, WS, 2009, "needs check",
    "Regional description only. ERC lists JP Dolneni as the provider: " + ERC)
add("MK00504", None, None,
    "No municipal statement on the source type of Krivogaštani was found; only the "
    "regional Pelagonia (Crna Reka alluvium / Prilep Neogene) description applies.",
    S_WS, WS, 2009, "needs check",
    "Regional description only. ERC lists JP Pelagonija Krivogaštani as the provider: " + ERC)
add("MK00505", "Groundwater", "high",
    WS_SPRING + " The Treska division confirms the Studenčica karst spring as the main "
    "source for Kruševo.",
    S_WS, WS, 2009, "found", "Regional Studenčica system; no municipal share.")
add("MK00506", None, None,
    "No municipal statement on the source type of Mogila was found; only the regional "
    "Pelagonia alluvium description applies.",
    S_WS, WS, 2009, "needs check",
    "Regional description only. ERC lists JKP Pela Higiena Mogila as the provider: " + ERC)
add("MK00507", None, None,
    "No municipal statement on the source type of Novaci was found; only the regional "
    "Pelagonia alluvium description applies.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00508", "Groundwater", "high",
    WS_SPRING + " The Treska division: \"This source [Studenčica] is the main source for "
    "water supply in Kicevo, Makedonski Brod, Krusevo, Prilep and other suburbs\"; the "
    "Pelagonia division adds alluvial wells along the Crna Reka as a reserve for Prilep "
    "(120 l/s).",
    S_WS, WS, 2009, "found",
    "Both the main intake and the reserve are groundwater.")
add("MK00509", "Groundwater", "medium",
    "The Water Strategy's Prespa division: \"At Quaternary-Pliocene sediments in Resenska "
    "dolina capacity is 10-20 l/s. From these sources water supply for Resen is enable (50 "
    "l/s).\" Lake Prespa and Lake Ohrid are not named as supply sources for Resen.",
    S_WS, WS, 2009, "found", "Wells in the Resen valley; no share.")

# ------------------------- Polog (MK006) -------------------------
add("MK00601", "Groundwater", "low",
    "A 2026 report on the Polog villages describes Bogovinje's village systems as fed by "
    "springs: \"во Пирок има изградено нов водоводен систем со резервоар ... тука треба "
    "само помала интервенција кај каптажата\" (a captage = spring capture), and residents "
    "say they brought the water from the mountain springs themselves.",
    "Рацин, \"Изобилство извори на Шар Планина, а полошките села немаат вода за пиење\"",
    "https://racin.mk/makedonija/izobilstvo-izvori-na-shara-a-poloshkite-sela-nemaat-voda-za-piene",
    2026, "found",
    "Journalistic, village-level evidence (Pirok, Siničane, Kamenjane, Bogovinje); the "
    "municipal centre's system is run by a village company, not the municipal utility. "
    "Springs/captages = groundwater. No share.")
add("MK00602", None, None,
    "No municipal statement on the source type of Brvenica was found; the municipal "
    "history lists the villages where water mains were built (Brvenica, Dolno Sedlarce, "
    "Milettino, Stenče, Radiovce) without naming a source.",
    S_WS, WS, 2009, "needs check",
    "Regional Polog description only. ERC lists OJP Vardar Brvenica as the provider: " + ERC)
add("MK00603", None, None,
    "No municipal statement on the source type of Vrapčište was found. The municipality "
    "built a joint filter/treatment plant for Vrapčište, Zubovce and Galate and improved "
    "local springs (Đurđevište, Dobri Dol, Toplica), but no source type or share is stated.",
    S_WS, WS, 2009, "needs check",
    "A treatment plant implies a surface or spring source that needs treatment; the type "
    "is not documented. ERC lists JKP Vrapčište as the provider: " + ERC)
add("MK00604", "Groundwater", "medium",
    WS_SPRING + " The Polog division adds that the Vrutok karst spring (0.5-5 m3/s) drains "
    "the Krasta massif and that wells in the Polog alluvium supplement Tetovo; the Vrutok "
    "spring is the source of the Vardar and feeds the Gostivar water main.",
    S_WS, WS, 2009, "found",
    "Springs plus alluvial wells, both groundwater; no share. The Vrutok sentence concerns "
    "the Gostivar supply, so Gostivar's own row is the stronger one.")
add("MK00605", None, None,
    "No municipal statement on the source type of Želino was found; only the regional "
    "Polog description (alluvial wells and karst springs) applies.",
    S_WS, WS, 2009, "needs check",
    "Regional description only. ERC lists JPKD Mirmbajtja Želino as the provider: " + ERC)
add("MK00606", None, None,
    "No municipal statement on the source type of Jegunovce was found; the municipality "
    "runs eleven separate village water systems, but no document names their sources.",
    S_WS, WS, 2009, "needs check",
    "Regional Polog description only; village systems are local springs/wells by the "
    "division text but are not documented per village.")
add("MK00607", None, None,
    "GIM prepared protection-zone reports for Mavrovo i Rostuše's water sources in 2022, "
    "which confirms local intakes (springs/wells) but names no source type or share.",
    S_GIM, GIM, 2022, "needs check",
    "The Water Strategy's Debar division describes karst springs on the west slope of "
    "Bistra and along the Radika (Rosoki, Tresonečka, Jadovska); those are named for "
    "Debar, not for Mavrovo.")
add("MK00608", "Groundwater", "low",
    "The same 2026 report on Polog: \"Тој резервоар, од каде што Теарце се снабдува со вода "
    "за пиење, не е доволно заштитен\" and residents of the municipality's villages manage "
    "\"изворите на вода од кои се снабдуваат нивните села\" - the supply is spring water "
    "collected in reservoirs.",
    "Рацин, \"Изобилство извори на Шар Планина, а полошките села немаат вода за пиење\"",
    "https://racin.mk/makedonija/izobilstvo-izvori-na-shara-a-poloshkite-sela-nemaat-voda-za-piene",
    2026, "found",
    "Journalistic and partly village-level; the town's reservoir is fed by springs. "
    "Springs = groundwater. No volume or share.")
add("MK00609", "Groundwater", "medium",
    WS_SPRING + " The Polog division text: \"Exploitation of water is made by number of "
    "wells. Water is used mainly for local water supply ... as additional water supply for "
    "Tetovo\" and names the karst springs Gergane, Forino, Volkovija and Vrutok.",
    S_WS, WS, 2009, "found",
    "Springs and alluvial wells, both groundwater; no share. The 2009 strategy predates "
    "the current Šar-planina source arrangements.")

# ------------------------- Northeast (MK007) -------------------------
add("MK00701", "Surface water", "medium",
    WS_SURF + " The Zletovica system was also designed to serve Kratovo.",
    S_WS, WS, 2009, "found",
    "The strategy's Bregalnica text adds that the Zletovica system was to solve the supply "
    "of Kratovo alongside Štip, Probištip and Sveti Nikole; local springs remain.")
add("MK00702", "Groundwater", "medium",
    WS_SPRING + " GIM's 2022 practice examples show \"определени граници на прва "
    "заштитна зона на бунари за водоснабдување на Крива Паланка\" (wells), which points "
    "to wells rather than the springs named in 2009; both are groundwater.",
    S_WS + "; " + S_GIM, GIM, 2022, "found",
    "The two documents disagree on spring vs wells but not on the category.")
add("MK00703", "Surface water", "medium",
    WS_SURF + " Kumanovo's supply is the Lipkovo accumulation on the Lipkovska Reka, "
    "supplemented by Pčinja alluvium wells.",
    S_WS, WS, 2009, "found",
    "Wells supplement the treated surface water; no share published.")
add("MK00704", None, None,
    "No municipal statement on the source type of Lipkovo was found. The Lipkovo "
    "accumulation is the surface-water source for Kumanovo, but nothing states what the "
    "municipality's own villages use.",
    S_WS, WS, 2009, "needs check",
    "Do not attribute Kumanovo's reservoir to Lipkovo municipality without a statement.")
add("MK00705", None, None,
    "No municipal, utility or national statement on the source type of Rankovce was found.",
    "", "", "undated", "no source found",
    "Documented negative. The Pčinja division text describes alluvial wells and local karst "
    "without naming Rankovce.")
add("MK00706", "Groundwater", "low",
    "GIM's practice examples include \"прва заштитна зона на бунар с. Пелинце, Општина "
    "Старо Нагоричане\" - a well supplying the village of Pelince.",
    S_GIM, GIM, 2022, "found",
    "Village-level (Pelince) evidence only; the rest of the municipality is not covered.")

# ------------------------- Skopje (MK008) -------------------------
def skopje(lau, note=""):
    add(lau, "Groundwater", "low", SKOPJE_EV, S_SKOPJE, SKOPJE, "undated", "found",
        ("Utility-level attribution: this municipality is part of the City of Skopje and is "
         "served by the single Skopje water system; the utility statement is for the city as "
         "a whole, not for this municipality. " + note).strip())

skopje("MK00801", "Rašče is a karst spring; the Nerezi and Lepenec well fields are groundwater.")
skopje("MK00803", "")
skopje("MK00804", "Gazi Baba also has local intakes (Rastak, Bulačani) with their own protection zones.")
skopje("MK00805", "")
skopje("MK00808", "")
skopje("MK00809", "")
skopje("MK00811", "Saraj is partly served by the Skopje system and partly by local village systems.")
skopje("MK00814", "")
skopje("MK00815", "")
skopje("MK00817", "")
add("MK00802", None, None,
    "No municipal statement on the source type of Aračinovo was found.",
    S_WS, WS, 2009, "needs check",
    "The Skopje division describes the Vardar alluvium wells and the Rašče/Rastak springs "
    "for the region, without naming Aračinovo. ERC lists no separate provider.")
add("MK00806", None, None,
    "No municipal statement on the source type of Zelenikovo was found; the Skopje division "
    "describes alluvial wells and karst springs for the area only.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00807", None, None,
    "No municipal statement on the source type of Ilinden was found; ERC lists JKP Vodovod "
    "Ilinden as the provider but gives no source data.",
    S_ERC, ERC, 2025, "needs check", "Provider named, source type not documented.")
add("MK00810", None, None,
    "No municipal statement on the source type of Petrovec was found; the Skopje division "
    "describes alluvial wells and karst springs for the area only.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00812", None, None,
    "No municipal statement on the source type of Sopište was found; the Skopje division "
    "describes alluvial wells and karst springs (Skopska Crna Gora) for the area only.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00813", None, None,
    "No municipal statement on the source type of Studeničani was found; the Skopje "
    "division describes alluvial wells and karst springs for the area only.",
    S_WS, WS, 2009, "needs check", "Regional description only.")
add("MK00816", "Groundwater", "medium",
    "GIM's practice examples define the first, second and third protection zones of the "
    "\"Dulo\" spring in Čučer-Sandevo for public water supply.",
    S_GIM, GIM, 2022, "found",
    "A named spring supplying the municipality; no volume or share.")

# ---------------------------------------------------------------------------
POP_OVERRIDE = {  # GISCO POP_2021 is 0 for these; values are 2021 census (SSO T-01/T-02)
    "MK00801": 77735, "MK00803": 37968, "MK00809": 61965, "MK00812": 6713,
    "MK00814": 43893, "MK00815": 62586, "MK00817": 25726,
}

# 2021 census, total resident population by municipality (SSO, T-01 census 2021).
# Used instead of GISCO POP_2021 because the GISCO column sums to 2,063,419 for MK,
# i.e. it is an estimate rather than the census (census total 1,836,713).
CENSUS = {
    "MK00101": 48463, "MK00102": 3233, "MK00103": 3777, "MK00104": 35733,
    "MK00105": 2264, "MK00106": 18194, "MK00107": 3796, "MK00108": 15320,
    "MK00109": 7942, "MK00201": 10890, "MK00202": 14475, "MK00203": 13585,
    "MK00204": 2086, "MK00205": 3420, "MK00206": 31602, "MK00207": 6439,
    "MK00208": 3983, "MK00209": 13417, "MK00210": 5471, "MK00211": 44866,
    "MK00301": 2359, "MK00303": 15412, "MK00304": 3719, "MK00307": 39669,
    "MK00308": 5889, "MK00310": 51428, "MK00311": 4222, "MK00312": 50980,
    "MK00313": 3720, "MK00401": 7339, "MK00402": 11508, "MK00403": 10508,
    "MK00404": 10552, "MK00405": 21582, "MK00406": 3084, "MK00407": 2725,
    "MK00408": 6972, "MK00409": 24122, "MK00410": 49995, "MK00501": 85164,
    "MK00502": 7260, "MK00503": 13126, "MK00504": 5167, "MK00505": 8385,
    "MK00506": 5283, "MK00507": 2648, "MK00508": 69025, "MK00509": 14373,
    "MK00601": 22906, "MK00602": 13645, "MK00603": 19842, "MK00604": 59770,
    "MK00605": 18988, "MK00606": 8895, "MK00607": 5042, "MK00608": 17694,
    "MK00609": 84770, "MK00701": 7545, "MK00702": 18059, "MK00703": 98104,
    "MK00704": 22308, "MK00705": 3465, "MK00706": 3501, "MK00801": 77735,
    "MK00802": 12676, "MK00803": 37968, "MK00804": 69626, "MK00805": 44844,
    "MK00806": 3361, "MK00807": 17435, "MK00808": 63760, "MK00809": 61965,
    "MK00810": 9150, "MK00811": 38399, "MK00812": 6713, "MK00813": 21970,
    "MK00814": 43893, "MK00815": 62586, "MK00816": 9200, "MK00817": 25726,
}

COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes"]


def main():
    munis = list(csv.DictReader(open(BASE / "municipalities.csv", encoding="utf-8")))
    missing = [m["LAU_ID"] for m in munis if m["LAU_ID"] not in ROWS]
    extra = [k for k in ROWS if k not in {m["LAU_ID"] for m in munis}]
    if missing or extra:
        raise SystemExit(f"missing rows: {missing}\nextra rows: {extra}")

    out = []
    for m in munis:
        lau = m["LAU_ID"]
        r = ROWS[lau]
        pop = CENSUS[lau]
        pop = "" if pop in ("", "0.0", 0.0) else str(int(float(pop)))
        out.append({
            "country": "MK", "lau_id": lau, "municipality": m["LAU_NAME"],
            "population": pop, "current_category": "", "current_value_type": "",
            **r,
        })

    with open(BASE.parent / "MK.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(out)
    print(f"wrote {len(out)} rows")


if __name__ == "__main__":
    main()
