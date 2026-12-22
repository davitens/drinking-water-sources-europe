"""Write data/search/IS.csv (69 GISCO LAU 2021 units) and data/search/IS/municipalities.csv.

Sources: the utilities' own statements. Veitur ("Kalt vatn - Vatnsvinnsla 2025" and its water-distribution page),
Norðurorka and HS Veitur. A utility's statement applies to every municipality it names as served (utility-level,
confidence low, when the statement is about the utility and not the municipality). Units without a statement stay
`needs check` (Iceland is on a national average: about 96% groundwater).
Every quote is checked against the freshly fetched source (PDF text or page text); the script stops if one is missing.
Run from the repository root (needs pypdf): python data/search/IS/apply_sources.py
"""
import html
import io
import re
import urllib.request
from pathlib import Path

import pandas as pd
import pypdf

HERE = Path(__file__).parent
SEARCH = HERE.parent
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
VR = ("https://eu-assets.contentstack.com/v3/assets/blt5bf0023ca96cf071/bltd8104cf4ba6549e5/69efe18391ae1f5f1a170902/"
      "Kalt_vatn_-_Vatnsvinnsla_2025.pdf")
VR_NAME = "Veitur, Kalt vatn - Vatnsvinnsla 2025"
VD = "https://veitur.is/en/distribution-system-cold-water"
VD_NAME = "Veitur, Water distribution (cold water)"
NO = "https://www.no.is/is/veiturnar-okkar/vatnsveita/um-vatnsveituna"
NO2 = "https://www.no.is/is/veiturnar-okkar/vatnsveita/hvadan-kemur-kalda-vatnid"
NO_NAME = "Norðurorka, Vatnsveita"
HS = "https://www.hsveitur.is/spurt-og-svarad/um-veiturnar/vatnsveita/"
HS_NAME = "HS Veitur, Upplýsingar um vatnsveitudreifikerfi"
HEID = "Vatnstakan byggir á vinnslu úr tveimur grunnvatnsstraumum"
WHOLESALE = "Veitur also sells water in wholesale to Mosfellsbær and Seltjarnarnes"
NO_ALL = "Norðurorka rekur vatnsveitur á Akureyri, í Hrísey og Grímsey, Svalbarðsstrandahrepp"
NO_GW = "aðgang að afar góðu og heilnæmu köldu grunnvatni"
LAGAR = "Aðalvatnstökusvæði okkar er í gjá í hrauninu í Lágum. Ferskt vatn flýtur ofan á jarðsjónum á þessum slóðum."
# lau_id: (category, confidence, [(url, quote), ...], source name, source url, notes, water body)
ROWS = {
    "0000": ("Groundwater", "medium", [(VD, "We distribute water in the Reykjavík"), (VR, HEID)], VR_NAME, VR,
             "Heiðmörk boreholes (Gvendarbrunnar, Jaðar, Myllulækur, Vatnsendakrikar)", ""),
    "1100": ("Groundwater", "low", [(VD, WHOLESALE), (VR, HEID)], VD_NAME, VD,
             "utility-level: bulk Heiðmörk groundwater from Veitur", ""),
    "1604": ("Groundwater", "low", [(VD, WHOLESALE), (VR, HEID)], VD_NAME, VD,
             "utility-level: bulk Heiðmörk groundwater from Veitur; the town may also have its own sources", ""),
    "3000": ("Surface water", "medium",
             [(VR, "Neysluvatn fyrir vatnsveituna á Akranesi er fengið úr Berjadalsá, Óslæk og Slögu.")], VR_NAME, VR,
             "a river (Berjadalsá) and two brooks at Akrafjall", "Berjadalsá; Óslækur; Slaga"),
    "3609": ("Groundwater", "medium", [(VR, "Megin vatnstaka er úr borholum í Grábrókarhrauni og á Seleyri.")],
             VR_NAME, VR, "Borgarnes, Bifröst and nearby; also springs in Hafnarfjall, Steindórsstaðir, Fossamelar", ""),
    "3711": ("Groundwater", "medium",
             [(VR, "Vatnsból Stykkishólms eru lindir sem spretta fram undan Svelgsárhrauni í Helgafellssveit.")],
             VR_NAME, VR, "springs", ""),
    "3709": ("Groundwater", "medium",
             [(VR, "Vatnstaka er úr þremur virkjuðum borholum (GR-02, GR-03 og GR-04) og einum brunni (GR-01)")],
             VR_NAME, VR, "boreholes and a well at Grund", ""),
    "6000": ("Groundwater", "medium",
             [(NO2, "Um 75-80% neysluvatns bæjarbúa Akureyrar kemur frá tveimur lindasvæðum")], NO_NAME, NO2,
             "springs in Hlíðarfjall plus the Vaglir protection area", ""),
    "6601": ("Groundwater", "low", [(NO, NO_ALL), (NO, NO_GW)], NO_NAME, NO,
             "utility-level: Norðurorka runs the supply; the utility states its water is groundwater", ""),
    "2000": ("Groundwater", "medium", [(HS, "Við eigum og rekum dreifikerfi fyrir kalt vatn í Reykjanesbæ"),
                                       (HS, LAGAR)], HS_NAME, HS,
             "fresh groundwater lens in a lava fissure (gjá) at Lágar", ""),
    "2510": ("Groundwater", "medium",
             [(HS, "Garður fær sitt vatn úr borholu sem staðsett er við Árnarétt og er einnig úr lögn sem tengd er "
                   "gjá Lágavæði.")], HS_NAME, HS, "Garður part; Sandgerði also receives HS Veitur water", ""),
    "2506": ("Groundwater", "medium",
             [(HS, "Íbúar í sveitarfélaginu í Vogum fá sitt vatn úr borholu við Vogavík")], HS_NAME, HS, "borehole", ""),
}

# Second pass (2026-12-22)
VV = ("https://fundur.reykjavik.is/sites/default/files/agenda-items/"
      "vi._framkvaemdastjorn_um_vatnsvernd_arsskyrsla_2020_lokautg.pdf")
VV_NAME = "Framkvæmdastjórn um vatnsvernd á höfuðborgarsvæðinu, ársskýrsla 2020"
CAPITAL = "Neysluvatn á höfuðborgarsvæðinu er grunnvatn sem sótt er í lokaðar borholur."
TH = "https://www.langanesbyggd.is/static/files/documents/thorshofn_vatnsv_valkostir_samsett_2013-05-30.pdf"
TH_NAME = "Langanesbyggð, Vatnsveita Þórshafnar: valkostir um vatnsöflun (2013)"
ROWS.update({
    "1000": ("Groundwater", "medium", [(VV, "Vatnsvinnsla fer fram í Vatnsendakrikum á vegum Kópavogsbæjar og Veitna."),
                                       (VV, CAPITAL)], VV_NAME, VV,
             "Kópavogur's own boreholes at Vatnsendakrikar (192 L/s in 2019)", ""),
    "1400": ("Groundwater", "medium", [(VV, "Vatnsvinnsla fer fram í Kaldárbotnum á vegum Vatnsveitu Hafnarfjarðar"),
                                       (VV, CAPITAL)], VV_NAME, VV,
             "Vatnsveita Hafnarfjarðar's intake at Kaldárbotnar (about 185 L/s)", ""),
    "1300": ("Groundwater", "low", [(VV, CAPITAL)], VV_NAME, VV,
             "region-level: the report covers the water protection areas of six capital-area municipalities including "
             "Garðabær and states that capital-area drinking water is groundwater from closed boreholes; Garðabær's "
             "own intake is not named", ""),
    "6709": ("Groundwater", "medium", [(TH, "Vatnið er tekið úr tveimur lindum")], TH_NAME, TH,
             "Þórshöfn: two springs at the foot of Gunnólfsvíkurfjall (2013); Bakkafjörður not covered", ""),
    "2300": ("Groundwater", "low",
             [(HS, "Önnur sveitarfélög á Suðurnesjum fá afhent kalt vatn frá okkur en reka sín eigin dreifikerfi."),
              (HS, LAGAR)], HS_NAME, HS,
             "utility-level: Grindavík runs its own network with cold water delivered by HS Veitur, whose main intake is "
             "the groundwater lens at Lágar", ""),
})
YEAR = {"1000": "2020", "1400": "2020", "1300": "2020", "6709": "2013"}


def fetch(url):
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
    if url.endswith(".pdf"):
        t = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(raw)).pages)
    else:
        t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", raw.decode("utf-8", "ignore"),
                                                         flags=re.S)))
    return " ".join(t.split())


texts = {u: fetch(u) for u in {u for r in ROWS.values() for u, _ in r[2]}}
for k, r in ROWS.items():
    for u, q in r[2]:
        assert q in texts[u], (k, q)

lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
lau = lau[lau.CNTR_CODE == "IS"].rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                                                 "POP_2021": "population"})
lau["population"] = lau.population.astype(float).astype(int)
out = lau[["country", "lau_id", "municipality", "population"]].copy()
for c in COLS[4:]:
    out[c] = ""
out["status"] = "needs check"
out["notes"] = "no utility statement found yet (Kópavogur, Hafnarfjörður, Árborg, Múlaþing… run their own supplies)"
for i, r in out.iterrows():
    if r.lau_id in ROWS:
        cat, conf, quotes, name, url, note, wb = ROWS[r.lau_id]
        out.loc[i, ["found_category", "confidence", "source_name", "source_url", "year", "status", "water_body"]] = [
            cat, conf, name, url, YEAR.get(r.lau_id, "2025"), "found", wb]
        out.at[i, "evidence"] = " / ".join(f'"{q}"' for _, q in quotes)
        out.at[i, "notes"] = note
out[COLS].to_csv(SEARCH / "IS.csv", index=False)
out[["country", "lau_id", "municipality", "population"]].to_csv(HERE / "municipalities.csv", index=False)
print(len(out), "units;", (out.status == "found").sum(), "found;", out[out.status == "found"].found_category.value_counts().to_dict())
