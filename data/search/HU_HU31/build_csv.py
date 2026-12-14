#!/usr/bin/env python3
"""Write data/search/HU_HU31.csv (Northern Hungary, NUTS HU31) from the sources below.

Inputs (not committed, download them yourself):
  * VGT3 2-1-b "Felszín alatti ivóvízbázisok" (register of groundwater drinking-water bases)
    https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx
    -> the operating base of each settlement and its water-type code
       (P = parti szűrés / bank filtration, R = rétegvíz, T = talajvíz, K = karszt,
        E = egyéb hasadékos, H = egyéb, nem besorolható, Psz = parti szűrés (folyó))
  * VGT3 2-1-a "Felszíni ivóvízbázisok" (same workbook) -> the region's surface-water bases
  * ÉRV Zrt. (Északmagyarországi Regionális Vízművek) — the eleven "Szolgáltatási Üzem" pages
    (service-unit level statements) and its served-settlement list PDF:
      https://www.ervzrt.hu/cegunkrol/ellatasi-terulet/  (PDF:
      https://www.ervzrt.hu/uploads/2024/07/Az-ERV-Zrt.-altal-ellatott-telepulesek-listaja.pdf)
      unit pages: /mihalygergei-szolgaltatasi-uzem, /ozdi-szolgaltatasi-uzem,
      /csucsvizmu-szolgaltatasi-uzem, /matrai-szolgaltatasi-uzem,
      /hasznosi-szolgaltatasi-uzem, /miskolci-szolgaltatasi-uzem,
      /vizbazis-vedelem-a-lazberci-tarozonal
  * MEKH "Erőművek éjszakája" site descriptions of ÉRV works (Csúcsvízmű, Lázbérci,
    Pásztó-Hasznos, Sátoraljaújhelyi ivóvíztelep)
      https://eromuvekejszakaja.hu/erv-zrt-csucsvizmu/ , https://eromuvekejszakaja.hu/erv-lazberc/
      https://eromuvekejszakaja.hu/erv-hasznos/ ,
      https://eromuvekejszakaja.hu/erv-zrt-satoraljaujhelyi-ivoviztelep/
  * DMRV Zrt. üzletszabályzat v23, Annex 32 — the Nógrád county group of its drinking-water
    service area (drinking water, 116,600 Ft/m3), applied with DMRV's own majority statement
      https://www.dmrvzrt.hu/static/internet/download/Uzletszab_v23_MEKH_jovahagyott.pdf
      https://www.dmrvzrt.hu/hu/vizbazis-vedelem
  * Mezőkövesd municipality — "Az ország legjobb vize" (2024-03-21): the Kács and Sály karst
    bases supply the area
      https://mezokovesd.hu/hir/az-orszag-legjobb-vize-a8492

Run:  python data/search/HU_HU31/build_csv.py [path/to/2_1_melleklet_ivovizbazisok.xlsx]
"""
import re
import sys

import pandas as pd

XLSX = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/hu31/vgt3.xlsx"
HERE = "data/search/HU_HU31"
OUT = "data/search/HU_HU31.csv"

VGT3_URL = ("https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/"
            "2_1_melleklet_ivovizbazisok.xlsx")
VGT3_NAME = "VGT3 (3rd river basin management plan), Annex 2-1/b groundwater drinking-water bases"
VGT3_A_NAME = "VGT3 (3rd river basin management plan), Annex 2-1/a surface-water drinking-water bases"

ERV = "ÉRV Zrt. (Északmagyarországi Regionális Vízművek)"
ERV_LIST_URL = ("https://www.ervzrt.hu/uploads/2024/07/"
                "Az-ERV-Zrt.-altal-ellatott-telepulesek-listaja.pdf")
ERV_U = {
    "mihalygerge": "https://www.ervzrt.hu/mihalygergei-szolgaltatasi-uzem",
    "ozd": "https://www.ervzrt.hu/ozdi-szolgaltatasi-uzem",
    "csucs": "https://www.ervzrt.hu/csucsvizmu-szolgaltatasi-uzem",
    "matra": "https://www.ervzrt.hu/matrai-szolgaltatasi-uzem",
    "hasznos": "https://www.ervzrt.hu/hasznosi-szolgaltatasi-uzem",
    "salgotarjan": "https://www.ervzrt.hu/salgotarjani-szolgaltatasi-uzem",
    "miskolc": "https://www.ervzrt.hu/miskolci-szolgaltatasi-uzem",
    "kazincbarcika": "https://www.ervzrt.hu/kazincbarcikai-szolgaltatasi-uzem-2",
    "lazberc": "https://www.ervzrt.hu/vizbazis-vedelem-a-lazberci-tarozonal",
}
EJSZ_CSUCS = "https://eromuvekejszakaja.hu/erv-zrt-csucsvizmu/"
EJSZ_LAZBERC = "https://eromuvekejszakaja.hu/erv-lazberc/"
EJSZ_HASZNOS = "https://eromuvekejszakaja.hu/erv-hasznos/"
EJSZ_SATOR = "https://eromuvekejszakaja.hu/erv-zrt-satoraljaujhelyi-ivoviztelep/"
DMRV_URL = "https://www.dmrvzrt.hu/static/internet/download/Uzletszab_v23_MEKH_jovahagyott.pdf"
DMRV_PROT_URL = "https://www.dmrvzrt.hu/hu/vizbazis-vedelem"
MEZOKOVESD_URL = "https://mezokovesd.hu/hir/az-orzág-legjobb-vize-a8492".replace(
    "az-orzág", "az-orszag")

TYPE_EN = {
    "P": "parti szűrés / bank filtration",
    "R": "rétegvíz / confined (deep) groundwater",
    "T": "talajvíz / shallow groundwater",
    "K": "karsztvíz / karst water",
    "E": "egyéb, hasadékos / other fissured rock",
    "H": "egyéb, nem besorolható / other, not classifiable",
    "Psz": "parti szűrés (folyó) / river-bank filtration",
}
TYPE_CAT = {"P": "Bank filtration", "Psz": "Bank filtration", "R": "Groundwater",
            "T": "Groundwater", "K": "Groundwater", "E": "Groundwater"}

# --- VGT3 2-1-a: the operating surface-water drinking-water bases of the region ------------
SURFACE_BASE = {
    "Bánhorváti": ("Lázbérci víztározó (Bán-patak felső, 10+300 fkm)", 13700),
    "Bátonyterenye": ("Zagyva-patak (151+463 fkm)", 1000),
    "Borsodszirák": ("Bódva (5+300 fkm)", 14040),
    "Gyöngyössolymos": ("Csórréti víztározó (Gyöngyös-patak felső, 41+700 fkm)", 1452),
    "Litke": ("Komravölgyi-tározó (Komra-patak, 1+094 fkm)", 7945),
    "Nógrádszakál": ("Ipoly, bal part (Ráróspuszta, 125+260 fkm)", 16.2),
    "Parád": ("Köszörűvölgyi-víztározó (Parádi-Tarna, Köszörű-patak, 0+370 fkm)", 1370),
    "Pásztó": ("Hasznosi tározó (Kövicses-patak felső, 8+200 fkm)", 5753),
    "Szilvásvárad": ("Szalajka-patak (4+295 fkm)", 4320),
}
# Gyöngyös's registered surface base (Csatorna-patak) is `üzemen kívüli`, so it is not used.

# --- settlements whose supply is described by a settlement-level statement ----------------
# (name -> dict with the row values; see the quotes in the function below)
EXPLICIT = {
    "Ózd": dict(cat="Surface water", conf="low", src=ERV, url=ERV_U["lazberc"], year="undated",
                wb="Lázbérci víztározó (Bán-patak felső)",
                ev=("\"A Lázbérci tározó ... Ózd és Kazincbarcika városok, a régió települései, "
                    "valamint igény szerint a Hevesi Regionális Vízmű rendszerek egészséges "
                    "ivóvízzel való ellátását biztosítja\" (the Lázbérci reservoir supplies the "
                    "towns of Ózd and Kazincbarcika, the region's settlements and, on demand, the "
                    "Heves regional waterworks systems); the treatment plant at Bánhorváti-"
                    "Lázbérc serves \"nagyobb városok Kazincbarcika, Ózd és a kapcsolódó "
                    "települések\", close to 150,000 consumers. The VGT3 register has no base at "
                    "all for Ózd."),
                note=("settlement-level: the operator names Ózd as supplied from the Lázbérci "
                      "surface reservoir. Plant description: " + EJSZ_LAZBERC)),
    "Kazincbarcika": dict(cat="Surface water", conf="low", src=ERV, url=ERV_U["lazberc"],
                          year="undated", wb="Lázbérci víztározó (Bán-patak felső)",
                          ev=("\"A Lázbérci tározó ... Ózd és Kazincbarcika városok ... "
                              "egészséges ivóvízzel való ellátását biztosítja\" (the Lázbérci "
                              "reservoir supplies the towns of Ózd and Kazincbarcika); the "
                              "Kazincbarcikai Szolgáltatási Üzem lists \"Lázbérci víztározó és "
                              "Víztisztító Telep\" first among the surface bases that supply its "
                              "area. The VGT3 register lists only a closed base here "
                              "(Kazincbarcika II. Telep, üzemen kívül, type T)."),
                          note=("settlement-level: the operator names the town as supplied from "
                                "the Lázbérci reservoir; the unit also runs the Bódva (Borsod-"
                                "sziráki) plant, the Szalajka plant and karst and deep wells, so "
                                "no per-settlement share exists. Unit page: "
                                + ERV_U["kazincbarcika"])),
    "Sárospatak": dict(cat="Groundwater", conf="low", src=ERV, url=EJSZ_SATOR, year="undated",
                       wb="", ev=("The operator describes its Sátoraljaújhely northern well "
                                  "field: \"Régen a Ronyva akkori medre ezen a helyen ment "
                                  "keresztül, és a Ronyva kavicsteraszain 20-40 méteres kutakat "
                                  "fúrtak\" (boreholes 20-40 m deep in the Ronyva's gravel "
                                  "terrace) and \"Az északi vízbázisról látjuk el Sátoraljaújhely, "
                                  "Sárospatak városokat és a környező településeket\" (from the "
                                  "northern base we supply the towns of Sátoraljaújhely and "
                                  "Sárospatak and the surrounding settlements)."),
                       note=("settlement-level statement by the operator. Wells/boreholes count "
                             "as Groundwater; the page does not call the field bank filtration, "
                             "so it is not typed as such. Sárospatak has no base of its own in "
                             "the VGT3 register.")),
    "Mezőkövesd": dict(cat="Groundwater", conf="low", src=ERV, url=MEZOKOVESD_URL, year="2024",
                       wb="", ev=("ÉRV Zrt.'s technology and environment manager, speaking about "
                                  "the Kács and Sály bases: \"Mind a két vízbázist az ÉRV Zrt. "
                                  "üzemelteti... a karsztos vízbázisok számomra a legfinomabb "
                                  "vizek\" (both bases are operated by ÉRV; the karst bases); "
                                  "\"a két vízművet az 1970-es években építették meg, azóta "
                                  "látják el a térségben élő lakosságot ... összesen mintegy 40 "
                                  "ezer lakos fogyasztja ezt a vizet\" (the two works have supplied "
                                  "the area's population since the 1970s, about 40,000 people)."),
                       note=("utility-level: the operator states that the area's supply rests on "
                             "the Kács and Sály karst bases and names both as karst; the "
                             "municipality published the talk, but the text does not list the "
                             "settlements one by one. Mezőkövesd has no base of its own in the "
                             "VGT3 register. The town is in ÉRV's Dél-borsodi service unit.")),
    "Salgótarján": dict(cat="Surface water", conf="low", src=ERV, url=ERV_U["hasznos"],
                        year="undated", wb="Hasznosi tározó (Kövicses-patak felső)",
                        ev=("\"A Hasznosi tározó az 1980-as évek közepén létesült Salgótarján "
                            "déli irányú megtáplálására, valamint a tó és a megyeszékhely közötti "
                            "települések ellátására\" (the Hasznosi reservoir was built in the "
                            "mid-1980s to feed Salgótarján from the south and to supply the "
                            "settlements between the lake and the county seat); the Salgótarjáni "
                            "Szolgáltatási Üzem says its area is supplied \"elsősorban két "
                            "felszíni víztározóból származó vízzel (Komravölgyi tározó, Hasznosi "
                            "tározó) és több felszín alatti vízbázis\" (primarily with water from "
                            "two surface reservoirs and several groundwater bases)."),
                        note=("The register lists only three small bases at Salgótarján (296 + "
                              "15.1 + 28.8 m3/day of protected production, types T and R), far "
                              "below a city's demand, and the operator states that the Hasznosi "
                              "reservoir was built to supply the town. The unit also runs "
                              "several well bases, so no per-settlement share exists.")),
}

# bases whose own name lists another settlement (the register files the base under the first
# settlement); name -> (base settlement, base-name substring)
BASE_NAME_LINK = {
    "Csincse": ("Vatta", "Vatta-Csincse"),
    "Domoszló": ("Kisnána", "Domoszló-Kisnána"),
    "Erdőkövesd": ("Váraszó", "Váraszó-Erdőkövesd"),
    "Golop": ("Tállya", "Golop, körzeti"),
    "Hejőkürt": ("Tiszatarján", "Tiszatarján-Hejőkürt"),
    "Hidasnémeti": ("Tornyosnémeti", "Hidasnémeti vízmű"),
    "Jósvafő": ("Aggtelek", "Jósvafő vm."),
    "Lőrinci": ("Heréd", "Lőrinci térségi"),
    "Nagyhuta": ("Kishuta", "Kishuta-Nagyhuta"),
    "Patak": ("Dejtár", "Dejtár-Patak"),
    "Poroszló": ("Sarud", "Sarud-Tnána-Poroszló"),
    "Taktaszada": ("Taktaharkány", "Taktaharkány-Taktaszada"),
}

# --- ÉRV service units: settlements and the unit's own statement of its sources -------------
# The settlement lists are the unit pages' own "Ellátott települések" tables and ÉRV's served-
# settlement list (settlement -> service unit). Settlement parts (e.g. "Sátoraljaújhely ...") are
# reduced to the LAU unit.
MIHALYGERGE = [  # page 73, table column "Ivívó-szolgáltatás X"
    "Egyházasgerge", "Endrefalva", "Etes", "Hollókő", "Ipolytarnóc", "Karancsalja",
    "Karancsberény", "Karancskeszi", "Karancslapujtő", "Karancsság", "Kisbárkány",
    "Kishartyán", "Litke", "Lucfalva", "Ludányhalászi", "Magyargéc", "Márkháza",
    "Mihálygerge", "Nagybárkány", "Nagykeresztúr", "Nagylóc", "Nógrádmegyer",
    "Nógrádsipek", "Nógrádszakál", "Piliny", "Rimóc", "Ságújfalu", "Sámsonháza",
    "Sóshartyán", "Szalmatercs", "Szécsény", "Szécsényfelfalu", "Varsány",
]
OZDI = ["Arló", "Borsodnádasd", "Borsodszentgyörgy", "Bükkmogyorósd", "Csernely",
        "Csokvaomány", "Domaháza", "Hangony", "Járdánháza", "Kissikátor", "Lénárddaróc",
        "Ózd"]
MISKOLC_HANDED = ["Mályi", "Nyékládháza", "Kistokaj", "Bükkszentkereszt", "Répáshuta"]
SAJOECSEG = ["Sajóecseg", "Sajóbábony", "Boldva", "Sajókeresztúr", "Szirmabesenyő"]
MATRAI = ["Abasár", "Bodony", "Bükkszék", "Bükkszenterzsébet", "Erdőkövesd", "Halmajugra",
          "Istenmezeje", "Ivád", "Kisfüzes", "Markaz", "Mátraballa", "Mátraderecske",
          "Mátraszentimre", "Parád", "Parádsasvár", "Pétervására", "Recsk", "Sirok",
          "Szajla", "Szentdomonkos", "Tarnalelesz", "Tarnaszentmária", "Terpes", "Váraszó",
          "Verpelét"]
# the Mátrai page names these as having their own sources instead of the two reservoirs
MATRAI_OWN = {
    "Parádsasvár": ("Groundwater", "the unit's spring catchment \"Parádsasvár: A források "
                                   "vízgyűjtő területe ... Források nevei: Erzsi, Andor, "
                                   "Zoltán, Sándor, Ágnes, Zsó\""),
    "Ivád": ("Groundwater", "\"Ivád: A forrás vízgyűjtő területe a Tópatak völgye\""),
    "Verpelét": ("Groundwater", "\"Felszín alatti vizek: Verpelét, Tarnaszentmária és Váraszó "
                                "települések területén különböző talpmélységű kutakból származó "
                                "vizek kerülnek ivóvíz célú hasznosításra\""),
    "Tarnaszentmária": ("Groundwater", "\"Felszín alatti vizek: Verpelét, Tarnaszentmária és "
                                       "Váraszó települések területén különböző talpmélységű "
                                       "kutakból származó vizek kerülnek ivóvíz célú "
                                       "hasznosításra\""),
    "Váraszó": ("Groundwater", "\"Felszín alatti vizek: Verpelét, Tarnaszentmária és Váraszó "
                               "települések területén különböző talpmélységű kutakból származó "
                               "vizek kerülnek ivóvíz célú hasznosításra\""),
}
HASZNOSI = ["Tar", "Pásztó", "Mátraszőlős", "Szurdokpüspöki", "Jobbágyi", "Szarvasgede",
            "Kisbágyon", "Csécse", "Ecseg", "Kozárd", "Buják", "Cserhátszentiván",
            "Alsótold", "Felsőtold", "Garáb", "Bér", "Szirák", "Egyházasdengeleg", "Palotás",
            "Héhalom", "Erdőkürt", "Erdőtarcsa", "Kálló", "Bokor", "Kutasó"]
CSÚCSVÍZMŰ = [  # ÉRV served-settlement list, service unit "CSÚCSVÍZMŰ SZÜ"
    "Alsóvadász", "Arnót", "Aszaló", "Belegrád", "Berzék", "Boldva", "Bőcs", "Csobád",
    "Felsőzsolca", "Gesztely", "Girincs", "Hernádkak", "Hernádnémeti",
    "Hernádszentandrás", "Homrogd", "Ináncs", "Kesznyéten", "Kiscsécs", "Köröm", "Muhi",
    "Onga", "Ónod", "Sajóbábony", "Sajóecseg", "Sajóhidvég", "Sajókeresztúr", "Sajólád",
    "Sajópetri", "Sajópálfala", "Sajósenye", "Sajóvámos", "Szikszó", "Szirmabesenyő",
    "Újharangod",
]
# DMRV Zrt. üzletszabályzat v23, Annex 32 — the Nógrád county group of its drinking-water
# service area (116,600 Ft/m3). Applied with DMRV's majority statement, utility-level.
DMRV_NOGRAD = [
    "Alsópetény", "Balassagyarmat", "Bánk", "Becske", "Bercel", "Berkenye", "Borsosberény",
    "Cserháthaláp", "Cserhátsurány", "Csesztve", "Csitár", "Debercsény", "Dejtár",
    "Diósjenő", "Drégelypalánk", "Érsekvadkert", "Felsőpetény", "Galgaguta", "Herencsény",
    "Hont", "Horpács", "Hugyag", "Iliny", "Ipolyszög", "Ipolyvece", "Keszeg", "Kétbodony",
    "Kisecset", "Legénd", "Magyarnándor", "Mohora", "Nagyoroszi", "Nézsa", "Nógrád",
    "Nógrádkövesd", "Nógrádmarcal", "Nógrádsáp", "Nőtincs", "Őrhalom", "Ősagárd", "Patak",
    "Patvarc", "Pusztaberki", "Rétság", "Romhány", "Szanda", "Szátok", "Szécsénke", "Szente",
    "Szügy", "Terény", "Tereske", "Tolmács", "Vanyarc",
]
DMRV_STATEMENT = ("Víztermelésünk jelentősebb hányada a Duna jobb- és bal partján található "
                  "partiszűrésű vízbázisokról, kisebb része karsztvíz-, rétegvíz- és "
                  "talajvízbázisokról történik.")
DMRV_STATEMENT_EN = ("the larger part of our water production comes from the bank-filtered "
                     "bases on the right and left banks of the Danube, a smaller part from "
                     "karst, confined (deep) and shallow groundwater bases")

# settlements where the operator and the municipality were checked and nothing usable was found
CHECKED_NOTHING = {
    "Szerencs": ("the town's website front page was opened and carries no statement about the "
                 "origin of the drinking water; the VGT3 register lists only a reserve base "
                 "(Szerencs, körzeti vízmű, tartalék, type R), and a reserve base is not a "
                 "source",
                 "https://szerencs.hu/", "Szerencs Város Önkormányzata"),
    "Edelény": ("the town's website front page was opened and carries no statement about the "
                "origin of the drinking water; the VGT3 register lists only a reserve base "
                "(Edelény Városi vm., tartalék, type T)",
                "https://edeleny.hu/", "Edelény Város Önkormányzata"),
    "Putnok": ("the town's website front page was opened and carries no statement about the "
               "origin of the drinking water (it publishes a notice on household wells only); "
               "the VGT3 register has no row for the town",
               "https://putnok.hu/", "Putnok Város Önkormányzata"),
}


def row_base(name, lau, pop):
    return dict(country="HU", lau_id=lau, municipality=name, population=pop,
                current_category="", current_value_type="", found_category="",
                confidence="", evidence="", source_name="", source_url="", year="",
                status="no source found", notes="", water_body="", water_body_lat="",
                water_body_lon="")


def main():
    m = pd.read_csv(f"{HERE}/municipalities.csv", dtype={"LAU_ID": str})

    b = pd.read_excel(XLSX, sheet_name="2-1-b FAV vízbázisok", header=1)
    b.columns = [c.strip() for c in b.columns]

    def codes(t):
        """Water-type codes of the register's type field (the first token; later tokens are
        capacity and vulnerability codes such as Q3, Iv7, Fm4)."""
        first = str(t).strip().split()[0] if str(t).strip() else ""
        return [c for c in re.split(r"[+,]", first) if c in TYPE_CAT]

    b["codes"] = b["Vízbázis típuskódja"].map(codes)
    b["prod"] = pd.to_numeric(b["Vízbázis védendő termelése (m3/nap)"], errors="coerce")
    a = pd.read_excel(XLSX, sheet_name="2-1-a FEV vízbázisok", header=1)
    a.columns = [c.strip() for c in a.columns]
    a = a[a["Vízbázis státusza"].astype(str).str.startswith("üzemelő", na=False)]
    surf_prod = {r["Település"]: float(r["Vízbázis védendő termelése (m3/nap)"])
                 for _, r in a.iterrows()}

    names = set(m.LAU_NAME)
    b = b[b["Település"].isin(names)]
    op = b[b["Vízbázis státusza"].astype(str).str.startswith("üzemelő", na=False)]

    units = {}
    for lst, key in ((MIHALYGERGE, "mihalygerge"), (OZDI, "ozd"), (MISKOLC_HANDED, "miskolc"),
                     (SAJOECSEG, "sajoecseg"), (MATRAI, "matra"), (HASZNOSI, "hasznos"),
                     (CSÚCSVÍZMŰ, "csucs"), (DMRV_NOGRAD, "dmrv")):
        for n in lst:
            units.setdefault(n, []).append(key)
    # the five Sajóecsegi works settlements are part of the Csúcsvízmű unit; their own
    # statement (Bódva water) is more specific, so it wins.
    PRIORITY = {"sajoecseg": 0, "mihalygerge": 1, "ozd": 1, "miskolc": 1, "matra": 1,
                "hasznos": 1, "csucs": 2, "dmrv": 3}
    for n, v in units.items():
        v.sort(key=lambda k: PRIORITY[k])
    clash = {n: v for n, v in units.items() if len(v) > 1
             and set(v) != {"csucs", "sajoecseg"}}
    assert not clash, clash

    rows = []
    for _, r in m.iterrows():
        name, lau, pop = r.LAU_NAME, r.LAU_ID, (int(r.POP_2021) if pd.notna(r.POP_2021) else "")
        row = row_base(name, lau, pop)
        own = op[op["Település"] == name]
        types = [c for cs in own["codes"] for c in cs]
        kinds = set(TYPE_CAT[t] for t in types)
        unit = units.get(name, [None])[0]

        # 1. the register
        if len(kinds) == 1 and name not in ("Salgótarján",) and name in SURFACE_BASE:
            # both an operating groundwater base and an operating surface-water base are
            # registered at the settlement: the register's protected production decides which
            # is the main one (only Pásztó and Bátonyterenye).
            wb, sp = SURFACE_BASE[name]
            gp = own["prod"].max()
            t = types[0]
            if sp > gp:
                row.update(status="found", found_category="Surface water", confidence="low",
                           evidence=(f"The VGT3 register lists two operating bases at {name}: "
                                     f"the surface-water base '{wb}' with protected production "
                                     f"{sp:,.0f} m3/day (sheet 2-1/a), and the settlement's "
                                     f"groundwater base "
                                     f"'{own['Vízbázis név'].iloc[0]}' with {gp:,.0f} m3/day, "
                                     f"water-type code {t} ({TYPE_EN[t]}) (sheet 2-1/b). The "
                                     f"surface base is the larger of the two; the operator also "
                                     f"states that the Hasznosi works supplies the settlements "
                                     f"'Galyatetőtől Pásztó környékéig'."),
                           source_name=VGT3_A_NAME, source_url=VGT3_URL, year="2022",
                           water_body=wb,
                           notes=("low confidence: the register gives protected production, not "
                                  "delivered volume; the surface base is 8x the settlement's "
                                  "groundwater base, and no share is published. The works "
                                  "description is " + EJSZ_HASZNOS))
            else:
                row.update(status="found", found_category=TYPE_CAT[t], confidence="medium",
                           evidence=(f"The VGT3 register lists two operating bases at {name}: "
                                     f"the groundwater base "
                                     f"'{own['Vízbázis név'].iloc[0]}' with water-type code {t} "
                                     f"({TYPE_EN[t]}) and {gp:,.0f} m3/day of protected production "
                                     f"(sheet 2-1/b), and the smaller surface-water base '{wb}' "
                                     f"with {sp:,.0f} m3/day (sheet 2-1/a). The groundwater base "
                                     f"is the larger of the two."),
                           source_name=VGT3_NAME, source_url=VGT3_URL, year="2022",
                           notes=("region-wide: VGT3 2-1/b ivóvízbázisok; category from the "
                                  "register's vízadó típusa code. A surface-water base is also "
                                  "registered here (" + wb + ", " + f"{sp:,.0f}"
                                  + " m3/day), but it is the smaller of the two."))
        elif len(kinds) == 1 and name not in ("Salgótarján",):
            t = types[0]
            bases = "; ".join(own["Vízbázis név"].astype(str).tolist()[:3])
            more = "" if len(own) <= 3 else f" (+{len(own) - 3} more)"
            prods = " and ".join(f"{p:,.0f}" for p in own["prod"].dropna())
            row.update(status="found", found_category=TYPE_CAT[t], confidence="medium",
                       evidence=(f"The VGT3 register of drinking-water bases lists "
                                 f"{len(own)} operating base{'s' if len(own) > 1 else ''} for "
                                 f"{name} — {bases}{more} — with water-type code "
                                 f"{'/'.join(sorted(set(types)))} "
                                 f"({', '.join(TYPE_EN[x] for x in sorted(set(types)))}); "
                                 f"protected production: {prods} m3/day. No operating base of "
                                 f"another water type is listed at the settlement."),
                       source_name=VGT3_NAME, source_url=VGT3_URL, year="2022",
                       notes=("region-wide: VGT3 2-1/b ivóvízbázisok; category read from the "
                              "register's vízadó típusa code; base-level register of the "
                              "supply's wells, not metered delivery."))
        # 2. a registered surface-water base at the settlement
        elif name in SURFACE_BASE and name not in EXPLICIT:
            wb, prod = SURFACE_BASE[name]
            row.update(status="found", found_category="Surface water", confidence="medium",
                       evidence=(f"The VGT3 register's surface-water sheet lists one operating "
                                 f"drinking-water base at {name}: '{wb}', protected production "
                                 f"{prod:,.0f} m3/day, treatment category "
                                 f"{a.loc[a['Település'] == name, 'Kezelési kategória'].iloc[0]}."),
                       source_name=VGT3_A_NAME, source_url=VGT3_URL, year="2022",
                       water_body=wb,
                       notes=("region-wide: VGT3 2-1/a felszíni ivóvízbázisok; the register "
                              "gives the intake and the water body but publishes no coordinates. "
                              "No operating base of another water type is registered at the "
                              "settlement."))
        # 3. settlements with a settlement-level statement
        elif name in EXPLICIT:
            e = EXPLICIT[name]
            row.update(status="found", found_category=e["cat"], confidence=e["conf"],
                       evidence=e["ev"], source_name=e["src"], source_url=e["url"],
                       year=e["year"], notes=e["note"], water_body=e["wb"])
        # 4. a base whose own name lists the settlement
        elif name in BASE_NAME_LINK:
            bs, frag = BASE_NAME_LINK[name]
            src = op[(op["Település"] == bs)
                     & op["Vízbázis név"].astype(str).str.contains(frag, regex=False)]
            t = src["codes"].iloc[0][0]
            prod = src["prod"].iloc[0]
            row.update(status="found", found_category=TYPE_CAT[t], confidence="low",
                       evidence=(f"{name} has no base of its own in the VGT3 register, but the "
                                 f"register lists one operating base at {bs} whose own name "
                                 f"includes {name} — '{src['Vízbázis név'].iloc[0]}' — with "
                                 f"water-type code {t} ({TYPE_EN[t]}) and protected production "
                                 f"{prod:,.0f} m3/day."),
                       source_name=VGT3_NAME, source_url=VGT3_URL, year="2022",
                       notes=(f"low confidence: the register files the base under {bs} and "
                              f"gives no settlement-level delivery, but the base's own name "
                              f"lists {name}."))
        # 5. ÉRV service-unit rules
        elif unit == "mihalygerge":
            row.update(status="found", found_category="Surface water", confidence="low",
                       evidence=("The Mihálygergei Szolgáltatási Üzem states: \"Ráróspusztai "
                                 "vízkivételi átemelő szivattyúival juttatjuk el a nyersvizet az "
                                 "Ipoly folyóból a Komravölgyi tározóba ... gravitációsan jut el "
                                 "a nyersvíz a Mihálygergei tisztítóműbe\" and that after "
                                 "treatment it supplies Szécsény, the Szécsény district, the "
                                 "Dobrodavölgy and Ménesvölgy settlements and part of "
                                 "Salgótarján; " + name + " is in the unit's drinking-water "
                                 "table."),
                       source_name=ERV, source_url=ERV_U["mihalygerge"], year="undated",
                       water_body="Ipoly (Ráróspuszta intake); Komravölgyi-tározó",
                       notes=("utility-level: the settlement is in the unit's own drinking-water "
                              "settlement table and the unit's raw water comes from the Ipoly "
                              "through the Komravölgyi reservoir; no per-settlement volume is "
                              "published. The unit has 28 settlements and 58,800 consumers."))
        elif unit == "ozd":
            row.update(status="found", found_category="Surface water", confidence="low",
                       evidence=("The Ózdi Szolgáltatási Üzem names " + name + " in its "
                                 "drinking-water settlement list, and ÉRV states that \"a "
                                 "Lázbérci tározó ... Ózd és Kazincbarcika városok, a régió "
                                 "települései ... egészséges ivóvízzel való ellátását "
                                 "biztosítja\" (the Lázbérci reservoir supplies Ózd and "
                                 "Kazincbarcika and the region's settlements)."),
                       source_name=ERV, source_url=ERV_U["lazberc"], year="undated",
                       water_body="Lázbérci víztározó (Bán-patak felső)",
                       notes=("utility-level: ÉRV names the Lázbérci surface reservoir as the "
                              "supply of the Ózdi unit's area (\"a kapcsolódó települések\", "
                              "close to 150,000 consumers); the settlement list is the Ózdi "
                              "Szolgáltatási Üzem's. No per-settlement share."))
        elif unit == "sajoecseg":
            row.update(status="found", found_category="Surface water", confidence="low",
                       evidence=("The Csúcsvízmű Szolgáltatási Üzem states: \"A Sajóecsegi "
                                 "Regionális Vízmű a Borsodsziráki Vízműben termelt ivóvizet "
                                 "juttatja el a környező öt településhez\", and the VGT3 "
                                 "surface-water register lists the Borsodsziráki plant's base as "
                                 "'Bódva (5+300 fkm)'. " + name + " is one of the five "
                                 "settlements of the Sajóecsegi regional works."),
                       source_name=ERV, source_url=ERV_U["csucs"], year="undated",
                       water_body="Bódva (5+300 fkm)",
                       notes=("utility-level: the operator names the five settlements the "
                              "Sajóecsegi regional works supplies with water produced at the "
                              "Borsodsziráki plant, whose registered base is the Bódva. Water "
                              "body from VGT3 2-1/a: " + VGT3_URL))
        elif unit == "csucs":
            row.update(status="found", found_category="Groundwater", confidence="low",
                       evidence=("The operator states of the Csúcsvízmű: \"A Csúcsvízmű vízbázisa "
                                 "a Sajó és a Hernád összefolyásától északra található "
                                 "(Hernádkak, Hernádnémeti települések közelében). A termelő "
                                 "kutak a Hernád folyó kavicsteraszára települtek, a folyótól "
                                 "150-1000 m távolságra\" (the production wells stand on the "
                                 "Hernád's gravel terrace), and \"Jelenleg 21 település ... "
                                 "számára biztosítja az ivóvizet\". " + name + " is in the "
                                 "unit's drinking-water settlement list."),
                       source_name=ERV, source_url=EJSZ_CSUCS, year="undated",
                       notes=("utility-level: wells on the Hernád's gravel terrace count as "
                              "Groundwater; the operator does not call the field bank "
                              "filtration, so it is not typed as such. Unit list: "
                              + ERV_LIST_URL))
        elif unit == "miskolc":
            row.update(status="found", found_category="Groundwater", confidence="low",
                       evidence=("The Miskolci Üzemmérnökség states that \"Miskolc város "
                                 "vízellátása elsősorban a Bükk hegység karsztvizeire épül\", "
                                 "and lists among its tasks \"a Mályi – Nyékládháza – Kistokaj, "
                                 "illetve Bükkszentkereszt – Répáshuta felé történő "
                                 "ivóvízátadás\" (drinking-water transfer towards Mályi–"
                                 "Nyékládháza–Kistokaj and Bükkszentkereszt–Répáshuta)."),
                       source_name=ERV, source_url=ERV_U["miskolc"], year="undated",
                       notes=("utility-level: the town receives water handed over from "
                              "Miskolc's karst system; no per-settlement volume."))
        elif unit == "matra" and name in MATRAI_OWN:
            cat, q = MATRAI_OWN[name]
            row.update(status="found", found_category=cat, confidence="medium",
                       evidence=("The Mátrai Szolgáltatási Üzem's water-supply section names "
                                 f"{name}'s own source: {q}."),
                       source_name=ERV, source_url=ERV_U["matra"], year="undated",
                       notes=("settlement-level: the operator names the settlement's own "
                              "springs/wells. Springs and wells count as Groundwater."))
        elif unit == "matra":
            row.update(status="found", found_category="Surface water", confidence="low",
                       evidence=("The Mátrai Szolgáltatási Üzem states that it operates \"2 db "
                                 "felszíni víztározót\" for the water supply of the lower and "
                                 "upper Mátra settlements — the Csórréti reservoir (\"a Mátrában "
                                 "lévő települések ... ivóvíz-minőségű vízszükségletének "
                                 "biztosítása\") and the Köszörűvölgyi reservoir (\"a Mátra "
                                 "északi oldalán lévő települések\") — and names only "
                                 "Parádsasvár, Ivád, Verpelét, Tarnaszentmária and Váraszó as "
                                 "having their own springs or wells. " + name + " is in the "
                                 "unit's settlement list."),
                       source_name=ERV, source_url=ERV_U["matra"], year="undated",
                       water_body="Csórréti víztározó; Köszörűvölgyi víztározó",
                       notes=("utility-level: the unit's supply rests on its two surface "
                              "reservoirs, and the settlements with their own springs or wells "
                              "are excluded by name; no per-settlement volume is published."))
        elif unit == "hasznos":
            row.update(status="found", found_category="Surface water", confidence="low",
                       evidence=("ÉRV states of the Hasznosi works: \"A Hasznosi Vízmű a Hasznosi "
                                 "Víztározó vizéből állít elő ivóvizet és azzal látja el a "
                                 "környék településeit Galyatetőtől Pásztó környékéig\" (the "
                                 "Hasznosi works produces drinking water from the Hasznosi "
                                 "reservoir and supplies the area's settlements with it, from "
                                 "Galyatető to the Pásztó area); " + name + " is in the "
                                 "Hasznosi Szolgáltatási Üzem's drinking-water table."),
                       source_name=ERV, source_url=EJSZ_HASZNOS, year="undated",
                       water_body="Hasznosi tározó (Kövicses-patak felső)",
                       notes=("utility-level: the operator states that the reservoir's water "
                              "supplies the settlements of the area; the unit also runs the "
                              "Pásztó, Szirák and Szurdokpüspöki wells, so no per-settlement "
                              "share exists (settlements with their own registered base are "
                              "typed from the register instead). Unit list: "
                              + ERV_U["hasznos"]))
        elif unit == "dmrv":
            row.update(status="found", found_category="Bank filtration", confidence="low",
                       evidence=("DMRV Zrt. states for its whole service area: \""
                                 + DMRV_STATEMENT + "\" — " + DMRV_STATEMENT_EN + ". " + name
                                 + " is in the Nógrád county group of DMRV's drinking-water "
                                 "service area (üzletszabályzat v23, Annex 32)."),
                       source_name="DMRV Duna Menti Regionális Vízmű Zrt.",
                       source_url=DMRV_PROT_URL, year="undated",
                       notes=("utility-level: the operator's company-wide majority statement "
                              "applied to a settlement it names as served; no county- or "
                              "settlement-level split is published (DMRV took the Nyugat-Nógrád "
                              "area over in 2011). Annex 32: " + DMRV_URL))
        else:
            if name in CHECKED_NOTHING:
                what, url, src = CHECKED_NOTHING[name]
                row.update(status="no source found", evidence=f"Checked: {what}.",
                           source_name=src, source_url=url, year="undated",
                           notes="checked, nothing usable found; not searched further (time box)")
            else:
                row.update(status="no source found",
                           notes="not searched (time box)")
        rows.append(row)

    out = pd.DataFrame(rows)[[
        "country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence", "source_name",
        "source_url", "year", "status", "notes", "water_body", "water_body_lat",
        "water_body_lon"]]
    out.to_csv(OUT, index=False)

    f = out[out.status == "found"]
    print(f"rows: {len(out)}  found: {len(f)}  needs check: "
          f"{(out.status == 'needs check').sum()}  none: {(out.status == 'no source found').sum()}")
    print(f"population with a value: {int(out.loc[out.status == 'found', 'population'].sum()):,}"
          f" of {int(out.population.sum()):,} "
          f"({out.loc[out.status == 'found', 'population'].sum() / out.population.sum() * 100:.1f}%)")
    print("categories:", f.found_category.value_counts().to_dict())
    print("confidence:", f.confidence.value_counts().to_dict())
    print("region-wide rows:", out.notes.astype(str).str.startswith("region-wide").sum())
    print("utility-level rows:", out.notes.astype(str).str.contains("utility-level").sum())
    print("largest 20 without a value:",
          out[out.status == "no source found"].nlargest(20, "population")[
              ["LAU_NAME" if "LAU_NAME" in out else "municipality", "population"]]
          .to_dict("records"))


if __name__ == "__main__":
    main()
