"""Write data/search/IE.csv (one row per local electoral area, GISCO LAU 2021) and IE/municipalities.csv.

Region-wide pass from the supplier's (Uisce Éireann) and the regulator's (EPA audit reports) statements about the
supplies of the five cities: every electoral area of Dublin's four councils and of Cork, Galway, Limerick and Waterford
cities. Then (AREAS) 66 electoral areas outside the cities, each from the EPA audit report of the supply of its main
town (candidates found by IE/match_schemes.py). Every other electoral area is `no source found` /
`not searched (time box)`.
Run from the repository root: python data/search/IE/make_csv.py
"""
import csv
from pathlib import Path

SEARCH = Path(__file__).resolve().parents[1]
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]
EPA = "https://www.epa.ie/publications/compliance--enforcement/drinking-water/audit-reports/"
# city: (LAU_ID test, confidence, evidence, source name, URL, year, notes, water body)
CITIES = {
    "Dublin": (lambda i: i.startswith("132604"), "low",
               '"The River Liffey supplies 85% of the water requirements for 1.7 million people in Dublin, Meath, '
               'Kildare and Wicklow." and "Today, we have just one source to supply 85% of the water for the Greater '
               'Dublin Area"',
               "Uisce Éireann, Water Supply Project (Eastern and Midlands)",
               "https://www.water.ie/projects/national-projects/water-supply-project-east-1", "2026",
               "utility-level: the statement is for the Greater Dublin Area supply as a whole (85% River Liffey, the "
               "rest mainly Vartry reservoir), applied to every electoral area of Dublin's four councils; not "
               "measured per electoral area.",
               "River Liffey"),
    "Cork City": (lambda i: i.startswith("0134041"), "low",
                  'Cork City PWS: "serving a population of 87,265 people. The supply is sourced from the River Lee which '
                  'runs adjacent to the plant on the Lee Road." Cork City and Harbour PWS (Inniscarra WTP, '
                  f'{EPA}cork-city/Inniscarra-WTP-Audit-14122023.pdf): "Raw water is abstracted from the River Lee at '
                  'the Inniscarra Lake."',
                  "EPA, Cork City PWS audit report (18/09/2024)",
                  f"{EPA}cork-city/Cork-City-PWS-Audit-18092024.pdf", "2024",
                  "utility-level: the city's two public supplies (Lee Road and Inniscarra) both take River Lee water; "
                  "which supply serves each electoral area is not stated.",
                  "River Lee"),
    "Galway City": (lambda i: i in {"01360420", "01360421", "01360422"}, "medium",
                    '"Uisce Éireann has successfully relocated the raw water intake infrastructure on the River Corrib." '
                    '... "a more secure water supply can be provided from Terryland Water Treatment Plant to Galway City '
                    'and surrounding areas."',
                    "Uisce Éireann, news: Terryland raw water intake on the River Corrib",
                    "https://water.ie/news/uisce-eireann-secures-sup", "2024",
                    "supply-area statement for Galway City (Terryland WTP).", "River Corrib"),
    "Limerick City": (lambda i: i in {"13120420", "13120421", "13120422"}, "medium",
                      '"The water supply for Limerick City comes from the River Shannon and is treated at the Clareville '
                      'Water Works."',
                      "Limerick City and County Council, Limerick a Green City: Water",
                      "https://www.limerick.ie/node/37023", "undated",
                      "supply-area statement for Limerick City.", "River Shannon"),
    "Waterford City": (lambda i: i in {"13220420", "13220421", "13220422"}, "medium",
                       '"The East Waterford Water Supply Scheme (EWWSS) serves a population of 66,046 including Waterford '
                       'City, Tramore, Dunmore East and surrounding areas." 2026 audit '
                       f'({EPA}waterford-county/East-Waterford-Audit-17042026.pdf): "The sources of the supply are the '
                       'Ballyshunnock impoundment, River Clodiagh and River Mahon"',
                       "EPA, East Waterford Water Supply Scheme audit report (2021)",
                       f"{EPA}waterford-county/East-Waterford-Water-Supply-Scheme-Audit-Report.pdf", "2021",
                       "supply-area statement naming Waterford City and Tramore; all three sources are surface water.",
                       "River Clodiagh; River Mahon; Ballyshunnock impoundment"),
}

# Electoral areas outside the cities, from the EPA audit reports (first pages read; candidates listed by
# match_schemes.py). (council LAU prefix, area, category, people served by the cited supplies, water body,
# [(audit PDF under EPA, audit year, quote)], note, confidence override). Confidence: medium when the cited supplies
# serve at least half the area's 2021 population, otherwise low.
AREAS = [
    ("013404", "Midleton", "Surface water", 8187, "Owenacurra River",
     [("cork-county/Midleton.pdf", "2015", "The supply has one raw water source; the Owenacurra River.")], "", ""),
    ("013404", "Bandon - Kinsale", "Surface water", 28894, "River Bandon",
     [("cork-county/Bandon-Final-Report.pdf", "2022", "The supply is sourced from the Bandon River."),
      ("cork-county/Innishannon.pdf", "2017", "The water is abstracted from the River Bandon.")],
     "Bandon Regional (9,170) and Innishannon (19,724, EPA register 2024) supplies", ""),
    ("013404", "Macroom", "Surface water", 4148, "Sullane River",
     [("cork-county/Macroom-PWS-Audit-Report.pdf", "2021", "Raw water is abstracted from the Sullane River.")], "", ""),
    ("013404", "Fermoy", "Bank filtration", 7381, "River Blackwater (infiltration gallery at Cregg)",
     [("cork-county/EPA-Audit-Report---Fermoy-PWS-25072024.pdf", "2024",
       "The supply is sourced from an infiltration gallery, located at Cregg, on the River Blackwater, and from a "
       "borehole, also located at Cregg.")], "an infiltration gallery beside the river plus one borehole", ""),
    ("131604", "Navan", "Surface water", 38331, "River Blackwater; River Boyne",
     [("meath/Navan-Mid-Meath-Liscarton-PWS-Audit-Report.pdf", "2021", "Water is abstracted from the River Blackwater"),
      ("meath/Navan-Mid-Meath-Kilcarn-Audit-10102025.pdf", "2025", "Kilcarn WTP abstracts raw water from the River Boyne.")],
     "Navan Mid-Meath Liscarton (27,931) and Kilcarn (10,400) supplies", ""),
    ("013604", "Tuam", "Surface water", 40632, "Lough Corrib",
     [("galway/Audit-Report-Tuam-18.09.19.pdf", "2019",
       "Luimnagh water treatment plant supplies Tuam Regional Water Supply serving 40,632 people. [...] the audit "
       "inspected the abstraction point from Lough Corrib")], "", ""),
    ("013704", "Tralee", "Surface water", 62421, "Lough Guitane; Owgarriff River",
     [("kerry/Central-Regional-Lough-Guitane-20.09.18.pdf", "2018",
       "The Central Regional Public Water Supply sources water from Lough Guitane and the Owgarriff River.")],
     "Central Regional supply (62,421, EPA register 2024), shared with Killarney and Castleisland", "low"),
    ("013704", "Killarney", "Surface water", 62421, "Lough Guitane; Owgarriff River",
     [("kerry/Central-Regional-Lough-Guitane-20.09.18.pdf", "2018",
       "The Central Regional Public Water Supply sources water from Lough Guitane and the Owgarriff River.")],
     "Central Regional supply (62,421, EPA register 2024), shared with Tralee and Castleisland", "low"),
    ("013704", "Castleisland", "Surface water", 62421, "Lough Guitane; Owgarriff River",
     [("kerry/Central-Regional-Lough-Guitane-20.09.18.pdf", "2018",
       "The Central Regional Public Water Supply sources water from Lough Guitane and the Owgarriff River.")],
     "Central Regional supply (62,421, EPA register 2024), shared with Tralee and Killarney", "low"),
    ("131404", "Dundalk South", "Surface water", 46155, "River Fane",
     [("louth/Cavanhill-PWS---Audit-Report-25072023.pdf", "2023",
       "Cavanhill PWS serves a population of 46,155 (EDEN figures) people in Dundalk and the surrounding area. Water is "
       "abstracted from the River Fane")], "", ""),
    ("131604", "Kells", "Surface water", 11886, "Lough Bane; River Blackwater",
     [("meath/Kells_Oldcastle-Clavins-Bridge-Audit-24052023.pdf", "2023",
       "Kells-Oldcastle Public Water Supply serves a population of 11,886 people (EDEN figure) and is supplied by Lough "
       "Bane and Clavin's Bridge WTPs. [...] Clavin's Bridge WTP sources its water from the River Blackwater")], "", ""),
    ("131004", "Portlaoise", "Groundwater", 26000, "nine boreholes (Derrygarron, Straboe, Eyne, Ballydavis, Coolbanagher)",
     [("laois/Portlaoise-PWS-Audit-Report-20.11.2025.pdf", "2025",
       "Portlaoise Public Water Supply (PWS) produces on average 8,500 m3/day serving a population of over 26,000. The raw "
       "water is sourced from nine boreholes")], "", ""),
    ("131604", "Trim", "Surface water", 11201, "River Boyne",
     [("meath/Trim.pdf", "2018", "Water for the supply is abstracted from the River Boyne (90%) and an on-site borehole (10%).")],
     "", ""),
    ("013304", "Ennis", "Groundwater", 27945, "Drumcliff spring",
     [("clare/Ennis-PWS-Audit-Report.pdf", "2021",
       "Raw water is abstracted from the Drumcliff spring and treated at the Ennis WTP.")], "", ""),
    ("013304", "Shannon", "Surface water", 21623, "Castle Lake",
     [("clare/SSMB-Audit-24042024.pdf", "2024", "Raw water is abstracted from Castle Lake")], "", ""),
    ("013404", "Skibbereen-West Cork", "Surface water", 8121, "River Ilen",
     [("cork-county/Skibbereen-Audit-02072026.pdf", "2026", "The supply is sourced from the River Ilen")], "", ""),
    ("131804", "Tullamore", "Groundwater", 12200, "Ardan boreholes",
     [("offaly/Tullamore-North-and-Ardan-PWS-02-03-2023.pdf", "2023", "Intake is via groundwater from three boreholes")],
     "Tullamore North/Ardan supply; Tullamore South takes mainly boreholes plus the Clodiagh River", ""),
    ("132404", "Wexford", "Surface water", 21055, "River Sow; Coolree impoundment",
     [("wexford/Wexford-Town---Oct-2020.pdf", "2020",
       "Raw water is abstracted from the Sow river (intake at Edenvale) (80% of supply) and the Coolree impoundment "
       "reservoir (20% of supply).")], "", ""),
    ("013904", "Kilkenny", "Surface water", 29374, "River Nore",
     [("kilkenny/Troyswood---Audit-Report-13092024.pdf", "2024", "The main source for the supply is the River Nore.")], "", ""),
    ("013704", "Listowel", "Surface water", 14781, "River Feale",
     [("kerry/Listowel-PWS-Audit-Report.pdf", "2021",
       "The Listowel Regional Water Supply serves a population of 14,781 including the settlements of Listowel, Lixnaw, "
       "Ballybunion, Ballyduff, Moyvane and surrounding areas. The supply volume is 9,749m3/day and the source of the "
       "supply is the River Feale.")], "", ""),
    ("132504", "Wicklow", "Surface water", 16590, "Vartry Reservoir",
     [("wicklow/Wicklow-Regional-PWS-Audit-Report-16.02.2024.pdf", "2024",
       "The Wicklow Regional Public Water Supply (PWS) is supplied with treated water from the Vartry Reservoir and serves "
       "a population of 16,590 (EDEN figure).")], "", ""),
    ("132504", "Arklow", "Groundwater", 15105, "Woodenbridge wellfield",
     [("wicklow/Arklow-PWS-Audit-Report-25.04.2024.pdf", "2024",
       "Arklow PWS produces on average 4,200 m3/day to a population of approximately 15,105 (from EDEN for all 3 "
       "supplies) from a wellfield at Woodenbridge.")], "", ""),
    ("013604", "Ballinasloe", "Surface water", 8082, "Bunowen River",
     [("galway/Audit-Ballinasloe-PWS-05.04.19.pdf", "2019",
       "The source of Ballinasloe public water supply is taken from the Bunowen River")], "", ""),
    ("131004", "Graiguecullen -Portarlington", "Groundwater", 9393, "La Bergerie boreholes",
     [("laois/Portarlington.pdf", "2018", "Portarlington PWS is supplied by three boreholes at La Bergerie water treatment plant.")],
     "", ""),
    ("132404", "New Ross", "Surface water", 8515, "Dranagh stream; Poulmonty stream",
     [("wexford/New-Ross-Audit-30072026.pdf", "2026",
       "The supply is sourced from two locations: Dranagh mountain stream and Poulmonty lowland stream.")], "", ""),
    ("131204", "Newcastle West", "Surface water", 9939, "River Deel",
     [("limerick-county/Newcastle-West-Audit-02112022.pdf", "2022",
       "The Newcastle West Public Water Supply (PWS) is sourced from the River Deel.")],
     "the audit adds that the Tobergal Springs supply is used to augment it", ""),
    ("132404", "Enniscorthy", "Mixed", 11450, "River Slaney; Edermine and Killagooley boreholes",
     [("wexford/Enniscorthy2.pdf", "2018",
       "The Enniscorthy public water supply is sourced from the river Slaney and two boreholes at Edermine and Killagooley.")],
     "", ""),
    ("132504", "Baltinglass", "Groundwater", 2442, "Bawnogues springs; Tinoran and Parkmore wells",
     [("wicklow/Baltinglass-PWS-Audit-16.11.2023.pdf", "2023",
       "Raw water is abstracted from two springs (at Bawnogues) and two wells (at Tinoran and Parkmore).")], "", ""),
    ("132304", "Mullingar", "Surface water", 48251, "Lough Owel",
     [("westmeath/Audit-Portloman-WTP-090119.pdf", "2019",
       "The Mullingar Regional Water Supply serves a total population of 48,251 people with water sourced from Lough Owel")],
     "", ""),
    ("013204", "Cavan - Belturbet", "Surface water", 13831, "Lough Acanon; River Erne",
     [("cavan/Cavan-Audit-05032024.pdf", "2024", "The raw water abstraction is from Lough Acanon."),
      ("cavan/Belturbet-Audit-13052026.pdf", "2026", "The Belturbet public water supply abstracts water from the River Erne")],
     "Cavan RWSS (11,672, EPA register 2024) and Belturbet (2,159) supplies", ""),
    ("013204", "Ballyjamesduff", "Surface water", 4663, "Nadreegeel Lough",
     [("cavan/Ballyjamesduff-RWSS-01-12-2022.pdf", "2022",
       "Ballyjamesduff RWSS serves a population of 4,663 in Ballyjamesduff, Co. Cavan. [...] The raw water abstraction is "
       "from Nadreegeel Lough")], "", ""),
    ("131804", "Birr", "Surface water", 4800, "Camcor River; Kinnitty River",
     [("offaly/Birr-Audit-14.07.2026.pdf", "2026",
       "The raw water abstraction is from the Camcor River via Syngefield pumping station and is supplemented by a "
       "gravity-fed line from Kinnitty River.")], "", ""),
    ("013904", "Callan-Thomastown", "Groundwater", 2675, "spring and borehole at Callan",
     [("kilkenny/Callan-PWS-Audit-Report.pdf", "2021",
       "The supply is a mix of water from a spring located approximately 800m away (gravity fed to the plant) and from an "
       "on-site borehole.")], "Thomastown PWS (4,432) is groundwater in the EPA register 2024 too", ""),
    ("131404", "Ardee", "Mixed", 7972, "River Dee; borehole",
     [("louth/Ardee-PWS---Audit-14122022.pdf", "2022",
       "There are two sources for the plant: the river Dee and a borehole located approximately 300m from the plant.")],
     "", ""),
    ("131504", "Ballina", "Surface water", 11686, "Lough Conn",
     [("mayo/Ballina-Lisglennon-Audit-Report.pdf", "2016", "The Lisglennon PWS is sourced from Lough Conn"),
      ("mayo/Wherrew-Audit-Report_130516.pdf", "2016", "The Wherrew PWS is sourced from Lough Conn")],
     "Ballina-Lisglennon (8,646) and Ballina-Wherrew (3,040) supplies, EPA register 2024", ""),
    ("013704", "Kenmare", "Surface water", 2271, "Carrig East Stream (Eirk Lough)",
     [("kerry/Kenmare.pdf", "2018",
       "The Kenmare Public Water Supply sources raw water from the Carrig East Stream which originates from Eirk Lough.")],
     "", ""),
    ("013204", "Bailieborough - Cootehill", "Surface water", 11123, "Lough Skeagh; Coragh Lake",
     [("cavan/Bailieborough-Audit-07102025.pdf", "2025", "The raw water abstraction is from Lough Skeagh."),
      ("cavan/Cootehill-PWS-Audit-Report.pdf", "2021",
       "The Cootehill public water supply serves a population of 2,191 with water from Coragh Lake")],
     "Bailieborough (8,932) and Cootehill (2,191) supplies", ""),
    ("013504", "Glenties", "Surface water", 3456, "Lough Anna",
     [("donegal/Glenties-Ardara-Audit-20012026.pdf", "2026", "Raw water is abstracted from Lough Anna.")], "", ""),
    ("131804", "Edenderry", "Groundwater", 7000, "Edenderry borehole",
     [("offaly/Edenderry-Offaly-Audit-24042024.pdf", "2024",
       "Raw water is abstracted from a single boreholes located at the WTP and partially supplemented (approximately 50%) "
       "by Rhode PWS (Toberdaly WTP).")], "about half the water comes from the Rhode supply, whose source is not stated", ""),
    ("131904", "Roscommon", "Groundwater", 7364, "spring and six boreholes",
     [("roscommon/Roscommon-Central.pdf", "2015",
       "The new Roscommon Central drinking water treatment plant has multiple sources comprising a spring and six "
       "operational boreholes within the treatment plant site.")], "", ""),
    ("131704", "Monaghan", "Groundwater", 7877, "eight boreholes",
     [("monaghan/Monaghan-.pdf", "2017", "The raw water is sourced from eight boreholes, of which three are currently in use.")],
     "", ""),
    ("132304", "Athlone", "Surface water", 19019, "River Shannon",
     [("westmeath/Athone-_Final.pdf", "2018", "Two inlet pumps (duty and standby) abstract water from the River Shannon.")],
     "", ""),
    ("013404", "Bantry-West Cork", "Surface water", 2178, "Mealagh River; Drombrow Lake",
     [("cork-county/Bantry-Cahernacrin-Audit-Report-16-11-18.pdf", "2018",
       "The supply is sourced from the Mealagh River and Drombrow Lake.")], "", ""),
    ("013504", "Buncrana", "Surface water", 3672, "Lough Doo",
     [("donegal/Buncrana-Audit-30052024.pdf", "2024",
       "Raw water for the supply is abstracted from Lough Doo (approximately 7km from the plant).")], "", ""),
    ("131904", "Boyle", "Groundwater", 6914, "Rockingham and Hughestown boreholes",
     [("roscommon/Boyle.pdf", "2015",
       "The new Rockingham drinking water treatment plant has two sources comprising three boreholes at Rockingham and "
       "three boreholes at Hughestown.")], "", ""),
    ("131704", "Carrickmacross-Castleblayney", "Groundwater", 5173, "Carrickmacross boreholes",
     [("monaghan/Carrickmacross-PWS---Audit-Report-21022024.pdf", "2024",
       "sources its water from multiple boreholes at sites located within the local vicinity of the treatment plant.")],
     "", ""),
    ("132104", "Nenagh", "Surface water", 15161, "Lough Derg",
     [("tipperary/Nenagh-Regional-Audit-07-07-21-Final-Report.pdf", "2021",
       "Raw water is abstracted from Lough Derg and undergoes treatment at the Coolbawn Water Treatment Plant.")], "", ""),
    ("013904", "Piltown", "Groundwater", 2913, "spring and groundwater source",
     [("kilkenny/Piltown-Fiddown-15.11.18.pdf", "2018",
       "The raw water source is a mixture of spring water (supplies 30-40% depending on time of year) and a groundwater "
       "source.")], "", ""),
    ("132004", "Sligo-Strandhill", "Surface water", 20894, "Lough Gill",
     [("sligo/Foxes-Den-PWS-27-07-2023.pdf", "2023", "Raw water is abstracted via a lake source from Lough Gill.")],
     "Foxes Den supply (20,894 in County Sligo); the audit does not name the towns served", "low"),
    ("132004", "Sligo-Drumcliff", "Surface water", 20894, "Lough Gill",
     [("sligo/Foxes-Den-PWS-27-07-2023.pdf", "2023", "Raw water is abstracted via a lake source from Lough Gill.")],
     "Foxes Den supply (20,894 in County Sligo); the audit does not name the towns served", "low"),
    ("132204", "Dungarvan", "Groundwater", 11472, "four boreholes at the treatment plant",
     [("waterford-county/Dungarvan-19-08-20-due-23.10.20.pdf", "2020",
       "The Dungarvan public water supply (PWS) produces 5,236m3/d of water serving a population of 11,472 in Dungarvan "
       "town and the surrounding area including Ring Helvick. Raw water is abstracted from 4 no. boreholes")], "", ""),
    ("013304", "Killaloe", "Groundwater", 1738, "Creeroe borehole; Garraunboy spring",
     [("clare/Killaloe-Audit-16052023.pdf", "2023", "Raw water is sourced from the on-site Creeroe borehole (9 m3/hr) and "
       "the Garraunboy spring source (45 m3/hr)")], "", ""),
    ("132104", "Carrick-On-Suir", "Surface water", 4170, "Lingaun River",
     [("tipperary/Carrick-On-Suir-(Lingaun-River)---Audit-Report-18072025.pdf", "2025", "The plant is sourced by the Linguan River.")],
     "", ""),
    ("132104", "Thurles", "Surface water", 11424, "River Clodiagh",
     [("tipperary/Thurles-Regional---Audit-Report-30092024.pdf", "2024", "The source for the supply is the River Clodiagh.")],
     "", ""),
    ("013104", "Tullow", "Surface water", 3059, "River Slaney",
     [("carlow/Tullow-.pdf", "2017", "The source of the water is the River Slaney.")], "", ""),
    ("131504", "Westport", "Surface water", 1230, "Lough Moher; Lough Mask",
     [("mayo/Westport-PWS-audit-(Protozoal-Barrier)-10.04.2024.pdf", "2024",
       "Raw water is abstracted from Lough Moher, during periods of high demand or dry weather the supply is supplemented "
       "with water from the Lough Mask Water Treatment Plant")], "", ""),
    ("131504", "Swinford", "Groundwater", 1684, "Carrowcanada Spring",
     [("mayo/Swinford.pdf", "2016", "The Swinford PWS is sourced from the Carrowcanada Spring.")], "", ""),
    ("132204", "Portlaw-Kilmacthomas", "Groundwater", 2132, "Portlaw spring; Kilmacthomas springs",
     [("waterford-county/Portlaw-Audit-23022023.pdf", "2023", "The spring is the main source for the supply."),
      ("waterford-county/Kilmacthomas.pdf", "2017", "The Kilmacthomas supply is fed by three main spring sources")], "", ""),
    ("132404", "Kilmuckridge", "Groundwater", 940, "borehole",
     [("wexford/Kilmuckridge---Audit-Report-01022024.pdf", "2024", "The source for the supply is a borehole")], "", ""),
    ("131304", "Longford", "Surface water", 17500, "Lough Forbes",
     [("longford/Longford-Central-PWS-Audit-Report.pdf", "2021",
       "Lough Forbes water treatment plant provides drinking water to 17,500 people in Longford Central public water "
       "supply. Water is abstracted from Lough Forbes")],
     "the Lanesboro boreholes also send about 1,000 m3/day to this supply (Lanesboro audit 2024)", ""),
    ("131304", "Ballymahon", "Surface water", 8168, "River Inny",
     [("longford/Audit-Report-Ballymahon-PWS-16.04.19.pdf", "2019",
       "Abbeyshrule water treatment plant abstracts water from the River Inny and serves Ballymahon public water supply")],
     "", ""),
    ("013504", "Milford", "Surface water", 3570, "Lough Columbkill",
     [("donegal/Milford-PWS.pdf", "2016", "The Milford PWS abstracts water from Lough Columbkill")], "", ""),
    ("131504", "Belmullet", "Surface water", 4295, "Carrowmore Lake",
     [("mayo/Erris-Audit-05092025.pdf", "2025",
       "The Erris regional public water supply (RPWS) sourced from Carrowmore Lake, distributes an average volume of "
       "4,174m3/day (design capacity is 4,500m3/Day) to a population of 4295 in Bangor Erris, Belmullet and the "
       "surrounding areas.")], "", ""),
    ("131104", "Carrick-On-Shannon", "Surface water", 15390, "River Shannon",
     [("leitrim/South-Leitrim-Regional-Audit-24012023.pdf", "2023",
       "South Leitrim Regional Public Water Supply serves a population of 15,390 people (EDEN figure) and and is supplied "
       "by Carrick-on-Shannon WTP")], "", ""),
    ("132204", "Lismore", "Groundwater", 1701, "borehole",
     [("waterford-county/Lismore-Deerpark-Audit-Report.pdf", "2021", "The source is a borehole located next to the planthouse.")],
     "", ""),
    ("131304", "Granard", "Surface water", 2578, "Lough Kinale",
     [("longford/Granard-PWS-Audit-Report-16.10.2025.pdf", "2025", "deterioration of raw water quality from Lough Kinale")],
     "", ""),
    # follow-up pass (2026-12-22): areas left `not searched` in the first pass; non-EPA cites carry a full URL
    ("013504", "Letterkenny", "Surface water", 19647, "Lough Keel; Lough Salt; Lough Greenan",
     [("donegal/Letterkenny.pdf", "2016",
       "The source of the supply is from 3 upland lakes: Lough Greenan, Lough Salt and Lough Keel."),
      ("donegal/Letterkenny-Audit-Report-11.10.2024.pdf", "2024", "serves a population of 19,647 people")],
     "Letterkenny supply (Goldrum WTP)", ""),
    ("131404", "Drogheda Urban", "Surface water", 69271, "River Boyne",
     [("louth/South-Louth-and-East-Meath-PWS-(Staleen-WTP)---Audit-Report-22082023.pdf", "2023",
       "The South Louth East Meath (SLEM) Public Water Supply (PWS) serves a population of 69,271 people. Water is "
       "abstracted from the River Boyne and treated at Staleen Water Treatment Plant")],
     "South Louth East Meath supply (Staleen WTP), whose main town is Drogheda; the audit does not list towns",
     "low"),
    ("131404", "Drogheda Rural", "Surface water", 69271, "River Boyne",
     [("louth/South-Louth-and-East-Meath-PWS-(Staleen-WTP)---Audit-Report-22082023.pdf", "2023",
       "The South Louth East Meath (SLEM) Public Water Supply (PWS) serves a population of 69,271 people. Water is "
       "abstracted from the River Boyne and treated at Staleen Water Treatment Plant")],
     "South Louth East Meath supply (Staleen WTP); the audit does not list towns", "low"),
    ("131504", "Castlebar", "Surface water", 35879, "Lough Mask",
     [("mayo/Lough-Mask-Audit-07112024.pdf", "2024",
       "serves a population of 35,879 people. Raw water is abstracted from Lough Mask."),
      ("https://www.rte.ie/news/2016/0912/816100-mayo-water", "2016",
       "The notice applies to the public supply in and around the towns of Ballinrobe, Westport, Castlebar, "
       "Claremorris, Ballyhaunis and Knock.")],
     "Lough Mask regional supply (Tourmakeady WTP); the towns it serves are named by RTÉ during the 2016 Lough Mask "
     "boil-water notice", "low"),
    ("131504", "Claremorris", "Surface water", 35879, "Lough Mask",
     [("mayo/Lough-Mask-Audit-07112024.pdf", "2024",
       "serves a population of 35,879 people. Raw water is abstracted from Lough Mask."),
      ("https://www.rte.ie/news/2016/0912/816100-mayo-water", "2016",
       "The notice applies to the public supply in and around the towns of Ballinrobe, Westport, Castlebar, "
       "Claremorris, Ballyhaunis and Knock.")],
     "Lough Mask regional supply (Tourmakeady WTP); the towns it serves are named by RTÉ during the 2016 Lough Mask "
     "boil-water notice", "low"),
    ("132504", "Bray East", "Surface water", 200000, "Vartry Reservoir",
     [("dublin-city/Vartry-new-WTP-Audit-Report.pdf", "2021",
       "There are 7 supplies on the EPA’s Remedial Action List (RAL) which are supplied by Vartry water treatment plant; "
       "DLR Zone 6 (Roundwood), Wicklow Regional, Bray, Enniskerry, Greystones / Windgates / Templecarrig"),
      ("https://www.water.ie/projects/local-projects/vartry/faqs", "2026",
       "Upgrading control measures to ensure efficient supply of water from the Vartry reservoir to the water "
       "treatment plant.")],
     "Vartry supply (over 200,000 people in Wicklow and Dublin), which the audit names as supplying Bray", "low"),
    ("132504", "Bray West", "Surface water", 200000, "Vartry Reservoir",
     [("dublin-city/Vartry-new-WTP-Audit-Report.pdf", "2021",
       "There are 7 supplies on the EPA’s Remedial Action List (RAL) which are supplied by Vartry water treatment plant; "
       "DLR Zone 6 (Roundwood), Wicklow Regional, Bray, Enniskerry, Greystones / Windgates / Templecarrig"),
      ("https://www.water.ie/projects/local-projects/vartry/faqs", "2026",
       "Upgrading control measures to ensure efficient supply of water from the Vartry reservoir to the water "
       "treatment plant.")],
     "Vartry supply (over 200,000 people in Wicklow and Dublin), which the audit names as supplying Bray", "low"),
    ("132504", "Greystones", "Surface water", 200000, "Vartry Reservoir",
     [("dublin-city/Vartry-new-WTP-Audit-Report.pdf", "2021",
       "There are 7 supplies on the EPA’s Remedial Action List (RAL) which are supplied by Vartry water treatment plant; "
       "DLR Zone 6 (Roundwood), Wicklow Regional, Bray, Enniskerry, Greystones / Windgates / Templecarrig"),
      ("https://www.water.ie/projects/local-projects/vartry/faqs", "2026",
       "Upgrading control measures to ensure efficient supply of water from the Vartry reservoir to the water "
       "treatment plant.")],
     "Vartry supply (over 200,000 people in Wicklow and Dublin), which the audit names as supplying Greystones", "low"),
    ("132104", "Clonmel", "Surface water", 13473, "Glenary River; Comeragh streams",
     [("tipperary/Glenary---Audit-Report---08052025.pdf", "2025",
       "The Glenary Public Water Supply (PWS) serves a population of 11,038 and supplies 4565 m3/day to the town of "
       "Clonmel and the surrounding area. The plant is sourced by the Glenary River and the Glenabbey Spring in "
       "drought conditions."),
      ("tipperary/Clonmel-Poulavanogue-05072023.pdf", "2023",
       "The Clonmel Poulavanogue Public Water Supply (PWS) serves a population of 2,435 [...] Raw water is obtained "
       "from three sources (Princes, Boulla and Nugents streams).")],
     "Glenary (11,038) and Poulavanogue (2,435) supplies; Clonmel's other supplies not quantified", ""),
    ("013804", "Naas", "Surface water", 806000, "River Liffey (Poulaphouca reservoir)",
     [("dublin-city/BME_12.03.2026---Final-Report.pdf", "2026",
       "Ballymore Eustace Water Treatment Plant (WTP) is the largest water treatment plant in the country, which "
       "supplies water to approximately 806,000 people in Dublin City, South County Dublin, Dun Laoghaire Rathdown "
       "and Kildare."),
      ("https://water.ie/news/notice-planned-outage-naas-and-surrounds-tuesday-13-august", "2024",
       "Customers in Naas and surrounds will continue to have interrupted supplies and no water until later this "
       "evening"),
      ("https://www.water.ie/projects/national-projects/water-supply-project-east-1", "2026",
       "The River Liffey supplies 85% of the water requirements for 1.7 million people in Dublin, Meath, Kildare and "
       "Wicklow.")],
     "Ballymore Eustace WTP (Liffey water from Poulaphouca); Naas lost supply during the 2024 repair of the "
     "Ballymore Eustace-Saggart trunk main; parts of Naas are now fed from Srowland WTP (River Barrow)", "low"),
]

AREA = {(a[0], a[1]): a for a in AREAS}
lau = [r for r in csv.DictReader(open(SEARCH / "lau_2021_list.csv", encoding="utf-8")) if r["CNTR_CODE"] == "IE"]
with open(Path(__file__).with_name("municipalities.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, ["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021"], lineterminator="\n")
    w.writeheader()
    w.writerows(lau)
rows = []
for r in lau:
    pop = str(int(float(r["POP_2021"]))) if r["POP_2021"] else ""
    hit = [(c, v) for c, v in CITIES.items() if v[0](r["LAU_ID"])]
    if hit:
        city, (_, conf, ev, sname, url, year, notes, wb) = hit[0]
        rows.append(["IE", r["LAU_ID"], r["LAU_NAME"], pop, "", "", "Surface water", conf, ev, sname, url, year,
                     "found", f"region-wide: city supply statements ({city}); " + notes, wb, "", ""])
    elif (r["LAU_ID"][:6], r["LAU_NAME"]) in AREA:
        _, name, cat, served, wb, cites, note, conf = AREA[(r["LAU_ID"][:6], r["LAU_NAME"])]
        conf = conf or ("medium" if served >= 0.5 * int(pop) else "low")
        full = lambda u: u if u.startswith("http") else EPA + u
        ev = " | ".join(f'"{q}" ({full(u)})' for u, _, q in cites)
        rows.append(["IE", r["LAU_ID"], r["LAU_NAME"], pop, "", "", cat, conf, ev,
                     "EPA, drinking water audit report" + ("s" if len(cites) > 1 else "")
                     + ("; Uisce Éireann / RTÉ statements" if any(u.startswith("http") for u, _, _ in cites) else ""),
                     full(cites[0][0]),
                     max(y for _, y, _ in cites), "found",
                     f"region-wide: EPA audit reports; supply of the area's main town, about {served:,} people served "
                     f"of the area's {int(pop):,}" + (f"; {note}" if note else "") + "; utility-level, not every "
                     "village of the area is on this supply.", wb, "", ""])
    else:
        rows.append(["IE", r["LAU_ID"], r["LAU_NAME"], pop, "", "", "", "", "", "", "", "", "no source found",
                     "not searched (time box)", "", "", ""])
with open(SEARCH / "IE.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(COLS)
    w.writerows(rows)
print(sum(r[12] == "found" for r in rows), "found of", len(rows))
