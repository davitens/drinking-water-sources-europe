"""Build CZ_CZ02.csv, CZ_CZ04.csv, CZ_CZ06.csv, CZ_CZ07.csv and CZ_CZ08.csv: towns that CZ.csv leaves at `needs check`.

CZ.csv (CZ/build_cz.py) types municipalities from the regional PRVK cards; these towns have cards naming both kinds of
water and no shares. Here each is typed from its operator's own statement. Every quote is asserted against the text of
the page or PDF (HTML pages are reduced to their visible text).

    python data/search/CZ_towns/build_cz_towns.py <dir with vodakva.html pvk.html msk222.html msk224.html smvak.txt e15.html vkm.txt
    vodarnazlin.html brezova.txt cgs1622.txt>
"""
import csv, html, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1])

SOURCES = {   # key: (file, source_name, url, year)
    "vodakva": ("vodakva.html", "Vodárny a kanalizace Karlovy Vary, Pitná voda",
                "https://www.vodakva.cz/cs/o-vode/pitna-voda.html", "2026"),
    "pvk": ("pvk.html", "Pražské vodovody a kanalizace, Water Treatment Plant Želivka: The Central Control Room",
            "https://cistavoda.pvk.cz/en/water-treatment-plant-zelivka/the-central-control-room/", "2026"),
    "msk222": ("msk222.html", "PRVK Moravskoslezského kraje, karta obce Karviná (stav 16. 12. 2024)",
               "https://prvk.msk.cz/prvkuk/prvk/karty/nahled?id=222", "2024"),
    "msk224": ("msk224.html", "PRVK Moravskoslezského kraje, karta obce Petrovice u Karviné (stav 16. 12. 2024)",
               "https://prvk.msk.cz/prvkuk/prvk/karty/nahled?id=224", "2024"),
    "smvak": ("smvak.txt", "SmVaK Ostrava, Z první ruky, léto 2026",
              "https://www.smvak.cz/data/media/casopis/SmVaK%20Ostrava%20-%20Z%20prvn%C3%AD%20ruky%20-%20L%C3%A9to%202026.pdf",
              "2026"),
    "e15": ("e15.html", "E15, Bude pít Kladno vodu z Prahy?",
            "https://www.e15.cz/magazin/bude-pit-kladno-vodu-z-prahy-846483", "2010"),
    "vkm": ("vkm.txt", "Vodárny Kladno – Mělník, VKM stanovilo cenu vody pro rok 2020 (tisková zpráva)",
            "https://libis.cz/data/files/tiskova-zprava-vodne-2020.pdf", "2019"),
    "vz": ("vodarnazlin.html", "Vodárna Zlín, Provozované vodovody",
           "https://www.vodarnazlin.cz/o-nas/provozovane-vodovody/", "2026"),
    "brezova": ("brezova.txt", "PRVK Zlínského kraje, karta obce Březová",
                "https://geoportal.kr-zlinsky.cz/PRVKUK/V_TEXT/V7211_002_01_01469.pdf", "undated"),
    "cgs": ("cgs1622.txt", "ČGS, Rebilance zásob podzemních vod, průvodní list HGR 1622",
            "https://cgs.gov.cz/system/files/rebilance/hgr_1622.pdf", "2016"),
}

OVK = ("Oblastní vodovod Karlovarska je nejrozsáhlejším skupinovým vodovodem na území provozovaném Vodakvou. Zásobuje "
       "pitnou vodou města Karlovy Vary, Chodov, Ostrov, Horní Slavkov a další obce")
OVK_SRC = ("hlavním zdrojem pitné vody je úpravna vody Březová, která odebírá surovou vodu ze Stanovické přehrady. "
           "Doplňkové zdroje systému jsou úpravna Myslivny, prameniště Hřebečná a vrty u Božího Daru")
SMVAK = ("95 % z ní pochází z údolních nádrží v Beskydech (Šance a Morávka) a podhůří Jeseníků (kaskáda Slezská Harta – "
         "Kružberk)")
KAR = ("Voda je dodávána z centrálních zdrojů Ostravského oblastního vodovodu (OOV) a z oblastních zdrojů podzemní vody - "
       "prameniště Staré Město")
KAR_END = "Po roce 2015 bude zrušen"
PET = ("Veřejný vodovod v katastru Petrovice u Karviné je součástí vodovodu celé obce, který je ve správě SmVaK Ostrava "
       "a.s., RS 3 Karviná a navazuje na vodovod města Karviná")
SMVAK_NOTE = ("SmVaK Ostrava, the operator, says of its whole production (" + SOURCES["smvak"][2] + "): “" + SMVAK + "”.")

PVK_TUNNEL = ("The supply tunnel, on the other hand, is used to carry water to Trhový Štěpánov, Vlašim, Divišov, "
              "Čerčany, Benešov, Velké Popovice, Jílové, Davle, Luka pod Medníkem, Týnec nad Sázavou, Jesenice and "
              "Průhonice")
PVK_PRAGUE = ("From the Prague water supply system, water is sent on to Říčany, Roztoky, Beroun, Černošice and other "
              "communities in the Central Bohemia region")
E15 = "„Hlavním zdrojem pitné vody je v současné době Mělnická Vrutice a nádrž Klíčava,“"
E15_SHARE = ("ve špičce z ní vodárny odebírají průměrně 110 litrů za sekundu, v létě kolem 80 litrů. Mělnická Vrutice "
             "jako podzemní zdroj nouzi o vodu zatím nemá, průměrně z ní vodárny berou 380 litrů za sekundu")
VKM = ("přivádí vodu z Mělnické Vrutice pro celou oblast Kladenska, ale i Kralup nad Vltavou, Odolenu Vodu a desít- ky "
       "dalších obcí")
VKM_NOTE = ("The VKM release of 2019 (" + SOURCES["vkm"][2] + ") still has the Mělnická Vrutice main supplying “the "
            "whole Kladno area” and Kralupy; it adds that VKM bought over 5 million litres a day from Prague in summer "
            "(682 thousand m3 a year bought against 15,965 thousand m3 from its own sources). Low: the shares are from 2010.")

KLE = ("Zásobeno z ÚV Klečůvka: Východní část Zlína a dále místní část a obce Štípa, Kostelec, Fryšták, Želechovice nad "
       "Dřevnicí, Lípa nad Dřevnicí, Březová u Zlína, část obce Kašava, Lukov, Zádveřice, část obce Vizovice, Velíková, "
       "Ostrata, Hrobice, Veselá, Lužkovice, Lukoveček")
TLU = ("Zásobeno z ÚV Tlumačov: Západní část Zlína a dále místní části a obce Jaroslavice, Racková, Březnice u Zlína, "
       "Otrokovice, Napajedla, Machová, Mysločovice, Hostišová, Sazovice, Tlumačov na Moravě, Halenkovice, Žlutava, "
       "Karlovice u Zlína, Spytihněv, Pohořelice u Napajedel, Oldřichovice u Napajedel, Lhota u Malenovic, Salaš u "
       "Zlína, Komárov u Napajedel, Lhotka, Chlum, Tečovice, Bohuslavice u Zlína, Šarovy")
KLE_KIND = "Zdrojem je ÚV Klečůvka (vodárenská nádrž Slušovice)"
TLU_KIND = ("Nejvýznamnějšími jímacími územími v HGR 1622 jsou Tovačov II, Brodek u Přerova, Troubky, Břest, Plešovec, "
            "Kroměříž – Hradisko, Kroměříž – Podzámecká zahrada, Hulín, Kvasice, Tlumačov a Otrokovice – Kaplička")
KLE_NOTE = ("Kind of ÚV Klečůvka from the PRVK card of Březová (" + "https://geoportal.kr-zlinsky.cz/PRVKUK/V_TEXT/"
            "V7211_002_01_01469.pdf): “" + KLE_KIND + "”. CZ.csv left it open because the Zlín group supply (SV Zlín) "
            "as a whole has two plants of different kinds.")
TLU_NOTE = ("Kind of ÚV Tlumačov: the Tlumačov and Kvasice well fields are groundwater intake areas (ČGS rebilance HGR 1622, "
            "https://cgs.gov.cz/system/files/rebilance/hgr_1622.pdf: “" + TLU_KIND + "”). CZ.csv left it open because "
            "the Zlín group supply (SV Zlín) as a whole has two plants of different kinds.")
ZLIN_KLE = [("585211", "Fryšták"), ("500011", "Želechovice nad Dřevnicí"), ("549622", "Lípa nad Dřevnicí"),
            ("585131", "Březová u Zlína"), ("585467", "Lukov"), ("585998", "Zádveřice"), ("557170", "Ostrata"),
            ("585262", "Hrobice"), ("585921", "Veselá")]
ZLIN_TLU = [("585670", "Racková"), ("538744", "Březnice u Zlína"), ("585599", "Otrokovice"), ("585513", "Napajedla"),
            ("585491", "Machová"), ("585505", "Mysločovice"), ("585254", "Hostišová"), ("585726", "Sazovice"),
            ("585858", "Tlumačov na Moravě"), ("585220", "Halenkovice"), ("586013", "Žlutava"),
            ("587052", "Karlovice u Zlína"), ("585793", "Spytihněv"), ("549461", "Pohořelice u Napajedel"),
            ("549444", "Oldřichovice u Napajedel"), ("573434", "Lhota u Malenovic"), ("549436", "Komárov u Napajedel"),
            ("549649", "Tečovice"), ("585092", "Bohuslavice u Zlína"), ("585815", "Šarovy")]

ROWS = {   # file: [(lau_id, category, confidence, key, quotes, note, water body)]
    "CZ_CZ07": [(i, "Surface water", "medium", "vz", [KLE], f"Listed as “{n}”. " + KLE_NOTE, "Slušovice reservoir")
                for i, n in ZLIN_KLE]
               + [(i, "Groundwater", "medium", "vz", [TLU], f"Listed as “{n}”. " + TLU_NOTE, "") for i, n in ZLIN_TLU],
    "CZ_CZ02": [
        ("539325", "Surface water", "medium", "pvk", [PVK_TUNNEL],
         "Želivka water (Švihov reservoir) through the Prague supply tunnel; the PRVK card names no intake.",
         "Švihov reservoir (Želivka)"),
        ("539571", "Surface water", "medium", "pvk", [PVK_TUNNEL],
         "Želivka water (Švihov reservoir) through the Prague supply tunnel; the PRVK card names no intake.",
         "Švihov reservoir (Želivka)"),
        ("539627", "Surface water", "medium", "pvk", [PVK_PRAGUE],
         "Takes the kind of the Prague system, which CZ.csv types as Surface water (mainly Želivka); the PRVK card "
         "names no intake.", ""),
        ("532053", "Groundwater", "low", "e15", [E15, E15_SHARE], VKM_NOTE, "Mělnická Vrutice"),
        ("534951", "Groundwater", "low", "vkm", [VKM],
         "Mělnická Vrutice is a groundwater well field (" + SOURCES["e15"][2] + ": “Mělnická Vrutice jako podzemní "
         "zdroj”). The PRVK card names no intake; VKM also buys some water from Prague.", "Mělnická Vrutice"),
    ],
    "CZ_CZ04": [
        ("554961", "Surface water", "high", "vodakva", [OVK, OVK_SRC],
         "The PRVK card names both kinds (an old river intake and wells); the operator gives the Stanovice reservoir "
         "as the main source of the system that supplies the city.", "Stanovice reservoir"),
        ("560383", "Surface water", "medium", "vodakva", [OVK, OVK_SRC],
         "The PRVK card also names the Horka reservoir (surface) and the Nebanice well field (groundwater); no shares.",
         "Stanovice reservoir"),
    ],
    "CZ_CZ06": [
        ("547492", "Surface water", "medium", "pvk",
         ["The towns of Zruč nad Sázavou, Ledeč nad Sázavou, Světlá nad Sázavou, Havlíčkův Brod, Čechtice, Humpolec, "
          "Pelhřimov and Pacov are supplied with water directly from the treatment plant"],
         "Želivka treatment plant, raw water from the Švihov reservoir. The PRVK card names wells only for the local "
         "part Benátky.", "Švihov reservoir (Želivka)"),
    ],
    "CZ_CZ08": [
        ("598917", "Surface water", "medium", "msk222", [KAR, KAR_END], SMVAK_NOTE + " The card plans to close the "
         "Staré Město well field after 2015.", ""),
        ("599077", "Surface water", "medium", "msk224", [PET], "Takes the kind of the Karviná network: " + SMVAK_NOTE, ""),
    ],
}

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]


def text(path):
    t = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix == ".html":
        t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return " ".join(t.split())


def main():
    texts = {k: text(SRC / v[0]) for k, v in SOURCES.items()}
    assert SMVAK in texts["smvak"]
    assert "Mělnická Vrutice jako podzemní zdroj" in texts["e15"]
    assert KLE_KIND in texts["brezova"] and TLU_KIND in texts["cgs"]
    for _, n in ZLIN_KLE + ZLIN_TLU:
        assert n in texts["vz"], n
    lau = {r["LAU_ID"]: r for r in csv.DictReader(open(BASE / "lau_2021_list.csv", encoding="utf-8"))
           if r["CNTR_CODE"] == "CZ"}
    for stem, rows in ROWS.items():
        out = []
        for lau_id, cat, conf, key, quotes, note, wb in rows:
            for q in quotes:
                assert q in texts[key], f"quote not in {key}: {q[:60]}"
            _, name, url, year = SOURCES[key]
            out.append({"country": "CZ", "lau_id": lau_id, "municipality": lau[lau_id]["LAU_NAME"],
                        "population": str(int(float(lau[lau_id]["POP_2021"]))), "current_category": "",
                        "current_value_type": "", "found_category": cat, "confidence": conf,
                        "evidence": " … ".join(f"“{q}”" for q in quotes), "source_name": name, "source_url": url,
                        "year": year, "status": "found", "notes": note,
                        "water_body": wb, "water_body_lat": "", "water_body_lon": ""})
        with open(BASE / f"{stem}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, COLS)
            w.writeheader()
            w.writerows(out)
        print(f"{stem}.csv: {len(out)} rows, {sum(int(r['population']) for r in out)} people")


if __name__ == "__main__":
    main()
