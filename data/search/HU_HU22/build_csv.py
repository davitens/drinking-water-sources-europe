#!/usr/bin/env python3
"""Write data/search/HU_HU22.csv (Western Transdanubia, NUTS HU22) from the sources below.

Inputs (not committed, download them yourself):
  * VGT3 2-1/b "Felszín alatti ivóvízbázisok" (register of groundwater drinking-water bases)
    https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx
    -> the operating base of each settlement and its water-type code
       (P/Psz = parti szűrés / bank filtration, R = rétegvíz, T = talajvíz,
        K = karszt, E = egyéb hasadékos)
    sheet 2-1/e links each base to the surface-water body of its protection zone.
  * Zalavíz Zrt. — Ellátási terület (162 served settlements) + Ivóvíz szolgáltatás
    https://www.zalaviz.hu/index.php/rolunk/ellatasi_terulet
    https://www.zalaviz.hu/index.php/rolunk/ivoviz-szolgaltatas
  * Vasivíz Zrt. — Vízellátás (statement) + the settlement-selector API (215 served settlements)
    https://www.vasiviz.hu/hu/szolgáltatások/vízellátás
    https://oufi.vasiviz.hu/api/ufi/telepules/list
  * Délzalai Víz- és Csatornamű Zrt. (DZVIZ) — Cégkrónika + vízmű book (Mura base names the
    settlements) https://dzviz.hu/cegunkrol/cegunkrol_cegkronika
    https://dzviz.hu/letoltesek/vizmu-konyv-no-copy.pdf
  * Pannon-Víz Zrt. — Vízbázisvédelem + Szőgyei vízmű (statements)
    https://pannon-viz.hu/miert-fontos-a-vizbazisok-vedelme
    https://pannon-viz.hu/tarsasagunkrol/telephelyek/gyori-uzemmernokseg/szogyei-vizmu/
  * AQUA Szolgáltató Kft. — Ivóvíz-szolgáltatás (per-plant settlement lists)
    https://aquakft.hu/szolgaltatasok/ivoviz-szolgaltatas/
  * Soproni Vízmű Zrt. — Ivóvízellátás (served systems + settlements)
    https://www.sopronivizmu.hu/szolgaltatas/ivóvízellátás
  * Győr-Moson-Sopron Vármegyei Kormányhivatal — ivóvízellátó rendszerek listája (the join:
    system -> operator + served settlements)
    https://mail.kormanyhivatalok.hu/sites/default/files/dokumentumtar/gyor-moson-sopron/
    ivovizellato-rendszerek_vbt_gymsv.pdf
  * Hévíz város 2024. évi környezeti állapotjelentés (settlement-level statement)
  * Keszthelyi Televízió, 2023-07-21 (DRV spokesman: Keszthely from the nyirádi karst base)

Run:  python data/search/HU_HU22/build_csv.py [2_1_melleklet_ivovizbazisok.xlsx]
      (the script also needs /tmp/opencode/hu22/zalaviz.txt and vas_list.json)
"""
import json
import re
import sys

import pandas as pd

XLSX = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/hu22/vgt3.xlsx"
ZALAVIZ_TXT = "/tmp/opencode/hu22/zalaviz.txt"
VASIVIZ_JSON = "/tmp/opencode/hu22/vas_list.json"
HERE = "data/search/HU_HU22"
OUT = "data/search/HU_HU22.csv"

VGT3_URL = ("https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/"
            "2_1_melleklet_ivovizbazisok.xlsx")
VGT3_NAME = ("VGT3 (3rd river basin management plan), Annex 2-1/b groundwater "
             "drinking-water bases")

ZALAVIZ_URL = "https://www.zalaviz.hu/index.php/rolunk/ivoviz-szolgaltatas"
ZALAVIZ_LIST_URL = "https://www.zalaviz.hu/index.php/rolunk/ellatasi_terulet"
ZALAVIZ_STATEMENT = ("Jelenleg 99 db kútból termeljük ki a szükséges vízmennyiséget. "
                     "Kútjaink mélyfúrásúak, a termelt víz védett vízadó rétegből "
                     "származik")

VASIVIZ_URL = "https://www.vasiviz.hu/hu/szolg%C3%A1ltat%C3%A1sok/v%C3%ADzell%C3%A1t%C3%A1s"
VASIVIZ_LIST_URL = "https://oufi.vasiviz.hu/api/ufi/telepules/list"
VASIVIZ_STATEMENT = ("A földrajzi adottságoknak köszönhetően a megye vízellátását jó "
                     "minőségű, jellemzően rétegvizek adják.")

DZVIZ_URL = "https://dzviz.hu/cegunkrol/cegunkrol_cegkronika"
DZVIZ_BOOK_URL = "https://dzviz.hu/letoltesek/vizmu-konyv-no-copy.pdf"

PANNO_URL = "https://pannon-viz.hu/miert-fontos-a-vizbazisok-vedelme"
PANNO_SZOGYE_URL = ("https://pannon-viz.hu/tarsasagunkrol/telephelyek/"
                    "gyori-uzemmernokseg/szogyei-vizmu/")
PANNO_STATEMENT = ("A PANNON-VÍZ Zrt. működési területének ivóvízellátása 100%-ban "
                   "felszín alatti vizekből származik. Győr térségében főként parti "
                   "szűrésű vízbázisokon keresztül termeljük ki a nyersvizet")
PANNO_GYOR = ("Győr és térségének vízellátását 2 parti szűrésű vízbázis biztosítja. "
              "Az egyik a révfalui vízbázis ... A másik a szőgyei vízbázis 18 db kútból "
              "álló kútsorral, amely Győrtől északkeletre fekszik a Duna mentett oldalán.")

AQUA_URL = "https://aquakft.hu/szolgaltatasok/ivoviz-szolgaltatas/"
AQUA_STATEMENT = ("A nap 24 órájában egészséges ivóvizet szolgáltatunk felszín alatti "
                  "mélyfúrású saját kutas rétegvíztermeléssel az ellátási területen élő "
                  "lakosságnak.")

SOPRON_URL = "https://www.sopronivizmu.hu/szolgaltatas/iv%C3%B3v%C3%ADzell%C3%A1t%C3%A1s"
SOPRON_STATEMENT = ("A szolgáltatott ivóvíz a működési területünkön jellemzően mélyfúrású "
                    "kutakból kerül kitermelésre.")

KESZTHELY_URL = "https://tvkeszthely.hu/news/772-keszthelyen-nem-kell-tartani-vizhianytol"
KESZTHELY_QUOTE = ("Keszthely és térsége vízellátását a stabil vízhozamú és vízmennyiségű "
                   "nyirádi karsztbázisból biztosítja a DRV.")
HEVIZ_URL = "https://onkormanyzat.heviz.hu/letolt/9508"
HEVIZ_QUOTE = ("Hévíz vízellátását a Nyugat-balatoni Regionális Vízmű (NYBRV) nyirádi "
               "karsztvíz bázisa, és a regionális rendszer helyi kútjainak víztermelése "
               "biztosítja")

# Spelling variants between the operators' settlement lists and GISCO LAU 2021 names.
ALIAS = {
    "Mezőőrs": "Mezőörs",
    "Szíjártóháza": "Szijártóháza",
    "Rábahidvég": "Rábahídvég",
    "Baktüttős": "Baktüttös",
}

TYPE_EN = {
    "P": "parti szűrés / bank filtration",
    "Psz": "parti szűrés / bank filtration (river-bank well field)",
    "R": "rétegvíz / confined (deep) groundwater",
    "T": "talajvíz / shallow groundwater",
    "K": "karsztvíz / karst water",
    "E": "egyéb, hasadékos / other fissured rock",
    "H": "egyéb, nem besorolható / other, unclassified",
}
TYPE_CAT = {"P": "Bank filtration", "Psz": "Bank filtration", "R": "Groundwater",
            "T": "Groundwater", "K": "Groundwater", "E": "Groundwater", "H": "Groundwater"}

# ---------------------------------------------------------------- served settlement lists

# Pannon-Víz Zrt. systems from the Győr-Moson-Sopron county government's list of drinking-water
# systems (2023 revision): system name -> settlements.  Settlements outside HU22 fall out later.
PANNO_SYSTEMS = {
    "Győr és térsége": [
        "Győr", "Abda", "Börcs", "Dunaszeg", "Dunaszentpál", "Győrújfalu", "Győrzámoly",
        "Győrladamér", "Ikrény", "Kisbajcs", "Mecsér", "Nagybajcs", "Vámosszabadi", "Vének"],
    "Gönyű-Nagyszentjános": ["Gönyű", "Nagyszentjános"],
    "Csorna és térsége": [
        "Acsalag", "Barbacs", "Bezi", "Bősárkány", "Cakóháza", "Csorna", "Dör", "Enese",
        "Farád", "Kóny", "Maglóca", "Fehértó", "Győrsövényház", "Markotabödöge",
        "Rábcakapi", "Tárnokréti"],
    "Győrszemere kistérség": ["Sokorópátka", "Tényő", "Felpéc", "Győrszemere", "Kajárpéc"],
    "Kapuvár térsége": ["Babót", "Kapuvár", "Veszkény", "Vitnyéd", "Osli", "Szárföld"],
    "Lébény-Mosonszentmiklós": ["Lébény", "Mosonszentmiklós"],
    "Mórichida": ["Árpás", "Egyed", "Mórichida", "Rábaszentmiklós", "Rábasebes", "Vág"],
    "Pannonhalma regionális": [
        "Koroncó", "Mezőőrs", "Bőny", "Écs", "Győrasszonyfa", "Győrújbarát", "Nyalka",
        "Nyúl", "Pannonhalma", "Győrság", "Pázmándfalu", "Pér", "Ravazd", "Rétalap", "Táp",
        "Tápszentmiklós", "Tarjánpuszta", "Töltéstava"],
    "Rábacsécsény kistérség": ["Bodonhely", "Kisbabot", "Mérges", "Rábacsécsény",
                               "Rábaszentmihály"],
    "Tét kistérség": ["Gyömöre", "Tét"],
    "Észak-bakonyi regionális": ["Bakonyszentlászló", "Románd", "Sikátor",
                                 "Veszprémvarsány", "Bakonygyirót", "Bakonypéterd",
                                 "Fenyőfő", "Lázi"],
    "Bogyoszló": ["Bogyoszló", "Jobaháza", "Potyond", "Rábatamási", "Sopronnémeti"],
    "Beled": ["Beled", "Rábakecöl", "Vásárosfalu", "Edve", "Páli"],
    "Mihályi": ["Mihályi", "Kisfalud", "Vadosfa"],
    "Rábapordány": ["Rábapordány", "Bágyogszovát"],
    "Szany": ["Szany", "Rábaszentandrás", "Sobor"],
    "Szil": ["Szil", "Magyarkeresztúr", "Zsebeháza"],
    "Szilsárkány": ["Szilsárkány", "Rábacsanak", "Pásztori"],
    "Cirák": ["Cirák", "Himod", "Dénesfa", "Gyóró", "Hövej"],
    "Csikvánd": ["Csikvánd"],
    "Szerecseny": ["Szerecseny"],
    "Gyarmat": ["Gyarmat"],
    "Rábapatona": ["Rábapatona"],
    "Öttevény-Kunsziget": ["Öttevény", "Kunsziget"],
}

# AQUA Szolgáltató Kft. — the three plants and the settlements each one supplies (page text).
AQUA_PLANTS = {
    "Dunakiliti": ["Dunakiliti", "Dunasziget", "Rajka", "Bezenye", "Feketeerdő"],
    "Feketeerdő": ["Mosonmagyaróvár", "Hegyeshalom", "Jánossomorja", "Levél", "Újrónafő",
                   "Mosonudvar", "Mosonszolnok", "Várbalog"],
    "Darnózseli": ["Kisbodak", "Püski", "Dunaremete", "Lipót", "Darnózseli", "Kimle",
                   "Károlyháza", "Hédervár", "Ásványráró", "Halászi", "Máriakálnok"],
}

# Soproni Vízmű Zrt. — the Sopron-Fertőd system's settlements (its own page).  Its other
# systems are in Vas (Bük) and the small Győr-Moson-Sopron ones from the county list.
SOPRON_FERTOD = [
    "Sopron", "Fertőszentmiklós", "Fertőd", "Fertőrákos", "Ágfalva", "Kópháza", "Harka",
    "Hegykő", "Fertőszéplak", "Sarród", "Petőháza", "Agyagosszergény", "Fertőendréd",
    "Fertőhomok", "Fertőboz", "Hidegség",
]
SOPRON_OTHER = [
    # the operator's own list of its other systems (Bük, Lövő, Nagycenk, Szakony, Iván,
    # Vasszilvágy, Simaság, Röjtökmuzsaj, Csapod, Pusztacsalád, Sopronkövesd)
    "Bük", "Bő", "Gór", "Chernelházadamonya", "Répceszentgyörgy",
    "Lövő", "Újkér", "Sopronhorpács", "Egyházasfalu", "Und", "Völcsej", "Nemeskér",
    "Nagycenk", "Nagylózs", "Pereszteg", "Pinnye",
    "Zsira", "Szakony", "Répcevis", "Gyalóka",
    "Iván", "Csáfordjánosfa", "Répceszemere", "Csér",
    "Acsád", "Meszlen", "Vasszilvágy",
    "Simaság", "Sajtoskál",
    "Röjtökmuzsaj", "Ebergőc",
    "Csapod", "Pusztacsalád", "Sopronkövesd",
]

# DZVIZ (Délzalai Víz- és Csatornamű Zrt.) — the settlements the Molnári (Mura) works names.
DZVIZ_MURA = [
    "Nagykanizsa", "Molnári", "Semjénháza", "Tótszerdahely", "Tótszentmárton", "Becsehely",
    "Szepetnek", "Sormás", "Eszteregnye", "Petrivente", "Rigyác", "Újudvar", "Gelsesziget",
    "Liszó", "Fűzvölgy", "Hosszúvölgy", "Homokkomárom", "Magyarszentmiklós",
    "Magyarszerdahely", "Bocska", "Murakeresztúr",
]

# Settlements whose operator is DRV and whose water origin is stated by the town itself.
DRV_TOWN_ROWS = {
    "Keszthely": (KESZTHELY_URL, KESZTHELY_QUOTE, "Keszthelyi Televízió (DRV spokesman)"),
    "Hévíz": (HEVIZ_URL, HEVIZ_QUOTE, "Hévíz Város Önkormányzata — környezeti állapotjelentés"),
}

# Vonyarcvashegy: the Balaton sub-unit plan lists "Vonyarcvashegy/Erzsébet-forrás 2 300 m3/nap"
# among the six groundwater intakes of the regional system that supplies the Balaton shore;
# the VGT3 register files the village's other spring (Festetics) as out of operation.
JVK_URL = ("https://vizeink.hu/wp-content/uploads/2020/04/"
           "4_2_Balaton_kozvetlen_JVK_2020_12_jovahagyott.pdf")
JVK_VONYARC = ("A felszíni víz mellett a regionális vízellátó rendszer felszín alatti "
               "vízbázisokból is táplálkozik, a vízigények kiszolgálását 6 db felszín alatti "
               "vízkivételi mű biztosítja (Keszthely/Vadaskert 1 240 m3/nap, "
               "Vonyarcvashegy/Erzsébet-forrás 2 300 m3/nap, Nyirád 38 400 m3/nap ...)")


def read_zalaviz():
    txt = open(ZALAVIZ_TXT, encoding="utf-8").read()
    names = re.findall(r'^\s*\d+\.\s+([A-ZÁÉÍÓÖŐÚÜŰ][A-Za-záéíóöőúüű\- ]+?)\s{2,}X',
                       txt, re.M)
    return {ALIAS.get(n.strip(), n.strip()) for n in names}


def read_vasiviz():
    d = json.load(open(VASIVIZ_JSON, encoding="utf-8"))
    return {ALIAS.get(r["TELEPULES_NEV"], r["TELEPULES_NEV"]) for r in d}


def main():
    m = pd.read_csv(f"{HERE}/municipalities.csv", dtype={"LAU_ID": str})
    names = set(m.LAU_NAME)

    b = pd.read_excel(XLSX, sheet_name="2-1-b FAV vízbázisok", header=1)
    b.columns = [c.strip() for c in b.columns]
    b["type"] = b["Vízbázis típuskódja"].astype(str).str.split().str[0]
    b["prod"] = pd.to_numeric(b["Vízbázis védendő termelése (m3/nap)"], errors="coerce")
    b = b[b["Település"].isin(names)]
    op = b[b["Vízbázis státusza"].astype(str).str.startswith("üzemelő")]

    # surface-water body linked to each base (sheet 2-1/e, "vízfolyás víztest" / "állóvíz víztest")
    e = pd.read_excel(XLSX, sheet_name="2-1-e felszíni víz kapcsolat", header=1)
    e.columns = [c.strip() for c in e.columns]
    e = e[e["Felszíni víztest érintettség típusa"].astype(str).str.contains("víztest")
          & ~e["Felszíni víztest érintettség típusa"].astype(str).str.contains("vízgyűjtő")]
    e = e.drop_duplicates(["Vízbázis település", "Vízbázis neve"])

    def water_body(settlement, basename):
        r = e[(e["Vízbázis település"] == settlement) & (e["Vízbázis neve"] == basename)]
        if len(r) == 0:
            return ""
        return str(r["Felszíni víztest neve"].iloc[0])

    zalaviz = read_zalaviz()
    vasiviz = read_vasiviz()

    rows = []
    for _, r in m.iterrows():
        name, lau, pop = r.LAU_NAME, r.LAU_ID, int(r.POP_2021)
        row = dict(country="HU", lau_id=lau, municipality=name, population=pop,
                   current_category="", current_value_type="", found_category="",
                   confidence="", evidence="", source_name="", source_url="",
                   year="", status="no source found", notes="",
                   water_body="", water_body_lat="", water_body_lon="")
        own = op[op["Település"] == name]

        if len(own):
            types = list(dict.fromkeys(own["type"].tolist()))
            if len(types) == 1 or all(t in TYPE_CAT for t in types):
                # one kind, or several that are all groundwater / all bank filtration
                cats = {TYPE_CAT[t] for t in types if t in TYPE_CAT}
                unknown = [t for t in types if t not in TYPE_CAT]
                prod_cat = own.assign(cat=own["type"].map(TYPE_CAT)).groupby("cat")["prod"].sum()
                share = prod_cat / prod_cat.sum() if prod_cat.sum() else prod_cat
                if len(cats) == 1 and not unknown:
                    cat = cats.pop()
                elif len(cats) > 1 and share.max() > 0.5:
                    # two kinds at one settlement: the register's protected production decides
                    cat = share.idxmax()
                else:
                    cat = None
                if cat:
                    prod_by_type = own.groupby("type")["prod"].sum()
                    # a settlement with several codes of the same kind: report the shares
                    t = max(types, key=lambda x: prod_by_type.get(x, 0))
                    bases = "; ".join(own["Vízbázis név"].astype(str).tolist()[:3])
                    more = "" if len(own) <= 3 else f" (+{len(own) - 3} more)"
                    prods = " and ".join(f"{p:,.0f}" for p in own["prod"].dropna())
                    extra = ""
                    multi = len(prod_cat) > 1
                    if len(types) > 1:
                        if multi:
                            extra = (" The register lists two kinds of base here: "
                                     + ", ".join(f"{x} {prod_by_type.get(x, 0):,.0f} m3/day"
                                                 for x in types)
                                     + f"; protected production is {share[cat] * 100:.1f}% "
                                       f"{cat.lower()}, so that kind is taken.")
                        else:
                            extra = (" Two groundwater codes are recorded at the settlement ("
                                     + ", ".join(f"{x} {prod_by_type.get(x, 0):,.0f} m3/day"
                                                 for x in types)
                                     + "), both of which are groundwater.")
                    wb = ""
                    if cat == "Bank filtration":
                        wbs = []
                        for _, x in own.iterrows():
                            w = water_body(name, x["Vízbázis név"])
                            if w and w not in wbs:
                                wbs.append(w)
                        wb = "; ".join(wbs)
                    row.update(
                        status="found", found_category=cat,
                        confidence="low" if multi else "medium",
                        evidence=(f"The VGT3 register of drinking-water bases lists "
                                  f"{len(own)} operating base{'s' if len(own) > 1 else ''} "
                                  f"for {name} — {bases}{more} — with water-type code "
                                  f"{'/'.join(types)} ({TYPE_EN[t]}); protected production "
                                  f"of the base(s): {prods} m3/day."
                                  + ("" if multi else
                                     " No base of another water type is listed as operating "
                                     "at the settlement.")
                                  + extra),
                        source_name=VGT3_NAME, source_url=VGT3_URL, year="2022",
                        water_body=wb,
                        notes=("region-wide: VGT3 2-1/b ivóvízbázisok; category read from "
                               "the register's vízadó típusa code; base-level register of "
                               "the supply's wells, not metered delivery."
                               + (" The category rests on the register's protected "
                                  "production, not on metered delivery, hence low "
                                  "confidence." if multi else "")
                               + (" Water body from the register's sheet 2-1/e "
                                  "(Vízbázis védőterületek és felszíni víztestek "
                                  "kapcsolata): the protection zone of the base lies "
                                  "partly inside that surface-water body."
                                  if wb else "")))
                else:
                    parts = "; ".join(f"{x['Vízbázis név']} ({x['type']}, "
                                      f"{x['prod']:,.0f} m3/day)"
                                      for _, x in own.iterrows())
                    row.update(
                        status="needs check",
                        evidence=(f"The VGT3 register lists bases of several water types at "
                                  f"{name}: {parts}. The register gives protected "
                                  f"production, not delivered volume, and no operator "
                                  f"statement gives a share, so no kind can be shown to "
                                  f"supply more than 50% of the settlement."),
                        source_name=VGT3_NAME, source_url=VGT3_URL, year="2022",
                        notes="Mixed intake types at the settlement; shares of delivered "
                              "water not published.")
            else:
                parts = "; ".join(f"{x['Vízbázis név']} ({x['Vízbázis típuskódja']})"
                                  for _, x in own.iterrows())
                row.update(
                    status="needs check",
                    evidence=(f"The VGT3 register lists the operating base(s) {parts} at "
                              f"{name}, but the type field carries no water-type code for "
                              f"at least one of them, so the source kind is not given."),
                    source_name=VGT3_NAME, source_url=VGT3_URL, year="2022",
                    notes="Register row without a vízadó típusa code.")
        # --- settlement-level statements by the town/operator (settlements with no base) ---
        elif name in DRV_TOWN_ROWS:
            url, quote, sname = DRV_TOWN_ROWS[name]
            row.update(
                status="found", found_category="Groundwater", confidence="medium",
                evidence=(f'The settlement\'s own report states: "{quote}" — the town is '
                          f"supplied from the Nyirád karst water base and from karst wells "
                          f"(Vadaskert, Dobogó) of the regional system."),
                source_name=sname, source_url=url, year="2024" if name == "Hévíz" else "2023",
                notes="settlement-level statement; operator is DRV Zrt. (Keszthelyi "
                      "üzemmérnökség). Karst water counts as groundwater. No delivered "
                      "share published.")
        elif name == "Gyenesdiás":
            row.update(
                status="found", found_category="Groundwater", confidence="low",
                evidence=('The neighbouring village\'s planning study, describing the same '
                          'Keszthely-area system (Keszthely, Gyenesdiás, Vonyarcvashegy, '
                          'Balatongyörök), states: "A vízellátás a Nyugat-Balatoni '
                          'Regionális Vízmű szállító vezetékén Nyirádról érkező karsztvízből '
                          'és helyi vízbázisból biztosított", and lists "János forrás: '
                          'Gyenesdiás 1.400 m3/nap" among its own bases (all karst springs '
                          'and karst water).'),
                source_name=("Vonyarcvashegy Nagyközség — településfejlesztési koncepció, "
                             "megalapozó vizsgálat (2016)"),
                source_url=("https://webtara.kozadat.hu/webfarma/download/arch.ph11/szsza/"
                            "kapcs_szerv_vez/szerv_vez/"
                            "1468401333170-vonyarcvashegy-megalapozo-teljes.pdf"),
                year="2016",
                notes=("utility-level: the document describes the Keszthely-area regional "
                       "system as a whole, not the village's meter; the VGT3 register files "
                       "the Gyenesdiás spring ('János forrás') as 'üzemen kívül leállóban', "
                       "so the local share is uncertain, but both karst water and the karst "
                       "spring are groundwater. No delivered share published."))
        elif name == "Vonyarcvashegy":
            row.update(
                status="found", found_category="Groundwater", confidence="low",
                evidence=('The Balaton sub-unit river-basin plan states that apart from '
                          'surface water the regional system is fed from underground bases '
                          'and lists its six intakes: "' + JVK_VONYARC + '" — a karst '
                          'spring base named after the village, 2,300 m3/day.'),
                source_name="OVF — 4-2 Balaton közvetlen vízgyűjtő-gazdálkodási terv (2020)",
                source_url=JVK_URL, year="2020",
                notes=("utility-level: the plan names the spring base of the village as one of "
                       "the regional system's intakes; the operator (DRV) supplies the "
                       "Balaton-shore settlements from that system. The VGT3 register files "
                       "the village's other spring ('Vonyarcvashegy - Festetics forr.') as "
                       "out of operation, so the village's own supply is not documented "
                       "settlement by settlement. A spring counts as groundwater."))
        elif name in DZVIZ_MURA:
            row.update(
                status="found", found_category="Bank filtration", confidence="medium",
                evidence=("The operator Délzalai Víz- és Csatornamű Zrt. states in its "
                          "company chronicle: 'Nagykanizsa és környékének (22 település) "
                          "teljes vízellátása jelenleg is a murai vízbázisról történik'; "
                          "its works book adds that 'Nagykanizsa város és a térség 21 "
                          "településének ivóvízellátásáról a molnári vízműtelep "
                          "gondoskodik' and describes the '10 db, a Mura folyó "
                          "kavicsteraszán telepített csőkút' (ten tube wells built on the "
                          "gravel terrace of the Mura) feeding 'parti szűrésű kutak' "
                          "(bank-filtered wells)."),
                source_name="Délzalai Víz- és Csatornamű Zrt. (DZVIZ)", source_url=DZVIZ_URL,
                year="undated", water_body="Mura",
                notes=("settlement-level for Nagykanizsa (named in the chronicle); for the "
                       "other villages the works book names the Mura base as their supply. "
                       "Works book: " + DZVIZ_BOOK_URL + " . The town's own wells were shut "
                       "down in 1994 because of their high iron content."))
        elif name in SOPRON_FERTOD:
            row.update(
                status="found", found_category="Groundwater", confidence="low",
                evidence=(f'Soproni Vízmű Zrt. lists {name} among the settlements of its '
                          f"Sopron-Fertőd regional water-supply system and states: "
                          f'"{SOPRON_STATEMENT}" It draws the water from "23 föld alatti '
                          f'vízbázisból, továbbá egy talajvizes galériából" (23 underground '
                          f"water bases and one shallow-groundwater gallery)."),
                source_name="Soproni Vízmű Zrt.", source_url=SOPRON_URL, year="undated",
                notes="utility-level: the operator's system list names the settlement, the "
                      "kind is stated for its whole area ('jellemzően mélyfúrású kutakból'). "
                      "No per-settlement share.")
        elif name in SOPRON_OTHER:
            row.update(
                status="found", found_category="Groundwater", confidence="low",
                evidence=(f'Soproni Vízmű Zrt. states for its whole service area: '
                          f'"{SOPRON_STATEMENT}" and names {name} as served through one of '
                          f"its systems (county list of drinking-water systems)."),
                source_name="Soproni Vízmű Zrt.", source_url=SOPRON_URL, year="undated",
                notes="utility-level: operator statement for its whole area, applied to a "
                      "settlement the county government's system list assigns to Soproni "
                      "Vízmű. No per-settlement share.")
        else:
            aqua = [p for p, ss in AQUA_PLANTS.items() if name in ss]
            panno = [s for s, ss in PANNO_SYSTEMS.items()
                     if name in {ALIAS.get(x, x) for x in ss}]
            if aqua:
                plant = aqua[0]
                wells = {"Dunakiliti": "2 mélyfúrású kút, 80-150 m mélységből",
                         "Feketeerdő": "8 db nagykapacitású mélyfúrású kút, 75-90 m mélységből",
                         "Darnózseli": "4 db mélyfúrású, 95-140 m mélységű kút"}[plant]
                row.update(
                    status="found", found_category="Groundwater", confidence="medium",
                    evidence=(f'AQUA Szolgáltató Kft. states: "{AQUA_STATEMENT}" and names '
                              f"{name} among the settlements supplied by its {plant} plant, "
                              f"whose {wells} draw confined (deep) groundwater."),
                    source_name="AQUA Szolgáltató Kft.", source_url=AQUA_URL,
                    year="undated",
                    notes=(f"operator-level: the company names the settlement in the plant's "
                           f"list and states the kind for its whole area (deep confined "
                           f"groundwater, 'rétegvíz'). Plant: {plant}."))
            elif name in PANNO_GYOR_SETTLEMENTS:
                row.update(
                    status="found", found_category="Bank filtration", confidence="low",
                    evidence=(f'Pannon-Víz Zrt. states: "{PANNO_GYOR}" and "{PANNO_STATEMENT}"; '
                              f"it adds that the bank-filtered intakes of Győr and its "
                              f"agglomeration stand on the 'Mosoni-Duna és Duna-menti "
                              f"területek' (Mosoni-Duna and Danube-side areas). {name} is "
                              f"named in the county list as a settlement of Pannon-Víz's "
                              f"'Győr és térsége' water-supply system."),
                    source_name="Pannon-Víz Zrt.", source_url=PANNO_URL, year="2024",
                    water_body="Mosoni-Duna; Duna",
                    notes=("utility-level: the operator's statement for Győr and its "
                           "surroundings, applied to a settlement of that system; no "
                           "per-settlement share. System list: "
                           "https://mail.kormanyhivatalok.hu/sites/default/files/"
                           "dokumentumtar/gyor-moson-sopron/"
                           "ivovizellato-rendszerek_vbt_gymsv.pdf . Szőgye plant page: "
                           + PANNO_SZOGYE_URL))
            elif name in PANNO_OTHER_SETTLEMENTS:
                system = panno[0]
                row.update(
                    status="found", found_category="Groundwater", confidence="low",
                    evidence=(f'Pannon-Víz Zrt. states for its whole service area: '
                              f'"{PANNO_STATEMENT}" — its supply comes entirely from '
                              f"subsurface water, and only in the Győr area is it mainly "
                              f"bank-filtered ('főként parti szűrésű'). {name} belongs to "
                              f"the operator's '{system}' system (county list of "
                              f"drinking-water systems), which is outside the Győr "
                              f"bank-filtered group."),
                    source_name="Pannon-Víz Zrt.", source_url=PANNO_URL, year="2024",
                    notes=("utility-level: the operator's area statement, applied to a "
                           f"settlement of its '{system}' system. No per-settlement share."))
            elif name in zalaviz:
                row.update(
                    status="found", found_category="Groundwater", confidence="low",
                    evidence=(f'Zalavíz Zrt. states: "{ZALAVIZ_STATEMENT}" (our wells are '
                              f"deep boreholes, the water produced comes from a protected "
                              f"aquifer) and names {name} among the 162 settlements it "
                              f"supplies with drinking water."),
                    source_name="Zalavíz Zrt.", source_url=ZALAVIZ_URL, year="undated",
                    notes=("utility-level: the operator's statement for its whole service "
                           "area, applied to a settlement in its own served list "
                           f"({ZALAVIZ_LIST_URL}). No per-settlement share."))
            elif name in vasiviz:
                row.update(
                    status="found", found_category="Groundwater", confidence="low",
                    evidence=(f'Vasivíz Zrt. states: "{VASIVIZ_STATEMENT}" (thanks to the '
                              f"geological conditions the county's supply is good-quality "
                              f"confined groundwater, 'jellemzően rétegvizek') and names "
                              f"{name} among the settlements it serves."),
                    source_name="Vasivíz Zrt.", source_url=VASIVIZ_URL, year="undated",
                    notes=("utility-level: the operator's county-wide statement applied to a "
                           "settlement in its own served-settlement list ("
                           + VASIVIZ_LIST_URL + "). No per-settlement share."))
            else:
                row["notes"] = "not searched (time box)"

        rows.append(row)

    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT}: {len(out)} rows")
    print(out.status.value_counts().to_dict())
    print(out.found_category.value_counts().to_dict())
    print(out.confidence.value_counts().to_dict())
    print("sourced population: %.1f%%" % (
        out.loc[out.status == "found", "population"].sum() / out.population.sum() * 100))


PANNO_GYOR_SETTLEMENTS = {ALIAS.get(n, n) for n in PANNO_SYSTEMS["Győr és térsége"]}
PANNO_OTHER_SETTLEMENTS = {ALIAS.get(n, n) for s, ss in PANNO_SYSTEMS.items()
                           if s != "Győr és térsége" for n in ss}

if __name__ == "__main__":
    main()
