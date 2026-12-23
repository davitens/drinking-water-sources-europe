"""Write data/search/FI.csv: the 39 kunta that scripts/build_fi.py leaves without a value, and FI/municipalities.csv.

build_fi.py types a kunta from the residents connected to the networks registered in it (VEETI 2024). These 39 have
too few registered residents: HSY files its networks under Helsinki (Espoo, Vantaa, Kauniainen), many utilities did
not report connected residents for 2024, and Åland is not in VEETI.

Here a kunta takes the 2024 water mix of the utility that runs its main network (the utility with the largest supplied
volume among those with drinking-water networks registered in the kunta), from the same VEETI open interface (CC BY 4.0):
intake volumes by water type plus water bought from other utilities, followed through three rounds of resale.
VEETI water types: 1 surface water, 2 groundwater, 3 artificial groundwater (infiltrated surface water, counted as
surface water, as in build_fi.py). Types 4-6 have no published label, so they count as unknown and stay in the
denominator. A kind above 50% of the volume wins.
Espoo, Vantaa and Kauniainen: HSY (member cities, HSY's Pääkaupunkiseudun Vesi page), HSY's mix from VEETI.
Run from the repository root: python data/search/FI/apply_sources.py
"""
import collections
import io
import json
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd
import pypdf

HERE = Path(__file__).parent
SEARCH = HERE.parent
API = "https://api.ymparisto.fi/veeti/odata/"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
KIND = {1: "Surface water", 2: "Groundwater", 3: "Surface water"}
HSY = 2984
HSY_URL = "https://www.hsy.fi/vesi-ja-viemarit/nain-vesihuolto-toimii/paakaupunkiseudun-vesi/"
HSY_Q = ('"HSY Helsingin seudun ympäristöpalvelut -kuntayhtymä (Helsinki, Espoo, Vantaa, Kauniainen)" (HSY, '
         'Pääkaupunkiseudun Vesi ja Päijännetunneli); "HSY produces supply water for residents in the Helsinki '
         'metropolitan area at two surface water treatment plants" (hsy.fi/en/water-and-sewers/how-the-water-supply-works/)')
# Not typed: no utility with 2024 volumes, or the only one has no network in the kunta. Åland is not in VEETI.
NOT_TYPED = {"020", "181", "742", "072", "082", "099", "588"}


def get(entity, flt=None):
    out, skip = [], 0
    while True:
        q = {"api-version": "1.0", "$top": "1000", "$skip": str(skip)}
        if flt:
            q["$filter"] = flt
        req = urllib.request.Request(API + entity + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "Mozilla/5.0"})
        page = json.load(urllib.request.urlopen(req, timeout=300))["value"]
        out += page
        if len(page) < 1000:
            return out
        skip += 1000


intake = {n["id"]: n["vesityyppiId"] for n in get("Vedenottamo")}
link = {v["id"]: v for v in get("VedenottamoVesihuoltoOrganisaatio")}
orgs = {o["id"]: o["nimi"] for o in get("VesihuoltoOrganisaatio")}
nets = [v for v in get("Verkko") if v["tyyppiId"] == 1]
own = collections.defaultdict(collections.Counter)
for r in get("Vedenotto", "vuosi eq 2024"):
    v = link.get(r["vedenottamoVesihuoltoOrganisaatioId"])
    if v and r["maara"]:
        own[v["vesihuoltoOrganisaatioId"]][KIND.get(intake[v["vedenottamoId"]], "unknown")] += r["maara"]
trade = get("TalousvedenOstoJaMyynti", "vuosi eq 2024")
mix = dict(own)
for _ in range(3):
    new = {k: collections.Counter(c) for k, c in own.items()}
    for t in trade:
        m, q = mix.get(t["myyjaVesihuoltoOrganisaatioId"]), t["maara"] or 0
        if m and q and sum(m.values()):
            tot = sum(m.values())
            new.setdefault(t["ostajaVesihuoltoOrganisaatioId"], collections.Counter())
            for k, x in m.items():
                new[t["ostajaVesihuoltoOrganisaatioId"]][k] += q * x / tot
    mix = new

# Åland (not in VEETI): the VASAM table of Åland's larger waterworks and their distribution areas (2024), published by
# Jomala kommun. Each quote is checked against the freshly fetched PDF text.
VASAM = "https://jomala.ax/sites/default/files/2024-12/information-om-vattentjanster-14.11.2024-2.pdf"
VASAM_NAME = "VASAM / Jomala kommun, Information om vattentjänster (12.11.2024): Vattenverk på Åland"
DALK = ("Dalkarby vattenverk Dalkarby träsk, Markusbölefjärden, Långsjön 2 231 000 Mariehamn, Jomala, Lemland, "
        "Lumparland, Hammarland, Eckerö, Finström, Geta")
BOCK = "Bocknäs vattenverk Lavsböle träsk 223 000 Saltvik, Vårdö, Sund"
SUND = "Sundets vattenverk Borgsjön 36 000 Sund"
KOK = "Kökar vattenverk Oppsjön 21 000 Kökar"
BRA = "Brändö vattenverk Grundvatten 5 700 Brändö"
FOG = "vattenverk för avsaltning av havsvatten finns idag i Föglö"
GW = "Grundvattenverk finns främst i skärgården (Brändö, Kumlinge, Sottunga)"
SURF = "Det mesta av det dricksvatten som produceras på Åland idag kommer från ytvattentäkter."
ALAND = {  # lau_id: (category, confidence, quotes, notes, water body)
    "478": ("Surface water", "medium", [DALK], "Ålands Vatten, Dalkarby waterworks (three lakes)",
            "Dalkarby träsk; Markusbölefjärden; Långsjön"),
    "170": ("Surface water", "medium", [DALK], "Ålands Vatten, Dalkarby waterworks", "Dalkarby träsk; Markusbölefjärden; Långsjön"),
    "060": ("Surface water", "medium", [DALK], "Ålands Vatten, Dalkarby waterworks", "Dalkarby träsk; Markusbölefjärden; Långsjön"),
    "417": ("Surface water", "medium", [DALK], "Ålands Vatten, Dalkarby waterworks", "Dalkarby träsk; Markusbölefjärden; Långsjön"),
    "438": ("Surface water", "low", [DALK], "utility-level: in Ålands Vatten's distribution area; private wells also common",
            "Dalkarby träsk; Markusbölefjärden; Långsjön"),
    "076": ("Surface water", "low", [DALK], "utility-level: in Ålands Vatten's distribution area; private wells also common",
            "Dalkarby träsk; Markusbölefjärden; Långsjön"),
    "065": ("Surface water", "low", [DALK], "utility-level: in Ålands Vatten's distribution area; private wells also common",
            "Dalkarby träsk; Markusbölefjärden; Långsjön"),
    "043": ("Surface water", "low", [DALK, "Storby vattenverk Grundvatten 4 700 Eckerö"],
            "utility-level: Ålands Vatten (surface) plus the small Storby groundwater works", "Dalkarby träsk"),
    "736": ("Surface water", "medium", [BOCK, "Tjenan vattenverk Toböle träsk 18 000 Saltvik"],
            "Bocknäs (Lavsböle träsk) and Tjenan (Toböle träsk) waterworks", "Lavsböle träsk; Toböle träsk"),
    "771": ("Surface water", "medium", [SUND, BOCK], "Sundets (Borgsjön) and Bocknäs (Lavsböle träsk) waterworks",
            "Borgsjön; Lavsböle träsk"),
    "941": ("Surface water", "low", [BOCK], "utility-level: in the Bocknäs waterworks' distribution area", "Lavsböle träsk"),
    "318": ("Surface water", "medium", [KOK], "Kökar waterworks on lake Oppsjön", "Oppsjön"),
    "035": ("Groundwater", "medium", [BRA, GW], "Brändö vatten wells", ""),
    "062": ("Desalinated seawater", "medium", [FOG, "Föglö vattenverk Östersjön 16 000 Föglö"], "Föglö waterworks desalinates Baltic water", ""),
    "295": ("Groundwater", "low", [GW], "archipelago groundwater works; no utility named", ""),
    "766": ("Groundwater", "low", [GW], "archipelago groundwater works; no utility named", ""),
}
_req = urllib.request.Request(VASAM, headers={"User-Agent": "Mozilla/5.0"})
_vt = " ".join("\n".join(pg.extract_text() or "" for pg in pypdf.PdfReader(io.BytesIO(
    urllib.request.urlopen(_req, timeout=120).read())).pages).split())
for _k, _v in ALAND.items():
    for _q in _v[2]:
        assert _q in _vt, (_k, _q)

lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
lau = lau[lau.CNTR_CODE == "FI"]
done = set(pd.read_csv(SEARCH.parent / "places_fi_communes.csv", dtype=str).lau_id)
lau = lau[~lau.LAU_ID.isin(done)]
rows = []
for _, r in lau.iterrows():
    row = dict.fromkeys(COLS, "")
    row.update(country="FI", lau_id=r.LAU_ID, municipality=r.LAU_NAME, population=int(float(r.POP_2021)),
               status="needs check", notes="no utility with 2024 VEETI volumes runs a network in the kunta")
    k = int(r.LAU_ID)
    cand = {v["vesihuoltoOrganisaatioId"] for v in nets if v["kuntaId"] == k}
    if r.LAU_ID in {"049", "092", "235"}:
        cand = {HSY}
    cand = [o for o in cand if sum(mix.get(o, {}).values())]
    if k in (35, 43, 60, 62, 65, 76, 170, 295, 318, 417, 438, 478, 736, 766, 771, 941):
        row["notes"] = "Åland: not in VEETI; Ålands Vatten not checked in the time box"
    if cand and r.LAU_ID not in NOT_TYPED:
        o = max(cand, key=lambda o: sum(mix[o].values()))
        m = mix[o]
        tot = sum(m.values())
        kind, x = max(m.items(), key=lambda kv: kv[1])
        shares = ", ".join(f"{k2} {v / tot:.0%}" for k2, v in sorted(m.items(), key=lambda kv: -kv[1]))
        if kind != "unknown" and x / tot > 0.5:
            row.update(found_category=kind, confidence="medium", year="2024", status="found",
                       source_name="SYKE VEETI open interface (intakes, abstraction 2024, water trade 2024, networks)",
                       source_url=API + "Vedenotto?api-version=1.0&$filter=vuosi eq 2024",
                       evidence=f"VEETI 2024: {orgs[o]} supplied {tot:,.0f} m3 ({shares}; own intakes by water type "
                                "plus water bought)" + ("; " + HSY_Q if o == HSY else ""),
                       notes=f"utility-level: {orgs[o]} runs the kunta's main network"
                             + (" (HSY member city)" if o == HSY else "; connected residents not reported for 2024"),
                       water_body="Päijänne" if o == HSY else "")
    if r.LAU_ID in ALAND:
        cat, conf, qs, note, wb = ALAND[r.LAU_ID]
        row.update(found_category=cat, confidence=conf, year="2023", status="found", source_name=VASAM_NAME,
                   source_url=VASAM, evidence=" / ".join(f'"{q}"' for q in qs), notes=note, water_body=wb)
    rows.append(row)
out = pd.DataFrame(rows, columns=COLS)
out.to_csv(SEARCH / "FI.csv", index=False)
out[["country", "lau_id", "municipality", "population"]].to_csv(HERE / "municipalities.csv", index=False)
f = out[out.status == "found"]
print(len(out), "kunta;", len(f), "found;", f.found_category.value_counts().to_dict(), int(f.population.sum()), "people")
print(f[["lau_id", "municipality", "found_category", "evidence"]].to_string())
