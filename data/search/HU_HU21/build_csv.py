#!/usr/bin/env python3
"""Write data/search/HU_HU21.csv (Central Transdanubia, NUTS HU21) from the sources below.

Inputs (not committed, download them yourself):
  * VGT3 2-1/b "Felszín alatti ivóvízbázisok" (register of groundwater drinking-water bases)
    https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx
    -> the operating base of each settlement and its water-type code
       (P/Psz = parti szűrés / bank filtration, R = rétegvíz, T = talajvíz, K = karszt, E = egyéb hasadékos)
  * the same workbook, 2-1-a "Felszíni ivóvízbázisok" (Balaton bases) and 2-1-e (surface-water body link)
  * Fejérvíz Zrt., "A FEJÉRVÍZ ZRt. által ellátott települések" (service list)
    https://fejerviz.hu/wp-content/uploads/2023/02/FEJERVIZ-ellatasi-terulet-2023-2.pdf
  * Fejérvíz's statement of its water's origin, reported by Feol (2021-11-05)
    https://www.feol.hu/helyi-kozelet/2021/11/a-vizunk-egesz-fejerben-ivoviz-minosegu
  * BAKONYKARSZT Zrt.: "Honnan származik a BAKONYKARSZT Zrt. által szolgáltatott ivóvíz?"
    https://bakonykarszt.hu/ideas/ivoviz-szolgaltatas/vizminoseg-vedelem/honnan-szarmazik-a-bakonykarszt-zrt-altal-szolgaltatott-ivoviz-vannak-e-az-ivovizben-gyogyszermaradvanyok-hormonok_21
    + the settlement list of its tariff selector ("Kérjük, válasszon települést!")
    https://bakonykarszt.hu/hu/water_select
  * ÉDV Zrt. (Északdunántúli Vízmű): "Regionális vízellátó rendszerek" (statement of origin)
    https://edv.hu/szolgaltatasaink/vizellatas  (read via Wayback on 2026-12-14)
    + one page per üzem with its settlement list, https://edv.hu/uzemek/<slug>
  * Tapolca környezetvédelmi program 2021-2026 (town's own document: the supply comes from the
    Nyírád-area karst base)
    https://www.tapolca.hu/content/hivatal/tapolca_varos_kp_felulvizsgalata_2021_2026.pdf

Run:  python data/search/HU_HU21/build_csv.py [path/to/2_1_melleklet_ivovizbazisok.xlsx]
"""
import sys

import pandas as pd

XLSX = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/hu21/vgt3.xlsx"
HERE = "data/search/HU_HU21"
OUT = "data/search/HU_HU21.csv"

VGT3_URL = ("https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/"
            "2_1_melleklet_ivovizbazisok.xlsx")
FEV_URL = "https://fejerviz.hu/wp-content/uploads/2023/02/FEJERVIZ-ellatasi-terulet-2023-2.pdf"
FEOL_URL = "https://www.feol.hu/helyi-kozelet/2021/11/a-vizunk-egesz-fejerben-ivoviz-minosegu"
BK_URL = ("https://bakonykarszt.hu/ideas/ivoviz-szolgaltatas/vizminoseg-vedelem/"
          "honnan-szarmazik-a-bakonykarszt-zrt-altal-szolgaltatott-ivoviz-vannak-e-az-ivovizben-"
          "gyogyszermaradvanyok-hormonok_21")
BK_LIST_URL = "https://bakonykarszt.hu/hu/water_select"
EDV_URL = "https://edv.hu/szolgaltatasaink/vizellatas"
EDV_ARC = "https://web.archive.org/web/20260519133603/" + EDV_URL
TAPOLCA_URL = ("https://www.tapolca.hu/content/hivatal/"
               "tapolca_varos_kp_felulvizsgalata_2021_2026.pdf")

TYPE_EN = {
    "P": "parti szűrés / bank filtration",
    "Psz": "parti szűrés / bank filtration",
    "R": "rétegvíz / confined (deep) groundwater",
    "T": "talajvíz / shallow groundwater",
    "K": "karsztvíz / karst water",
    "E": "egyéb, hasadékos / other fissured rock",
}
TYPE_CAT = {"P": "Bank filtration", "Psz": "Bank filtration", "R": "Groundwater",
            "T": "Groundwater", "K": "Groundwater", "E": "Groundwater"}

# --- Fejérvíz Zrt. ---------------------------------------------------------
# Settlements in the 2023 service list of Fejérvíz (v = ivóvízszolgáltatás), filtered to HU21 later.
FEV_SERVED = """Aba Alap Alcsútdoboz Alsószentiván Bakonycsernye Balinka Baracska Bicske Bodajk
Bodmér Cece Csabdi Csákberény Csákvár Csókakő Csór Csősz Dég Enying Ercsi Etyek Felcsút Füle Gyúró
Gánt Hantos Igar Jenő Jásd Kajászó Kisláng Káloz Kőszárhegy Lajoskomárom Lovasberény Martonvásár
Mezőkomárom Mezőszilas Mány Mátyásdomb Mór Nagykarácsony Nagylók Nagyveleg Nádasdladány Perkáta
Polgárdi Pusztavám Pákozd Pátka Ráckeresztúr Seregélyes Soponya Szabadbattyán Szabadegyháza
Szabadhídvég Szár Szárliget Székesfehérvár Sárbogárd Sáregres Sárkeresztúr Sárkeszi Sárosd
Sárszentmihály Sárszentágota Söréd Tabajd Tordas Tác Vajta Vál Vértesacsa Vértesboglár Zámoly
Óbarok Újbarok Úrhida""".split()

FEV_STATEMENT = ("A Fejérvíz Zrt. 115 megyei települést, illetve önálló településrészt lát el "
                 "egészséges ivóvízzel … A területen üzemelő ivóvízbázisok egy része karsztvíz, "
                 "egy része rétegvíz, egyetlen település esetében (Ercsi) parti szűrésű víz.")
FEV_STATEMENT_EN = ("Fejérvíz supplies 115 settlements … the drinking-water bases operating in the "
                    "area are partly karst water and partly confined (deep) groundwater; in one "
                    "settlement only (Ercsi) bank-filtered water")

# The ten settlements the same article says are supplied from the Ercsi bank-filtered wells.
ERCSI_GROUP = ["Adony", "Beloiannisz", "Gárdony", "Iváncsa", "Kápolnásnyék", "Kulcs",
               "Nadap", "Pusztaszabolcs", "Sukoró", "Velence"]
ERCSI_QUOTE = ("Tíz település (Adony, Beloiannisz, Gárdony, Iváncsa, Kápolnásnyék, Kulcs, Nadap, "
               "Pusztaszabolcs, Sukoró és Velence) vízellátása az ercsi parti szűrésű kutakból "
               "történik, a rendszeren víztisztító technológia nincs kiépítve. A kitermelt víz vas- "
               "és mangántartalma nagymértékben függ a Duna vízállásától.")
ERCSI_QUOTE_EN = ("ten settlements (Adony, Beloiannisz, Gárdony, Iváncsa, Kápolnásnyék, Kulcs, "
                  "Nadap, Pusztaszabolcs, Sukoró and Velence) are supplied from the bank-filtered "
                  "wells at Ercsi … the iron and manganese content of the extracted water depends "
                  "greatly on the Danube's water level")

# --- BAKONYKARSZT Zrt. -----------------------------------------------------
# Settlements of its tariff selector (https://bakonykarszt.hu/hu/water_select, 2026).
BK_SERVED = """Adorjánháza Ajka Ajkarendek Alsóörs Apácatorna Aszófő Bakonybél Bakonygyepes
Bakonynána Bakonyoszlop Bakonyszentkirály Balatonakali Balatonalmádi Balatoncsicsó Balatonfüred
Balatonfűzfő Balatonfűzfő-gyárt. Balatonhenye Balatonszepezd Balatonszőlős Balatonudvari Bánd
Barnag Békás Berhida Bodorfa Borszörcsök Borzavár Csajág Csehbánya Csesznek Csetény Csopak Csór
Csögle Dabronc-Ötvös Dabrony Devecser Doba Dörgicse Dudar Egeralja Egyházaskesző Eplény Farkasgyepű
Felsőörs Gógánfa Gyepükaján Hajmáskér Halimba Hárskút Hegyesd Hegymagas Herend Hetyefő Hidegkút
Ihász Iszkáz Kamond Kapolcs Káptalanfa Karakószörcsök Keléd Kerta Királyszentistván Kiscsősz Kislőd
Kispirit Kisszőlős Kolontár Kővágóörs Kővágóörs-Pálköve Köveskál Küngös Litér Lókút Lovas
Magyarpolány Malomsok Marcaltő Márkó Megyer Mencshely Mezőlak Mindszentkálla Monostorapáti Monoszló
Monoszló-Hegyestű Nagyacsád Nagyalásony Nagyesztergár Nagypirit Nagyvázsony Nemesgörzsöny Nemeshany
Nemesszalók Nemesvámos Németbánya Noszlop Óbudavár Olaszfalu Oroszi Öcs Örvényes Ősi Öskü Ötvös
Padragkút Paloznak Papkeszi Pécsely Pénzesgyőr Peremarton Peremarton-gyártelep Pétfürdő Porva Pula
Pusztamiske Raposka Révfülöp Rigács Sáska Sóly Somlójenő Somlószőlős Somlóvásárhely Somlóvecse
Szápár Szentantalfa Szentbékkálla Szentgál Szentjakabfa Szentkirályszabadja Szőc Tagyon Taliándörögd
Tés Tihany Tótvázsony Tüskevár Ukk Úrkút Várkesző Városlőd Várpalota Vászoly Veszprém Veszprémfajsz
Vid Vigántpetend Vilonya Vöröstó Zalaerdőd Zalagyömörő Zalahaláp Zalameggyes Zánka Zirc""".split()

BK_STATEMENT = ("A BAKONYKARSZT Zrt. felszín alatti vízbázisokból termeli ki a szolgáltatott "
                "ivóvizet. … Vízbázisaink 84 %-a kiváló minőségű karsztvíz … Vízbázisaink további "
                "16 %-a rétegvíz")
BK_STATEMENT_EN = ("BAKONYKARSZT produces the water it supplies from subsurface bases … 84% of "
                   "our bases are high-quality karst water … a further 16% is confined (deep) "
                   "groundwater")

# --- ÉDV Zrt. --------------------------------------------------------------
# One page per üzem, its settlement list as published on 2026-05-19 (Wayback).
EDV_UZEM = {
    "tatabanya-tata-vizmu-uzem-2": """Baj Budajenő Dunaszentmiklós Gyermely Héreg Kocs Mocsa
Naszály Perbál Szomor Szomód Tardos Tarján Tata Tatabánya Telki Tök Vértestolna Vértesszőlős
Zsámbék""".split(),
    "duna-volgyi-vizmu-uzem-2": """Ács Almásfüzitő Bajót Dunaalmás Komárom Lábatlan Neszmély
Nyergesújfalu Süttő Csém""".split(),
    "oroszlany-kisber-vizmu-uzem-2": """Ácsteszér Ászár Bábolna Bakonybánk Bakonyszombathely
Bakonysárkány Bársonyos Bokod Császár Csép Dad Ete Kecskéd Kerékteleki Kisbér Kisigmánd Kömlőd
Környe Nagyigmánd Oroszlány Réde Súr Szákszánd Szákszend Tárkány Várgesztes Vérteskethely
Vértessomló Aka Csatka""".split(),
    "esztergom-dorog-vizmu-uzem-2": """Annavölgy Bajna Csolnok Dág Dorog Epöl Esztergom Kesztölc
Leányvár Mogyorósbánya Nagysáp Piliscsév Sárisáp Tát Tokod Tokodaltáró Máriahalom Úny""".split(),
}
EDV_TORV = ("A Tatabánya-Oroszlány- (TORV) és Bicske (BIRV) regionális vízellátó rendszer "
            "Tatabánya, Tata, Bicske, Oroszlány, valamint Kisbér térségének vízellátását "
            "biztosítja legnagyobb részt a tatabányai karsztvízzel. A vízellátás kiváló minőségű "
            "karsztvízzel biztosított.")
EDV_TORV_EN = ("the Tatabánya-Oroszlány (TORV) and Bicske (BIRV) regional systems supply Tatabánya, "
               "Tata, Bicske, Oroszlány and the Kisbér area, largely with Tatabánya's karst water; "
               "the supply is of high-quality karst water")
EDV_ESZTERGOM = ("A regionális vízmű vízbázisát nagyrészt a tokodaltárói ereszkék, Dunára telepített "
                 "Prímás-szigeti partiszűrésű kutak, valamint a dorogi és a sárisápi mélyfúrású kút "
                 "karsztvízkészlete jelenti.")
EDV_ESZTERGOM_EN = ("the regional works' base is largely the fissures of Tokodaltáró, the "
                    "bank-filtered wells on the Danube at Prímás-sziget, and the karst water of the "
                    "deep boreholes at Dorog and Sárisáp")

# --- Balaton surface-water bases (VGT3 2-1-a) ------------------------------
# Filled from the 2-1-a sheet in main().

# Settlements of the Ercsi group that are in HU21 (the rest are in Pest county).
ERCSI_HU21 = {"Adony", "Beloiannisz", "Gárdony", "Iváncsa", "Kulcs", "Nadap", "Sukoró", "Velence"}

TAPOLCA_QUOTE = ("Saját vízművel is rendelkezik, de ezt tartalék ivóvízbázisként tartják számon. … "
                 "A város közüzemi ivóvízellátása jelenleg a Nyirád térségi karsztvíz-bázisból "
                 "történik.")
TAPOLCA_QUOTE_EN = ("the town has its own waterworks but it is kept as a reserve base … the town's "
                    "public drinking-water supply currently comes from the Nyírád-area karst water "
                    "base")


def clean_base(name):
    return str(name).replace("\n", " ").strip()


def main():
    m = pd.read_csv(f"{HERE}/municipalities.csv", dtype={"LAU_ID": str})
    names = set(m.LAU_NAME)

    b = pd.read_excel(XLSX, sheet_name="2-1-b FAV vízbázisok", header=1)
    b.columns = [c.strip() for c in b.columns]
    b["type"] = b["Vízbázis típuskódja"].astype(str).str.split().str[0]
    b["prod"] = pd.to_numeric(b["Vízbázis védendő termelése (m3/nap)"], errors="coerce").fillna(0)
    b["status"] = b["Vízbázis státusza"].astype(str).str.strip()
    b = b[b["Település"].isin(names)]
    op = b[b["status"].str.startswith("üzemelő") | b["status"].eq("tartalék beindult")]

    a = pd.read_excel(XLSX, sheet_name="2-1-a FEV vízbázisok", header=1)
    a.columns = [c.strip() for c in a.columns]
    a = a[a["Település"].isin(names) & a["Vízbázis státusza"].astype(str).str.startswith("üzemelő")]

    rows = []
    for _, r in m.iterrows():
        name, lau, pop = r.LAU_NAME, r.LAU_ID, int(r.POP_2021)
        row = dict(country="HU", lau_id=lau, municipality=name, population=pop,
                   current_category="", current_value_type="", found_category="",
                   confidence="", evidence="", source_name="", source_url="",
                   year="", status="no source found", notes="",
                   water_body="", water_body_lat="", water_body_lon="")

        own = op[op["Település"] == name]
        types = sorted(set(own["type"]))
        surf = a[a["Település"] == name]

        if len(own) and types == ["Psz"] or len(own) and types == ["P"]:
            t = types[0]
            bases = "; ".join(clean_base(x) for x in own["Vízbázis név"])
            prods = " and ".join(f"{p:,.0f}" for p in own["prod"])
            row.update(
                found_category="Bank filtration", confidence="medium", status="found",
                evidence=(f"The VGT3 register lists {len(own)} operating drinking-water base"
                          f"{'s' if len(own) > 1 else ''} for {name} — {bases} — with water-type "
                          f"code {t} (parti szűrés / bank filtration, a river-bank well field); "
                          f"protected production {prods} m3/day. No base of another water type is "
                          f"listed as operating at the settlement. Annex 2-1-e of the same workbook "
                          f"links this base to the Danube water body."),
                source_name=("VGT3 (3rd river basin management plan), Annex 2-1/b groundwater "
                             "drinking-water bases"),
                source_url=VGT3_URL, year="2022",
                notes=("region-wide: VGT3 2-1/b ivóvízbázisok; category read from the register's "
                       "vízadó típusa code 'Psz' (bank-filtered river-bank wells); base-level "
                       "register of the supply's wells, not metered delivery. Water body from "
                       "annex 2-1-e. No coordinates published."),
                water_body="Duna")
        elif len(own) and len(types) > 1:
            tot = own["prod"].sum()
            share = own.groupby("type")["prod"].sum() / tot if tot else None
            top = share.idxmax() if share is not None else types[0]
            top_share = float(share.max()) if share is not None else 0
            parts = "; ".join(f"{clean_base(t['Vízbázis név'])} ({t['type']}, {t['prod']:,.0f} m3/day)"
                              for _, t in own.iterrows())
            if top_share > 0.5 and top in TYPE_CAT:
                row.update(
                    found_category=TYPE_CAT[top], confidence="low", status="found",
                    evidence=(f"The VGT3 register lists bases of two water types at {name}: "
                              f"{parts}. {top_share * 100:.0f}% of the settlement's protected "
                              f"production comes from the {TYPE_EN[top]} base(s)."),
                    source_name=("VGT3 (3rd river basin management plan), Annex 2-1/b groundwater "
                                 "drinking-water bases"),
                    source_url=VGT3_URL, year="2022",
                    notes=("region-wide: VGT3 2-1/b ivóvízbázisok; category from the type holding "
                           f"{top_share * 100:.0f}% of the settlement's protected production — a "
                           "capacity figure, not metered delivery, hence low confidence. Water "
                           "body from annex 2-1-e. No coordinates published."),
                    water_body="Duna" if TYPE_CAT[top] == "Bank filtration" else "")
            else:
                row.update(
                    status="needs check",
                    evidence=(f"The VGT3 register lists bases of several water types at {name}: "
                              f"{parts}. The largest holds only {top_share * 100:.0f}% of the "
                              f"settlement's protected production, so no kind can be shown to "
                              f"supply more than 50% of its water."),
                    source_name=("VGT3 (3rd river basin management plan), Annex 2-1/b groundwater "
                                 "drinking-water bases"),
                    source_url=VGT3_URL, year="2022",
                    notes="Several intake types at the settlement; shares of delivered water not published.")
        elif len(own) and types[0] not in TYPE_CAT:
            row.update(
                status="needs check",
                evidence=(f"The VGT3 register lists the operating base "
                          f"'{clean_base(own['Vízbázis név'].iloc[0])}' at {name}, but its type "
                          f"field reads '{own['Vízbázis típuskódja'].iloc[0]}' with no water-type "
                          f"code, so the source kind is not given."),
                source_name=("VGT3 (3rd river basin management plan), Annex 2-1/b groundwater "
                             "drinking-water bases"),
                source_url=VGT3_URL, year="2022",
                notes="Register row without a vízadó típusa code.")
        elif len(own):
            t = types[0]
            bases = "; ".join(clean_base(x) for x in own["Vízbázis név"])
            prods = " and ".join(f"{p:,.0f}" for p in own["prod"])
            extra = ""
            if len(surf) and surf["Vízbázis védendő termelése (m3/nap)"].fillna(0).sum() > own["prod"].sum():
                s = surf.iloc[0]
                sp = s["Vízbázis védendő termelése (m3/nap)"]
                extra = (f" The register's surface-water sheet 2-1-a also lists the operating base "
                         f"'{s['Vízbázis név']}' on {s['Érintett víztest neve']} at the settlement, "
                         f"{sp:,.0f} m3/day, which is larger than the subsurface base(s) here, so "
                         f"the majority kind is surface water.")
                row.update(
                    found_category="Surface water", confidence="low", status="found",
                    evidence=(f"The VGT3 register lists the operating base(s) {bases} at {name} "
                              f"(water-type code {t}, {TYPE_EN[t]}, {prods} m3/day), and its "
                              f"surface-water sheet 2-1-a lists '{s['Vízbázis név']}' on "
                              f"{s['Érintett víztest neve']}, {sp:,.0f} m3/day — the larger of the "
                              f"two, so the water body named is the main source."),
                    source_name="VGT3 (3rd river basin management plan), Annexes 2-1/a (surface-water bases) and 2-1/b (groundwater bases)",
                    source_url=VGT3_URL, year="2022",
                    notes=("Base-level register, not metered delivery: the category rests on the "
                           "protected production of the two bases, hence low confidence. No "
                           "coordinates published."),
                    water_body=str(s["Érintett víztest neve"]).strip())
            else:
                row.update(
                    found_category=TYPE_CAT[t], confidence="medium", status="found",
                    evidence=(f"The VGT3 register of drinking-water bases lists {len(own)} operating "
                              f"base{'s' if len(own) > 1 else ''} for {name} — {bases} — with "
                              f"water-type code {t} ({TYPE_EN[t]}); protected production of the "
                              f"base(s): {prods} m3/day. No base of another water type is listed "
                              f"as operating at the settlement." + (extra if extra else "")),
                    source_name="VGT3 (3rd river basin management plan), Annex 2-1/b groundwater drinking-water bases",
                    source_url=VGT3_URL, year="2022",
                    notes=("region-wide: VGT3 2-1/b ivóvízbázisok; category read from the register's "
                           "vízadó típusa code; base-level register of the supply's wells, not "
                           "metered delivery. No coordinates published."),
                    water_body="Duna" if TYPE_CAT[t] == "Bank filtration" else "")
        elif len(surf):
            s = surf.iloc[0]
            sp = s["Vízbázis védendő termelése (m3/nap)"]
            row.update(
                found_category="Surface water", confidence="medium", status="found",
                evidence=(f"The VGT3 register's surface-water sheet lists one operating drinking-water "
                          f"base for {name} — '{s['Vízbázis név']}' — on the water body "
                          f"'{s['Érintett víztest neve']}', protected production {sp:,.0f} m3/day, "
                          f"treatment category {s['Kezelési kategória']}. No subsurface base is "
                          f"registered as operating at the settlement."),
                source_name="VGT3 (3rd river basin management plan), Annex 2-1/a surface-water drinking-water bases",
                source_url=VGT3_URL, year="2022",
                notes=("region-wide: VGT3 2-1/a felszíni ivóvízbázisok; the register's base-level "
                       "surface-water list, not metered delivery. No coordinates published."),
                water_body=str(s["Érintett víztest neve"]).strip())
        elif name == "Tapolca":
            row.update(
                found_category="Groundwater", confidence="medium", status="found",
                evidence=(f"The town's own environmental programme states: '{TAPOLCA_QUOTE}' "
                          f"({TAPOLCA_QUOTE_EN}). The VGT3 register has only the town's reserve base "
                          f"('Tapolca tartalék vízbázis', type K, 500 m3/day, üzemen kívül), which "
                          f"matches the programme's statement that the town's own works is a reserve."),
                source_name="Tapolca Város Önkormányzata — környezetvédelmi program 2021-2026",
                source_url=TAPOLCA_URL, year="2021",
                notes=("settlement-level: the town's own document names the source of its supply. "
                       "Karst water counts as groundwater. Register cross-check: " + VGT3_URL))
        elif name in ERCSI_HU21:
            row.update(
                found_category="Bank filtration", confidence="medium", status="found",
                evidence=(f"Fejérvíz Zrt. told the county paper about the Ercsi well field: "
                          f"'{ERCSI_QUOTE}' ({ERCSI_QUOTE_EN}). The same article records the "
                          f"operator's statement that the bases in its area are 'egy része "
                          f"karsztvíz, egy része rétegvíz, egyetlen település esetében (Ercsi) "
                          f"parti szűrésű víz'."),
                source_name="Fejérvíz Zrt. (statement reported by Feol)",
                source_url=FEOL_URL, year="2021",
                notes=("settlement-level: the operator's own statement names the town among the ten "
                       "supplied from the Ercsi bank-filtered wells; the water body is the Danube, "
                       "whose level the article names as the controlling factor. VGT3 lists the "
                       "Ercsi base as operating, type Psz, 16,100 m3/day: " + VGT3_URL +
                       " . No coordinates published."),
                water_body="Duna")
        elif name == "Ács":
            row.update(
                found_category="Bank filtration", confidence="medium", status="found",
                evidence=("The town's environmental programme states: 'Ács város vízellátását a "
                          "Komárom, Koppánymonostoron lévő parti szűrésű vízműkutak biztosítják. A "
                          "vízbázis védőterületei Komárom …' (the town's water is supplied by the "
                          "bank-filtered waterworks wells at Komárom-Koppánymonostor). The VGT3 "
                          "register lists that base ('Kom.-Koppánymonostor') as operating, type "
                          "Psz, 5,000 m3/day, linked to the Danube in annex 2-1-e; the register's "
                          "only bases at Ács itself are future ones ('távlati')."),
                source_name="Ács Város Önkormányzata — környezetvédelmi program 2021-2026",
                source_url="https://www.acsvaros.hu/docs/acs_KVP.pdf", year="2021",
                notes=("settlement-level: the town's own programme names the base. Register "
                       "cross-check: " + VGT3_URL + " . No coordinates published."),
                water_body="Duna")
        elif name == "Sümeg":
            row.update(
                found_category="Groundwater", confidence="medium", status="found",
                evidence=("The local paper reports the operator's answer about the town's supply: "
                          "'Sümeg ivóvízellátását biztosító DRV Zrt. illetékese … megerősítette, "
                          "hogy … Sümeg ivóvízellátása továbbra is biztosított a nyirádi "
                          "vízbázisból' (the DRV official confirmed that Sümeg's supply continues "
                          "to come from the Nyírád water base). The VGT3 register lists the 'Nyirád "
                          "térségi vízmű' as an operating base with water-type code K (karsztvíz / "
                          "karst water), 43,200 m3/day."),
                source_name="Sümegi Szó (DRV Zrt. statement)",
                source_url="https://sumegiszo.com/2026/08/03/tajekoztatas-sumeg-vizellatasa-es-vizkorlatozas/",
                year="2026",
                notes=("settlement-level: the operator names the base that supplies the town; the "
                       "base's water type is read from the VGT3 register (karst counts as "
                       "groundwater). Register: " + VGT3_URL + " . The Nyírád base also supplies "
                       "Tapolca, whose own programme says so."))
        elif name in EDV_TORV_TOWNS:
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=(f"ÉDV Zrt. states for the regional systems it operates: '{EDV_TORV}' "
                          f"({EDV_TORV_EN}). The operator's own üzem page lists {name} in the "
                          f"service area of the {EDV_TOWN_UZEM[name]} Vízmű Üzem."),
                source_name="ÉDV Zrt. (Északdunántúli Vízmű)",
                source_url=EDV_ARC, year="2023",
                notes=("utility-level: the operator's statement for the Tatabánya-Oroszlány-Bicske "
                       "regional systems applied to a settlement its own üzem page names as served; "
                       "no settlement-level share published. Üzem page: https://edv.hu/uzemek/"
                       + EDV_TOWN_UZEM_SLUG.get(name, "") + " (read via Wayback on 2026-12-14)."))
        elif name in EDV_ESZTERGOM_TOWNS:
            row.update(
                status="needs check",
                evidence=(f"ÉDV Zrt. states for the Esztergom-Dorog regional system, whose service "
                          f"area its üzem page shows {name} in: '{EDV_ESZTERGOM}' "
                          f"({EDV_ESZTERGOM_EN}). The regional system therefore draws on both "
                          f"bank-filtered Danube water and karst water, and the source gives no "
                          f"share, so no kind can be shown to supply more than 50%."),
                source_name="ÉDV Zrt. (Északdunántúli Vízmű)",
                source_url=EDV_ARC, year="2023",
                notes=("Several intake types in the regional system that serves the settlement, and "
                       "no share published. Üzem page: https://edv.hu/uzemek/esztergom-dorog-vizmu-"
                       "uzem-2 (read via Wayback on 2026-12-14)."))
        elif name in BK_SERVED_HU21:
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=(f"BAKONYKARSZT Zrt. states: '{BK_STATEMENT}' ({BK_STATEMENT_EN}). The "
                          f"settlement is in the service area of the operator, which lists "
                          f"{name} in the settlement selector of its tariff pages."),
                source_name="BAKONYKARSZT Víz- és Csatornamű Zrt.",
                source_url=BK_URL, year="undated",
                notes=("utility-level: the operator's own statement for all its bases (84% karst, "
                       "16% confined groundwater — both groundwater) applied to a settlement in its "
                       "service area; no settlement-level share published. Service list: "
                       + BK_LIST_URL))
        elif name in FEV_SERVED_HU21:
            row.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=(f"Fejérvíz Zrt. states: '{FEV_STATEMENT}' ({FEV_STATEMENT_EN}). {name} is "
                          f"in the operator's own list of supplied settlements, and Ercsi is the "
                          f"only settlement the statement names as bank-filtered."),
                source_name="Fejérvíz Zrt. (statement reported by Feol)",
                source_url=FEOL_URL, year="2021",
                notes=("utility-level: the operator's statement for its whole area applied to a "
                       "settlement in its service list; both kinds it names (karst and confined "
                       "groundwater) are groundwater, so the category is not a majority guess. "
                       "Service list: " + FEV_URL))
        else:
            row["notes"] = "not searched (time box)"

        rows.append(row)

    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT}: {len(out)} rows")
    print(out.status.value_counts().to_dict())
    print(out.found_category.value_counts().to_dict())
    print(out.confidence.value_counts().to_dict())
    print(f"sourced population: "
          f"{out.loc[out.status == 'found', 'population'].sum() / out.population.sum() * 100:.1f}%")


# ÉDV üzem membership, built from EDV_UZEM so the two cannot drift apart.
EDV_TOWN_UZEM = {}
EDV_TOWN_UZEM_SLUG = {}
for slug, towns in EDV_UZEM.items():
    for t in towns:
        EDV_TOWN_UZEM[t] = {
            "tatabanya-tata-vizmu-uzem-2": "Tatabánya-Tata",
            "duna-volgyi-vizmu-uzem-2": "Duna-völgyi",
            "oroszlany-kisber-vizmu-uzem-2": "Oroszlány-Kisbér",
            "esztergom-dorog-vizmu-uzem-2": "Esztergom-Dorog",
        }[slug]
        EDV_TOWN_UZEM_SLUG[t] = slug
EDV_TORV_TOWNS = {t for s in ("tatabanya-tata-vizmu-uzem-2", "oroszlany-kisber-vizmu-uzem-2")
                  for t in EDV_UZEM[s]}
EDV_ESZTERGOM_TOWNS = set(EDV_UZEM["esztergom-dorog-vizmu-uzem-2"])
EDV_DUNAVOLGY_TOWNS = set(EDV_UZEM["duna-volgyi-vizmu-uzem-2"])
# Csór is in BAKONYKARSZT's tariff selector and in Fejérvíz's service list; Fejérvíz's own list
# (and its statement, in which Ercsi is the only bank-filtered settlement) is used for it, so it is
# dropped from the BAKONYKARSZT group.
BK_SERVED_HU21 = set(BK_SERVED) - {"Csór"}
FEV_SERVED_HU21 = set(FEV_SERVED)

if __name__ == "__main__":
    main()
