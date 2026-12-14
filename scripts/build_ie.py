"""Ireland, local electoral area by local electoral area, from the EPA's 2024 drinking-water supply register.

    python scripts/build_ie.py

Source: EPA Ireland, Drinking Water Monitoring Results and Water Supply Details for 2024 (DrinkingWater_All_Data_2024.xlsx,
saved in data/raw/ie_epa), sheet "4. All schemes by County". Each scheme has a source type: GR groundwater, SP spring
(counts as groundwater), SU surface water, Mixture (more than one source). Schemes with an end date are left out.

Originals: an electoral area whose name is the name of a current scheme takes that scheme's source type, as the city layers
do. The scheme is named for that place, but the rest of the electoral area is not known to be served by it, and the row says so.

Averages: every other electoral area takes its county's population-weighted split of current schemes. This is a county
average, not a measurement of the electoral area. Rows are marked value_type = "average" and say so in averaging.

The county of an electoral area is the Natural Earth county polygon that contains its representative point.

Outputs: data/places_ie_communes.csv (originals), data/places_ie_average_communes.csv (county averages)
"""
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "ie_epa" / "DrinkingWater_All_Data_2024.xlsx"
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
NE = ROOT / "data" / "external" / "ne10m_admin1" / "ne_10m_admin_1_states_provinces.shp"
URL = "https://eparesearch.epa.ie/safer/displayResource.jsp?rID=72025"
YEAR = 2024
CATEGORY = {"GR": "Groundwater", "SP": "Groundwater", "SU": "Surface water", "Mixture": "Mixed"}


def load_schemes():
    s = pd.read_excel(RAW, sheet_name="4. All schemes by County")
    s.columns = [c.strip() for c in s.columns]
    s = s[s["Source Type"].isin(CATEGORY) & s["Scheme End Date"].isna()].copy()
    s["category"] = s["Source Type"].map(CATEGORY)
    s["county"] = s["Organisation Name"].map(county_of_org)
    return s


def county_of_org(org):
    name = re.sub(r"\s+(City and County|City|County) Council$", "", org)
    return name.replace("Dun Laoghaire Rathdown", "Dún Laoghaire–Rathdown")


def county_split(group):
    pop = group.groupby("category")["Population Served"].sum()
    total = pop.sum()
    share = {k: 100 * pop.get(k, 0) / total for k in ("Groundwater", "Surface water", "Mixed")}
    category = next((k for k in ("Groundwater", "Surface water") if share[k] > 50), "Mixed")
    return category, share, total


def county_polygons():
    ne = gpd.read_file(NE)
    ne = ne[ne["iso_a2"] == "IE"].copy()
    ne["county"] = ne["name"].replace({"North Tipperary": "Tipperary", "South Tipperary": "Tipperary",
                                       "Laoighis": "Laois"})
    return ne.dissolve("county")[["geometry"]].reset_index()


def main():
    schemes = load_schemes()
    lau = gpd.read_file(LAU, where="CNTR_CODE='IE'")[["LAU_ID", "LAU_NAME", "geometry"]]
    pts = lau.copy()
    pts["geometry"] = lau.geometry.representative_point()
    pts = gpd.sjoin(pts, county_polygons(), how="left", predicate="within")
    print("electoral areas without a county:", int(pts["county"].isna().sum()), "of", len(pts))

    norm = lambda x: re.sub(r"[^a-z]", "", str(x).lower())
    schemes["key"] = schemes["Scheme Name"].map(norm)
    originals, averages = [], []
    for _, a in pts.iterrows():
        match = schemes[schemes["key"] == norm(a["LAU_NAME"])]
        if len(match):
            c = match.sort_values("Population Served", ascending=False).iloc[0]
            originals.append({
                "country": "IE", "lau_id": a["LAU_ID"], "name": a["LAU_NAME"], "category": c["category"],
                "evidence": f"Scheme '{c['Scheme Name']}' ({c['Scheme Code']}, {c['Source Type']}, "
                            f"{int(c['Population Served'])} people served), named after the electoral area",
                "year": YEAR, "basis": "EPA SAFER 2024, scheme source type", "source_url": URL,
                "value_type": "original", "averaging": "",
            })
            continue
        group = schemes[schemes["county"] == a["county"]]
        if not len(group):
            continue
        category, share, _ = county_split(group)
        averages.append({
            "country": "IE", "lau_id": a["LAU_ID"], "name": a["LAU_NAME"], "category": category,
            "evidence": f"County average, {a['county']}: groundwater {share['Groundwater']:.0f}% (incl. springs), "
                        f"surface water {share['Surface water']:.0f}%, mixed {share['Mixed']:.0f}% of population "
                        f"served by current schemes",
            "year": YEAR, "basis": "EPA SAFER 2024 schemes, population-weighted by county",
            "source_url": URL, "value_type": "average",
            "averaging": "County average: the county's population-weighted split of current water supply schemes is "
                         "given to every electoral area of the county. Not measured for the electoral area.",
        })
    orig, avg = pd.DataFrame(originals), pd.DataFrame(averages)
    orig.to_csv(ROOT / "data" / "places_ie_communes.csv", index=False)
    avg.to_csv(ROOT / "data" / "places_ie_average_communes.csv", index=False)
    print("originals:", len(orig), "| averages:", len(avg))
    print(avg.groupby("evidence").size().head(3).to_string() if len(avg) else "no averages")


if __name__ == "__main__":
    main()
