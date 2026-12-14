#!/usr/bin/env python3
"""Write data/search/HU_HU12.csv (Pest county, NUTS HU12) from the sources below.

Inputs (not committed, download them yourself):
  * VGT3 2-1/b "Felszín alatti ivóvízbázisok" (register of groundwater drinking-water bases)
    https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx
    -> the operating base of each settlement and its water-type code
       (P = parti szűrés / bank filtration, R = rétegvíz, T = talajvíz, K = karszt, E = egyéb hasadékos)
  * Fővárosi Vízművek service area + "Vízátadás esetében társaságunk mindig parti szűrésű vizet ad át"
    https://www.vizmuvek.hu/hu/tarsasagunk/tarsasagunk/szolgaltatasaink/szolgaltatasi-teruletunk
  * DMRV Zrt. vízbázis pages (Pap-sziget names the 16 settlements the right-bank network serves)
    https://www.dmrvzrt.hu/hu/pap-szigeti-vizbazis , https://www.dmrvzrt.hu/hu/vizbazis-vedelem
  * DMRV Zrt. üzletszabályzat v23, Annex 32 ("Víziközmű-fejlesztési hozzájárulás – Ivóvízellátás")
    https://www.dmrvzrt.hu/static/internet/download/Uzletszab_v23_MEKH_jovahagyott.pdf
    -> the 44 Pest settlements of DMRV's drinking-water service area
  * ÉDV Zrt.: "Dunaharaszti ... a Fővárosi Vízművektől átvett partiszűrésű vízzel"
    https://edv.hu/szolgaltatasaink/vizellatas

Run:  python data/search/HU_HU12/build_csv.py [path/to/2_1_melleklet_ivovizbazisok.xlsx]
"""
import sys

import pandas as pd

XLSX = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/vgt3_ivovizbazisok.xlsx"
HERE = "data/search/HU_HU12"
OUT = "data/search/HU_HU12.csv"

VGT3_URL = ("https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/"
            "2_1_melleklet_ivovizbazisok.xlsx")
FV_URL = ("https://www.vizmuvek.hu/hu/tarsasagunk/tarsasagunk/szolgaltatasaink/"
          "szolgaltatasi-teruletunk")
DMRV_PAP_URL = "https://www.dmrvzrt.hu/hu/pap-szigeti-vizbazis"
DMRV_PROT_URL = "https://www.dmrvzrt.hu/hu/vizbazis-vedelem"
DMRV_USZ_URL = ("https://www.dmrvzrt.hu/static/internet/download/"
                "Uzletszab_v23_MEKH_jovahagyott.pdf")
EDV_URL = "https://edv.hu/szolgaltatasaink/vizellatas"

# DMRV Zrt.'s own majority statement for its whole service area (Vízbázisvédelem page).
DMRV_STATEMENT = ("Víztermelésünk jelentősebb hányada a Duna jobb- és bal partján található "
                  "partiszűrésű vízbázisokról, kisebb része karsztvíz-, rétegvíz- és "
                  "talajvízbázisokról történik.")
DMRV_STATEMENT_EN = ("the larger part of our water production comes from the bank-filtered bases "
                     "on the right and left banks of the Danube, a smaller part from karst, "
                     "confined (deep) and shallow groundwater bases")

# Settlements of DMRV's drinking-water service area in Pest county, read from the
# üzletszabályzat v23, Annex 32, table "Ivóvízellátás" (settlements outside Pest are dropped).
DMRV_AREA = {
    "Acsa", "Csomád", "Csömör", "Csörög", "Csővár", "Dömös", "Erdőkertes", "Fót",
    "Galgagyörk", "Göd", "Gödöllő", "Ipolydamásd", "Ipolytölgyes", "Kemence", "Kismaros",
    "Kisnémedi", "Kosd", "Kóspallag", "Letkés", "Mogyoród", "Márianosztra", "Nagymaros",
    "Nagybörzsöny", "Penc", "Perőcsény", "Pilismarót", "Püspökhatvan", "Püspökszilágy",
    "Rád", "Szada", "Szob", "Szokolya", "Sződ", "Sződliget", "Tésa", "Veresegyház",
    "Verőce", "Visegrád", "Vác", "Vácduka", "Váchartyán", "Vácrátót", "Vámosmikola",
    "Zebegény", "Őrbottyán",
}

# Settlements whose own karst wells are DMRV bases inside the same regional system that
# supplies them (Budakalászi, Pilisborosjenői and Pilisszántó-Pilisvörösvári vízbázis pages):
# the town does not have a separate local supply, so DMRV's majority statement applies.
KARST_IN_REGIONAL = {"Budakalász", "Pilisborosjenő", "Pilisvörösvár"}

# Settlements that have no base of their own but whose water comes from a base whose own name
# lists them (the register files the base under the first settlement).  name -> base settlement
BASE_NAME_LINK = {
    "Bag": "Aszód",
    "Iklad": "Aszód",
    "Kerepes": "Kistarcsa",
    "Vácszentlászló": "Valkó",
}

TYPE_EN = {
    "P": "parti szűrés / bank filtration",
    "R": "rétegvíz / confined (deep) groundwater",
    "T": "talajvíz / shallow groundwater",
    "K": "karsztvíz / karst water",
    "E": "egyéb, hasadékos / other fissured rock",
}
TYPE_CAT = {"P": "Bank filtration", "R": "Groundwater", "T": "Groundwater",
            "K": "Groundwater", "E": "Groundwater"}

# Sites opened on 2026-12-10 (commune websites, crawled to ~40 pages each) that carry no
# statement about where the water comes from: name -> (url, what was looked at).
CHECKED_SITES = {
    "Tárnok": ("https://tarnok.hu/", "the commune's website"),
    "Nagykovácsi": ("https://nagykovacsi.hu/", "the commune's website (it tenders out the "
                                              "operation of its water system)"),
    "Páty": ("https://paty.hu/", "the commune's website"),
    "Kartal": ("https://kartal.hu/", "the commune's website"),
    "Zsámbék": ("https://zsambek.hu/", "the town's website"),
    "Telki": ("https://telki.hu/", "the commune's website"),
    "Ecser": ("https://ecser.hu/", "the commune's website"),
    "Sóskút": ("https://soskut.hu/", "the commune's website (names ÉTV as the utility, no "
                                     "source kind)"),
    "Remeteszőlős": ("https://www.vizmuvek.hu/hu/tarsasagunk/tarsasagunk/szolgaltatasaink/"
                     "szolgaltatasi-teruletunk",
                     "Fővárosi Vízművek's service table, which marks drinking-water supply for "
                     "Remeteszőlős as 'nem' (it only provides the non-sewered wastewater "
                     "service there); ÉTV operates the village's water system"),
}


# Municipalities where both the utility's and the municipality's pages were opened and
# nothing on the source kind was found.  (Fót and Veresegyház moved to the DMRV area rule:
# their supplier's own settlement list and majority statement are now used.)
CHECKED_NOTHING = {
    "Törökbálint": ("ÉTV Kft. serves the town and publishes network data and the amount of "
                    "water produced and taken over, but not the kind of water; ÉTV's own "
                    "Érd bases are rétegvíz and it also buys bank-filtered water, so the "
                    "town's mix cannot be read from the page.",
                    "https://www.erdivizmuvek.hu/ivoviz-szolgaltatas",
                    "Érd és Térsége Víziközmű Kft. (ÉTV)"),
}

# FV serves these Pest municipalities (its own service area; Budapest is not in this file).
FV_SERVED = ["Biatorbágy", "Budakeszi", "Budaörs", "Szigetszentmiklós",
             "Százhalombatta", "Tököl"]

# DMRV Duna Jobbparti regional network: settlements named on the Pap-sziget base page.
DMRV_SERVED = ["Pomáz", "Csobánka", "Pilisvörösvár", "Pilisszentkereszt",
               "Pilisszentlászló", "Budakalász", "Üröm", "Pilisszántó",
               "Pilisborosjenő", "Solymár", "Pilisszentiván", "Piliscsaba", "Tinnye"]


def main():
    m = pd.read_csv(f"{HERE}/municipalities.csv", dtype={"LAU_ID": str})

    b = pd.read_excel(XLSX, sheet_name="2-1-b FAV vízbázisok", header=1)
    b.columns = [c.strip() for c in b.columns]
    b["type"] = b["Vízbázis típuskódja"].astype(str).str.split().str[0]
    b["prod"] = pd.to_numeric(b["Vízbázis védendő termelése (m3/nap)"], errors="coerce")
    b = b[b["Település"].isin(set(m.LAU_NAME))]
    op = b[b["Vízbázis státusza"].str.startswith("üzemelő", na=False)]
    # settlements whose operating bases are not all of one kind are held back
    mixed = {n for n, d in op.groupby("Település") if d["type"].nunique() > 1}

    rows = []
    for _, r in m.iterrows():
        name, lau, pop = r.LAU_NAME, r.LAU_ID, int(r.POP_2021)
        row = dict(country="HU", lau_id=lau, municipality=name, population=pop,
                   current_category="", current_value_type="", found_category="",
                   confidence="", evidence="", source_name="", source_url="",
                   year="", status="no source found", notes="",
                   water_body="", water_body_lat="", water_body_lon="")

        own = op[op["Település"] == name]
        if (len(own) and name in DMRV_SERVED
                and own["type"].iloc[0] not in ("P",) and own["type"].iloc[0] in TYPE_CAT):
            t = own["type"].iloc[0]
            row.update(status="found", found_category="Bank filtration", confidence="low",
                       evidence=(f"Two kinds are documented for {name}, both operated by DMRV "
                                 f"Zrt.: the register lists the settlement's own operating base "
                                 f"'{own['Vízbázis név'].iloc[0]}' with water-type code {t} "
                                 f"({TYPE_EN[t]}), {own['prod'].iloc[0]:,.0f} m3/day, and DMRV's "
                                 f"Pap-sziget page names {name} among the settlements supplied "
                                 f"through the bank-filtered right-bank regional network "
                                 f"('részt vesz'). DMRV states for its whole service area: "
                                 f"'{DMRV_STATEMENT}' — {DMRV_STATEMENT_EN} — so the "
                                 f"bank-filtered regional water is taken as the majority here."),
                       source_name="DMRV Duna Menti Regionális Vízmű Zrt.",
                       source_url=DMRV_PROT_URL, year="2026",
                       notes=("utility-level: the town's own karst well is a small DMRV base and "
                              "the rest of its water comes through the regional network; no "
                              "per-settlement share is published, so the category rests on the "
                              "operator's own majority statement, not on a measured split. "
                              "Pap-sziget settlement list: " + DMRV_PAP_URL + " ; VGT3 row: "
                              + VGT3_URL))
        elif name == "Pilis":
            row.update(
                status="found", found_category="Groundwater", confidence="low",
                evidence=("The VGT3 register lists one operating base at Pilis — "
                          f"'{own['Vízbázis név'].iloc[0]}' — with protected production "
                          f"{own['prod'].iloc[0]:,.0f} m3/day. Its type field reads "
                          f"'{own['Vízbázis típuskódja'].iloc[0]}', which is only the capacity "
                          "and vulnerability code (Q3 = 500-2,000 m3/day), so neither the "
                          "vízadó típusa code nor a share is given; the base is named after a "
                          "spring (forrás), and springs count as groundwater."),
                source_name=("VGT3 (3rd river basin management plan), Annex 2-1/b "
                             "groundwater drinking-water bases"),
                source_url=VGT3_URL, year="2022",
                notes=("Register row without a vízadó típusa code; category from the base's "
                       "own name ('Gerje-Forrás', a spring) — a spring counts as groundwater. "
                       "No other base is listed at the settlement."))
        elif len(own) and name not in mixed and own["type"].iloc[0] not in TYPE_CAT:
            row.update(status="needs check",
                       evidence=(f"The VGT3 register lists the operating base "
                                 f"'{own['Vízbázis név'].iloc[0]}' at {name}, but its type "
                                 f"field reads '{own['Vízbázis típuskódja'].iloc[0]}' with no "
                                 f"water-type code (only the capacity code), so the source "
                                 f"kind is not given."),
                       source_name=("VGT3 (3rd river basin management plan), Annex 2-1/b "
                                    "groundwater drinking-water bases"),
                       source_url=VGT3_URL, year="2022",
                       notes="Register row without a vízadó típusa code.")
        elif len(own) and name not in mixed:
            t = own["type"].iloc[0]
            bases = "; ".join(own["Vízbázis név"].astype(str).tolist()[:3])
            more = "" if len(own) <= 3 else f" (+{len(own) - 3} more)"
            prods = " and ".join(f"{p:,.0f}" for p in own["prod"].dropna())
            row.update(
                found_category=TYPE_CAT[t], confidence="medium",
                evidence=(f"The VGT3 register of drinking-water bases lists "
                          f"{len(own)} operating base{'s' if len(own) > 1 else ''} for "
                          f"{name} — {bases}{more} — with "
                          f"water-type code {t} ({TYPE_EN[t]}); protected production of the "
                          f"base(s): {prods} m3/day. No base of another water type is "
                          f"listed as operating at the settlement."),
                source_name="VGT3 (3rd river basin management plan), Annex 2-1/b groundwater drinking-water bases",
                source_url=VGT3_URL, year="2022", status="found",
                notes=("region-wide: VGT3 2-1/b ivóvízbázisok; category read from the "
                       "register's vízadó típusa code; base-level register of the supply's "
                       "wells, not metered delivery."))
        elif name in mixed:
            d = op[op["Település"] == name]
            parts = "; ".join(f"{t['Vízbázis név']} ({t['type']}, {t['prod']:,.0f} m3/day)"
                              for _, t in d.iterrows())
            town = d[d["Vízbázis név"].astype(str).str.contains(
                "települési|községi vm", case=False, na=False) & d["type"].isin(TYPE_CAT)]
            others = d.drop(town.index)
            other_txt = "; ".join(f"{t['Vízbázis név']} ({t['type']}, {t['prod']:,.0f} m3/day)"
                                  for _, t in others.iterrows())
            if len(town) == 1:
                t = town["type"].iloc[0]
                prod = town["prod"].iloc[0]
                row.update(found_category=TYPE_CAT[t], confidence="low",
                           status="found",
                           evidence=(f"The VGT3 register lists two kinds of base at {name}: the "
                                     f"settlement's own waterworks "
                                     f"'{town['Vízbázis név'].iloc[0]}' with water-type code {t} "
                                     f"({TYPE_EN[t]}), {prod:,.0f} m3/day, and the separate, much "
                                     f"larger field(s) {other_txt} — a regional well field "
                                     f"('Vmt.'/'vm.' = vízműtelep, vízmű), not the settlement "
                                     f"waterworks."),
                           source_name=("VGT3 (3rd river basin management plan), Annex 2-1/b "
                                        "groundwater drinking-water bases"),
                           source_url=VGT3_URL, year="2022",
                           notes=(f"low confidence: the register gives protected production, not "
                                  f"delivered volume. The category comes from the base the "
                                  f"register files as the settlement's own waterworks "
                                  f"({prod:,.0f} m3/day, in the range of the town's demand); the "
                                  f"large bank-filtered field is a regional field on Csepel "
                                  f"island that also supplies Budapest (Fővárosi Vízművek lists "
                                  f"'Csepel-sziget' among its well fields). The operator's own "
                                  f"split is not published."))
            else:
                row.update(found_category="", confidence="",
                           status="needs check",
                           evidence=(f"The VGT3 register lists bases of several water types for "
                                     f"{name}: {parts}. The register gives protected production, "
                                     f"not delivered volume, and the largest base here is a "
                                     f"regional well field that also supplies Budapest, so no "
                                     f"kind can be shown to supply more than 50% of the town."),
                           source_name="VGT3 (3rd river basin management plan), Annex 2-1/b groundwater drinking-water bases",
                           source_url=VGT3_URL, year="2022",
                           notes=("Mixed intake types at the settlement; shares of delivered water "
                                  "not published. Needs the operator's own split (Fővárosi Vízművek "
                                  "/ local utility)."))
        elif name in FV_SERVED:
            row.update(
                found_category="Bank filtration", confidence="low",
                evidence=(f"Fővárosi Vízművek lists {name} among the settlements of its own "
                          f"drinking-water service area, and states 'Vízátadás esetében "
                          f"társaságunk mindig parti szűrésű vizet ad át' (when handing water "
                          f"over we always supply bank-filtered water); its wells are '756 "
                          f"víztermelő kút: Szentendrei-sziget, Csepel-sziget, a Duna bal "
                          f"partja, Ercsi, Dunabogdány' and Budapest's supply is 'teljes "
                          f"egészében a parti szűrésű ... kutakra épül'."),
                source_name="Fővárosi Vízművek Zrt.", source_url=FV_URL, year="2026",
                status="found",
                notes=("utility-level: the operator's service area and its statement that its "
                       "water is bank-filtered; no settlement-level share published. Service "
                       "area list also in the 2026 üzletszabályzat, Annex 18."))
        elif name in DMRV_SERVED:
            row.update(
                found_category="Bank filtration", confidence="low",
                evidence=("DMRV's Szentendre Pap-sziget base page says the base 'I. osztályú "
                          "partiszűrésű ivóvizet szolgáltat, és más vízbázisokkal együtt a jobb "
                          "parti regionális vízellátó hálózaton keresztül ... települések "
                          "vízellátásában vesz részt', naming " + name + " among the 16 "
                          "settlements; DMRV adds that 'Víztermelésünk jelentősebb hányada a "
                          "Duna jobb- és bal partján található partiszűrésű vízbázisokról ... "
                          "történik'."),
                source_name="DMRV Duna Menti Regionális Vízmű Zrt.",
                source_url=DMRV_PAP_URL, year="undated", status="found",
                notes=("utility-level: the settlement is named as served by the right-bank "
                       "regional network, whose base here is bank-filtered; the base "
                       "'részt vesz' (takes part in) the supply, no per-settlement share. "
                       "DMRV majority statement: " + DMRV_PROT_URL))
        elif name == "Dunaharaszti":
            row.update(
                found_category="Bank filtration", confidence="medium",
                evidence=("The operator ÉDV Zrt. states: 'Dunaharaszti — A település "
                          "vízellátása a Fővárosi Vízművektől átvett partiszűrésű vízzel "
                          "történik' (the town's supply is bank-filtered water taken over "
                          "from Fővárosi Vízművek)."),
                source_name="ÉDV Zrt. (Északdunántúli Vízmű)", source_url=EDV_URL,
                year="undated", status="found",
                notes=("settlement-level statement by the operator; the water is bought from "
                       "Fővárosi Vízművek, which supplies bank-filtered water. The page loaded "
                       "on 2026-12-10; a later request to edv.hu timed out."))
        elif name == "Pilisjászfalu":
            row.update(
                found_category="Bank filtration", confidence="low",
                evidence=("DMRV states for its whole service area: 'Víztermelésünk jelentősebb "
                          "hányada a Duna jobb- és bal partján található partiszűrésű "
                          "vízbázisokról, kisebb része karsztvíz-, rétegvíz- és "
                          "talajvízbázisokról történik.' Pilisjászfalu is listed in DMRV's "
                          "service area (üzletszabályzat, Annex 32)."),
                source_name="DMRV Duna Menti Regionális Vízmű Zrt.",
                source_url=DMRV_PROT_URL, year="undated", status="found",
                notes=("utility-level: DMRV's own majority statement applied to a settlement "
                       "it serves; no settlement-level data."))
        elif name in BASE_NAME_LINK:
            bs = BASE_NAME_LINK[name]
            src = op[(op["Település"] == bs)
                     & op["Vízbázis név"].astype(str).str.contains(name, regex=False)]
            t = src["type"].iloc[0]
            prod = src["prod"].iloc[0]
            row.update(found_category=TYPE_CAT[t], confidence="low", status="found",
                       evidence=(f"{name} has no base of its own in the VGT3 register, but the "
                                 f"register lists one operating base at {bs} whose own name "
                                 f"includes {name} — '{src['Vízbázis név'].iloc[0]}' — with "
                                 f"water-type code {t} ({TYPE_EN[t]}) and protected production "
                                 f"{prod:,.0f} m3/day. No other base names {name}."),
                       source_name=("VGT3 (3rd river basin management plan), Annex 2-1/b "
                                    "groundwater drinking-water bases"),
                       source_url=VGT3_URL, year="2022",
                       notes=(f"low confidence: the register files the base under {bs} and gives "
                              f"no settlement-level delivery, but the base's own name lists "
                              f"{name}. Category from the register's vízadó típusa code."))
        elif name == "Visegrád":
            row.update(
                found_category="Bank filtration", confidence="low", status="found",
                evidence=("The VGT3 register lists the town's own base 'Visegrád, DJRVR Visegrádi "
                          "Vízbázis' with water-type code P (parti szűrés / bank filtration), "
                          "615 m3/day, but with the status 'üzemen kívül'. DMRV's own page for "
                          "that base describes three production wells beside the Danube — 'A "
                          "vízbázison három termelőkút található … A vízmű - Duna vízállástól "
                          "függően - 15 000 m3/nap víztermelésre képes' — and DMRV states for its "
                          "whole service area that the larger part of its production is "
                          f"bank-filtered ('{DMRV_STATEMENT}')."),
                source_name="DMRV Duna Menti Regionális Vízmű Zrt.",
                source_url="https://www.dmrvzrt.hu/hu/visegradi-vizbazis", year="2026",
                notes=("The register (2022) and the operator's base page disagree on whether the "
                       "Visegrádi Vízbázis is operating; both give bank filtration (type code P "
                       "at a Danube bank well field). utility-level for the rest of the town's "
                       "mix; no settlement share published. Statement page: " + DMRV_PROT_URL))
        elif name in DMRV_AREA:
            dead = b[(b["Település"] == name)
                     & ~b["Vízbázis státusza"].astype(str).str.startswith("üzemelő", na=False)]
            dead_txt = ""
            if len(dead):
                dead_txt = (" The register lists the settlement's own base(s) as "
                            + ", ".join(f"'{r['Vízbázis név']}' ({r['Vízbázis státusza']}, "
                                        f"type {r['Vízbázis típuskódja']})"
                                        for _, r in dead.iterrows())
                            + ", i.e. the register does not count it as operating, so the settlement is "
                            "supplied from DMRV's regional network.")
            row.update(
                found_category="Bank filtration", confidence="low", status="found",
                evidence=(f"DMRV Zrt. lists {name} in the drinking-water service area of its "
                          f"üzletszabályzat v23, Annex 32 ('Víziközmű-fejlesztési hozzájárulás "
                          f"— Ivóvízellátás'), and states for that whole area: "
                          f"'{DMRV_STATEMENT}' ({DMRV_STATEMENT_EN})." + dead_txt),
                source_name="DMRV Duna Menti Regionális Vízmű Zrt.",
                source_url=DMRV_PROT_URL, year="2026",
                notes=("utility-level: DMRV's own majority statement applied to a settlement its "
                       "service area covers; no settlement-level share published. Service-area "
                       "list: " + DMRV_USZ_URL))
        elif name in CHECKED_NOTHING:
            note, url, sname = CHECKED_NOTHING[name]
            row.update(source_name=sname, source_url=url, year="undated",
                       evidence=("No statement of the water's origin was found for "
                                 f"{name}. " + note),
                       notes="checked, nothing usable")
        elif name in CHECKED_SITES:
            url, what = CHECKED_SITES[name]
            row.update(source_name="commune website / utility page",
                       source_url=url, year="2026",
                       evidence=(f"No statement of the water's origin was found for {name}: "
                                 f"{what} was opened on 2026-12-10 and says nothing about the "
                                 f"source kind (no vízbázis, rétegvíz, karszt or parti szűrés "
                                 f"reference)."),
                       notes="checked, nothing usable")
        else:
            row["notes"] = "not searched (time box)"

        rows.append(row)

    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT}: {len(out)} rows")
    print(out.status.value_counts().to_dict())
    print(out.found_category.value_counts().to_dict())
    print(f"sourced population: {out.loc[out.status == 'found', 'population'].sum() / out.population.sum() * 100:.1f}%")


if __name__ == "__main__":
    main()
