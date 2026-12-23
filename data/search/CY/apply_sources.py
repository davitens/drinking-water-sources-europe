"""Write data/search/CY.csv (615 GISCO LAU 2021 units) and data/search/CY/municipalities.csv.

First pass: the Paphos urban and suburban area. The Asprokremmos reservoir feeds the water refinery that supplies
"the urban and suburban area of Paphos, from Kouklia to Ayios Georgios Peyia" with 30,000 m3/day, against a district
demand of 43,000 m3/day (agriculture ministry, May 2025): about 70% surface water, so Surface water, confidence low
(system-level share computed from two statements). The rest of Cyprus stays `needs check`: water comes from the
Water Development Department's government water works, mixing desalination (about 80% nationally in 2026), treated
dam water and boreholes, and no per-area share was found for Nicosia, Larnaca, Famagusta or Limassol.
Second part: the Water Development Department's "Desalination Plants" page (gov.cy, dated 03/02/2026). Dhekelia
"covers for the drinking water requirements of the Free Famagusta area" (Desalinated seawater; medium for Paralimni and
Ayia Napa, low for the villages, which may also use local boreholes). Dhekelia and Larnaca "satisfy a great part of
the drinking water requirements of the Districts of Nicosia, Larnaca": read as a majority, so Desalinated seawater,
confidence low, for the urban municipalities of the Nicosia and Larnaca water boards only. Limassol stays `needs check`:
the same page says the Episkopi and Vassilikos plants satisfy "a great part" of Limassol's needs, while EOA Limassol
(2026) says the city is supplied mainly from the Kouris and Germasogeia dams.
The Cyprus Mail quotes are checked against freshly fetched pages; the script stops if one is missing. gov.cy answers
scripts with 403, so the WDD quotes were checked by hand in a browser (2026-12-22) and are not refetched here.
Third part (2026-12-23): Tseri and Anthoupoli are named by EOA Nicosia (via Cyprus Mail, 28 Aug 2025) among the
areas whose supply comes from "Nicosia reservoirs" filled by the WDD pipeline, so the WDD Nicosia statement is applied
to them as to the other Nicosia water-board municipalities (district-level, low). Notes only, status unchanged:
the EOA Lemesos service area (its own list of municipalities and communities) and the western Nicosia communities
that EOA Nicosia says "still depend on boreholes and small reservoirs" ("small reservoirs" may be the Klirou and
Tamassos dams, so the kind is not clear).
Run from the repository root: python data/search/CY/apply_sources.py
"""
import html
import re
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SEARCH = HERE.parent
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
ASP = "https://www.cyprus-mail.com/2025/01/29/contracts-signed-for-asprokremmos-water-refinery-extension"
DEM = "https://cyprus-mail.com/2025/05/20/paphos-to-get-enough-water-says-ministry"
Q1 = ("The water in the refinery comes from Asprokremmos reservoir, which supplies the urban and suburban area of "
      "Paphos, from Kouklia to Ayios Georgios Peyia, with 30,000 cubic metres per day.")
Q2 = "the daily demand was 43,000 cubic metres of water"
# ponytail: hand-picked coastal/suburban LAUs between Kouklia and Peyia; hill villages left as needs check
PAPHOS = ["6000", "6010", "6020", "6022", "6133", "6026", "6011", "6027", "6025", "6104", "6023", "6101", "6100",
          "6021", "6014"]

WDD = "https://www.gov.cy/moa-wdd/en/documents/desalination-plants/"
WDD_NAME = "Water Development Department, Desalination Plants (gov.cy, 03/02/2026)"
W_FAM = ("The Dhekelia Desalination Plant covers for the drinking water requirements of the Free Famagusta area and "
         "part of the requirements of Larnaca.")
W_NL = ("The Desalination Plants in Dhekelia and Larnaca satisfy a great part of the drinking water requirements of "
        "the Districts of Nicosia, Larnaca and Free Famagusta")
W_LAR = "The Larnaca Desalination Plant presently satisfies to a great extent, the requirements of the Districts of Nicosia and Larnaca."
# lau_id: (confidence, [quotes], notes)
DESAL = {}
for k in ["3101", "3100"]:
    DESAL[k] = ("medium", [W_FAM], "Dhekelia desalination plant (WDD)")
for k in ["3102", "3103", "3104", "3105", "3110", "3111", "3114"]:
    DESAL[k] = ("low", [W_FAM], "system-level: Dhekelia desalination plant supplies the Free Famagusta area; "
                                "villages may also use local boreholes")
for k in ["1000", "1010", "1011", "1012", "1013", "1021", "1023", "1024"]:
    DESAL[k] = ("low", [W_NL, W_LAR], "district-level: Larnaca and Dhekelia desalination cover 'a great part' of "
                                      "Nicosia district needs; the rest is treated dam water (Tersefanou, Kornos)")
for k in ["4000", "4010", "4011", "4014", "4102"]:
    DESAL[k] = ("low", [W_LAR, W_FAM], "district-level: Larnaca and Dhekelia desalination plants supply Larnaca "
                                       "'to a great extent'")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.S)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\u2019", "'").split())


texts = {ASP: fetch(ASP), DEM: fetch(DEM)}
assert Q1 in texts[ASP], Q1
assert Q2 in texts[DEM], Q2

lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
lau = lau[lau.CNTR_CODE == "CY"].rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                                                 "POP_2021": "population"})
lau["population"] = lau.population.astype(float).astype("Int64")  # some units have no population
out = lau[["country", "lau_id", "municipality", "population"]].copy()
for c in COLS[4:]:
    out[c] = ""
out["status"] = "needs check"
out["notes"] = ("government water works mix desalination (about 80% nationally, 2026), treated dam water and boreholes; "
                "no per-area share found")
m = out.lau_id.isin(PAPHOS)
assert m.sum() == len(PAPHOS)
out.loc[m, ["found_category", "confidence", "source_name", "source_url", "year", "status", "water_body"]] = [
    "Surface water", "low", "Cyprus Mail (2025-01-29, 2025-05-20), reporting the Water Development Department and "
    "the agriculture ministry", ASP, "2025", "found", "Asprokremmos reservoir"]
out.loc[m, "evidence"] = f'"{Q1}" / "{Q2}" ({DEM})'
out.loc[m, "notes"] = ("system-level: Asprokremmos refinery 30,000 of 43,000 m3/day district demand (~70%); "
                       "rest from boreholes and desalination (Kouklia plant, mobile units)")
for k, (conf, qs, note) in DESAL.items():
    i = out.index[out.lau_id == k]
    assert len(i) == 1, k
    out.loc[i, ["found_category", "confidence", "source_name", "source_url", "year", "status", "notes"]] = [
        "Desalinated seawater", conf, WDD_NAME, WDD, "2026", "found", note]
    out.loc[i, "evidence"] = " / ".join(f'"{q}"' for q in qs)

# Third part (2026-12-23)
NIC = "https://cyprus-mail.com/2025/08/28/nicosia-water-supply-network-restored-after-cuts"
N1 = "The water supply interruption due to a damaged pipeline affected various areas in Lakatamia, Tseri, Anthoupoli and Ergates."
N2 = "the availability of water supply in Nicosia reservoirs serving the affected areas has been exhausted"
WEST = "https://cyprus-mail.com/2025/11/03/western-nicosia-still-relying-on-boreholes-says-eoa"
B1 = "communities in the western Nicosia district still depend on boreholes and small reservoirs for their water supply"
B2 = ("water supply to communities such as Agrokipia, Anayia, Astromeritis, Denia, Ergates, Mammari, Orounta and Solea "
      "would not be adequate until the area joined the desalination water pipeline")
EOAL = "https://eoalemesos.org.cy/en/water-supply-service"
L1 = "Water Supply Areas Municipalities: Limassol Kato Polemidia Amathus"
for u, qs in [(NIC, [N1, N2]), (WEST, [B1, B2]), (EOAL, [L1])]:
    t = fetch(u)
    for q in qs:
        assert q in t, q
for k in ["1225", "1022"]:  # Tseri, Anthoupoli
    i = out.index[out.lau_id == k]
    assert len(i) == 1, k
    out.loc[i, ["found_category", "confidence", "source_name", "source_url", "year", "status", "notes"]] = [
        "Desalinated seawater", "low", WDD_NAME, WDD, "2026", "found",
        f"district-level: Larnaca and Dhekelia desalination cover 'a great part' of Nicosia district needs; the rest "
        f"is treated dam water (Tersefanou, Kornos). Served by EOA Nicosia reservoirs fed by the WDD pipeline: "
        f"'{N1}' / '{N2}' ({NIC})"]
    out.loc[i, "evidence"] = f'"{W_NL}" / "{W_LAR}"'
for k in ["1212", "1231", "1362", "1242", "1230", "1244", "1327"]:  # western Nicosia communities named by EOA Nicosia
    i = out.index[out.lau_id == k]
    assert len(i) == 1, k
    out.loc[i, "notes"] = (f"EOA Nicosia (Cyprus Mail, 3 Nov 2025, {WEST}): '{B1}'; '{B2}'. No share; 'small "
                           "reservoirs' may be small dams (Klirou, Tamassos rapid filtration), so the kind is unclear")
# EOA Lemesos service area: only the municipalities, districts and communities its page names
LIM = ["5000", "5022", "5020", "5100", "5103", "5120", "5121", "5122", "5123", "5124", "5125",
       "5128", "5129", "5200", "5201", "5202", "5203", "5210", "5211", "5212", "5214"]
for k in LIM:
    i = out.index[(out.lau_id == k) & (out.status != "found")]
    assert len(i) == 1, k
    out.loc[i, "notes"] = (f"named in the EOA Lemesos water supply areas ({EOAL}). Kind unresolved: WDD says Episkopi and Vassilikos "
                           "desalination 'satisfy a great part' of Limassol district needs, EOA Lemesos's president "
                           "(Filenews via talanews, 9 Mar 2026) says the city is supplied 'mainly from the two dams of "
                           "Kourris and Germasogeia' while listing 55,000 m3/day of desalination against 80,000 supplied")
out[COLS].to_csv(SEARCH / "CY.csv", index=False)
out[["country", "lau_id", "municipality", "population"]].to_csv(HERE / "municipalities.csv", index=False)
f = out.status == "found"
print(len(out), "units;", f.sum(), "found;", out[f].population.sum(), "people;", out[f].found_category.value_counts().to_dict())
