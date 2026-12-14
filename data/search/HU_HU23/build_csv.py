#!/usr/bin/env python3
"""Write data/search/HU_HU23.csv (Southern Transdanubia, NUTS HU23) from the sources below.

Inputs (not committed, download them yourself):
  * VGT3 2-1/b "Felszín alatti ivóvízbázisok" (register of groundwater drinking-water bases)
    https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx
    -> the operating bases of each settlement and their water-type code
       (P/Psz = parti szűrés / bank filtration, R = rétegvíz, T = talajvíz, K = karszt,
        E = egyéb hasadékos, H = egyéb, nem besorolható)
  * the same workbook, 2-1-a "Felszíni ivóvízbázisok" (surface-water bases: Balaton, Duna, canals)
  * Tettye Forrásház Zrt. (Pécs): "Vízminőség" (origin of the water of its supply area)
    https://www.tettyeforrashaz.hu/vizminoseg + the served-settlement list
    https://www.tettyeforrashaz.hu/uzemeltetes
  * Szekszárd: the new Danube bank-filtered base at Fadd (magyarepitok.hu, MTI, 2015-11) and
    E.R.Ö.V. Víziközmű Zrt.'s 2026 drought notice (Danube level controls the town's supply)
    https://magyarepitok.hu/evtizedekre-megoldottak-szekszard-ivovizellatasat
    https://www.erovzrt.hu/felhivas-visszafogott-vizhasznalatra/
  * Komló: the town's vízkárelhárítási terv + környezetvédelmi program (2022/2023), which names
    the two well fields of the regional system (Budafa 22, Liget 7); both are registered in
    VGT3 2-1/b under the neighbouring settlements Mánfa ("Komló-Mánfa-Kőlyuk") and Liget
    ("Komló-Liget vb.") with type R
    https://www.komloonk.hu/userfiles/fajlok/Előterjesztések_2023/04.26/16.Települési Vízkárelhárítási Terv és Környezetvédelmi program elfogadása.pdf
  * LikeBalaton (2024-09-29), quoting DRV Zrt.: the tap water of the Balaton south shore comes
    from the Balatonszéplak surface-water plant's Balaton raw water
    https://likebalaton.hu/telepules/zamardi/hireink/budos-csapviz-a-balaton-parti-telepuleseken-mi-all-a-hatterben-381280/

Run:  python data/search/HU_HU23/build_csv.py [path/to/2_1_melleklet_ivovizbazisok.xlsx]
"""
import sys

import pandas as pd

XLSX = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/hu23/vgt3.xlsx"
HERE = "data/search/HU_HU23"
OUT = "data/search/HU_HU23.csv"

VGT3_URL = ("https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/"
            "2_1_melleklet_ivovizbazisok.xlsx")
VGT3_NAME = ("VGT3 (3rd river basin management plan), Annex 2-1/b groundwater "
             "drinking-water bases")
VGT3A_NAME = ("VGT3 (3rd river basin management plan), Annex 2-1/a surface-water "
              "drinking-water bases")
TETTYE_URL = "https://www.tettyeforrashaz.hu/vizminoseg"
TETTYE_LIST_URL = "https://www.tettyeforrashaz.hu/uzemeltetes"
TETTYE_NAME = "Tettye Forrásház Zrt. (Pécs)"
SZEKSZARD_URL = "https://magyarepitok.hu/evtizedekre-megoldottak-szekszard-ivovizellatasat"
SZEKSZARD_NAME = "Magyar Építők — „Évtizedekre megoldották Szekszárd ivóvízellátását” (MTI, 2015)"
EROV_URL = "https://www.erovzrt.hu/felhivas-visszafogott-vizhasznalatra/"
KOMLO_URL = ("https://www.komloonk.hu/userfiles/fajlok/El%C5%91terjeszt%C3%A9sek_2023/04.26/"
             "16.Telep%C3%BCl%C3%A9si%20V%C3%ADzk%C3%A1relh%C3%A1r%C3%ADt%C3%A1si%20Terv%20"
             "%C3%A9s%20K%C3%B6rnyezetv%C3%A9delmi%20program%20elfogad%C3%A1sa.pdf")
KOMLO_NAME = ("Komló Város Önkormányzata — Települési Vízkárelhárítási Terv és "
              "Környezetvédelmi program (2022-2027)")
LIKEBALATON_URL = ("https://likebalaton.hu/telepules/zamardi/hireink/"
                   "budos-csapviz-a-balaton-parti-telepuleseken-mi-all-a-hatterben-381280/")
LIKEBALATON_NAME = "LikeBalaton (Mediaworks) — „Büdös csapvíz a Balaton-parti településeken” (2024-09-29)"

TYPE_EN = {
    "P": "parti szűrés / bank filtration",
    "Psz": "parti szűrés / bank filtration",
    "R": "rétegvíz / confined (deep) groundwater",
    "T": "talajvíz / shallow groundwater",
    "K": "karsztvíz / karst water",
    "E": "egyéb, hasadékos / other fissured rock",
    "H": "egyéb, nem besorolható / other, unclassified",
}
TYPE_CAT = {"P": "Bank filtration", "Psz": "Bank filtration", "R": "Groundwater",
            "T": "Groundwater", "K": "Groundwater", "E": "Groundwater", "H": "Groundwater"}

OPERATING = {"üzemelő", "üzemelő, kisebb termeléssel"}

# Bases the register files under one settlement but names as another town's supply. Key = the
# settlement whose row must not count the base; value = substring of the base name.
FOREIGN_BASES = {"Fadd": "Szekszárd vízmű"}

# Water body of register rows that the 2-1-e link sheet joins to a surface water body (the 2-1-b
# sheet itself carries no water body name for a groundwater base).
WATER_BODY_2_1_E = {
    "Mohács": ("Duna (Sió torkolat–országhatár között)",
               "the 2-1-e link sheet joins the operating base 'Mohács PMRV (regionális)' to the "
               "surface water body AOC755 'Duna Sió torkolat–országhatár között' "
               "('részben benne', partly inside)"),
}

# --- gap pass: rows that do not come from the VGT3 register -----------------
# Each entry: category, confidence, evidence (EN with the original wording in brackets),
# source_name, source_url, year, notes, water_body.

TETTYE_SERVED = """Aranyosgadány Bakonya Bicsérd Boda Bogád Cserkút Gyód Keszü Kozármisleny
Kökény Kővágószőlős Kővágótöttös Nagykozár Pellérd Pécs Romonya Szalánta Túrony Zók""".split()

TETTYE_QUOTE = ("A pécsiek és a környéken élők szomját legnagyobbrészt felszín alatti "
                "vízbázisokból származó ivóvíz oltja három saját vízbázisból: legnagyobb "
                "arányban a város határában lévő pellérdi és tortyogói mélyfúrású kutakból "
                "termelt kiváló minőségű rétegvíz, emellett a város felett fakadó Tettye-forrás "
                "karsztvize kerül a pécsi hálózatba. A saját vízmennyiséget a Dunántúli "
                "Regionális Vízműtől átvett ivóvíz egészíti ki.")
TETTYE_QUOTE_EN = ("the thirst of the people of Pécs and the surrounding area is quenched "
                   "for the most part by drinking water from subsurface bases, from three of "
                   "its own bases: in the largest proportion the confined (deep) groundwater "
                   "produced from the deep boreholes at Pellérd and Tortyogó at the edge of the "
                   "town, and the karst water of the Tettye spring rising above the town also "
                   "enters the Pécs network; the own quantity is supplemented by water taken "
                   "over from the Dunántúli Regionális Vízmű")

OVERRIDES = {}

for _t in TETTYE_SERVED:
    OVERRIDES[_t] = dict(
        cat="Groundwater", conf="low",
        evidence=(f'Tettye Forrásház Zrt., the operator of the town, states for its whole supply '
                  f'area: "{TETTYE_QUOTE}" ({TETTYE_QUOTE_EN}). Both kinds it names are '
                  f'subsurface: confined groundwater from the Pellérd and Tortyogó boreholes '
                  f'("legnagyobb arányban", in the largest proportion) and karst water from the '
                  f'Tettye spring.'),
        source_name=TETTYE_NAME, source_url=TETTYE_URL, year="undated",
        notes=('utility-level: the operator states that the water of Pécs and its surroundings '
               'is "legnagyobbrészt" (for the most part) subsurface and gives no per-settlement '
               'share; applied to a settlement in its served-settlement list. Service list: '
               + TETTYE_LIST_URL),
        wb="", wlat="", wlon="")

OVERRIDES.update({
    "Szekszárd": dict(
        cat="Bank filtration", conf="medium",
        evidence=('The register of drinking-water bases lists Szekszárd\'s supply under the '
                  'village of Fadd: "Fadd partiszűrésű vízbázis (Szekszárd vízmű)", status '
                  '"üzemelő" (operating), type code "P, T" (parti szűrés = bank filtration, '
                  'talajvíz = shallow groundwater), protected production 6,208 m3/day. The town\'s '
                  'own two bases are registered as not operating ("Szekszárd Lőtéri vb.", type T, '
                  '"üzemen kívül leállóban"; "Szekszárd-Gemenci kirándulóközpont", reserve, '
                  '27 m3/day). The 2015 report of the project that built the base: "A 2012-ben '
                  'indult projekt keretében a faddi Duna-parton nyolc parti szűrésű kutat fúrtak, '
                  'Bogyiszlón új tisztítóművet építettek … A Dunától közel húsz kilométernyi '
                  'távvezetéken juttatják el az ivóvizet Szekszárdra." (eight bank-filtered wells '
                  'on the Danube bank at Fadd … the water is carried to Szekszárd on a pipeline '
                  'almost twenty kilometres long). The operator E.R.Ö.V. Víziközmű Zrt. confirms '
                  'the link in 2026: "Szekszárd vízellátásában a Duna vízállása kulcs szerepet '
                  'játszik … a víztermelő kutak kapacitását csökkentenünk kellett." (the Danube\'s '
                  'water level plays a key role in Szekszárd\'s supply … the capacity of the '
                  'production wells had to be reduced).'),
        source_name=VGT3_NAME, source_url=VGT3_URL, year="2022",
        notes=('region-wide: VGT3 2-1/b ivóvízbázisok; the base that supplies the town is '
               'registered under the neighbouring village Fadd and its name states the link '
               '("Szekszárd vízmű"). Settlement-level corroboration: ' + SZEKSZARD_URL + ' (2015) '
               'and the operator\'s 2026 notice ' + EROV_URL + '. Capacity is not delivered '
               'volume, and the type code carries a second kind (T) of 500 m3/day elsewhere in '
               'the village.'),
        wb="Duna (Fadd)", wlat="", wlon=""),
    "Komló": dict(
        cat="Groundwater", conf="medium",
        evidence=('The town\'s own plan describes its regional supply system as two well fields: '
                  '"A térségi vízellátó rendszert a Budafa vízbázis 22 db (ebből 3 db tartalék) és '
                  'a Liget vízbázis 7 db (ebből 2 db üzemen kívül helyezve) alkotja. … A vízmű '
                  'kapacitása: 6000 m3/d" (the regional supply system is made up of the Budafa '
                  'base with 22 units, 3 of them reserve, and the Liget base with 7, 2 of them '
                  'out of operation; the works\' capacity is 6,000 m3/day). Both bases are in the '
                  'VGT3 register under the neighbouring settlements: "Komló-Mánfa-Kőlyuk" (Mánfa, '
                  'operating, type R = rétegvíz / confined groundwater, 5,400 m3/day) and '
                  '"Komló-Liget vb." (Liget, operating, type R, 3,500 m3/day).'),
        source_name=KOMLO_NAME, source_url=KOMLO_URL, year="2022",
        notes=('settlement-level: the town\'s plan names the two bases that supply it and the '
               'VGT3 register types both as R (rétegvíz / confined groundwater, 8,900 m3/day '
               'together): ' + VGT3_URL + '. The plan also states that the municipality has no '
               'designated surface drinking-water base ("Komló a jogszabály szerint kijelölt '
               'felszíni ivóvízbázist … sem érint").'),
        wb="", wlat="", wlon=""),
})

# Balatonszéplak surface-water plant (registered in VGT3 2-1-a under Siófok, 23,000 m3/day on
# Balaton); the 2024 news report names these settlements among those whose tap water came from it.
BALATONSZEPLAK = ["Zamárdi", "Ságvár", "Balatonendréd"]
for _t in BALATONSZEPLAK:
    OVERRIDES[_t] = dict(
        cat="Surface water", conf="low",
        evidence=('DRV Zrt.\'s explanation of the smell of the tap water on the Balaton shore, '
                  'reported by the county news site: "A Dunántúli Regionális Vízmű Zrt. (DRV) '
                  'tájékoztatása szerint a Balatonból származó ivóvíz kellemetlen szaga a tóban '
                  'bekövetkezett jelentős algavirágzásra vezethető vissza. … Ez a keveredés kihatott '
                  'a balatonszéplaki felszíni vízmű nyersvizére is" (according to DRV, the '
                  'unpleasant smell of the drinking water originating from Balaton goes back to a '
                  'major algal bloom in the lake … this mixing also affected the raw water of the '
                  'Balatonszéplak surface-water plant). The article lists the settlements where '
                  'the smell was noticed: "több községben, például Zamárdiban, Siófokon, Ságváron '
                  'és Balatonendréd környékén is tapasztalták".'),
        source_name=LIKEBALATON_NAME, source_url=LIKEBALATON_URL, year="2024",
        notes=('utility-level: the plant is the Balatonszéplak surface-water works, registered in '
               'VGT3 2-1-a under Siófok as "Balaton, Balatonszéplak", operating, treatment class '
               'A1, 23,000 m3/day on the water body Balaton (' + VGT3_URL + '); the news report '
               'names the settlement among those supplied with that water, but no share is '
               'published.'),
        wb="Balaton", wlat="", wlon="")


# Settlements searched one by one in this pass where nothing usable was found: the note says
# what was checked, so the next pass does not start from zero.
SEARCHED = {
    "Balatonlelle": ("DRV Zrt. runs a Balatonlelle ivóvíz-művezetőség "
                     "(https://www.drv.hu/uzemvezetosegeink, Wayback 2026-05-15) and the town's "
                     "own VGT3 base (Balatonlelle vb., type R) is out of operation, but no page "
                     "of DRV or of the town states the kind of water the town receives; the "
                     "operator's regional split (20-30% surface, 30-40% bank-filtered/confined, "
                     "40-45% karst) has no majority."),
    "Balatonboglár": ("Operator is DRV Zrt. (balatonboglar.hu/ugyintezes/vizszolgaltatas, opened "
                      "2026-12-14: a contact page only, no statement of origin); both VGT3 bases "
                      "at the town are reserve or out of operation."),
    "Harkány": ("Searched for ivóvíz / vízbázis: the town's and the spa's pages describe the "
                "thermal medicinal water only ('gyógyvíz'), not the drinking water. Baranya-Víz "
                "Zrt.'s 2023 report says the Harkány area takes water over from Tettye Forrásház "
                "Zrt.'s Harkány regional system ('A harkányi területen már 2022 évben el kellett "
                "indítanunk Tettye Forrásház Zrt.-től a Harkányi regionális rendszerről való "
                "vízátvételt'), whose intake kind is not stated."),
}


def load_vgt3(path):
    b = pd.read_excel(path, sheet_name="2-1-b FAV vízbázisok", header=1)
    a = pd.read_excel(path, sheet_name="2-1-a FEV vízbázisok", header=1)
    b.columns = [str(c).strip() for c in b.columns]
    a.columns = [str(c).strip() for c in a.columns]
    b["Tel"] = b["Település"].astype(str).str.strip()
    a["Tel"] = a["Település"].astype(str).str.strip()
    return a, b


def num(x):
    try:
        v = float(str(x).replace(",", ".").replace("\u00a0", "").strip())
    except (TypeError, ValueError):
        return 0.0
    return v if v == v else 0.0


def main():
    m = pd.read_csv(f"{HERE}/municipalities.csv", dtype={"LAU_ID": str})
    a, b = load_vgt3(XLSX)
    names = set(m["LAU_NAME"])

    b = b[b["Tel"].isin(names)].copy()
    a = a[a["Tel"].isin(names)].copy()
    b["op"] = b["Vízbázis státusza"].isin(OPERATING)
    a["op"] = a["Vízbázis státusza"].isin(OPERATING)
    b["type"] = (b["Vízbázis típuskódja"].astype(str).str.strip()
                 .str.split().str[0].str.strip(","))
    b["prod"] = b["Vízbázis védendő termelése (m3/nap)"].map(num)
    a["prod"] = a["Vízbázis védendő termelése (m3/nap)"].map(num)

    rows = []
    for _, r in m.iterrows():
        name, lau, pop = r["LAU_NAME"], r["LAU_ID"], r["POP_2021"]
        rows.append(dict(country="HU", lau_id=lau, municipality=name,
                         population=int(pop) if pop == pop else "",
                         current_category="", current_value_type="",
                         found_category="", confidence="", evidence="", source_name="",
                         source_url="", year="", status="no source found", notes="",
                         water_body="", water_body_lat="", water_body_lon=""))
        row = rows[-1]

        g = b[b["Tel"] == name]
        s = a[a["Tel"] == name]
        if name in FOREIGN_BASES:            # a base registered here for another town
            g = g[~g["Vízbázis név"].astype(str).str.contains(FOREIGN_BASES[name], na=False)]
        op_b = g[g["op"]]
        op_a = s[s["op"]]

        # ---- region-wide pass: the VGT3 register --------------------------------
        if len(op_b) or len(op_a):
            per = {}
            for t, v in zip(op_b["type"], op_b["prod"]):
                per[TYPE_CAT.get(t, "Groundwater")] = per.get(TYPE_CAT.get(t, "Groundwater"), 0) + v
            if len(op_a):
                per["Surface water"] = per.get("Surface water", 0) + op_a["prod"].sum()
            total = sum(per.values())
            best = max(per, key=per.get)
            share = per[best] / total if total else 0

            if len(per) == 1:
                cat = best
                conf = "medium"
            elif share > 0.5:
                cat = best
                conf = "low"
            else:
                row["status"] = "needs check"
                row["evidence"] = (
                    "The VGT3 register lists operating bases of more than one kind at "
                    f"{name} and the kind holding more than half of their protected production "
                    "cannot be established: " + type_list(g, op_b, op_a) + ".")
                row["source_name"] = VGT3_NAME
                row["source_url"] = VGT3_URL
                row["year"] = "2022"
                row["notes"] = ("Both a groundwater base and a surface-water base (or two kinds "
                                "with equal production) are registered as operating; no operator "
                                "statement of the split found.")
                continue

            wb = ""
            if cat == "Surface water" and len(op_a):
                wb = "; ".join(dict.fromkeys(x for x in op_a["Érintett víztest neve"]
                                             .astype(str).str.strip() if x and x != "nan"))
            extra_note = ""
            if name in WATER_BODY_2_1_E:
                wb, why = WATER_BODY_2_1_E[name]
                extra_note = " Water body: " + why + "."
            row.update(found_category=cat, confidence=conf,
                       evidence=vgt3_evidence(name, g, op_b, s, op_a, per, best, share),
                       source_name=VGT3_NAME if cat != "Surface water" else VGT3A_NAME,
                       source_url=VGT3_URL, year="2022", status="found",
                       notes=("region-wide: VGT3 2-1/b ivóvízbázisok; category read from the "
                              "register's vízadó típusa code; base-level register of the supply's "
                              "wells, not metered delivery."
                              + ("" if len(per) == 1 else
                                 " Two kinds are registered; the category is the one holding "
                                 f"{share:.0%} of the settlement's protected production, so "
                                 "capacity is not delivered volume.")
                              + extra_note),
                       water_body=wb)

        # ---- gap pass overrides (only where the register left the town empty) ----
        if name in OVERRIDES and row["status"] != "found":
            o = OVERRIDES[name]
            row.update(found_category=o["cat"], confidence=o["conf"], evidence=o["evidence"],
                       source_name=o["source_name"], source_url=o["source_url"],
                       year=o["year"], status="found", notes=o["notes"],
                       water_body=o["wb"], water_body_lat=o["wlat"],
                       water_body_lon=o["wlon"])

    out = pd.DataFrame(rows)[
        ["country", "lau_id", "municipality", "population", "current_category",
         "current_value_type", "found_category", "confidence", "evidence", "source_name",
         "source_url", "year", "status", "notes", "water_body", "water_body_lat",
         "water_body_lon"]]

    # rows left empty: say whether the place was searched
    empty = out["status"] == "no source found"
    out.loc[empty, "notes"] = "not searched (time box)"
    for nm, note in SEARCHED.items():
        sel = empty & (out["municipality"] == nm)
        out.loc[sel, "notes"] = note
        out.loc[sel, "source_url"] = ""
        out.loc[sel, "year"] = ""

    out.to_csv(OUT, index=False)

    f = out[out.status == "found"]
    print(f"{len(out)} rows; found {len(f)} ({f.population.sum():,} people, "
          f"{100 * f.population.sum() / out.population.sum():.1f}%)")
    print(out.status.value_counts().to_dict())
    print("categories:", f.found_category.value_counts().to_dict())
    print("confidence:", f.confidence.value_counts().to_dict())
    print("region-wide rows:", out.notes.astype(str).str.startswith("region-wide").sum())


def type_list(g, op_b, op_a):
    parts = []
    for _, x in op_b.iterrows():
        parts.append(f"{x['Vízbázis név']} ({x['type']}, {x['prod']:,.0f} m3/day)")
    for _, x in op_a.iterrows():
        parts.append(f"{x['Vízbázis név']} (surface water, {x['prod']:,.0f} m3/day)")
    return "; ".join(parts)


def vgt3_evidence(name, g, op_b, s, op_a, per, best, share):
    n = len(op_b) + len(op_a)
    ev = (f"The VGT3 register of drinking-water bases lists {n} operating base"
          f"{'s' if n > 1 else ''} for {name}: " + type_list(g, op_b, op_a) + ".")
    if len(op_b):
        types = sorted(set(op_b["type"]))
        ev += (" Water-type code" + ("s " if len(types) > 1 else " ")
               + ", ".join(f"{t} ({TYPE_EN.get(t, 'unknown')})" for t in types) + ".")
    if len(per) > 1:
        ev += (f" Of the settlement's total protected production, {best} holds {share:.0%}.")
    else:
        ev += " No base of another water type is listed as operating at the settlement."
    return ev


if __name__ == "__main__":
    main()
