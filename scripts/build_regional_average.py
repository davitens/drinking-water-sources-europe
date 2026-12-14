"""Countries with an official source split by region but nothing per municipality: REGIONAL AVERAGES.

    python scripts/build_regional_average.py

Sweden: SCB, table "Public water abstraction, by type of water and region" (MI0902, VattenUttagKom), 2020, by county
(län), in 1000 m³: groundwater, surface water, artificial groundwater, seawater. Artificial groundwater is surface water
infiltrated into an aquifer, so it counts as surface water. Values saved in data/raw/se_scb.

Czechia: ČSÚ, open dataset ZPR11 ("Kapacity vodojemů, úpravny vody, voda vyrobená"), 2025, by kraj: drinking water
produced in total and from groundwater, in thousand m³; the rest is surface water. The figures are by place of
production: Prague's own plants are almost all surface water, and the Želivka plant that supplies most of Prague is
counted in Středočeský kraj. Values saved in data/raw/cz_csu. The kraj of an obec is the Natural Earth kraj polygon it
overlaps most; those borders are coarse, so a few dozen border obce may sit in the neighbouring kraj.

Bulgaria: NSI, time series 9.1.2 "Water abstraction by statistical region (NUTS2)" (Ecology_9.1_en.xlsx), 2024: fresh
surface and groundwater abstracted for public water supply, in million m³. NSI estimates the regional figures with a
"water supplied" regionalising factor. Region membership by oblast code. Values saved in data/raw/bg_nsi.

Serbia: RZS (SORS), table 25010101 "Abstracted drinking water from public water supply", 2025 (provisional), by NUTS-2
region: groundwater (wells, springs) and surface water (watercourses, reservoirs and lakes), thousand m³. Values saved in
data/raw/rs_rzs. The region of an opština is that of the Natural Earth district it overlaps most. Šumadija and Western
Serbia is 50.01% surface water, so it is Surface water only by a hair.

A kind above 50% of the volume wins, otherwise Mixed. Every municipality of the region takes the region's category.
Rows are marked value_type = "average" and say so in averaging. Originals always win, and a regional average wins over
a national one (build_map.py ranks this file before places_national_average_communes.csv).

Output: data/places_regional_average_communes.csv
"""
import unicodedata
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
NE = ROOT / "data" / "external" / "ne10m_admin1" / "ne_10m_admin_1_states_provinces.shp"
SE_RAW = ROOT / "data" / "raw" / "se_scb" / "scb_vattenuttagkom_2020.csv"
CZ_RAW = ROOT / "data" / "raw" / "cz_csu" / "zpr11_voda_vyrobena_2025.csv"
SE_URL = "https://www.statistikdatabasen.scb.se/goto/en/ssd/VattenUttagKom"
CZ_URL = "https://data.csu.gov.cz/opendata/sady/ZPR11/distribuce/csv"
BG_RAW = ROOT / "data" / "raw" / "bg_nsi" / "nsi_9_1_2_public_supply_2024.csv"
BG_URL = "https://www.nsi.bg/sites/default/files/files/data/timeseries/Ecology_9.1_en.xlsx"
# Bulgarian NUTS-2 statistical regions by oblast (the first three letters of the GISCO LAU_ID)
BG_REGION = {"BG31": {"VID", "VRC", "LOV", "MON", "PVN"}, "BG32": {"VTR", "GAB", "RAZ", "RSE", "SLS"},
             "BG33": {"VAR", "DOB", "SHU", "TGV"}, "BG34": {"BGS", "SLV", "JAM", "SZR"},
             "BG41": {"SOF", "SFO", "BLG", "PER", "KNL"}, "BG42": {"PDV", "PAZ", "HKV", "SML", "KRZ"}}
RS_RAW = ROOT / "data" / "raw" / "rs_rzs" / "rzs_25010101_abstracted_drinking_water_2025.csv"
RS_URL = "https://data.stat.gov.rs/Home/Result/25010101?languageCode=en-US"
# Serbian NUTS-2 regions by district (okrug) number, as in ISO 3166-2:RS (00 is the City of Belgrade)
RS_REGION = {"RS11": {0}, "RS12": {1, 2, 3, 4, 5, 6, 7}, "RS21": {8, 9, 12, 13, 16, 17, 18, 19},
             "RS22": {10, 11, 14, 15, 20, 21, 22, 23, 24}}
SE_COUNTY = {"01": "Stockholm", "03": "Uppsala", "04": "Södermanland", "05": "Östergötland", "06": "Jönköping",
             "07": "Kronoberg", "08": "Kalmar", "09": "Gotland", "10": "Blekinge", "12": "Skåne", "13": "Halland",
             "14": "Västra Götaland", "17": "Värmland", "18": "Örebro", "19": "Västmanland", "20": "Dalarna",
             "21": "Gävleborg", "22": "Västernorrland", "23": "Jämtland", "24": "Västerbotten", "25": "Norrbotten"}


def key(text):
    return unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower().split()[0]


def category(shares):
    """shares: {kind: percent}; a kind above 50% wins, otherwise Mixed."""
    return next((k for k, v in shares.items() if v > 50), "Mixed")


def row(cc, lau_id, name, cat, evidence, year, basis, url, region_word):
    return {"country": cc, "lau_id": lau_id, "name": name, "category": cat, "evidence": evidence, "year": year,
            "basis": basis, "source_url": url, "value_type": "average",
            "averaging": f"Regional average ({region_word}): the published source split of the {region_word} is given "
                         f"to every municipality of the {region_word}. Not measured for the municipality."}


def sweden(lau):
    t = pd.read_csv(SE_RAW, dtype={"county": str})
    rows = []
    for _, c in t.iterrows():
        tot = c["total"]
        shares = {"Groundwater": 100 * c["ground_water"] / tot,
                  "Surface water": 100 * (c["surface_water"] + c["artificial_groundwater"]) / tot,
                  "Desalinated seawater": 100 * c["seawater"] / tot}
        cat = category(shares)
        county = SE_COUNTY[c["county"]]
        ev = (f"County average, {county} county, 2020: groundwater {shares['Groundwater']:.0f}%, surface water "
              f"{100 * c['surface_water'] / tot:.0f}%, artificial groundwater {100 * c['artificial_groundwater'] / tot:.0f}% "
              f"(counted as surface water), seawater {shares['Desalinated seawater']:.0f}% of public water abstraction")
        units = lau[(lau["CNTR_CODE"] == "SE") & (lau["LAU_ID"].str[:2] == c["county"])]
        rows += [row("SE", u["LAU_ID"], u["LAU_NAME"], cat, ev, 2020,
                     "SCB MI0902, public water abstraction by type of water and county", SE_URL, "county")
                 for _, u in units.iterrows()]
        print(f"SE {county}: {len(units)} kommuner -> {cat}")
    return rows


def czechia(lau):
    t = pd.read_csv(CZ_RAW)
    t["k"] = t["kraj"].map(lambda s: "praha" if "Praha" in s else key(s.replace("Kraj ", "")))
    ne = gpd.read_file(NE, where="iso_a2='CZ'")[["name", "geometry"]]
    ne["k"] = ne["name"].map(lambda s: "praha" if s == "Prague" else key(s))
    # an obec goes to the Natural Earth kraj polygon it overlaps most; Natural Earth borders are coarse, so the capital
    # kraj, which is the single obec Praha (554782), is set by code and left out of the overlap
    units = lau[lau["CNTR_CODE"] == "CZ"].to_crs(3035)
    ne = ne.to_crs(3035)
    parts = gpd.overlay(units[["LAU_ID", "geometry"]], ne[ne["k"] != "praha"], how="intersection")
    parts["area"] = parts.area
    best = parts.sort_values("area").drop_duplicates("LAU_ID", keep="last").set_index("LAU_ID")["k"]
    units["k"] = units["LAU_ID"].map(best)
    units.loc[units["LAU_ID"] == "554782", "k"] = "praha"
    print("CZ obce without a kraj:", int(units["k"].isna().sum()), "of", len(units))
    rows = []
    for _, c in t.iterrows():
        gw = 100 * c["produced_from_groundwater_thousand_m3"] / c["produced_total_thousand_m3"]
        cat = category({"Groundwater": gw, "Surface water": 100 - gw})
        ev = (f"Kraj average, {c['kraj']}, 2025: {gw:.0f}% of drinking water produced in the kraj from groundwater, "
              f"{100 - gw:.0f}% from surface water (by place of production)")
        mine = units[units["k"] == c["k"]]
        rows += [row("CZ", u["LAU_ID"], u["LAU_NAME"], cat, ev, 2025,
                     "ČSÚ ZPR11, drinking water produced in total and from groundwater, by kraj", CZ_URL, "kraj")
                 for _, u in mine.iterrows()]
        print(f"CZ {c['kraj']}: {len(mine)} obce -> {cat} ({gw:.0f}% groundwater)")
    return rows


def bulgaria(lau):
    t = pd.read_csv(BG_RAW)
    rows = []
    for _, c in t.iterrows():
        tot = c["surface_public_supply_mm3"] + c["ground_public_supply_mm3"]
        gw = 100 * c["ground_public_supply_mm3"] / tot
        cat = category({"Groundwater": gw, "Surface water": 100 - gw})
        ev = (f"Statistical region average, {c['region']} ({c['nuts2']}), 2024: groundwater {gw:.0f}%, surface water "
              f"{100 - gw:.0f}% of fresh water abstracted for public water supply (NSI estimates the regional split "
              f"from water supplied)")
        units = lau[(lau["CNTR_CODE"] == "BG") & lau["LAU_ID"].str[:3].isin(BG_REGION[c["nuts2"]])]
        rows += [row("BG", u["LAU_ID"], u["LAU_NAME"], cat, ev, 2024,
                     "NSI table 9.1.2, water abstraction by statistical region, public water supply", BG_URL,
                     "statistical region")
                 for _, u in units.iterrows()]
        print(f"BG {c['region']}: {len(units)} municipalities -> {cat} ({gw:.0f}% groundwater)")
    return rows


def serbia(lau):
    t = pd.read_csv(RS_RAW)
    t = t[t["nuts2"] != "RS"]
    # an opština goes to the Natural Earth district (okrug) it overlaps most, and the district to its NUTS-2 region;
    # Vojvodina is also LAU_ID 80xxx, which is checked against the overlap
    ne = gpd.read_file(NE, where="iso_a2='RS'")[["iso_3166_2", "geometry"]].to_crs(3035)
    ne["nuts2"] = ne["iso_3166_2"].map(lambda c: next(k for k, v in RS_REGION.items() if int(c[3:]) in v))
    units = lau[lau["CNTR_CODE"] == "RS"].to_crs(3035)
    parts = gpd.overlay(units[["LAU_ID", "geometry"]], ne[["nuts2", "geometry"]], how="intersection")
    parts["area"] = parts.area
    best = parts.sort_values("area").drop_duplicates("LAU_ID", keep="last").set_index("LAU_ID")["nuts2"]
    units["nuts2"] = units["LAU_ID"].map(best)
    print("RS opštine without a region:", int(units["nuts2"].isna().sum()), "| 80xxx outside Vojvodina:",
          int(((units["LAU_ID"].str[:2] == "80") != (units["nuts2"] == "RS12")).sum()))
    rows = []
    for _, c in t.iterrows():
        gw = 100 * c["groundwater_thousand_m3"] / c["total_thousand_m3"]
        cat = category({"Groundwater": gw, "Surface water": 100 - gw})
        ev = (f"Region average, {c['region']} ({c['nuts2']}), 2025 (provisional): groundwater {gw:.1f}% (wells "
              f"{c['from_groundwater_thousand_m3']}, springs {c['from_springs_thousand_m3']} thousand m³), surface water "
              f"{100 - gw:.1f}% (watercourses {c['from_watercourses_thousand_m3']}, reservoirs and lakes "
              f"{c['from_reservoirs_lakes_thousand_m3']} thousand m³) of drinking water abstracted for public supply")
        mine = units[units["nuts2"] == c["nuts2"]]
        rows += [row("RS", u["LAU_ID"], u["LAU_NAME"], cat, ev, 2025,
                     "RZS (SORS) table 25010101, abstracted drinking water from public water supply, by region", RS_URL,
                     "region")
                 for _, u in mine.iterrows()]
        print(f"RS {c['region']}: {len(mine)} opštine -> {cat} ({gw:.1f}% groundwater)")
    return rows


def main():
    lau = gpd.read_file(LAU, where="CNTR_CODE IN ('SE','CZ','BG','RS')")
    out = pd.DataFrame(sweden(lau) + czechia(lau) + bulgaria(lau) + serbia(lau))
    out.to_csv(ROOT / "data" / "places_regional_average_communes.csv", index=False)
    print("rows:", len(out))
    print(out.groupby(["country", "category"]).size().to_string())


if __name__ == "__main__":
    main()
