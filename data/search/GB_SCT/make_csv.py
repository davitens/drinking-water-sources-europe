#!/usr/bin/env python3
"""Write data/search/GB_SCT.csv (one row per Scottish council area).

Every row is written here with the source it rests on; run
`python data/search/GB_SCT/check_sources.py` afterwards to re-open every URL and confirm the quoted
words are on the page. Population comes from municipalities.csv (ONS mid-year estimates, Nomis NM_31_1).
"""
import csv
from pathlib import Path

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

SW_WQ = ("Scottish Water, 'Water quality: where water comes from'",
         "https://www.scottishwater.co.uk/your-home/your-water/water-quality")
KATRINE_GOV = ("Scottish Government, Hydro Nation annual report 2021 (Katrine aqueduct)",
               "https://www.gov.scot/publications/hydro-nation-annual-report-2021/pages/3")
BALMORE = KATRINE_GOV  # the same page names the towns served by Milngavie and Balmore WTWs
AYRSHIRE = ("Scottish Water, 'Record investment in water services for one million customers'",
            "https://www.scottishwater.co.uk/about-us/news-and-views/2025/10/311025-ayrshire-glasgow-resilience")
AFTON = ("Scottish Water, 'Afton Reservoir peatland project complete'",
         "https://www.scottishwater.co.uk/About-Us/News-and-Views/2025/06/030625-Afton-Peatland-Project-Complete")
CARRON = ("Scottish Water, 'Carron Valley' reservoir page",
          "https://www.scottishwater.co.uk/In-Your-Area/Visiting-our-Reservoirs/Sites/Carron-Valley")
TAYSIDE = ("Scottish Water, 'Customers in Tayside urged to save water'",
           "https://www.scottishwater.co.uk/About-Us/News-and-Views/2025/10/161025-Customers-in-Tayside-urged-to-save-water")
SOUTH_ESK = ("River South Esk Catchment Partnership, 'Drinking Water Supplies'",
             "https://theriversouthesk.org/issues/water-as-a-resource/drinking-water-supplies")
INVERCANNIE_CLUSTER = ("Water Projects Online, 'Invercannie Water Treatment Cluster' (Scottish Water authors)",
                       "https://waterprojectsonline.com/wp-content/uploads/case_studies/2007/Invercannie-Mannofield-WTWs-2007.pdf")
INVERCANNIE = ("Water Projects Online, 'Invercannie WTW (2020)' (ESD JV / Scottish Water)",
               "https://waterprojectsonline.com/case-studies/invercannie-wtw-2020")
WHITEADDER = ("Scottish Water, 'Official switch on for GBP 3m green hydro energy scheme at East Lothian reservoir'",
              "https://www.scottishwater.co.uk/About-Us/News-and-Views/2025/01/300125-Whiteadder-switch-on")
INVERNESS = ("Scottish Water, DOReS information event boards (Inverness WTW, Loch Ness resilience)",
             "https://app-sw-sitecore-prod-cd.azurewebsites.net/-/media/scottishwater/document-hub/in-your-area/investments/dores/021219-dores-information-event.pdf")
DWQR24 = ("Drinking Water Quality Regulator for Scotland, Drinking Water Quality in Scotland 2024",
          "https://dwqr.scot/media/wnsh0mb2/public-supplies-annual-report-2024.pdf")
DWQR21 = ("Drinking Water Quality Regulator for Scotland, Drinking Water Quality in Scotland 2021",
          "https://dwqr.scot/media/jj0l5oof/annual-report-public-supplies-2021.pdf")
DWQR25 = ("Drinking Water Quality Regulator for Scotland, Drinking Water Quality in Scotland 2025",
          "https://dwqr.scot/media/ed4lxeno/public-supplies-annual-report-2025.pdf")
EAST_LOTHIAN = ("East Lothian Council, Tree and Woodland Strategy SEA Environment Report",
                "https://www.eastlothian.gov.uk/sites/default/files/downloads/TWS_Strategic_Environmental_Assessment_Environment_Report.pdf")
GLADHOUSE = ("Scottish Water, 'Investing in Gladhouse Reservoir'",
             "https://www.scottishwater.co.uk/in-your-area/investments-in-your-area/gladhouse-reservoir")
GLENCORSE = ("Water Projects Online, 'Glencorse WTW' (Scottish Water article)",
             "https://waterprojectsonline.com/wp-content/uploads/case_studies/2012/Glencorse-WTW-2012.pdf")
BBC_MEGGET = ("BBC News, 'Megget Reservoir: the valley quenching Edinburgh's thirst'",
              "https://www.bbc.co.uk/news/uk-scotland-south-scotland-66934528")
BLACK_ESK = ("Scottish Water, 'New multi-million pound water treatment works planned for Dumfries and Galloway'",
             "https://www.scottishwater.co.uk/About-Us/News-and-Views/2024/03/Black-Esk-News-Release")
MORAY = ("Moray Council, Evidence Report (Local Development Plan 2027)",
         "https://www.moray.gov.uk/media/4pxndqxe/file155614.pdf")
GLENLATTERACH = ("Water Projects Online, 'Glenlatterach WTW (2019)' (ESD JV / Scottish Water)",
                 "https://waterprojectsonline.com/case-studies/glenlatterach-wtw")
SANDY_LOCH = ("NatureScot, 'Peatland ACTION case study: peat and drinking water catchments'",
              "https://www.nature.scot/peatland-action-case-study-whats-connection-between-peat-and-drinking-water-catchments")
TULLICH = ("EPS Water, 'Tullich WTW, Scotland'",
           "https://epswater.ie/projects/tullich-wtw-scotland")
LOCH_ECK = ("Water Projects Online, 'Loch Eck Water Treatment Works' (Scottish Water article)",
            "https://waterprojectsonline.com/wp-content/uploads/case_studies/2007/Loch-Eck-WTW-2007.pdf")
KIRBISTER = ("The Orcadian, 'Water treatment resumes at Kirbister following clean-up operation'",
             "https://orcadian.co.uk/water-treatment-resumes-at-kirbister-following-clean-up-operation")
BOARDHOUSE = ("Drinking Water Quality Regulator for Scotland, Boardhouse WTW technical audit summary 2025",
              "https://dwqr.scot/media/i0ajylut/dwqr-technical-audit-web-summary-boardhouse-wtw-june-2025.pdf")
LOCHMADDY = ("Water Projects Online, 'Lochmaddy WTW (2019)'",
             "https://waterprojectsonline.com/case-studies/lochmaddy-wtw")
MUIRdyKES = ("Renfrewshire24, 'Water treatment works upgrade will benefit more than 84,000 people in Renfrewshire'",
             "https://www.renfrewshire24.co.uk/2017/05/09/water-treatment-works-upgrade-will-benefit-more-than-84-000-people-in-renfrewshire")
PICKETLAW = ("Scottish Water, 'Picketlaw Water Treatment Works' news release",
             "https://www.scottishwater.co.uk/about-us/news-and-views/2023/02/220223-picketlaw-water-treatment-works")
GREENOCK = ("Envirotec, 'GBP 11.3 million mains upgrade in Inverclyde and Renfrewshire' (quoting Scottish Water)",
            "https://envirotecmagazine.com/2016/11/18/11-3-million-mains-upgrade-in-inverclyde-and-renfrewshire")
LOCH_THOM = ("Inverclyde Now, 'Scottish Water reveal scale of response as they battled ice at Greenock reservoir'",
             "https://www.inverclydenow.com/scottish-water-reveal-scale-of-response-as-they-battled-to-deal-with-ice-at-greenock-reservoir")
GLENFARG = ("Scottish Water, 'Glenfarg WTW project'",
            "https://www.scottishwater.co.uk/in-your-area/investments-in-your-area/glenfarg-wtw-project")

# lau_id, name, category, confidence, evidence, source, year, notes, water_body
ROWS = [
    ("S12000033", "Aberdeen City", "Surface water", "medium",
     "\"The water treatment works at Mannofield, in Aberdeen City, and Invercannie, 20 miles west of Aberdeen, treat raw water extracted from the River Dee and provide the sole source of potable water to Aberdeen and surrounding areas.\"",
     INVERCANNIE_CLUSTER, "2007",
     "supply-area statement by Scottish Water's own engineers; both works are still the city's works (DWQR 2025 names \"Mannofield and Invercannie WTWs (Aberdeen, Banchory and Stonehaven)\", https://dwqr.scot/media/ed4lxeno/public-supplies-annual-report-2025.pdf).",
     "River Dee"),
    ("S12000034", "Aberdeenshire", "Surface water", "medium",
     "Invercannie WTW \"draws its water from the River Dee and serves around 300,000 customers across the North East\"; Scottish Water adds that it \"directly serves the neighbouring areas of Banchory, Aboyne and Stonehaven, and as far as Rhynie, Alford and Ellon\" (https://www.scottishwater.co.uk/About-Us/News-and-Views/2024/09/Official-Opening-of-Invercannie-Water-Treatment-Works).",
     INVERCANNIE, "2020",
     "supply-area statement naming the Aberdeenshire towns served; the intake is the River Dee.",
     "River Dee"),
    ("S12000041", "Angus", "Surface water", "medium",
     "\"The main source of drinking water for residents in the River South Esk catchment and wider region of Angus, is Loch Lee ... and Loch of Lintrathen and Backwater Reservoir\"; Backwater supplies water to 300,000 people in Angus, Dundee and Perth and Kinross.",
     SOUTH_ESK, "undated",
     "catchment partnership page; Scottish Water's own 2025 statement names Backwater and Lintrathen as serving \"parts of Angus\" (https://www.scottishwater.co.uk/About-Us/News-and-Views/2025/10/161025-Customers-in-Tayside-urged-to-save-water).",
     "Backwater Reservoir; Loch of Lintrathen; Loch Lee"),
    ("S12000035", "Argyll and Bute", "Surface water", "medium",
     "Tullich WTW \"supplies drinking water to the communities in and around Oban\" and \"takes raw water from Loch Gleann A'Bhearraidh Reservoir\"; Loch Eck WTW treats Loch Eck water for Dunoon and south Cowal.",
     TULLICH, "2018",
     "two works, two sources; Loch Eck WTW is named in the DWQR 2021 audit list (\"Loch Eck, Dunoon\") and in the Water Projects Online Loch Eck article: https://waterprojectsonline.com/wp-content/uploads/case_studies/2007/Loch-Eck-WTW-2007.pdf",
     "Loch Gleann A'Bhearraidh Reservoir; Loch Eck"),
    ("S12000005", "Clackmannanshire", "Surface water", "low",
     "\"control of the coagulation process at Glendevon WTW serving Fife, Clackmannanshire and Kinross-shire was lost for over ten hours\" - the regulator names the works that supplies the council area.",
     DWQR24, "2024",
     "utility-level: the regulator names one of the works' sources, \"one of the Glendevon sources (Castlehill reservoir)\" (DWQR incident assessment, Glendevon WTW, October 2024: https://dwqr.scot/media/uzjp0avd/dwqr-incident-assessment-glendevon-wtw-15075-october-2024.pdf); the other sources are not named, so the category also rests on Scottish Water's statement that \"surface water supplies most of our customers\" (https://www.scottishwater.co.uk/your-home/your-water/water-quality).",
     "Castlehill reservoir"),
    ("S12000006", "Dumfries and Galloway", "Surface water", "medium",
     "\"Black Esk Reservoir supplies over 40,000 homes and businesses with nearly 22 million litres of water each day\", and the works \"will be supplied by raw water from Black Esk reservoir\"; Black Esk WTW supplies \"Lockerbie, Annan, Dumfries, and surrounding areas\".",
     BLACK_ESK, "2024",
     "supply-area statement for the largest works in the council area; Penwhirn Reservoir supplies Stranraer (Scottish Water, https://www.scottishwater.co.uk/About-Us/News-and-Views/2025/05/070525-Penwhirn-PV).",
     "Black Esk Reservoir; Penwhirn Reservoir"),
    ("S12000042", "Dundee City", "Surface water", "medium",
     "Levels at \"the Loch of Lintrathen and Backwater reservoir, which serve about 300,000 people\"; \"The areas served by this reservoir system include; Dundee, parts of Angus and parts of Perth and Kinross\".",
     TAYSIDE, "2025",
     "supply-area statement; Dundee is named first among the areas served.",
     "Backwater Reservoir; Loch of Lintrathen"),
    ("S12000008", "East Ayrshire", "Surface water", "low",
     "The \"Bradan WTW system which supplies more than 200,000 customers across much of Ayrshire\"; Afton Reservoir water is \"taken to a treatment works in Afton before it goes on to supply much of Ayrshire\".",
     AYRSHIRE, "2025",
     "utility-level; the statement covers Ayrshire as a whole, not East Ayrshire alone; Afton WTW serves the New Cumnock area (https://www.scottishwater.co.uk/About-Us/News-and-Views/2025/06/030625-Afton-Peatland-Project-Complete).",
     "Loch Bradan; Afton Reservoir"),
    ("S12000045", "East Dunbartonshire", "Surface water", "high",
     "The Katrine aqueduct takes raw water from Loch Katrine to Milngavie and Balmore WTWs; \"Balmore WTW serves some 600,000 customers in areas from Bishopbriggs, Lennoxtown and Torrance in the west to parts of north east Glasgow and Cumbernauld, north Motherwell and Linlithgow, Bo'ness and parts of Grangemouth in the east\".",
     BALMORE, "2022",
     "supply-area statement naming Bishopbriggs, Lennoxtown and Torrance, all in East Dunbartonshire.",
     "Loch Katrine"),
    ("S12000010", "East Lothian", "Surface water", "medium",
     "\"It takes around 32 million litres of water per day from the reservoir to Castle Moffat Water Treatment Works, where it then goes on to supply most of the East Lothian region with drinking water.\"",
     WHITEADDER, "2025",
     "supply-area statement for the county's main works; East Lothian Council's own assessment also lists \"the Whiteadder, Rosebery, Glencorse or Castle Moffat reservoirs\" but its PDF did not open from this session (https://www.eastlothian.gov.uk/sites/default/files/downloads/TWS_Strategic_Environmental_Assessment_Environment_Report.pdf).",
     "Whiteadder Reservoir"),
    ("S12000011", "East Renfrewshire", "Surface water", "low",
     "\"Households and businesses in Newton Mearns, Eaglesham and East Kilbride are currently served by the Picketlaw Water Treatment Works. The project will see their supply switched from the Eaglesham plant to Drumoyhill and Daer.\"",
     PICKETLAW, "2023",
     "partial: names the works now supplying Newton Mearns and Eaglesham but not Drumoyhill WTW's raw water; Daer is a reservoir works. The switch was completed in 2025 (Scottish Water investment page).",
     "Daer Reservoir"),
    ("S12000036", "City of Edinburgh", "Surface water", "medium",
     "Raw water reaches Glencorse WTW \"from a variety of sources; primarily the Talla, Fruid and Megget Reservoirs, located in the Scottish Borders. Glencorse Reservoir ... will also be utilised\"; the works supplies \"450,000 customers in Edinburgh and parts of Midlothian\".",
     GLENCORSE, "2012",
     "supply-area statement for the capital's main works; BBC 2023 reports Megget alone supplies \"more than a third of the capital's drinking water supply\" (https://www.bbc.co.uk/news/uk-scotland-south-scotland-66934528).",
     "Talla Reservoir; Fruid Reservoir; Megget Reservoir; Glencorse Reservoir"),
    ("S12000014", "Falkirk", "Surface water", "medium",
     "Balmore WTW serves \"parts of north east Glasgow and Cumbernauld, north Motherwell and Linlithgow, Bo'ness and parts of Grangemouth in the east\" with water from Loch Katrine; Carron Valley Reservoir \"provides water to roughly 135,000 people in the Forth valley\".",
     BALMORE, "2022",
     "two works serve the council area; Carron Valley is the other (https://www.scottishwater.co.uk/In-Your-Area/Visiting-our-Reservoirs/Sites/Carron-Valley).",
     "Loch Katrine; Carron Valley Reservoir"),
    ("S12000047", "Fife", "Surface water", "medium",
     "Glenfarg WTW is \"supplying drinking water to around 179,000 customers across Kinross-shire and Fife\", and work on \"the air curtain within the reservoir\" maintains \"the quality of the 'raw' water entering the WTW\"; Glendevon WTW also serves Fife.",
     GLENFARG, "2025",
     "supply-area statement; Glendevon WTW \"serving Fife, Clackmannanshire and Kinross-shire\" per DWQR 2024.",
     "Glenfarg Reservoir"),
    ("S12000049", "Glasgow City", "Surface water", "high",
     "The Katrine aqueduct takes \"raw water by gravity along its two routes from the south shore of Loch Katrine to the Milngavie and Balmore Water Treatment Works\"; \"Milngavie WTW serves more than 700,000 people across much of the Glasgow area\".",
     KATRINE_GOV, "2022",
     "supply-area statement published by the Scottish Government.",
     "Loch Katrine"),
    ("S12000017", "Highland", "Surface water", "medium",
     "\"Inverness Water Treatment Works serves a population equivalent of around 95,000. This includes ... the Highland Capital, the A96 corridor, Nairn and surrounding areas\"; \"The Water Treatment Works is served by Lochs Ashie and Duntelchaig\".",
     INVERNESS, "2019",
     "supply-area statement for the largest works; Loch Ness supplies Invermoriston WTW (Scottish Water letter, 2019).",
     "Loch Ashie; Loch Duntelchaig"),
    ("S12000018", "Inverclyde", "Surface water", "low",
     "\"Greenock WTW supplies about 70,000 customers in much of Inverclyde, including most of the population of Greenock and customers in Gourock, Wemyss Bay, Largs, Millport and Skelmorlie.\"",
     GREENOCK, "2016",
     "utility-level; the intake is Loch Thom, which feeds the Greenock works at Overton (https://www.inverclydenow.com/scottish-water-reveal-scale-of-response-as-they-battled-to-deal-with-ice-at-greenock-reservoir), not named in the quoted article.",
     "Loch Thom"),
    ("S12000019", "Midlothian", "Surface water", "high",
     "Gladhouse Reservoir \"is a drinking water source to 150,000 customers in Midlothian and parts of Edinburgh\".",
     GLADHOUSE, "2025",
     "supply-area statement by Scottish Water.",
     "Gladhouse Reservoir"),
    ("S12000020", "Moray", "Surface water", "low",
     "Glenlatterach WTW's raw water \"is abstracted from the Glenlatterach Reservoir\", \"supplying treated water to Elgin, Forres, Dallas, Lossiemouth and Kinloss\"; Moray Council lists Glenlatterach, Badentinian and Herricks as the works with capacity in the area.",
     GLENLATTERACH, "2019",
     "partial: the source of Badentinian and Herricks WTWs (which serve Lossiemouth, Buckie and Keith) was not established, so the council-wide row rests on the largest works plus Scottish Water's statement that surface water supplies most customers.",
     "Glenlatterach Reservoir"),
    ("S12000013", "Na h-Eileanan Siar", "Surface water", "low",
     "The new Lochmaddy WTW uses a \"New abstraction from Loch Fada\" and \"provides a single, improved drinking water supply for customers across North Uist and Berneray\".",
     LOCHMADDY, "2019",
     "partial: covers North Uist and Berneray; Stornoway and the southern isles take water from other lochs and reservoirs (e.g. Stoneybridge Reservoir, South Uist, DWQR 2021) whose intakes were not opened here.",
     "Loch Fada (North Uist)"),
    ("S12000021", "North Ayrshire", "Surface water", "low",
     "The \"Bradan WTW system which supplies more than 200,000 customers across much of Ayrshire\".",
     AYRSHIRE, "2025",
     "utility-level; covers Ayrshire as a whole, not North Ayrshire alone; the Bradan catchment is linked to the zone supplied by Camphill WTW (Water Projects Online Bradan article).",
     "Loch Bradan"),
    ("S12000050", "North Lanarkshire", "Surface water", "high",
     "Balmore WTW serves \"parts of north east Glasgow and Cumbernauld, north Motherwell and Linlithgow, Bo'ness and parts of Grangemouth in the east\" with water from Loch Katrine; Milngavie WTW serves \"much of the Glasgow area\".",
     BALMORE, "2022",
     "supply-area statement naming Cumbernauld and north Motherwell, both in North Lanarkshire.",
     "Loch Katrine"),
    ("S12000023", "Orkney Islands", "Surface water", "medium",
     "Kirbister WTW \"receives raw water from the loch\" (Loch of Kirbister) and \"serves properties in the East Mainland of Orkney, including Kirkwall, Finstown and Orphir, as well as the islands of Shapinsay, Burray and South Ronaldsay\"; Boardhouse WTW serves \"the west of the Orkney mainland\".",
     KIRBISTER, "2020",
     "supply-area statement quoting Scottish Water; Boardhouse's role from the DWQR audit summary (https://dwqr.scot/media/i0ajylut/dwqr-technical-audit-web-summary-boardhouse-wtw-june-2025.pdf).",
     "Loch of Kirbister; Loch of Boardhouse"),
    ("S12000048", "Perth and Kinross", "Surface water", "medium",
     "Levels at \"the Loch of Lintrathen and Backwater reservoir, which serve about 300,000 people\"; \"The areas served by this reservoir system include; Dundee, parts of Angus and parts of Perth and Kinross\".",
     TAYSIDE, "2025",
     "supply-area statement; Perth itself takes water from the River Tay (Scottish Water climate change adaptation plan 2024, https://www.scottishwater.co.uk/-/media/ScottishWater/Document-Hub/Key-Publications/Climate-Change/290224ScottishWaterAdaptationPlan.pdf).",
     "Backwater Reservoir; Loch of Lintrathen"),
    ("S12000038", "Renfrewshire", "Surface water", "low",
     "Muirdykes WTW \"provides water for homes and businesses in Renfrewshire, including Johnstone, Howwood, Linwood, Elderslie, Kilbarchan, Quarrelton, Craigend and parts of the south of Paisley\"; manganese problems came from \"Barcraigs reservoir near Howwood\".",
     MUIRdyKES, "2017",
     "utility-level: local news quoting Scottish Water's project manager and regional community manager; names the reservoir behind the works.",
     "Barcraigs Reservoir"),
    ("S12000026", "Scottish Borders", "Surface water", "medium",
     "Megget Reservoir \"still supplies more than a third of the capital's drinking water supply as well as the Peebles area in the Borders\"; water from Megget is stored in Gladhouse and Glencorse before treatment.",
     BBC_MEGGET, "2023",
     "partial: names the Peebles area only; Scottish Water confirms the Borders source: \"primarily the Talla, Fruid and Megget Reservoirs, located in the Scottish Borders\" (Glencorse WTW article).",
     "Megget Reservoir; Talla Reservoir; Fruid Reservoir"),
    ("S12000027", "Shetland Islands", "Surface water", "low",
     "\"Sandy Loch has a 440 hectare catchment, that Scottish Water use to provide around 12,000 customers with drinking water on Shetland.\"",
     SANDY_LOCH, "undated",
     "partial: covers Lerwick and much of the Mainland; the other island supplies (e.g. Eela Water, Northmavine) are separate loch sources not documented in the sources opened.",
     "Sandy Loch Reservoir"),
    ("S12000028", "South Ayrshire", "Surface water", "medium",
     "The two-way link joins \"the Milngavie Water Treatment Works (WTW) system ... and the Bradan WTW system which supplies more than 200,000 customers across much of Ayrshire\", with \"Loch Bradan in South Ayrshire\" at the southern end.",
     AYRSHIRE, "2025",
     "utility-level; Bradan WTW is the main works for South Ayrshire.",
     "Loch Bradan"),
    ("S12000029", "South Lanarkshire", "Surface water", "medium",
     "\"Areas receiving their water supply from Daer and Camps reservoirs experienced a prolonged period of intermittently discoloured water\"; the regulator's 2025 report describes \"supply systems downstream of Daer WTW (South Lanarkshire)\".",
     DWQR21, "2022",
     "regulator's incident report; a separate DWQR report places Daer WTW in South Lanarkshire (https://dwqr.scot/media/ed4lxeno/public-supplies-annual-report-2025.pdf).",
     "Daer Reservoir; Camps Reservoir"),
    ("S12000030", "Stirling", "Surface water", "medium",
     "Carron Valley Reservoir, which \"today provides water to roughly 135,000 people in the Forth valley and surrounding areas\", is treated at Carron Valley WTW.",
     CARRON, "2025",
     "supply-area statement; the works is in Stirlingshire (Scottish Water hydro news, 2025).",
     "Carron Valley Reservoir"),
    ("S12000039", "West Dunbartonshire", "Surface water", "low",
     "\"Surface water supplies most of our customers. A few receive their tap water from groundwater sources.\" No council-specific source statement was found; Blairlinnans WTW (Balloch) is the area's works.",
     SW_WQ, "undated",
     "utility-level: Scottish Water's statement for Scotland as a whole, applied because no West Dunbartonshire-specific statement was found; Blairlinnans WTW is audited as \"Blairlinnans (W. Dunbartonshire)\" by DWQR (2017 report) but its raw water source is not stated there.",
     ""),
    ("S12000040", "West Lothian", "Surface water", "high",
     "Balmore WTW serves \"parts of north east Glasgow and Cumbernauld, north Motherwell and Linlithgow, Bo'ness and parts of Grangemouth in the east\" with water from Loch Katrine; Glencorse WTW also supplies parts of West Lothian.",
     BALMORE, "2022",
     "supply-area statement naming Linlithgow, in West Lothian.",
     "Loch Katrine"),
]

POP = {r["lau_id"]: r["population"] for r in csv.DictReader(open(Path(__file__).with_name("municipalities.csv"),
                                                                encoding="utf-8"))}
out = Path(__file__).resolve().parents[1] / "GB_SCT.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
    w.writerow(COLS)
    for lau, name, cat, conf, ev, (sname, surl), year, notes, wb in ROWS:
        w.writerow(["GB", lau, name, POP[lau], "", "", cat, conf, ev, sname, surl, year, "found", notes, wb, "", ""])
print(f"{len(ROWS)} rows -> {out}")
