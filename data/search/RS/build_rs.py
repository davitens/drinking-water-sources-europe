#!/usr/bin/env python3
"""Build data/search/RS.csv (Serbia, 169 GISCO LAU 2021 units).

Evidence base
-------------
S1  Batut (Institute of Public Health of Serbia), Izveštaj o zdravstvenoj
    ispravnosti površinskih voda koje se zahvataju za vodosnabdevanje ... 2020.
    District table of surface-water sources used for public supply, and the
    statement that Vojvodina uses groundwater as its source.
S2  Same report for 2012, Prilog 2: names the intake and the municipality for
    every surface water abstracted for public supply.
S3  Procena rizika od katastrofa u Republici Srbiji: capacities and sources of
    the regional water systems (Rzav, Rasina, Barje, Bovan, Prvonek, Beograd,
    Niš, Kragujevac, Srem, Ruma-Irig).
S4  Petrović-Pantić et al., Vodoprivreda (2016): water supply of the Kosmaj /
    Mladenovac / Smederevo / Smederevska Palanka area is exclusively groundwater.
S5  JKP Naissus, "Vodovod danas": Niš systems (Medijana artificial recharge,
    Studena and Ljuberađa karst springs).
S6  JKP Gradski vodovod Prokuplje: Bumburek wellfield.
S7  JKP Vodovod Kraljevo, Program poslovanja 2025: 23 wells in the Ibar alluvium.
S8  GUP Bora: the town's supply depends on the quality of the Crni Timok.
S9  RTV Bor: Majdanpek abstracts from the Pek.
S10 JKP BVK: BVK supplies Novi Beograd, Zemun and Surčin.
S11 LEAP Šabac: izvorište "Mali Zabran" (wells).

Existing pipeline values (not re-researched) come from
data/places_cities_communes.csv: 10 Belgrade city municipalities and Novi Sad.
"""
import csv
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]

S1 = ("Institut za javno zdravlje Srbije „Dr Milan Jovanović Batut“ — Izveštaj o zdravstvenoj "
      "ispravnosti površinskih voda koje se zahvataju za vodosnabdevanje i koriste za rekreaciju, 2020")
U1 = "https://www.batut.org.rs/download/izvestaji/Izvestaj%20povrsinske%20vode%202020.pdf"
S2 = ("Institut za javno zdravlje Srbije „Dr Milan Jovanović Batut“ — Izveštaj o zdravstvenoj "
      "ispravnosti površinskih voda ... 2012, Prilog 2")
U2 = ("https://www.batut.org.rs/download/izvestaji/higijena/"
      "Izvestaj%20o%20zdravstvenoj%20ispravnosti%20povrsinskih%20voda%202012.pdf")
S3 = "Vlada Republike Srbije — Procena rizika od katastrofa u Republici Srbiji (regionalni vodovodni sistemi)"
U3 = "https://faolex.fao.org/docs/pdf/srb202292.pdf"
S4 = "Petrović-Pantić et al. — Hidrogeologija i vodoprivredna problematika na području Kosmaja, Mladenovca, Smedereva i Smederevske Palanke, Vodoprivreda (2016)"
U4 = "https://www.vodoprivreda.net/wp-content/uploads/2017/03/13-Tanja-Petrovic-Pantic-i-saradnici.pdf"

DISTRICT_COUNT = {
    "Mačvanski": 1, "Kolubarski": 2, "Moravički": 2, "Šumadijski": 4,
    "Borski": 1, "Zaječarski": 1, "Zlatiborski": 4, "Raški": 3,
    "Rasinski": 4, "Nišavski": 1, "Toplički": 2, "Pčinjski": 4,
    "Jablanički": 6, "Grad Beograd": 3,
}

# municipality -> (category, confidence, evidence, source_name, url, year, status, note)
R = {}


def put(m, cat, conf, ev, sn, url, year, status="found", note=""):
    R[m] = dict(cat=cat, conf=conf, ev=ev, sn=sn, url=url, year=year, status=status, note=note)


# ---------------------------------------------------------------- existing 11
OLD = pd.read_csv(ROOT / "data/places_cities_communes.csv", dtype=str)
OLD = OLD[OLD.country == "RS"]
for _, r in OLD.iterrows():
    conf = "high" if r["city"] == "Beograd" else "medium"
    put(r["name"], "Bank filtration", conf, r["evidence"],
        "JKP Beogradski vodovod i kanalizacija (BVK)" if r["city"] == "Beograd"
        else "021.rs — Novi Sad waterworks",
        r["source_url"], r["year"], "found",
        "Existing pipeline original (places_cities_communes.csv); not re-researched. " + r["basis"])

# ---------------------------------------------------------------- Vojvodina
VOJ = "the 2020 report states that in Vojvodina groundwater is used as the water-supply source („у Војводини као изворишта користе се подземне воде“) and its district table lists no surface-water intake there"
for m in ["Apatin", "Kula", "Odžaci", "Sombor", "Bač", "Bačka Palanka", "Bački Petrovac",
          "Beočin", "Bečej", "Vrbas", "Žabalj", "Petrovaradin", "Sremski Karlovci", "Srbobran",
          "Titel", "Temerin", "Alibunar", "Bela Crkva", "Vršac", "Kovačica", "Kovin", "Opovo",
          "Plandište", "Pančevo", "Ada", "Kanjiža", "Kikinda", "Novi Kneževac", "Senta", "Čoka",
          "Bačka Topola", "Mali Iđoš", "Subotica", "Žitište", "Zrenjanin", "Nova Crnja",
          "Novi Bečej", "Sečanj", "Inđija", "Irig", "Pećinci", "Ruma", "Sremska Mitrovica",
          "Stara Pazova", "Šid"]:
    put(m, "Groundwater", "low",
        "Batut's 2020 surface-water report counts no surface-water source used for public drinking-water supply in Vojvodina: " + VOJ + ".",
        S1, U1, 2021, "found",
        "Province-level statement, not a municipality-specific utility statement. Vojvodina settlements abstract from the Neogene/Quaternary aquifers. District: see municipalities.csv.")

# ---------------------------------------------------------------- Belgrade outer
put("Belgrade - Surčin", "Bank filtration", "medium",
    "JKP BVK reports regular supply of the municipalities Novi Beograd, Zemun and Surčin from the Belgrade waterworks, whose water comes from the Sava alluvial aquifer (Ranney wells) and the Makiš/Jezero plants.",
    "JKP Beogradski vodovod i kanalizacija (BVK)", "https://www.bvk.rs/uredno-vodosnabdevanje-na-opstinama-novi-beograd-surcin-i-zemun/", 2026, "found",
    "Utility-level: Surčin is supplied by BVK, so it shares Belgrade's bank-filtration source.")
put("Belgrade - Barajevo", "Bank filtration", "low",
    "The national risk assessment lists the Belgrade regional water system as serving the central city municipalities and the suburban municipalities Barajevo and part of Grocka; the system draws on the Sava alluvial aquifer plus direct river abstraction at Makiš I and Jezero.",
    S3, U3, 2018, "found",
    "Regional-system attribution (not a municipal statement); part of the municipality may use local wells.")
put("Belgrade - Grocka", "Mixed", "low",
    "The Belgrade regional system supplies only part of Grocka („дела општине Гроцка“); the rest of the municipality is served by local systems, and no other surface intake is reported for Grocka.",
    S3, U3, 2018, "found",
    "Partly BVK bank-filtered Sava water, partly local groundwater; no share published, so Mixed under the majority rule.")
put("Belgrade - Mladenovac", "Groundwater", "medium",
    "The hydrogeological study of the Kosmaj–Mladenovac–Smederevo area states that water supply there is exclusively from groundwater („Водоснабдевање се врши искључиво подземном водом“), with the larger wellfields located in Mladenovac.",
    S4, U4, 2016, "found", "Area-level study; matches the absence of a surface intake in the Batut tables.")
put("Belgrade - Sopot", "Groundwater", "low",
    "The Kosmaj–Mladenovac–Smederevo study reports exclusively groundwater supply for this area, and no surface-water intake is reported for Sopot.",
    S4, U4, 2016, "found", "Area-level study + absence of a reported surface intake.")
put("Belgrade - Lazarevac", "Groundwater", "low",
    "No surface-water intake is reported for Lazarevac; the surface sources counted for the City of Belgrade belong to the Belgrade waterworks (Sava and Danube raw water).",
    S1, U1, 2021, "found", "District-level inference; local Kolubara wellfields.")
put("Belgrade - Obrenovac", "Groundwater", "low",
    "No surface-water intake is reported for Obrenovac; the surface sources counted for the City of Belgrade belong to the Belgrade waterworks (Sava and Danube raw water).",
    S1, U1, 2021, "found", "District-level inference; local wellfield on the Sava plain, type not documented.")

# ---------------------------------------------------------------- surface water, municipality-specific
SURF = {
    "Valjevo": ("Gradac and Divčibarsko jezero", "the town intakes on the Gradac river and Lake Divčibare"),
    "Zaječar": ("Grlište", "the Grlište reservoir on its tributaries"),
    "Gornji Milanovac": ("Gornji Banjani", "the Gornji Banjani intake of the town waterworks"),
    "Ivanjica": ("Kumanica", "the Kumanica intake of the town waterworks"),
    "Arilje": ("Rzav", "the Rzav intake of the Rzav regional system (Ševelj dam, WTP 1,200 l/s)"),
    "Priboj": ("Radoinjsko jezero", "Lake Radoinjsko"),
    "Čajetina": ("Ribničko jezero", "Lake Ribnica"),
    "Užice": ("Vrutci", "the Vrutci reservoir"),
    "Novi Pazar": ("Raška", "the Raška river intake at Pazarište"),
    "Raška": ("Brvenica", "the Brvenica river intake"),
    "Vrnjačka Banja": ("Novoselska reka, Vrnjačka reka, Selište, Gočka", "the Novoselska/Vrnjačka reka and Selište/Gočka intakes"),
    "Kruševac": ("Ćelije", "the Ćelije reservoir on the Rasina (Rasina regional system)"),
    "Aleksandrovac": ("Rasina", "the Rasina river / Ćelije reservoir (Rasina regional system)"),
    "Brus": ("Paljevštica", "the Paljevštica intake"),
    "Trstenik": ("Zapadna Morava", "the Zapadna Morava and Paljevštica intakes"),
    "Blace": ("Pridvorica", "Lake Pridvorica"),
    "Vladičin Han": ("Vrla", "the Vrla river intake"),
    "Vranje": ("Prvonek", "the Prvonek reservoir on the Banjska reka (Prvonek regional system)"),
    "Vranjska Banja": ("Prvonek", "the Prvonek reservoir on the Banjska reka"),
    "Surdulica": ("Masurička reka", "the Masurička reka intake"),
    "Bojnik": ("Brestovac", "the Brestovac reservoir"),
    "Vlasotince": ("Vlasina", "the Vlasina river intake"),
    "Lebane": ("Šumanka", "the Šumanka river intake"),
    "Leskovac": ("Barje", "the Barje reservoir on the Veternica (Barje regional system, WTP since 2010)"),
    "Kragujevac": ("Gruža, Grošnica", "the Gruža reservoir and the Grošnica intake (120 l/s)"),
    "Arandjelovac": ("Garaši", "the Garaši reservoir"),    "Topola": ("Jasnica", "the Jasnica river intake"),
    "Čačak": ("Rzav", "the Rzav regional system (Ševelj dam, WTP 1,200 l/s)"),
    "Lučani": ("Rzav", "the Rzav regional system (Ševelj dam, WTP 1,200 l/s)"),
    "Požega": ("Rzav", "the Rzav regional system (Ševelj dam, WTP 1,200 l/s)"),
    "Sevojno": ("Vrutci", "the Vrutci reservoir via the Đetinja regional system"),
}
for m, (name, desc) in SURF.items():
    put(m, "Surface water", "medium",
        f"Batut's 2012 surface-water report lists {desc} as abstracted for public drinking-water supply in the municipality of {m}; the 2020 report still counts surface-water sources for the district.",
        S2, U2, 2012, "found",
        f"Surface intake named ({name}); no ground/surface percentage published, so the majority rule is applied to the central waterworks source.")
    if m in ("Arilje", "Požega", "Lučani", "Čačak", "Sevojno", "Vranje", "Kruševac", "Aleksandrovac"):
        R[m]["sn"] = S3
        R[m]["url"] = U3
        R[m]["year"] = 2018
R["Kragujevac"]["note"] = ("Surface: Gruža reservoir and the Grošnica intake (120 l/s); the Brzan wellfield in the Velika Morava "
                           "alluvium (350 l/s) is the main groundwater component, so surface is assumed to be above half.")
R["Kragujevac"]["year"] = 2018
R["Kragujevac"]["sn"] = S3
R["Kragujevac"]["url"] = U3

# regional systems from S3 that add municipalities
put("Aleksinac", "Surface water", "medium",
    "The national risk assessment describes the Bovan regional system: it relies on the multi-purpose reservoir on the Moravica and today supplies Aleksinac with water.",
    S3, U3, 2018, "found", "Reservoir source; connection of Ražanj/Sokobanja planned but not realised.")
put("Knić", "Surface water", "low",
    "The Grošnica intake (about 120 l/s) supplies settlements in the municipalities of Kragujevac, Knić and Batočina, according to the national risk assessment.",
    S3, U3, 2018, "found", "Regional-system attribution; Knić also has local wells.")
put("Batočina", "Surface water", "low",
    "The Grošnica intake (about 120 l/s) supplies settlements in the municipalities of Kragujevac, Knić and Batočina, according to the national risk assessment.",
    S3, U3, 2018, "found", "Regional-system attribution; Batočina also has local wells.")
put("Varvarin", "Surface water", "low",
    "The Rasina regional system (Ćelije reservoir) supplies Kruševac and Aleksandrovac, with the connection of settlements in Ćićevac and Varvarin in progress in 2018.",
    S3, U3, 2018, "found", "Connection in progress at the time of the source; verify whether it is now the main supply.")
put("Ćićevac", "Surface water", "low",
    "The Rasina regional system (Ćelije reservoir) supplies Kruševac and Aleksandrovac, with the connection of settlements in Ćićevac and Varvarin in progress in 2018.",
    S3, U3, 2018, "found", "Connection in progress at the time of the source; verify whether it is now the main supply.")
put("Kuršumlija", "Surface water", "low",
    "Batut's 2020 table counts two surface-water sources used for public supply in Toplički district: Lake Pridvorica (Blace) and one more; Prokuplje's own waterworks is documented as a wellfield, which leaves Kuršumlija as the second surface-supplied municipality.",
    S1, U1, 2021, "found",
    "By elimination from the district count — the individual intake is not named. Verify locally (Toplica/Kosanica).")

# ---------------------------------------------------------------- groundwater, municipality-specific
put("Šabac", "Groundwater", "medium",
    "The Šabac local environmental action plan describes the town source „Mali Zabran“, about 1.1 km north-west of the town, as a groundwater source (izvorište).",
    "Grad Šabac — Lokalni ekološki akcioni plan (LEAP)", "https://sabac.rs/wp-content/uploads/2020/06/leap_sapca_knjiga_i_-_opsti_uslovi.pdf", 2020, "found",
    "Town source; villages may differ.")
put("Požarevac", "Groundwater", "medium",
    "The national risk assessment describes Požarevac's supply from three wellfields: „Ključ“ (190 l/s), „Lovac“ (54 l/s) and the Mlava plant (13 l/s), all groundwater.",
    S3, U3, 2018, "found", "Wellfields in the Velika Morava alluvium.")
put("Prokuplje", "Groundwater", "medium",
    "JKP Gradski vodovod Prokuplje describes the „Bumburek“ source as a 25 l/s wellfield with boreholes and a pumping station.",
    "JKP Gradski vodovod Prokuplje", "https://www.vodovodprokuplje.rs/o-nama/osnovni-podaci", 2026, "found",
    "Town source; the municipality also has springs.")
put("Kraljevo", "Groundwater", "medium",
    "JKP Vodovod Kraljevo's 2025 programme states that water is exploited through 23 wells in the Ibar alluvium.",
    "JKP Vodovod Kraljevo — Program poslovanja 2025", "https://www.vodovodkv.co.rs/dokumenti/finansijski_izvestaji/pp2025.pdf", 2025, "found",
    "Wellfield source. Batut still counts three surface sources in Raški district (Vrnjačka Banja, Raška and one more), so a small surface intake may exist.")
for m in ["Niš - Medijana", "Niš - Pantelej", "Niš - Crveni Krst", "Niš - Palilula", "Niš - Niška Banja"]:
    put(m, "Groundwater", "medium",
        "JKP Naissus describes the Niš system: the Medijana source is groundwater artificially recharged with treated Nišava water (400–550 l/s), the Studena source is a karst spring (220–340 l/s) and the Ljuberađa–Niš system is a chain of karst springs (800–1,450 l/s). Springs therefore supply the larger share.",
        "JKP Naissus — Vodovod danas", "https://jkpnaissus.co.rs/vodovod-danas/", 2026, "found",
        "City-level: the five city municipalities are all served by NIVOS. The Medijana artificial-recharge component counts as surface water under the project rule, but is below half.")
put("Smederevo", "Groundwater", "medium",
    "The Kosmaj–Mladenovac–Smederevo–Smederevska Palanka study states that water supply in the area is exclusively from groundwater.",
    S4, U4, 2016, "found", "Area-level study; no surface intake reported in Batut's tables.")
put("Smederevska Palanka", "Groundwater", "medium",
    "The Kosmaj–Mladenovac–Smederevo–Smederevska Palanka study states that water supply in the area is exclusively from groundwater.",
    S4, U4, 2016, "found", "Area-level study; no surface intake reported in Batut's tables.")
put("Velika Plana", "Groundwater", "medium",
    "The Kosmaj–Mladenovac–Smederevo–Smederevska Palanka study states that water supply in the area is exclusively from groundwater; Batut's 2020 table has no surface intake for Podunavski district.",
    S4, U4, 2016, "found", "Area-level study; no surface intake reported in Batut's tables.")
put("Ćuprija", "Groundwater", "medium",
    "The national risk assessment states that the water systems of Ćuprija and Paraćin are connected through the „Sveta Petka“ spring; Batut reports no surface intake in Pomoravski district.",
    S3, U3, 2018, "found", "Spring source (groundwater under the project rule).")
put("Paraćin", "Groundwater", "medium",
    "The national risk assessment states that the water systems of Ćuprija and Paraćin are connected through the „Sveta Petka“ spring; Batut reports no surface intake in Pomoravski district.",
    S3, U3, 2018, "found", "Spring source (groundwater under the project rule).")

# ---------------------------------------------------------------- Bor / Majdanpek
put("Bor", "Surface water", "medium",
    "The Bor general urban plan states that the town's water supply depends on the quality of the Crni Timok, which is its source („снабдевање Бора водом зависи од стања квалитета вода Црног Тимока (извориште…)“).",
    "Grad Bor — Generalni urbanistički plan, Knjiga I", "https://bor.rs/wp-content/uploads/2018/02/Knjiga-I_Plan.pdf", 2018, "found",
    "River source; the Bogovina regional system and the Mrljiš source are also mentioned.")
put("Majdanpek", "Surface water", "low",
    "Reporting on the Majdanpek waterworks states that turbidity and dissolved plant matter reaching the Pek river affect the supply, i.e. the town abstracts from the Pek.",
    "RTV Bor — Voda u Majdanpeku ponovo ispravna za piće", "https://rtvbor.rs/voda-u-majdanpeku-ponovo-ispravna-za-pice-2/", 2026, "found",
    "Two waterworks (old and new) on the Pek; the article does not name the intake explicitly.")

# Mačva: the district's single surface source is not identified; these three are plain wellfield systems.
for m in ["Bogatić", "Vladimirci", "Koceljeva"]:
    put(m, "Groundwater", "low",
        f"No surface-water intake is reported for {m}. Mačvanski district has one surface-water source used for public supply, but neither Batut report names the municipality it belongs to, and {m} lies in the Mačva plain with no river intake described.",
        S1, U1, 2021, "found",
        "Weak attribution: the district's single surface source is unidentified (possibly Loznica or Krupanj); groundwater is inferred from the absence of a reported surface intake.")

# ---------------------------------------------------------------- default: district inference
LAU = pd.read_csv(BASE / "municipalities.csv", dtype=str)
for _, row in LAU.iterrows():
    m, dist = row["municipality"], row["district"]
    if m in R:
        continue
    if dist in DISTRICT_COUNT:
        ev = (f"Batut's 2020 report counts {DISTRICT_COUNT[dist]} surface-water source(s) used for public "
              f"drinking-water supply in {dist} district, all accounted for by other municipalities "
              f"(see the other rows of this district). No surface-water intake is reported for {m}, so its "
              f"public supply is groundwater.")
        note = "District-level (okrug) inference from the national surface-water count, not a municipal utility statement."
    else:
        ev = (f"Batut's 2020 report has no surface-water source used for public drinking-water supply in "
              f"{dist} district (the district is absent from its table), so {m} draws its public supply "
              f"from groundwater (wells or springs).")
        note = "District-level inference; the district reports no surface intake at all."
    put(m, "Groundwater", "low", ev, S1, U1, 2021, "found", note)

# ---------------------------------------------------------------- needs check
put("Tutin", None, "", "The Novopazarski public-health reporting unit counts two surface-water sources used for public supply, but neither the 2012 appendix nor the 2020 report names the intake for Tutin; the local utility (JKSP „Gradac“) publishes no source description.",
    S1, U1, 2021, "needs check", "Source type not documented; possibly the Tutinska/Bistrica river or local springs.")
put("Loznica", None, "", "The Mačvanski district reports one surface-water source used for public supply, but the intake is not named. Loznica's waterworks yield falls with the Drina's water level, which points to an intake hydraulically connected to the Drina, but neither the utility nor the reports state whether it is a river intake, bank filtration or a wellfield.",
    S1, U1, 2021, "needs check", "Likely Drina-influenced; type unconfirmed.")
put("Ljubovija", None, "", "No surface-water intake is named for Ljubovija and the one surface source counted in Mačvanski district is not identified; the utility publishes no source description.",
    S1, U1, 2021, "needs check", "Municipality lies on the Drina; source could be a spring, wellfield or river intake.")
put("Mali Zvornik", None, "", "No surface-water intake is named for Mali Zvornik and the one surface source counted in Mačvanski district is not identified; the utility publishes no source description.",
    S1, U1, 2021, "needs check", "Municipality lies on the Drina; source type unconfirmed.")
put("Krupanj", None, "", "Local reporting says the town source becomes turbid after heavy rain („замућеност изворишта“), which is consistent with a spring, but no source type is stated.",
    "RTS — Krupanj bez vode", "https://www.rts.rs/vesti/drustvo/717236/krupanj-bez-vode-.html", 2026, "needs check", "Spring suspected; not confirmed.")
put("Kladovo", None, "", "Kladovo lies on the Danube but no utility, municipal or national statement on the source type of its public supply was found; the 2020 district count of one surface source in Borski district is accounted for by Bor and Majdanpek, which leaves Kladovo's type unclear.",
    S1, U1, 2021, "needs check", "Danube bank wells or a river intake both plausible.")
put("Negotin", None, "", "No utility, municipal or national statement on the source type of Negotin's public supply was found.",
    S1, U1, 2021, "needs check", "Groundwater assumed in most secondary descriptions but not documented.")

# ---------------------------------------------------------------- write
rows = []
for _, row in LAU.iterrows():
    m = row["municipality"]
    r = R[m]
    rows.append({
        "country": "RS",
        "lau_id": row["lau_id"],
        "municipality": m,
        "population": row["population"],
        "current_category": "Bank filtration" if m in set(OLD["name"]) else "",
        "current_value_type": "original" if m in set(OLD["name"]) else "",
        "found_category": r["cat"] or "",
        "confidence": r["conf"],
        "evidence": r["ev"],
        "source_name": r["sn"],
        "source_url": r["url"],
        "year": r["year"],
        "status": r["status"],
        "notes": (r["note"] + f" District: {row['district']}. LAU_ID from GISCO LAU 2021.").strip(),
    })

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]
with open(BASE.parent / "RS.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", len(rows), "rows")
