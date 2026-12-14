#!/usr/bin/env python3
"""Write data/search/GB_NI.csv (one row per Northern Ireland district).

Northern Ireland has a single public supplier, NI Water, and no open zone-by-source register. The
evidence used here is a two-part chain, both halves official:

  1. NI Water's "Where are our drinking water catchments?" page gives, for each water treatment
     works, the line "Water comes from: ..." and the number of people it supplies.
  2. NI Water's / DWQR's Drinking Water Quality Annual Report 2025 (Appendix 3) lists, for every
     district, the water supply zones wholly or partly inside it. NI Water names each zone after the
     works that supplies it ("ZN0401 Dunore Point Antrim"), so the zone list names the works and
     (1) names their raw water.

Run `python data/search/GB_NI/check_sources.py` afterwards to re-open every URL and confirm the
quoted words are on the page. Population is NISRA's mid-2024 estimate for each local government
district (see GB_NI/municipalities.csv).
"""
import csv
from pathlib import Path

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

CATCH_URL = ("https://www.niwater.com/about-your-water/watercatchment/"
             "where-are-our-drinking-water-catchments")
NIW_REPORT = "https://www.niwater.com/media/rp0n3ud5/2025-ni-water-drinking-water-quality-annual-report.pdf"
DWI24 = ("https://www.daera-ni.gov.uk/sites/default/files/2026-02/"
         "DWI%20-%20Annual%20Report%202024%20-%20Drinking%20Water%20Quality%20Tables.PDF")
CCG_ZONES = ("https://causewaycoastandglens.gov.uk/assets/minutes/"
             "ITEM_13_-_170801_ES_Water_Quality_NI_Report_item.pdf")
NW_RESILIENCE = ("https://www.niwater.com/about-us/news/2020/"
                 "138-million-pumped-into-water-resilience-in-the-north-west")
BRE_CARRAN = "https://bregroup.com/case-studies/carran-hill-water-treatment-works"

SOURCE_NAME = ("NI Water, 'Where are our drinking water catchments?' (raw water per works) and DWQR "
               "2025 annual report Appendix 3 (zones per council area)")

# NI Water's own "Water comes from" wording, copied character for character from the catchment page
# (including its spellings "Lough Neath", "Moyla River", "Gentle Owens").
SRC = {
    "Altnahinch": "Altnahinch reservoir",
    "Ballinrees": "Ballinrees reservoir, fed by River Bann and 8 upland sub-catchments",
    "Belleek": "Lower Lough Erne",
    "Carmoney": "River Faughan",
    "Castor Bay": "Lough Neagh",
    "Caugh Hill": "Altnaheglish reservoir (Banagher Dam), Glenedra River",
    "Clay Lake": "Clay Lake, Gentle Owens",
    "Derg": "Derg River, Strule River",
    "Dorisland": ("Dorisland, Copeland, Lough Mourne and Woodburn North and South reservoirs and "
                  "French Park course"),
    "Drumaroad": "Silent Valley and Lough Island Reavy reservoirs, Annalong River",
    "Dungonnell": "Dungonnell reservoir, Lough Garve 1 and 2, Inver River, Colin Burn",
    "Dunore Point": "Lough Neagh",
    "Fofanny": "Spelga and Fofanny reservoirs, Shimna River",
    "Glenhordial": "Glenhordial reservoir, Camowen River, Strule River, Crosh River",
    "Killyhevlin": "Upper Lough Erne",
    "Killylane": "Killylane reservoir, Crosswater 1 and 2 and Donaghy's sub-catchment",
    "Lough Bradan": "Lough Bradan, Lough Lee",
    "Lough Fea": "Lough Fea, Whitewater reservoir, Sruhanaclogh and Srhanpollakeeran rivers",
    "Lough Macrory": "Lough Macrory, Lough Fingrean, Lough Carn, Strawdowen Burn",
    "Moneymore": "Moneymore borewell, Sherwood Sandstone aquifer",
    "Moyola": "Lough Neath, Moyla River",
    "Rathlin": "Rathlin borewell",
    "Seagahan": "Seagahan dam",
}
# "Supplies:" figures as printed on the same page
SUPPLIES = {
    "Altnahinch": "16,000 people", "Ballinrees": "96,0000 people", "Belleek": "5,000 people",
    "Carmoney": "35,000 people", "Castor Bay": "324,000 people", "Caugh Hill": "43,000",
    "Clay Lake": "4,000 people", "Derg": "29,000 people", "Dorisland": "92,000 people",
    "Drumaroad": "266,193 people", "Dungonnell": "18,748", "Dunore Point": "300,157 people",
    "Fofanny": "60, 307", "Glenhordial": "29,756 people", "Killyhevlin": "52,517 people",
    "Killylane": "23,188 people", "Lough Bradan": "30,304 people", "Lough Fea": "21,267 people",
    "Lough Macrory": "24,404 people", "Moneymore": "2,313 peopl", "Moyola": "27, 971 people",
    "Rathlin": "144 people", "Seagahan": "16,922 people",
}

COMMON_NOTE = (
    "zone list: DWQR 2025 annual report, Appendix 3 (<{}>). A supply zone is 'normally supplied from "
    "a single water supply source or combination of sources', and NI Water's register names each zone "
    "after the works that supplies it ('ZN0401 Dunore Point Antrim'), so the works behind each zone is "
    "the one its name carries; NI Water's 'Dunore' and 'Dunore Point' zones are both fed by Dunore "
    "Point WTW. National context: the same report gives NI Water's 2025/26 input as boreholes 0.1%, "
    "impounding reservoirs 43.8% and river/lough abstractions 56.1%, and DWI's 2024 tables give "
    "'Ground 0.1% / Surface 99.9% / Mixed-Other 0%' (<{}>)."
).format(NIW_REPORT, DWI24)


def works_sentence(works):
    """'Castor Bay and Dunore Point take \"Lough Neagh\" (324,000 and 300,157 people)' ..."""
    parts = []
    for w in works:
        parts.append(f"{w}: '{SRC[w]}' ('Supplies: {SUPPLIES[w]}')")
    return "; ".join(parts)


def zones_sentence(place, zones):
    return (f"DWQR's 2025 report lists the {len(zones)} water supply zones wholly or partly in {place}: "
            + ", ".join(zones) + ".")


# (lau_id, name, population, confidence, works in district order, zone list, extra evidence, extra notes,
#  water body)
ROWS = [
    ("N09000001", "Antrim and Newtownabbey", 148100, "medium",
     ["Dunore Point", "Castor Bay", "Dorisland", "Killylane", "Dungonnell"],
     ["Dunore Point Antrim", "Dunore Point Crumlin", "Dunore Point Hydepark", "Dunore Belfast North",
      "Castor Bay Stoneyford", "Dorisland Whiteabby", "Killylane Ballynure", "Dungonnell Portglenone"],
     "", "",
     ["Lough Neagh", SRC["Dorisland"], SRC["Killylane"], SRC["Dungonnell"]]),

    ("N09000011", "Ards and North Down", 165415, "medium",
     ["Drumaroad"],
     ["Drumaroad Bangor East", "Drumaroad Ards West", "Drumaroad Ards East", "Drumaroad Portaferry",
      "Drumaroad Bangor West", "Drumaroad Lisburn", "Drumaroad Ballynahinch", "Belfast Purdysburn"],
     "", "Belfast Purdysburn is a service-reservoir zone whose supplying works is not named in the "
         "sources opened; the other seven zones are all Drumaroad, which abstracts from the Silent "
         "Valley and Lough Island Reavy reservoirs.",
     [SRC["Drumaroad"]]),

    ("N09000002", "Armagh City, Banbridge and Craigavon", 222511, "medium",
     ["Castor Bay", "Fofanny", "Seagahan", "Clay Lake"],
     ["Castor Bay Craigavon East", "Castor Bay Moira", "Castor Bay Tandragee", "Castor Bay Portadown",
      "Fofanny Dromore", "Fofanny Hilltown", "Seagahan Armagh", "Clay Lake Keady"],
     "", "Lough Neagh water reaches Portadown here: NI Water's 2025 report says raw water 'is drawn "
         "from Lough Neagh to supply our Dunore Point, Moyola, and Castor Bay water treatment works' "
         "and 'includes homes and business in locations across much of Northern Ireland such as "
         "Portadown, Antrim, parts of Belfast and parts of Newry' (<" + NIW_REPORT + ">).",
     ["Lough Neagh", SRC["Seagahan"], SRC["Fofanny"], SRC["Clay Lake"]]),

    ("N09000003", "Belfast", 352390, "medium",
     ["Dunore Point", "Dorisland", "Drumaroad", "Castor Bay"],
     ["Dunore Ballygomartin North", "Dunore Ballygomartin South", "Dunore Belfast North",
      "Dunore Point Hydepark", "Dorisland Whiteabbey", "Drumaroad Ards West", "Drumaroad Lisburn",
      "Castor Bay Stoneyford", "Belfast Purdysburn", "Belfast Ballyhanwood", "Belfast Breda North",
      "Belfast Breda South", "Belfast Oldpark", "Poleglass Dunmurry", "Lisburn South"],
     "", "seven of the fifteen zones are service-reservoir or distribution zones (Belfast Purdysburn, "
         "Belfast Ballyhanwood, Belfast Breda North, Belfast Breda South, Belfast Oldpark, Poleglass "
         "Dunmurry, Lisburn South) whose supplying works is not named in the sources opened; the eight "
         "that carry a works name are Dunore/Dunore Point, Dorisland, Drumaroad and Castor Bay. NI "
         "Water's 2025 report puts 'parts of Belfast' on Lough Neagh water (<" + NIW_REPORT + ">).",
     ["Lough Neagh", SRC["Dorisland"], SRC["Drumaroad"]]),

    ("N09000004", "Causeway Coast and Glens", 141954, "medium",
     ["Carmoney", "Ballinrees", "Moyola", "Altnahinch", "Dungonnell", "Caugh Hill"],
     ["Ballinrees North", "Ballinrees South", "Ballinrees Limavady", "Moyola Magherafelt",
      "Altnahinch Bushmills", "Carmoney Eglinton", "Caugh Hill Dungiven", "Dungonnell Glarryford",
      "Rathlin Island", "Corrody Derry"],
     "", "Corrody (59,806 people, DWI 2024 Table 3) and Rathlin Island are named in the district's "
         "zone list but Corrody's raw water is not stated on any catchment page; a 2017 zone report "
         "taken to the council attributes a Corrody THM exceedance to 'treatment issues at Caugh Hill "
         "WTW' (<" + CCG_ZONES + ">), which would put Corrody on Banagher/Glenedra water. Rathlin is "
         "the island borewell ('Rathlin is a lowland, island groundwater catchment'; 'Water comes "
         "from: Rathlin borewell', 144 people) - 246 people, a groundwater minority in a surface-water "
         "district.",
     [SRC["Carmoney"], SRC["Ballinrees"], SRC["Moyola"], SRC["Altnahinch"], SRC["Dungonnell"],
      SRC["Caugh Hill"]]),

    ("N09000005", "Derry City and Strabane", 152383, "low",
     ["Carmoney", "Derg", "Lough Bradan", "Caugh Hill"],
     ["Carmoney Eglinton", "Caugh Hill Dungiven", "Corrody Derry", "Derg Strabane",
      "Lough Bradan Drumquin"],
     "", "utility-level for the Corrody zone: it is the district's largest (59,806 people, DWI 2024 "
         "Table 3) and no NI Water catchment page covers it. NI Water says Carmoney WTW 'is an "
         "essential source of water for customers throughout Derry city' (<" + NW_RESILIENCE + ">), "
         "and a 2017 zone report taken to Causeway Coast and Glens council attributes a Corrody THM "
         "exceedance to 'treatment issues at Caugh Hill WTW' (<" + CCG_ZONES + ">). Either way the "
         "zone is surface water, but which works supplies it is unresolved, hence confidence low.",
     [SRC["Carmoney"], SRC["Derg"], SRC["Lough Bradan"], SRC["Caugh Hill"]]),

    ("N09000006", "Fermanagh and Omagh", 117687, "medium",
     ["Derg", "Killyhevlin", "Lough Bradan", "Lough Macrory", "Glenhordial", "Belleek"],
     ["Derg Strabane", "Killyhevlin West", "Killyhevlin East", "Lough Bradan Drumquin",
      "Lough Macrory Beragh", "Lough Macrory Killyclogher", "Glenhordial Omagh", "Belleek Garrison"],
     "", "the Derg Strabane and Lough Bradan Drumquin zones also serve Derry City and Strabane, and "
         "the Lough Macrory Killyclogher zone also serves Mid Ulster, so a zone population is not a "
         "district population.",
     [SRC["Derg"], SRC["Killyhevlin"], SRC["Lough Bradan"], SRC["Lough Macrory"], SRC["Glenhordial"],
      SRC["Belleek"]]),

    ("N09000007", "Lisburn and Castlereagh", 151669, "medium",
     ["Drumaroad", "Dunore Point", "Castor Bay", "Fofanny"],
     ["Dunore Point Crumlin", "Dunore Point Hydepark", "Castor Bay Stoneyford", "Castor Bay Moira",
      "Drumaroad Lisburn", "Drumaroad Ballynahinch", "Drumaroad Ards West", "Fofanny Dromore",
      "Poleglass Dunmurry", "Belfast Ballyhanwood", "Belfast Purdysburn", "Lisburn South"],
     "", "four of the twelve zones are service-reservoir or distribution zones (Poleglass Dunmurry, "
         "Belfast Ballyhanwood, Belfast Purdysburn, Lisburn South) whose supplying works is not named "
         "in the sources opened; the eight named ones are Dunore Point, Castor Bay, Drumaroad and "
         "Fofanny, all surface water.",
     [SRC["Drumaroad"], "Lough Neagh", SRC["Fofanny"]]),

    ("N09000008", "Mid and East Antrim", 139913, "medium",
     ["Dunore Point", "Dorisland", "Killylane", "Dungonnell"],
     ["Dunore Point Ballymena", "Dunore Point Antrim", "Dorisland Whiteabbey", "Dorisland Carrick",
      "Killylane Ballynure", "Dungonnell Glarryford", "Dungonnell Portglenone"],
     "", "",
     ["Lough Neagh", SRC["Dorisland"], SRC["Killylane"], SRC["Dungonnell"]]),

    ("N09000009", "Mid Ulster", 152718, "medium",
     ["Castor Bay", "Moyola", "Ballinrees", "Killyhevlin", "Seagahan", "Lough Fea", "Lough Macrory"],
     ["Castor Bay Dungannon", "Castor Bay Portadown", "Moyola Magherafelt", "Moyola Unagh Mormeal",
      "Ballinrees South", "Killyhevlin East", "Seagahan Armagh", "Lough Fea Cookstown",
      "Lough Macrory Beragh", "Lough Macrory Killyclogher", "Moneymore"],
     "", "Moneymore is the one groundwater zone: NI Water's page calls it 'a lowland groundwater "
         "catchment' whose water 'comes from: Moneymore borewell, Sherwood Sandstone aquifer' "
         "(2,313 people; zone population 4,714 in DWI 2024 Table 3), a small minority of the "
         "district's 152,718 people. The Castor Bay and Moyola zones are the Lough Neagh works.",
     ["Lough Neagh", SRC["Ballinrees"], SRC["Killyhevlin"], SRC["Seagahan"], SRC["Lough Fea"],
      SRC["Lough Macrory"]]),

    ("N09000010", "Newry, Mourne and Down", 183115, "medium",
     ["Drumaroad", "Castor Bay", "Fofanny", "Clay Lake"],
     ["Drumaroad Lisburn", "Drumaroad Ballynahinch", "Drumaroad Downpatrick", "Castor Bay Tandragee",
      "Castor Bay Newry West", "Fofanny Dromore", "Fofanny Newry", "Fofanny Hilltown",
      "Fofanny Kilkeel", "Carran Hill Crossmaglen", "Carran Hill Camly", "Clay Lake Keady"],
     "Carran Hill WTW, which supplies the Crossmaglen and Camly zones, is the one works with no NI "
     "Water catchment page: BRE's case study of the works says it \"treats water from nearby Lough "
     "Ross\" (<" + BRE_CARRAN + ">).",
     "Carran Hill has no NI Water catchment page: BRE's case study of the works says it 'treats "
         "water from nearby Lough Ross' (<" + BRE_CARRAN + ">), which is why Lough Ross is named. NI "
         "Water's 2025 report puts 'parts of Newry' on Lough Neagh water (<" + NIW_REPORT + ">).",
     [SRC["Drumaroad"], "Lough Neagh", SRC["Fofanny"], "Lough Ross", SRC["Clay Lake"]]),
]


def main():
    out = Path(__file__).resolve().parents[1] / "GB_NI.csv"
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for lau, name, pop, conf, works, zones, extra_ev, extra_note, bodies in ROWS:
            evidence = (f"NI Water's catchment page gives the raw water of the works whose names "
                        f"appear in the water supply zones of {name} - {works_sentence(works)}. "
                        + (extra_ev + " " if extra_ev else "")
                        + zones_sentence("the district", zones))
            notes = COMMON_NOTE + (" " + extra_note if extra_note else "")
            w.writerow({
                "country": "GB", "lau_id": lau, "municipality": name, "population": pop,
                "current_category": "", "current_value_type": "",
                "found_category": "Surface water", "confidence": conf, "evidence": evidence,
                "source_name": SOURCE_NAME, "source_url": CATCH_URL, "year": "2025",
                "status": "found", "notes": notes,
                "water_body": "; ".join(bodies), "water_body_lat": "", "water_body_lon": "",
            })
    print(f"wrote {out} ({len(ROWS)} rows)")


if __name__ == "__main__":
    main()
