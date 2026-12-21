#!/usr/bin/env python3
"""Re-open every source URL in data/search/GB_SCT.csv and check the words quoted in the CSV are there.

    python data/search/GB_SCT/check_sources.py

Prints one line per source: HTTP status, whether each check phrase was found, and exits non-zero if any
URL fails or any phrase is missing. Nothing is written to the repository.
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_text import get, to_text  # noqa: E402

# phrases that must appear on the page (case-insensitive, whitespace-collapsed)
CHECKS = {
    "https://www.scottishwater.co.uk/your-home/your-water/water-quality":
        ["Surface water supplies most of our customers"],
    "https://www.scottishwater.co.uk/In-Your-Area/Investments-in-Your-Area/190321-Balmore-PV":
        ["able to treat water from Loch Katrine and Loch Lomond", "North Lanarkshire", "West Lothian"],
    "https://www.gov.scot/publications/hydro-nation-annual-report-2021/pages/3":
        ["from the south shore of Loch Katrine to the Milngavie and Balmore", "more than 700,000 people across much of the Glasgow area"],
    "https://www.scottishwater.co.uk/about-us/news-and-views/2025/10/311025-ayrshire-glasgow-resilience":
        ["Bradan WTW system which supplies more than 200,000 customers across much of Ayrshire", "Loch Bradan in South Ayrshire"],
    "https://www.scottishwater.co.uk/In-Your-Area/Visiting-our-Reservoirs/Sites/Carron-Valley":
        ["roughly 135,000 people in the Forth valley"],
    "https://www.scottishwater.co.uk/About-Us/News-and-Views/2025/10/161025-Customers-in-Tayside-urged-to-save-water":
        ["Loch of Lintrathen and Backwater reservoir, which serve about 300,000 people", "Dundee, parts of Angus and parts of Perth and Kinross"],
    "https://theriversouthesk.org/issues/water-as-a-resource/drinking-water-supplies":
        ["is Loch Lee", "Loch of Lintrathen and Backwater Reservoir"],
    "https://www.scottishwater.co.uk/About-Us/News-and-Views/2024/09/Official-Opening-of-Invercannie-Water-Treatment-Works":
        ["draws its water from the River Dee at Cairnton", "Banchory, Aboyne and Stonehaven"],
    "https://app-sw-sitecore-prod-cd.azurewebsites.net/-/media/scottishwater/document-hub/in-your-area/investments/dores/021219-dores-information-event.pdf":
        ["serves a population equivalent of around 95,000", "served by Lochs Ashie and Duntelchaig"],
    "https://dwqr.scot/media/uzjp0avd/dwqr-incident-assessment-glendevon-wtw-15075-october-2024.pdf":
        ["one of the Glendevon sources (Castlehill reservoir)"],
    "https://dwqr.scot/media/wnsh0mb2/public-supplies-annual-report-2024.pdf":
        ["Glendevon WTW serving Fife, Clackmannanshire and Kinross-shire"],
    "https://dwqr.scot/media/jj0l5oof/annual-report-public-supplies-2021.pdf":
        ["water supply from Daer and Camps reservoirs"],
    "https://www.eastlothian.gov.uk/sites/default/files/downloads/TWS_Strategic_Environmental_Assessment_Environment_Report.pdf":
        ["supplied by the Whiteadder, Rosebery, Glencorse or Castle Moffat"],
    "https://www.scottishwater.co.uk/in-your-area/investments-in-your-area/gladhouse-reservoir":
        ["drinking water source to 150,000 customers in Midlothian"],
    "https://waterprojectsonline.com/wp-content/uploads/case_studies/2012/Glencorse-WTW-2012.pdf":
        ["primarily the Talla, Fruid and Megget Reservoirs"],
    "https://www.bbc.co.uk/news/uk-scotland-south-scotland-66934528":
        ["more than a third of the capital", "Peebles area in the Borders"],
    "https://www.scottishwater.co.uk/About-Us/News-and-Views/2024/03/Black-Esk-News-Release":
        ["Black Esk Reservoir supplies over 40,000", "raw water from Black Esk reservoir"],
    "https://waterprojectsonline.com/case-studies/glenlatterach-wtw":
        ["abstracted from the Glenlatterach Reservoir", "Elgin, Forres, Dallas, Lossiemouth and Kinloss"],
    "https://www.nature.scot/peatland-action-case-study-whats-connection-between-peat-and-drinking-water-catchments":
        ["around 12,000 customers with drinking water on Shetland"],
    "https://epswater.ie/projects/tullich-wtw-scotland":
        ["takes raw water from Loch Gleann", "communities in and around Oban"],
    "https://orcadian.co.uk/water-treatment-resumes-at-kirbister-following-clean-up-operation":
        ["serves about 7300 properties in parts of Orkney", "including Kirkwall, Finstown and Orphir"],
    "https://www.moray.gov.uk/media/4pxndqxe/file155614.pdf":
        ["Glenlatterach - serves Glenlatterach, Pluscarden", "Herricks - serves Keith"],
    "https://waterprojectsonline.com/case-studies/lochmaddy-wtw":
        ["New abstraction from Loch Fada", "customers across North Uist and Berneray"],
    "https://www.renfrewshire24.co.uk/2017/05/09/water-treatment-works-upgrade-will-benefit-more-than-84-000-people-in-renfrewshire":
        ["provides water for homes and businesses in Renfrewshire", "Barcraigs reservoir near Howwood"],
    "https://www.scottishwater.co.uk/In-Your-Area/Investments-in-Your-Area/220223-Picketlaw-Water-Treatment-Works":
        ["switched from Picketlaw WTW to Drumoyhill and Daer WTW"],
    "https://envirotecmagazine.com/2016/11/18/11-3-million-mains-upgrade-in-inverclyde-and-renfrewshire":
        ["Greenock WTW supplies about 70,000 customers in much of Inverclyde"],
    "https://waterprojectsonline.com/case-studies/invercannie-wtw-2020":
        ["draws its water from the River Dee and serves around 300,000 customers across the North East"],
    "https://waterprojectsonline.com/wp-content/uploads/case_studies/2007/Invercannie-Mannofield-WTWs-2007.pdf":
        # two-column PDF: pdftotext interleaves the columns, so the sentence is checked in pieces
        ["raw water extracted", "from the River Dee and provide the sole source of potable water to"],
    "https://www.scottishwater.co.uk/About-Us/News-and-Views/2025/01/300125-Whiteadder-switch-on":
        ["from the reservoir to Castle Moffat Water Treatment Works", "supply most of the East Lothian region"],
    "https://www.scottishwater.co.uk/about-us/news-and-views/2023/02/220223-picketlaw-water-treatment-works":
        ["served by the Picketlaw Water Treatment Works", "switched from the Eaglesham plant to Drumoyhill and Daer"],
    "https://www.scottishwater.co.uk/in-your-area/investments-in-your-area/glenfarg-wtw-project":
        ["supplying drinking water to around 179,000 customers across Kinross-shire and Fife", "entering the WTW"],
}

def main():
    csv_path = Path(__file__).resolve().parents[1] / "GB_SCT.csv"
    used = {}
    with csv_path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            used.setdefault(row["source_url"], set()).add(row["municipality"])

    ok = True
    for url in sorted(used):
        phrases = CHECKS.get(url)
        try:
            body, ctype = get(url)
            text = re.sub(r"\s+", " ", to_text(body, ctype))
        except Exception as e:  # noqa: BLE001
            print(f"FAIL  {url}  ({e})")
            ok = False
            continue
        if phrases is None:
            print(f"OPEN  {url}  (no check phrase defined)")
            continue
        missing = [p for p in phrases if p.lower() not in text.lower()]
        status = "OK  " if not missing else "FAIL"
        if missing:
            ok = False
        print(f"{status}  {url}")
        for p in missing:
            print(f"        missing: {p!r}")
    print("\nALL SOURCES OK" if ok else "\nPROBLEMS FOUND")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
