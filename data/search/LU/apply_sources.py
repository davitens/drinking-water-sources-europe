"""Write data/search/LU.csv (102 communes) and data/search/LU/municipalities.csv.

Source: Administration de la gestion de l'eau, "Syndicats d'eau potable" / "Provenance de l'eau potable par commune"
(data.public.lu, CC0), layer Trinkwassersyndikate: per commune the syndicate (SYNDICAT), whether the commune has its own
resources (SOUR_PROP) and whether it takes water from outside (APPROV_EXT). GROUPS below was read from that layer by
placing a representative point of each GISCO LAU 2021 polygon in the layer's commune polygons; Wahl and Waldbredimus,
merged since 2021, take the group of the commune they are now part of.

An "autonomous" commune (no syndicate, own resources, no outside supply) gets its water "exclusively from their own
springs and wells" (infocrise.public.lu), so it is Groundwater. Luxembourg City: its own 2024 shares. Every other commune
buys from a syndicate that mixes its own groundwater with SEBES water from the Lac de la Haute-Sure (surface). The
Syndicat des Eaux du Sud (SES) states that about a third of its water is SEBES water and the rest comes from its springs
and boreholes, so its communes are Groundwater. The other syndicates publish no share: needs check.
Run from the repository root: python data/search/LU/apply_sources.py
"""
import io
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SEARCH = HERE.parent
DATA = "https://data.public.lu/en/datasets/syndicats-deau-potable/"
DATA_NAME = "Administration de la gestion de l'eau, Syndicats d'eau potable (Provenance de l'eau potable par commune)"
INFO = "https://infocrise.public.lu/en/eau-potable/informations-generales/origine-de-notre-eau-potable.html"
VDL = "https://www.vdl.lu/sites/default/files/2025-03/rapport%20d'activit%C3%A9%202024_mat%20Deckel.pdf"
VDL_NAME = "Ville de Luxembourg, Service des eaux, rapport d'activités 2024"
SES_URL = "https://www.ses-eaux.lu/online/www/navMain/12/43/FRE/index.html"
SES_NAME = "Syndicat des Eaux du Sud (SES), De la source au robinet"
SES_MEMBERS = ("Bertrange, Bettembourg, Differdange, Dippach, Dudelange, Esch-sur-Alzette, Frisange, Garnich, Habscht, "
               "Käerjeng, Kayl, Koerich, Leudelange, Mamer, Mondercange, Pétange, Reckange-sur-Mess, Roeser, Rumelange, "
               "Sanem, Schifflange et Steinfort")  # https://www.ses-eaux.lu/online/www/navMain/12/41/FRE/index.html
SES_Q = ('SES: "Notre eau potable provient en grande partie de la nappe du \"Grès de Luxembourg\"" … "Environ un tiers '
         'de notre eau potable provient du barrage d’Esch-sur-Sûre (SEBES), qui dispose d’une installation pour taiter '
         'les eaux de surface. Dans le réservoir principal, l’eau du SEBES est mélangée avec l’eau des différentes '
         'sources et avec l\'eau provenant de trois forages sur le Rebierg."')
AUTO = ('infocrise.public.lu: "autonomous municipalities providing their supply of drinking water exclusively from '
        'their own springs and wells"')
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
SYND = {"DEA": "Distribution d'Eau des Ardennes (DEA)", "SES": "Syndicat des Eaux du Sud (SES)",
        "SIDERE": "SIDERE (Est)", "SESE": "Syndicat des Eaux du Sud-Est (SESE)",
        "SEBES/SEC": "SEBES / Syndicat des Eaux du Centre"}
# LAU_ID,SYNDICAT ("none" = "non affiliée à un syndicat d'eau"),SOUR_PROP,APPROV_EXT
GROUPS = """
0101,SES,0,0 0102,SES,0,0 0103,SES,1,0 0104,SES,0,0 0105,SES,0,0 0106,SES,0,0 0107,SEBES/SEC,0,0 0108,SES,0,0
0110,SES,0,0 0201,SES,0,0 0202,SES,0,0 0203,SES,0,0 0204,SES,1,0 0205,SES,0,0 0206,SES,0,0 0207,SES,0,0 0208,SES,0,0
0209,SES,0,0 0210,SES,0,0 0211,SES,0,0 0212,SES,0,0 0213,SES,0,0 0214,SES,0,0 0301,SES,0,0 0302,SEBES/SEC,1,0
0303,SEBES/SEC,1,0 0304,SEBES/SEC,1,0 0305,SEBES/SEC,1,0 0306,none,0,1 0307,SIDERE,1,0 0308,SEBES/SEC,1,0
0309,SEBES/SEC,1,0 0310,SEBES/SEC,0,0 0311,none,1,0 0401,DEA,0,0 0402,SEBES/SEC,1,0 0403,SEBES/SEC,1,0 0404,none,1,1
0405,none,1,0 0406,none,1,1 0407,SEBES/SEC,1,0 0408,SEBES/SEC,1,0 0409,SEBES/SEC,1,0 0410,none,1,1 0501,DEA,0,0
0502,DEA,1,0 0503,DEA,0,0 0504,DEA,0,0 0505,DEA,0,0 0601,none,1,0 0602,DEA,0,0 0603,none,1,0 0604,DEA,1,0 0605,none,1,0
0606,DEA,0,0 0607,DEA,1,0 0608,none,1,0 0609,DEA,1,0 0610,none,1,1 0701,none,1,0 0702,DEA,1,0 0703,DEA,1,0 0704,DEA,0,0
0705,DEA,1,0 0706,none,1,0 0707,DEA,0,0 0708,DEA,0,0 0709,DEA,0,0 0710,DEA,1,0 0801,DEA,0,0 0802,DEA,0,0 0804,DEA,0,0
0805,DEA,0,0 0806,DEA,0,0 0807,DEA,0,0 0808,DEA,0,0 0901,DEA,1,0 0902,DEA,0,0 0903,DEA,0,1 1001,none,1,1 1002,none,1,1
1003,none,1,1 1004,none,1,1 1005,none,1,0 1006,SIDERE,1,1 1008,none,1,0 1101,SIDERE,1,0 1102,SIDERE,1,0
1103,SIDERE,1,0 1104,SIDERE,1,0 1105,SIDERE,1,1 1106,SIDERE,1,0 1107,SIDERE,0,0 1108,SIDERE,0,0 1201,SIDERE,0,0
1202,SIDERE,0,0 1203,SIDERE,0,0 1204,SESE,0,0 1205,SIDERE,0,0 1206,SESE,0,0 1207,SIDERE,0,0 1208,SIDERE,0,0
"""

g = pd.read_csv(io.StringIO("\n".join(GROUPS.split())), names=["lau_id", "synd", "own", "ext"], dtype=str)
lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
lau = lau[lau.CNTR_CODE == "LU"]
assert set(g.lau_id) == set(lau.LAU_ID) and len(g) == len(lau), "GROUPS must cover every LU commune once"
out = g.merge(lau.rename(columns={"LAU_ID": "lau_id", "LAU_NAME": "municipality", "POP_2021": "population"}), on="lau_id")
out["country"] = "LU"
out["population"] = out["population"].astype(float).astype(int)
for c in COLS[4:]:
    out[c] = ""
out["year"] = "2025"
for i, r in out.iterrows():
    synd = "non affiliée à un syndicat d'eau" if r.synd == "none" else r.synd
    attrs = f"layer Trinkwassersyndikate: SYNDICAT '{synd}', SOUR_PROP {r.own}, APPROV_EXT {r.ext}"
    if r.lau_id == "0304":  # Luxembourg City: member of SEBES with own resources; its own report gives the shares
        out.loc[i, ["found_category", "confidence", "status", "source_name", "source_url", "year"]] = \
            ["Groundwater", "medium", "found", VDL_NAME, VDL, "2024"]
        out.loc[i, "evidence"] = ('Ville de Luxembourg, rapport 2024: "L\'eau potable provient à 70% des sources '
                                  'captées appartenant à la Ville et à 30% du SEBES"; chart "Fourniture des sources en '
                                  '2024": "SEBES 30,3%" [the rest from the city\'s own springs]. ' + attrs + ".")
        out.loc[i, "notes"] = f"The city's springs tap the Luxembourg Sandstone aquifer. Group from {DATA}"
    elif r.synd == "none" and r.own == "1" and r.ext == "0":
        out.loc[i, ["found_category", "confidence", "status", "source_name", "source_url"]] = \
            ["Groundwater", "medium", "found", DATA_NAME, DATA]
        out.loc[i, "evidence"] = (f"{attrs} [not affiliated to a water syndicate, own resources, no outside supply: an "
                                  f"autonomous commune]. {AUTO}.")
        out.loc[i, "notes"] = f"Definition of autonomous communes: {INFO}"
    elif r.synd == "SES":
        member = r.municipality in SES_MEMBERS
        out.loc[i, ["found_category", "confidence", "status", "source_name", "source_url", "year"]] = \
            ["Groundwater", "low", "found", SES_NAME, SES_URL, "2026"]
        out.loc[i, "evidence"] = f"{SES_Q} {attrs}."
        out.loc[i, "notes"] = (
            "About two thirds spring and borehole water (Luxembourg Sandstone), one third SEBES lake water; "
            "utility-level share, not measured per commune. Low: the SES's 2019 brochure gave about 40% SEBES and "
            "2016 delivery volumes suggested nearer half, so the groundwater majority is narrow. "
            + ("Listed among the SES member communes (https://www.ses-eaux.lu/online/www/navMain/12/41/FRE/index.html). "
               if member else "Not in the SES member list; the national layer gives SES as its syndicate (the SES "
               "also supplies some non-member localities). ")
            + ("The commune also has its own springs or wells (SOUR_PROP 1). " if r.own == "1" else "")
            + f"Group from {DATA}")
    else:
        who = SYND.get(r.synd, "")
        kind = ("own resources plus outside supply, no syndicate" if r.synd == "none" else
                f"own resources plus {who}" if r.own == "1" else f"all water from {who}")
        out.loc[i, ["status", "source_name", "source_url"]] = ["needs check", DATA_NAME, DATA]
        out.loc[i, "evidence"] = attrs + "."
        out.loc[i, "notes"] = (f"{kind}; the syndicates mix their own groundwater with SEBES water from the Lac de la "
                               "Haute-Sûre (surface) and publish no share per commune.")
out[COLS].sort_values("lau_id").to_csv(SEARCH / "LU.csv", index=False)
lau.rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                    "POP_2021": "population"}).to_csv(HERE / "municipalities.csv", index=False)
f = out[out.status == "found"]
print(len(out), "communes;", len(f), "found;", f"{f.population.sum() / out.population.sum():.0%} of population")
