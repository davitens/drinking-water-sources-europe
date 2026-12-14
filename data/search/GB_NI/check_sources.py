#!/usr/bin/env python3
"""Re-open every URL behind data/search/GB_NI.csv and check the words quoted in the CSV are there.

    python data/search/GB_NI/check_sources.py

Prints one line per source and exits non-zero if any URL fails or any phrase is missing. Nothing is
written to the repository.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_text import get, to_text  # noqa: E402

CATCH = ("https://www.niwater.com/about-your-water/watercatchment/"
         "where-are-our-drinking-water-catchments")
NIW_REPORT = "https://www.niwater.com/media/rp0n3ud5/2025-ni-water-drinking-water-quality-annual-report.pdf"
DWI24 = ("https://www.daera-ni.gov.uk/sites/default/files/2026-02/"
         "DWI%20-%20Annual%20Report%202024%20-%20Drinking%20Water%20Quality%20Tables.PDF")
CCG_ZONES = ("https://causewaycoastandglens.gov.uk/assets/minutes/"
             "ITEM_13_-_170801_ES_Water_Quality_NI_Report_item.pdf")
NW_RESILIENCE = ("https://www.niwater.com/about-us/news/2020/"
                 "138-million-pumped-into-water-resilience-in-the-north-west")
BRE_CARRAN = "https://bregroup.com/case-studies/carran-hill-water-treatment-works"

# phrases that must appear on the page (case-insensitive, whitespace-collapsed)
CHECKS = {
    # every "Water comes from" string and "Supplies" figure used in the CSV
    CATCH: [
        "Water comes from:", "Altnahinch reservoir",
        "Ballinrees reservoir, fed by River Bann and 8 upland sub-catchments",
        "Lower Lough Erne", "River Faughan", "Lough Neagh",
        "Altnaheglish reservoir (Banagher Dam), Glenedra River", "Clay Lake, Gentle Owens",
        "Derg River, Strule River",
        "Dorisland, Copeland, Lough Mourne and Woodburn North and South reservoirs and French Park course",
        "Silent Valley and Lough Island Reavy reservoirs, Annalong River",
        "Dungonnell reservoir, Lough Garve 1 and 2, Inver River, Colin Burn",
        "Spelga and Fofanny reservoirs, Shimna River",
        "Glenhordial reservoir, Camowen River, Strule River, Crosh River",
        "Upper Lough Erne",
        "Killylane reservoir, Crosswater 1 and 2 and Donaghy's sub-catchment",
        "Lough Bradan, Lough Lee",
        "Lough Fea, Whitewater reservoir, Sruhanaclogh and Srhanpollakeeran rivers",
        "Lough Macrory, Lough Fingrean, Lough Carn, Strawdowen Burn",
        "Moneymore borewell, Sherwood Sandstone aquifer", "Lough Neath, Moyla River",
        "Rathlin borewell", "Seagahan dam",
        "324,000 people", "300,157 people", "266,193 people", "92,000 people", "60, 307",
        "27, 971 people", "2,313 peopl", "144 people", "16,922 people",
        "Rathlin is a lowland, island groundwater catchment",
        "Moneymore is a lowland groundwater catchment",
    ],
    NIW_REPORT: [
        # two-column pages: pdftotext interleaves the columns, so long sentences are checked in pieces
        "Raw water is drawn from Lough Neagh to supply",
        "Dunore Point, Moyola, and Castor Bay water",
        "Portadown, Antrim, parts of Belfast and parts of Newry",
        "which are normally supplied from a single water",
        "supply source or combination of sources.",
        "Boreholes", "Impounding", "River Abstractions", "43.8%", "56.1%", "0.1%",
        # the 11 appendix-3 zone lists
        "Dunore Point Antrim", "Dungonnell Portglenone", "Castor Bay Stoneyford",
        "Drumaroad Portaferry", "Clay Lake Keady", "Seagahan Armagh", "Dunore Ballygomartin North",
        "Poleglass Dunmurry", "Lisburn South", "Ballinrees Limavady", "Rathlin Island",
        "Corrody Derry", "Lough Bradan Drumquin", "Belleek Garrison", "Killyhevlin West",
        "Killyhevlin East", "Dorisland Carrick", "Lough Fea Cookstown", "Moneymore",
        "Carran Hill Crossmaglen", "Carran Hill Camly", "Castor Bay Newry West",
        "Drumaroad Downpatrick", "Fofanny Kilkeel", "Glenhordial Omagh", "Altnahinch Bushmills",
        "Moyola Unagh Mormeal", "Dorisland Whiteabby", "Dunore Point Ballymena",
    ],
    DWI24: [
        "Ground        0.1%", "Surface      99.9%", "Mixed/Other      0%",
        "Corrody Derry                         59,806",
        "Moneymore                              4,714",
        "Rathlin Island                          246",
    ],
    CCG_ZONES: ["Corrody Derry", "treatment issues at Caugh Hill WTW"],
    NW_RESILIENCE: ["essential source of water for customers throughout Derry city"],
    BRE_CARRAN: ["treats water from nearby Lough Ross"],
}


def main():
    ok = True
    for url, phrases in CHECKS.items():
        try:
            body, ctype = get(url)
            text = re.sub(r"\s+", " ", to_text(body, ctype))
        except Exception as e:  # noqa: BLE001
            print(f"FAIL  {url}  ({e})")
            ok = False
            continue
        missing = [p for p in phrases if re.sub(r"\s+", " ", p).lower() not in text.lower()]
        if missing:
            ok = False
        print(f"{'OK  ' if not missing else 'FAIL'}  {url}  ({len(phrases) - len(missing)}/{len(phrases)})")
        for p in missing:
            print(f"        missing: {p!r}")
    print("\nALL SOURCES OK" if ok else "\nPROBLEMS FOUND")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
