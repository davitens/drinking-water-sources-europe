#!/usr/bin/env python3
"""Fill the CH_SG rows for the 2026-12-14 pass (promote verified supplier entries to `found`).

Every row below was read on the live page named in source_url during the 2026-12-14 session; the shares, the
reading year and the wording were taken from that page. Read-only instruction, write on data/search/CH_SG.csv.
"""
import pandas as pd

CSV = "data/search/CH_SG.csv"
PLATFORM = ("own supplier entry for the municipal supply area on trinkwasser.ch (SVGW), not a utility-level "
            "attribution: the entry is keyed to the municipality and its PLZ area and entered by that "
            "municipality's own utility. The platform warns that the readings are entered by the supplier and not "
            "verified (\"Die aufgeführten Daten wurden vom Wasserversorger eingepflegt und nicht überprüft\").")
CONSIST = " Consistent with the trinkwasser.ch original already stored in data/places_ch_communes.csv (current_category)."

R = []


def add(lau_id, cat, conf, evidence, source_name, source_url, year, notes, water_body=""):
    R.append(dict(lau_id=lau_id, found_category=cat, confidence=conf, evidence=evidence, source_name=source_name,
                  source_url=source_url, year=str(year), notes=notes, water_body=water_body))


def reg(lau_id, cat, conf, supplier, area, url, year, shares_de, interp, extra="", water_body=""):
    add(lau_id, cat, conf,
        f'The trinkwasser.ch supply-area entry of {supplier} for "{area}" declares {shares_de} (readings {year}); '
        f'{interp}',
        f"trinkwasser.ch (SVGW) — {supplier}, supply area {area}", url, year,
        PLATFORM + extra + CONSIST, water_body)


# ---------------------------------------------------------------- own utility pages
add("CH3203", "Surface water", "high",
    'The St.Galler Stadtwerke answer their own question "Woher kommt das St.Galler Trinkwasser?" with "Das '
    'St.Galler Trinkwasser stammt zu 100 Prozent aus dem Bodensee. Das Wasser wird dem See in 60 Metern Tiefe '
    'entnommen und im Seewasserwerk Frasnacht zu hervorragendem Trinkwasser aufbereitet" (the city\'s drinking '
    'water comes 100% from Lake Constance, taken at 60 m depth and treated in the Frasnacht lake-water works) and '
    'explain "Weil in St.Gallen auf Stadthöhe nur wenig Quell- und Grundwasser vorhanden ist, wird die Versorgung '
    'mit Wasser aus dem Bodensee sichergestellt" (there is little spring and groundwater at the city\'s level, so '
    'the supply is secured from Lake Constance).',
    "St.Galler Stadtwerke — Wasser (Woher kommt das St.Galler Trinkwasser?)", "https://www.sgsw.ch/home/wasser.html",
    2026,
    "own municipal utility, whole city. The Frasnacht lake-water works belongs to the RWSG, whose management and "
    "operation lie with the Stadtwerke (said on the same page); the city is one of the RWSG partners, so this is "
    "the city's own statement about its own network, not a utility-level attribution.",
    "Bodensee (Lake Constance, Seewasserwerk Frasnacht)")

add("CH3340", "Groundwater", "high",
    'Under "Herkunft des Trinkwassers Rapperswil-Jona" the Wasserversorgung Rapperswil-Jona writes "Durchschnittlich '
    'ca. 80% des verteilten Trinkwassers in Rapperswil-Jona werden in den vier eigenen Grundwasserpumpwerken '
    'Grünfeld, Busskirch, Tägernau und Hanfländer gefördert. Ca. 15% ist aufbereitetes Seewasser von der '
    'Gruppenwasserversorgung Zürcher Oberland. Dieses wird in Stäfa und Männedorf aus dem Zürichsee gepumpt" and '
    '"Die Quellen der WV Goldingen-Meilen entspringen im Goldingertal und liefern ca. 5% des verteilten '
    'Trinkwassers" — about 80% from its own groundwater pump works, about 15% treated Lake Zurich water and about '
    '5% spring water.',
    "Wasserversorgung Rapperswil-Jona (WVRJ) — Herkunft des Trinkwassers", 
    "https://www.wvrj.ch/informationen/wissenswertes/allgemeine-infos/", 2026,
    "own utility (Genossenschaft) of the city, with a share per kind: 85% groundwater (pump works and springs), "
    "15% lake water. The same page lists the six pressure zones and which works feed each. The separate "
    "trinkwasser.ch entries for the six zones (e.g. \"Rapperswil-Jona: Untere Druckzone Ost\" Grundwasser 100%) "
    "point the same way.",
    "Zürichsee (15% share only)")

add("CH3427", "Groundwater", "medium",
    'The Technische Betriebe Wil publish their "Wasseranalysen 2024" with a "Herkunft" (origin) column per intake: '
    'Pumpwerk Thurau "Grundwasser", Pumpwerk Freudenau "Quellwasser", Pumpwerk Rossrüti "Grundwasser", Reservoir '
    'Boxloo "Quellwasser", Pumpwerk Wilen "Gemischt", Pumpwerk Grund "Quellwasser" and Bezug RVM-Süd "Gemischt" — '
    'wells, spring catchments and mixed ground/spring water, with no lake, river or other surface intake named '
    'anywhere in the sheet.',
    "Technische Betriebe Wil (TBW) — Wasseranalysen 2024 (Herkunft per intake)", 
    "http://web.archive.org/web/20260216182136/https://www.tb-wil.ch/wp-content/uploads/Downloads/Wasser/Wasserqualitaet/Wasseranalyse_2024.pdf",
    2024,
    "own municipal utility, whole city; springs count as groundwater. No share per intake is given, so the "
    "category rests on the enumeration of the seven origins (five of them explicitly groundwater or spring water, "
    "two declared \"Gemischt\", a term the sheet does not define) and on the absence of any surface-water intake. "
    "The Wasserqualität page adds that the water is led \"ungefiltert, unbehandelt und ungeimpft direkt von den "
    "Pumpwerken und Quellfassungen über die Reservoirs\" to the customers. tb-wil.ch blocks non-Swiss IPs "
    "(IP2Location country blocker), so both pages and the PDF were read through the Wayback Machine. The "
    "trinkwasser.ch register carries no entry for Wil SG (its \"Wil ZH\" and \"Wil AG\" areas are other communes).")

# ---------------------------------------------------------------- register rows
reg("CH3443", "Groundwater", "high", "Stadtwerke Gossau", "Stadtgebiet Gossau",
    "https://trinkwasser.ch/de/versorger/1059/stadtwerke-gossau/3507/stadtgebiet-gossau", 2025,
    '"Quellwasser (30%)", "Grundwasser (60%)" and "Seewasser (10%)"',
    "90% of the declared supply is groundwater and 10% lake water, so the majority kind is groundwater.",
    " The Stadtwerke's own water page confirms the mix in words: \"Die Stadtwerke Gossau versorgen die Stadt "
    "Gossau mit eigenem Quell- und Grundwasser. Mit den Quellen Chressbrunnen, Lätschen und Schwänberg sowie den "
    "Pumpwerken Heimat, Mooswies, Schwimmbad und Geretschwil … Zudem besteht eine Versorgungsleitung aus dem "
    "Bodensee der Regionalen Wasserversorgung St. Gallen AG (RWSG)\" "
    "(https://sw-gossau.ch/produkte/wasser/).")

reg("CH3408", "Groundwater", "high", "Technische Betriebe Uzwil", "Uzwil, Niederuzwil, Algetshausen, Wilen Watt",
    "https://trinkwasser.ch/de/versorger/613/technische-betriebe-uzwil/3378/uzwil-niederuzwil-algetshausen-wilen-watt",
    2025, '"Quellwasser (9%)" and "Grundwasser (91%)"',
    "91% groundwater and 9% spring water — no surface water at all.",
    " The utility's own page says the same in words: \"Der gesamte Wasserbedarf wird in eigenen Quellen, Brunnen "
    "und Grundwasserfassungen gefördert\" (https://www.uzwil.ch/de/versorgung/technische-betriebe/wasser). That "
    "page also states that Henau, Ober- und Niederstetten and Stolzenberg run their own small supplies, so the "
    "entry covers the four main zones, not those hamlets.")

reg("CH3271", "Groundwater", "high", "ewb Elektrizitäts- und Wasserwerk der Stadt Buchs", "Buchs SG",
    "https://trinkwasser.ch/de/versorger/899/ewb-elektrizitats-und-wasserwerk-der-stadt-buchs/3482/buchs-sg", 2025,
    '"Quellwasser (95%)" and "Grundwasser (5%)"',
    "the whole supply is groundwater (springs and wells).")

reg("CH3251", "Groundwater", "medium", "Wasserwerk Altstätten", "Altstätten",
    "https://trinkwasser.ch/de/versorger/901/wasserwerk-altstatten/3680/altstatten", 2025,
    '"Quellwasser (74%)" and "Zugekauft (26%)"',
    "74% of the supply is its own spring water, i.e. groundwater, and only 26% is bought in, so the majority kind "
    "is groundwater. The Einzugsgebiet reads \"Das Wasserwerk Altstätten versorgt neben der Stadt Altstätten die "
    "dazugehörigen Ortsteile Lüchingen, Hinterforst, Lienz und Plona\" — the whole town and its parts. The origin "
    "of the bought 26% is not declared (\"Keine Bemerkung\").")

reg("CH3402", "Groundwater", "high", "Technische Betriebe Flawil", "Flawil",
    "https://trinkwasser.ch/de/versorger/719/technische-betriebe-flawil/3205/flawil", 2025,
    '"Quellwasser (31%)", "Grundwasser (67%)" and "Zugekauft (2%)"',
    "98% of the supply is its own groundwater (springs and wells) and 2% is bought in.")

reg("CH3342", "Groundwater", "high", "Wasserversorgung Eschenbach SG", "Eschenbach",
    "https://trinkwasser.ch/de/versorger/684/wasserversorgung-eschenbach-sg/3604/eschenbach", 2025,
    '"Quellwasser (70%)" and "Grundwasser (30%)"',
    "the whole supply is groundwater (springs and wells). The same utility's second area, \"St.Gallenkappel\" "
    "(PLZ 8735, part of the municipality), declares \"Quellwasser (100%)\", so the municipality stays groundwater "
    "whichever zone is looked at. Beware of the namesake domain wasser-eschenbach.ch: it belongs to Eschenbach "
    "(Lucerne), not to this commune.")

reg("CH3213", "Surface water", "high", "Technische Betriebe Goldach", "Unterzone Goldach",
    "https://trinkwasser.ch/de/versorger/740/technische-betriebe-goldach/3415/unterzone-goldach", 2025,
    '"Seewasser (100%)" for each of its three pressure zones (Unterzone, Oberzone and Bergzone Goldach)',
    "the whole commune drinks lake water; the entry names no other kind and no bought water.",
    " The three zone pages (…/3415/unterzone-goldach, …/3416/oberzone-goldach, …/3417/bergzone-goldach) all "
    "declare the same 100%. The lake is not named on the page, so water_body is left empty.")

reg("CH3215", "Surface water", "high", "Technische Betriebe Rorschach", "Stadt Rorschach",
    "https://trinkwasser.ch/de/versorger/1405/technische-betriebe-rorschach/1264/stadt-rorschach", 2022,
    '"Seewasser (100%)"',
    "the whole city drinks lake water; the entry names no spring, well or bought water. The latest reading "
    "published in the register is 2022.",
    " The RWSG annual report 2025 (https://rwsg.ch/storage/rwsg_gb2025_web.pdf) carries a water-balance line "
    "\"SWW Rorschach\", i.e. a lake-water works for Rorschach. The lake itself is not named on the supply-area "
    "page, so water_body is left empty.")

reg("CH3392", "Groundwater", "high", "Wasserversorgung der Politischen Gemeinde Kirchberg",
    "Wasserversorgung der Politischen Gemeinde Kirchberg",
    "https://trinkwasser.ch/de/versorger/1289/wasserversorgung-der-politischen-gemeinde-kirchberg/3211/wasserversorgung-der-politischen-gemeinde-kirchberg",
    2025, '"Quellwasser (13%)" and "Grundwasser (87%)"',
    "87% groundwater and 13% spring water. The second supplier of the municipality, the Dorfkorporation Kirchberg, "
    "declares the mirror image (\"Quellwasser (87%)\", \"Grundwasser (13%)\"), so both of the commune's two "
    "supplies are groundwater.")

reg("CH3254", "Groundwater", "high", "Wasserversorgung Oberriet", "Politische Gemeinde Oberriet",
    "https://trinkwasser.ch/de/versorger/1485/wasserversorgung-oberriet/2087/politische-gemeinde-oberriet", 2024,
    '"Quellwasser (30%)" and "Grundwasser (70%)"',
    "70% groundwater and 30% spring water. The entry also names the intakes: the springs \"Neuenalp-Quelle, "
    "Loch-Quelle, Ulrika-Quelle, Benjamin-Quelle, Karola-Quellen\" and the well fields \"GWPW Balanggen, GWPW "
    "Feldhof, GWPW Rheinvorland\" — no surface water.")

reg("CH3379", "Groundwater", "high", "Thurwerke AG", "Wattwil, Krinau und Teile von Ricken",
    "https://trinkwasser.ch/de/versorger/963/thurwerke-ag/2731/wattwil-krinau-und-teile-von-ricken", 2024,
    '"Quellwasser (87%)" and "Grundwasser (13%)"',
    "the whole supply is groundwater (springs and wells). The area covers Wattwil, Krinau and parts of Ricken, "
    "i.e. the present municipality.")

reg("CH3293", "Groundwater", "high", "Elektrizitäts- und Wasserwerk Mels",
    "Mels Dorf, Vorderberg, Fontanix, Riet, Heiligkreuz, Plons und Ragnatsch",
    "https://trinkwasser.ch/de/versorger/1561/elektrizitats-und-wasserwerk-mels/3044/mels-dorf-vorderberg-fontanix-riet-heiligkreuz-plons-und-ragnatsch",
    2025, '"Quellwasser (100%)"',
    "the whole supply is spring water, i.e. groundwater. The same utility's five other areas of the municipality "
    "(Tils, Weisstannen, Schwendi, Vermol und Parmort, Hinterberg ohne Vermol und Parmort) each declare "
    "\"Quellwasser (100%)\" in the same 2025 reading, so every zone of Mels is spring water.")

reg("CH3231", "Groundwater", "high", "Wasserversorgung Politische Gemeinde Au", "Politische Gemeinde Au",
    "https://trinkwasser.ch/de/versorger/1479/wasserversorgung-politische-gemeinde-au/2075/politische-gemeinde-au",
    2023, '"Grundwasser (100%)"',
    "the whole supply is groundwater.",
    " The register also carries an area called simply \"Au\", but that one belongs to the WV Wila in the canton of "
    "Zürich (PLZ 8492) and was not used.")

reg("CH3216", "Surface water", "high", "Wasserversorgung Rorschacherberg", "Rorschacherberg Süd und Nordwest",
    "https://trinkwasser.ch/de/versorger/918/wasserversorgung-rorschacherberg/3649/rorschacherberg-sud-und-nordwest",
    2025, '"Quellwasser (11%)" and "Seewasser (89%)"',
    "89% lake water in both of its zones (Süd und Nordwest, Nordost), so the commune is a surface-water one; the "
    "entry names no well and no bought water.",
    " The lake is not named on the page, so water_body is left empty.")

reg("CH3237", "Surface water", "high", "Technische Betriebe Thal", "Thal",
    "https://trinkwasser.ch/de/versorger/721/technische-betriebe-thal/696/thal", 2021,
    '"Seewasser (100%)"',
    "the whole commune drinks lake water; the entry names no spring, well or bought water. The latest reading "
    "published in the register is 2021.",
    " The lake is not named on the page, so water_body is left empty.")

reg("CH3339", "Groundwater", "high", "Wasserversorgung Uznach",
    "Uznach: Ernetschwilerstrasse bis Hegnerstrasse (obere Druckzone)",
    "https://trinkwasser.ch/de/versorger/795/wasserversorgung-uznach/3299/uznach-ernetschwilerstrasse-bis-hegnerstrasse-obere-druckzone",
    2025, '"Quellwasser (100%)" in the upper pressure zone and "Quellwasser (50%)", "Grundwasser (50%)" in the '
          "rest of the commune",
    "both zones are groundwater only (springs and wells), so the commune is a groundwater one.")

reg("CH3407", "Groundwater", "high", "Wasserkorporation Oberuzwil", "Oberuzwil",
    "https://trinkwasser.ch/de/versorger/1376/wasserkorporation-oberuzwil/3325/oberuzwil", 2025,
    '"Quellwasser (30%)" and "Grundwasser (70%)"',
    "the whole supply is groundwater (springs and wells).")

reg("CH3291", "Groundwater", "high", "Wasserversorgung Bad Ragaz", "Bad Ragaz",
    "https://trinkwasser.ch/de/versorger/1598/wasserversorgung-bad-ragaz/3699/bad-ragaz", 2026,
    '"Quellwasser (98%)" and "Grundwasser (2%)"',
    "the whole supply is groundwater (springs and a small well share).")

reg("CH3274", "Groundwater", "medium", "Wasserversorgung Sennwald", "Politische Gemeinde Sennwald",
    "https://trinkwasser.ch/de/versorger/636/wasserversorgung-sennwald/729/politische-gemeinde-sennwald", 2022,
    '"Quellwasser (64%)", "Grundwasser (2%)" and "Zugekauft (34%)"',
    "66% of the supply is its own groundwater and 34% is bought in, so the majority kind is groundwater; the "
    "origin of the bought third is not declared.")

reg("CH3341", "Groundwater", "high", "Wasserversorgung Gommiswald", "Gommiswald - Ernetschwil - Rieden SG",
    "https://trinkwasser.ch/de/versorger/974/wasserversorgung-gommiswald/3426/gommiswald-ernetschwil-rieden-sg",
    2025, '"Quellwasser (95%)" and "Grundwasser (5%)"',
    "the whole supply is groundwater (springs and wells) across the three villages of the municipality.")

reg("CH3313", "Groundwater", "medium", "Wasserkorporation Kaltbrunn", "Kaltbrunn",
    "https://trinkwasser.ch/de/versorger/878/wasserkorporation-kaltbrunn/2310/kaltbrunn", 2024,
    '"Quellwasser (46%)", "Grundwasser (17%)" and "Zugekauft (37%)"',
    "63% of the supply is its own groundwater (springs and wells) and 37% is bought in, so the majority kind is "
    "groundwater; the origin of the bought 37% is not declared.")

reg("CH3424", "Groundwater", "high", "Wasserversorgung Oberbüren (WVO)", "Wasserversorgung Oberbüren",
    "https://trinkwasser.ch/de/versorger/770/wasserversorgung-oberburen-wvo/3526/wasserversorgung-oberburen", 2025,
    '"Grundwasser (100%)" plus a "Zugekauft (5%)" line',
    "the declared supply is entirely groundwater; the two figures do not add to 100% (the supplier's own entry).")

reg("CH3401", "Groundwater", "high", "Wasserversorgung Degersheim", "Degersheim",
    "https://trinkwasser.ch/de/versorger/1389/wasserversorgung-degersheim/2243/degersheim", 2024,
    '"Grundwasser (100%)"',
    "the whole supply is groundwater.")

reg("CH3315", "Groundwater", "high", "Wasserkorporation Schänis", "Schänis, Dorf-Schänis, Rufi, Maseltrangen",
    "https://trinkwasser.ch/de/versorger/679/wasserkorporation-schanis/3954/schanis-dorf-schanis-rufi-maseltrangen",
    2026, '"Quellwasser (95%)" and "Grundwasser (5%)"',
    "the whole supply is groundwater (springs and wells) across the four villages named in the area.")

reg("CH3272", "Groundwater", "high", "Wasserversorgung Gams", "Gemeinde Gams",
    "https://trinkwasser.ch/de/versorger/694/wasserversorgung-gams/3562/gemeinde-gams", 2025,
    '"Quellwasser (100%)"',
    "the whole supply is spring water, i.e. groundwater.")

reg("CH3235", "Mixed", "medium", "Werke Rheineck", "Stadt Rheineck",
    "https://trinkwasser.ch/de/versorger/1087/werke-rheineck/3183/stadt-rheineck", 2025,
    '"Grundwasser (62%)" and "Seewasser (38%)" for the town zone, and "Quellwasser (40%)", "Seewasser (60%)" for '
    "the Spanierhof / Brenden zone",
    "neither kind is above 50% across the commune as a whole (the town zone is groundwater-leaning, the "
    "Spanierhof / Brenden zone lake-leaning), so the row stays Mixed. That agrees with the Mixed value already "
    "stored in data/places_ch_communes.csv.",
    " The two zones cover different parts of the town; the register gives no population per zone, so the two "
    "readings cannot be weighted.")

reg("CH3312", "Groundwater", "medium", "Wasserkorporation Benken (SG)", "Benken SG",
    "https://trinkwasser.ch/de/versorger/987/wasserkorporation-benken-sg/3277/benken-sg", 2025,
    '"Grundwasser (54%)" and "Zugekauft (46%)"',
    "54% of the supply is its own groundwater, a bare majority, and 46% is bought in; the origin of the bought "
    "part is not declared.")

reg("CH3295", "Groundwater", "high", "Wasserversorgung der Ortsgemeinde Quarten", "Quarten und Unterterzen",
    "https://trinkwasser.ch/de/versorger/1167/wasserversorgung-der-ortsgemeinde-quarten/1857/quarten-und-unterterzen",
    2023, '"Quellwasser (100%)" plus a "Zugekauft (2%)" line',
    "the declared supply is entirely spring water, i.e. groundwater; the 2% bought line is a rounding leftover "
    "(the supplier's own entry, which does not add to exactly 100%).")

reg("CH3256", "Groundwater", "high", "Rüthi", "Rüthi",
    "https://trinkwasser.ch/de/versorger/881/ruthi/3267/ruthi", 2025,
    '"Quellwasser (56%)", "Grundwasser (43%)" and "Zugekauft (1%)"',
    "99% of the supply is its own groundwater (springs and wells).")

reg("CH3374", "Groundwater", "medium", "Wasserversorgung Lichtensteig", "Gemeinde Lichtensteig",
    "https://trinkwasser.ch/de/versorger/748/wasserversorgung-lichtensteig/3967/gemeinde-lichtensteig", 2025,
    '"Quellwasser (60%)", "Grundwasser (20%)" and "Zugekauft (20%)"',
    "80% of the supply is its own groundwater (springs and wells) and 20% is bought in, so the majority kind is "
    "groundwater; the origin of the bought fifth is not declared.")

reg("CH3311", "Groundwater", "high", "Politische Gemeinde Amden", "Amden Dorf",
    "https://trinkwasser.ch/de/versorger/1441/politische-gemeinde-amden/3122/amden-dorf", 2025,
    '"Quellwasser (99%)" and "Zugekauft (1%)" in both of its zones (Amden Dorf and Amden Arvenbüel)',
    "the whole supply is spring water, i.e. groundwater.")

reg("CH3316", "Groundwater", "high", "Wasserversorgung Weesen", "Weesen",
    "https://trinkwasser.ch/de/versorger/808/wasserversorgung-weesen/3955/weesen", 2026,
    '"Quellwasser (85%)", "Grundwasser (15%)" and "Zugekauft (15%)"',
    "the declared supply is entirely its own groundwater (springs and wells); the 15% bought line is an extra "
    "figure the supplier's own entry carries and does not add to 100%.")

reg("CH3218", "Groundwater", "high", "Wasserversorgung Tübach", "Tübach",
    "https://trinkwasser.ch/de/versorger/678/wasserversorgung-tubach/3832/tubach", 2025,
    '"Quellwasser (50%)" and "Grundwasser (50%)"',
    "half spring water and half well water — groundwater in both halves.")

d = pd.read_csv(CSV, dtype=str).fillna("")
before = d[d.status == "found"]
print(f"before: {len(before)} found, {pd.to_numeric(before.population).sum():,} inhabitants")
upd = {r["lau_id"]: r for r in R}
assert len(upd) == len(R), "duplicate lau_id in the patch"
missing = [k for k in upd if k not in set(d.lau_id)]
assert not missing, missing
for i, row in d.iterrows():
    p = upd.get(row.lau_id)
    if not p:
        continue
    if row.status == "found":
        raise SystemExit(f"{row.lau_id} is already found — the patch must not overwrite a found row")
    for col in ("found_category", "confidence", "evidence", "source_name", "source_url", "year", "notes"):
        d.at[i, col] = p[col]
    d.at[i, "status"] = "found"
    if "water_body" in d.columns:
        d.at[i, "water_body"] = p["water_body"]
d.to_csv(CSV, index=False)
after = d[d.status == "found"]
print(f"after:  {len(after)} found, {pd.to_numeric(after.population).sum():,} inhabitants")
print(d.status.value_counts().to_string())
