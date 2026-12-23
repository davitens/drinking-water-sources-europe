#!/usr/bin/env python3
"""Update data/search/BA.csv with verified follow-up results and water_body columns."""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CSV_PATH = BASE / "BA.csv"

PD5_URL = "https://www.voda.ba/udoc/nacrt%20plana/PD%205%20-%20FBiH%20-%20Zasticena%20podrucja.pdf"
PD5_NAME = "Agencija za vodno područje rijeke Save — PD 5 Zaštićena područja (Tabela 5)"
ZEPCE_VD_URL = "https://www.voda.ba/doc/va/27112014_R_VD_JP_KOMUNALNO_Zepce_vodozahvati.pdf"
RS_STRAT_URL = "http://www.voders.org/images/Strategija%20integralnog%20upravljanja%20vodama%20RS%202015-2024.pdf"
RS_STRAT_NAME = "Strategija integralnog upravljanja vodama RS 2015-2024"
JADRAN_URL = "https://avpjm.jadran.ba/uploads/PUVPJM2227/Sazetak_PUVPJM_2022_2027.pdf"

NEW_HEADER = [
    "country", "lau_id", "municipality", "population",
    "current_category", "current_value_type", "found_category", "confidence",
    "evidence", "source_name", "source_url", "year", "status", "notes",
    "water_body", "water_body_lat", "water_body_lon",
]

# Updates keyed by lau_id. Values override specific columns while preserving municipality/lau_id/existing geo notes.
UPDATES = {
    # --- Enrich existing Surface water / Mixed rows with water_body ---
    "BA-FBIH-ILIJAS": {
        "water_body": "Misoča",
    },
    "BA-RS-BANJA-LUKA": {
        "water_body": "Vrbas",
    },
    "BA-FBIH-TUZLA": {
        "water_body": "Modrac reservoir",
    },

    # --- Correct existing low-confidence row contradicted by AVP Sava PD 5 Tabela 5 ---
    "BA-FBIH-GORAZDE": {
        "found_category": "Surface water",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists Goražde drinking-water intakes: RIJEKA DRINA-VIKOVIĆI (type 4, watercourse, 250 l/s), DOCA (type 1, spring, 3 l/s) and BOŠINJ (type 1, spring, 5 l/s). Surface water accounts for 250 of 258 l/s (96.9%). [\"RIJEKA DRINA-VIKOVIĆI | 4 | 250\"]",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; replaces earlier low-confidence Klix.ba row referring to a future Hranjen tunnel intake",
        "water_body": "Drina",
    },

    # --- Resolve 7 of 10 existing `needs check` rows ---
    "BA-FBIH-ODZAK": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists Odžak drinking-water intake BUNARI -ODŽAK as type 3 (alluvial groundwater), 50 l/s. [\"BUNARI -ODŽAK | 3 | 50\"]",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 100% alluvial groundwater (50 l/s)",
    },
    "BA-FBIH-GRACANICA": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists five Gračanica intakes, all groundwater: SOKO ILIDŽA (type 1, spring, 12 l/s), SOKO VRELA (type 1, 14 l/s), SKLOP I i II (type 2, karst groundwater, 30 l/s), ŠKAHOVICA (type 1, 4 l/s), and SOLJANUŠA (type 2, 6 l/s) — 66 l/s total, 100% groundwater.",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 66 of 66 l/s groundwater/springs",
    },
    "BA-FBIH-BREZA": {
        "found_category": "Groundwater",
        "confidence": "medium",
        "evidence": "AVP Sava PD 5 Tabela 5 lists Breza intakes: MILKINO VRELO (type 1, 15-80 l/s), RAMINA PUMPA (type 1, 7-12 l/s), MAHMUTOVIĆ RIJEKA (type 1, 8-50 l/s), LAZ (type 1, 1-10 l/s), and untyped MALA RIJEKA (-, 40 l/s). All typed intakes are springs (type 1).",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 31-152 l/s typed spring (type 1) vs 40 l/s untyped (Mala rijeka)",
    },
    "BA-FBIH-ZEPCE": {
        "found_category": "Surface water",
        "confidence": "high",
        "evidence": "AVP Sava 2014 water permit grants JP Komunalno d.o.o. Žepče abstraction for municipal supply from open Tyrolean river intakes on Ravna rijeka (22 l/s) and Ograjina (10 l/s) [\"Otvorenog vodozahvata na Ravnoj rijeci – tirolski zahvat kapaciteta 22 l/s; Otvorenog vodozahvata na rijeci Ograjina – tirolski zahvat kapaciteta 10 l/s\"]. PD 5 Tabela 5 lists Ravna rijeka (type 4, 14 l/s) vs Jakovac spring (type 1, 2 l/s).",
        "source_name": "Agencija za vodno područje rijeke Save (water permit JP Komunalno Žepče)",
        "source_url": ZEPCE_VD_URL,
        "year": "2014",
        "status": "found",
        "extra_note": "corroborated by AVP Sava PD 5 Tabela 5 (Ravna rijeka 14 l/s type 4 vs Jakovac 2 l/s type 1)",
        "water_body": "Ravna rijeka; Ograjina",
    },
    "BA-RS-PRIJEDOR": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "Vodovod Prijedor describes its entire supply system as wells and karst springs: \"Sistem vodosnabdijevanja čine 7 bunara na izvorištu 'Tukovi-Mataruško polje' na lijevoj obali rijeke Sane i 1 bunar na izvorištu 'Prijedorčanka' na desnoj obali Sane, 1 bunar za vodosnabdijevanje Donje Dragotinje, 2 kaptirana kraška vrela: 'Ratkovo Vrelo' i 'Vrijeska'\".",
        "source_name": "Vodovod a.d. Prijedor",
        "source_url": "https://www.vodovod-pd.com/sistem-vodosnabdijevanja/",
        "year": "undated",
        "status": "found",
        "extra_note": "9 wells + 2 capped karst springs; 100% groundwater",
    },
    "BA-RS-BIJELJINA": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AD Vodovod i kanalizacija Bijeljina describes its drinking-water source Grmić as a wellfield undergoing well overhaul: \"Izvorište vode za piće 'Grmić', pravo geološko bogatstvo...\" [\"danas završen remont još jednog bunara na ... bijeljinskom izvorištu vode za piće 'Grmić'\"].",
        "source_name": "AD Vodovod i kanalizacija Bijeljina",
        "source_url": "https://www.bnvodovod.com/v2/en/danas-zavrsen-remont-jos-jednog-bunara-na-semberskom-biseru-bijeljinskom-izvoristu-vode-za-pice-grmic-2/",
        "year": "2026",
        "status": "found",
        "extra_note": "Grmić wellfield in Semberija; groundwater wells",
    },
    "BA-RS-TREBINJE": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "Vodovod Trebinje states the city is supplied from a deep-aquifer spring: \"Град Требиње снабдјева се водом из дубинске издани врело 'Око'\" (plus local water supply Lastva).",
        "source_name": "Vodovod a.d. Trebinje",
        "source_url": "https://vodovodtrebinje.com/kvalitet-vode-za-pice/",
        "year": "undated",
        "status": "found",
        "extra_note": "deep aquifer karst spring Vrelo Oko",
    },

    # --- Newly resolved FBiH municipalities (20 found + 1 needs check) ---
    "BA-FBIH-BOSANSKA-KRUPA": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists five Bosanska Krupa intakes, all alluvial groundwater (type 3): LUKE I (13 l/s), LUKE II (14 l/s), ADA I (80 l/s), ADA II (90 l/s), and ZIDINE (30 l/s) — 227 l/s total, 100% groundwater.",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; corroborated by Una Consulting reference on Ade and Luke wellfields",
    },
    "BA-FBIH-KLJUC": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists Ključ drinking-water intake OKAŠNICA as type 1 (spring), 48 l/s. [\"OKAŠNICA | 1 | 48\"]",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 100% spring (48 l/s)",
    },
    "BA-FBIH-VELIKA-KLADUSA": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists three Velika Kladuša intakes, all karst groundwater (type 2): KVRKULJA (120 l/s), DABRAVINE I (45 l/s), and DABRAVINE II (50 l/s) — 215 l/s total, 100% groundwater.",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 215 of 215 l/s karst groundwater",
    },
    "BA-FBIH-KLADANJ": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists six Kladanj intakes, all springs (type 1): STANIČKA RIJEKA (52 l/s), GLUHA BUKOVICA (48 l/s), BUŠEVAC (10 l/s), ALIČEVIĆA ČESMA (8 l/s), BEGOVA VODA (11 l/s), and DOBRE VODE (11 l/s) — 140 l/s total, 100% spring.",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 140 of 140 l/s spring",
    },
    "BA-FBIH-VARES": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists six Vareš intakes, all springs (type 1): OČEVLJA (80-100 l/s), JAČNIČKI-SAŠKI (16 l/s), PERUN (6 l/s), TRIFKOVIĆA POTOK (3 l/s), BUKOV POTOK (4 l/s), and PRNJAVOR (2.5 l/s).",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 100% spring (type 1)",
    },
    "BA-FBIH-KRESEVO": {
        "found_category": "",
        "confidence": "",
        "evidence": "AVP Sava PD 5 Tabela 5 lists three Kreševo intakes: ORUNJ (type 1, spring, 4 l/s), ŠĆONA (untyped, 6 l/s), and KOSTAJNICA (untyped, 12 l/s). Only 4 of 22 l/s have a recorded source type.",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "needs check",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; source types missing for Šćona and Kostajnica",
    },
    "BA-FBIH-BUSOVACA": {
        "found_category": "Surface water",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists two Busovača intakes, both watercourses (type 4): DUBOKI POTOK (35 l/s) and TOPALOVIĆA POTOK (15 l/s) — 50 l/s total, 100% surface water. [\"DUBOKI POTOK | 4 | 35; TOPALOVIĆA POTOK | 4 | 15\"]",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 50 of 50 l/s watercourse",
        "water_body": "Duboki potok; Topalovića potok",
    },
    "BA-FBIH-DONJI-VAKUF": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists four Donji Vakuf intakes, all springs (type 1): BUGET I, BUGET II (30 l/s), ŠANDRKOVO VRELO, and CRNO VRILO (22 l/s).",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 100% spring (type 1)",
    },
    "BA-FBIH-FOJNICA": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists two Fojnica intakes, both springs (type 1): BJEŽANIJA (30 l/s) and POŽARNA (70 l/s) — 100 l/s total. Corroborated by JKP Šćona Fojnica page on kaptaža Bježanija.",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; corroborated by https://scona.ba/izvoriste-bjezanija/",
    },
    "BA-FBIH-GORNJI-VAKUF-USKOPLJE": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists Gornji Vakuf intake KRUŠČICA as type 1 (spring), 48 l/s. [\"KRUŠČICA | 1 | 48\"]",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 100% spring (48 l/s)",
    },
    "BA-FBIH-KISELJAK": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists ten Kiseljak intakes, all springs (type 1) or karst groundwater (type 2): OKLOP (4), ČUBREN (7), GRAHOVCI (5), POTKRAJ (3), BORNA (4), VRBOVNIK (4), DOCI (4), BIJELE VODE (2), STUDENCI (2), and PARK (type 2, 10 l/s) — 45 l/s total, 100% groundwater.",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 45 of 45 l/s groundwater/springs",
    },
    "BA-FBIH-NOVI-TRAVNIK": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists Novi Travnik intakes: LUPEŽOVAC (type 1, 20 l/s), DUSINA (type 1, 50 l/s), TOČAK (type 1, 10 l/s), VRELO I i VRELO II (type 1, 6 l/s), OPARAC (type 1, 3 l/s), and DALEĆKO VRELO (untyped, 20 l/s). All typed intakes are springs (89 l/s), corroborated by JP Vilenica-Vodovod.",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; Dalečko vrelo spring corroborated by https://vilenica-vodovod.ba/2024/02/06/izvoriste-dalecko-vrelo-stavljeno-u-funkciju/",
    },
    "BA-FBIH-TRAVNIK": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists three Travnik intakes, all springs (type 1): PLAVA VODA (160 l/s), BAŠ-BUNAR (60 l/s), and GOLEŠ (28 l/s) — 248 l/s total, 100% spring.",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 248 of 248 l/s spring",
    },
    "BA-FBIH-VITEZ": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists two Vitez intakes, both groundwater: KRUŠČICA (type 1, spring, 420/120 l/s) and KREMENIK (type 2, karst groundwater, 70 l/s).",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 100% groundwater/springs",
    },
    "BA-FBIH-DRVAR": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "AVP Sava PD 5 Tabela 5 lists Drvar intake TOČKOVI as type 1 (spring), 40 l/s. [\"TOČKOVI | 1 | 40\"]",
        "source_name": PD5_NAME,
        "source_url": PD5_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "region-wide: AVP Sava PD 5 Tabela 5; 100% spring (40 l/s)",
    },
    "BA-FBIH-CITLUK": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "JP Broćanac Čitluk states its pumping station abstracts water from 4 capped wells along the Neretva riverbank: \"vodu crpi iz 4 kaptirana bunara u koje su smještene potopljene crpke ukupnog kapaciteta 300 l/s\" feeding central reservoir Jelina Glavica.",
        "source_name": "JP Broćanac d.o.o. Čitluk",
        "source_url": "https://jp-brocanac.ba/vodoopskrba/",
        "year": "undated",
        "status": "found",
        "extra_note": "4 capped alluvial wells (300 l/s); utility page notes it also supplies parts of Ljubuški, Čapljina and Mostar",
    },
    "BA-FBIH-NEUM": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "JP Komunalno Neum describes its water source Gabela in the Neretva alluvium: \"Izvorište je locirano u rejonu Gabele u aluviju rijeke Neretve. Izgrađena su 2 bušena bunara dubine oko 30 m.\"",
        "source_name": "JP Komunalno d.o.o. Neum",
        "source_url": "https://komunalno-neum.com/wp/o-nama/",
        "year": "undated",
        "status": "found",
        "extra_note": "2 drilled alluvial wells (~30 m deep) at Gabela",
    },
    "BA-FBIH-GRUDE": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "Općina Grude infrastructure page states: \"Vodozahvat ovog vodovoda je na izvoru Grudsko Vrilo... Na lokaciji izvora izrađena su 4 bunara pojedinačnog kapaciteta 1×22 l/s; 1×32 l/s; 1×40 l/s i 1×55 l/s\".",
        "source_name": "Općina Grude",
        "source_url": "https://grude.info/o-opcini/infrastruktura/",
        "year": "undated",
        "status": "found",
        "extra_note": "Grudsko Vrilo spring with 4 wells (149 l/s total)",
    },
    "BA-FBIH-LJUBUSKI": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "JP Parkovi Ljubuški states: \"Jedina mogućnost korištenja vode za vodoopskrbu je s izvorišta Vrioštice u Vitini i Studenčice u Studencima, te je na tim resursima i građena koncepcija vodoopskrbe područja Općine.\" Vrioštica emerges from a cave at Vitina.",
        "source_name": "JP Parkovi d.o.o. Ljubuški",
        "source_url": "https://jpparkovi-ljubuski.com/o-nama/djelatnosti/item/99-vodoopskrba-i-kanalizacija-prociscavanje-otpadnih-voda.html",
        "year": "undated",
        "status": "found",
        "extra_note": "karst springs Vrioštica (Vitina) and Studenčica (Studenci)",
    },
    "BA-FBIH-POSUSJE": {
        "found_category": "Surface water",
        "confidence": "medium",
        "evidence": "Hercegovina.info reports on Posušje water supply operated by JP Vodovod Posušje: \"glavne teme bile su stanje akumulacije Tribistovo i stabilnost vodoopskrbe stanovništva\" and notes boil-water notice due to seasonal processes in the reservoir. Corroborated by Adriatic RBMP summary listing akumulacija Tribistovo as a drinking-water protection area.",
        "source_name": "Hercegovina.info; AVP Jadranskog mora",
        "source_url": "https://www.hercegovina.info/hercegovina/posusje/u-posusju-i-dalje-obvezno-prokuhavanje-vode/261906/",
        "year": "2026",
        "status": "found",
        "extra_note": "corroborated by Adriatic RBMP summary (Sazetak_PUVPJM_2022_2027.pdf)",
        "water_body": "Tribistovo reservoir",
    },
    "BA-FBIH-TOMISLAVGRAD": {
        "found_category": "Groundwater",
        "confidence": "medium",
        "evidence": "Tomislavcity interview with JKP Tomislavgrad cites its five subsystems (Šujica, Duvanjski prsten, Josip Jović, Stipanići, Ostrožac) and states most boreholes and wells are at 50 m or deeper: \"većina bušotina i bunara nalazi na 50 ili više metara dubine\".",
        "source_name": "Tomislavcity (interview with JKP Tomislavgrad)",
        "source_url": "https://tomislavcity.com/tomislavgrad-redukcije-vode-nema-poskupljenje-na-vidiku",
        "year": "undated",
        "status": "found",
        "extra_note": "majority statement for JKP Tomislavgrad boreholes and wells",
    },

    # --- Newly resolved RS municipalities (12 found) ---
    "BA-RS-GRADISKA": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "Grad Gradiška reports commissioning a new production well at the Žeravica wellfield [\"novi eksploatacioni bunar na vodoizvorištu u Žeravici\"] to supply the Gradiška area; RS Water Strategy 2015-2024 lists groundwater wells in Gradiška [\"бунари на подручју Шамца, Брода и Градишке\"].",
        "source_name": "Grad Gradiška",
        "source_url": "https://www.gradgradiska.com/kategorija/vijesti/page/96/?script=lat",
        "year": "2020",
        "status": "found",
        "extra_note": "corroborated by Strategija integralnog upravljanja vodama RS 2015-2024",
    },
    "BA-RS-SAMAC": {
        "found_category": "Groundwater",
        "confidence": "medium",
        "evidence": "RS Water Management Strategy 2015-2024 explicitly cites wells in Šamac as examples of groundwater drinking-water sources: \"изворишта подземних вода су: ... бунари на подручју Шамца, Брода и Градишке\".",
        "source_name": RS_STRAT_NAME,
        "source_url": RS_STRAT_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "alluvial groundwater wells in Šamac",
    },
    "BA-RS-BROD": {
        "found_category": "Groundwater",
        "confidence": "medium",
        "evidence": "RS Water Management Strategy 2015-2024 explicitly cites wells in Brod as examples of groundwater drinking-water sources: \"изворишта подземних вода су: ... бунари на подручју Шамца, Брода и Градишке\".",
        "source_name": RS_STRAT_NAME,
        "source_url": RS_STRAT_URL,
        "year": "2015",
        "status": "found",
        "extra_note": "alluvial groundwater wells in Brod",
    },
    "BA-RS-KOTOR-VAROS": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "KP Bobas a.d. Kotor Varoš states its system combines the Sokoline karst spring (1965) and two dug wells at Bijelo polje (1977): \"kaptirano vrelo na području naselja Sokoline... Vrelo je kraškog tipa\" and \"na lokalitetu 'Bijelo polje' izgrađena su dva kopana bunara\".",
        "source_name": "KP Bobas a.d. Kotor Varoš",
        "source_url": "https://kpbobas.net/proizvodnja-i-distribucija-vode/",
        "year": "undated",
        "status": "found",
        "extra_note": "100% groundwater (karst spring + 2 dug wells)",
    },
    "BA-RS-SRBAC": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "Vodovod Srbac states the town and Lijevče polje settlements are supplied from two wells at Prijebljezi, and Kobaš from a separate well: \"izvorišta: ,,Prijebljezi”, koje čini: dva bunara\" and \"Vodovod Kobaš ima zaseban bunar\".",
        "source_name": "KP Vodovod a.d. Srbac",
        "source_url": "https://vodovod-srbac.com/vodovod",
        "year": "undated",
        "status": "found",
        "extra_note": "100% groundwater wells (Prijebljezi + Kobaš)",
    },
    "BA-RS-KOSTAJNICA": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "Radio Kostajnica quoting KP Komunalno states: \"Vodosnabdjevanje Kostajnice vrši se sa izvorišta 'Mraovo polje' ... sa minimalnom izdašnosti oko 26 l/s i 'Tašli Bunar' sa minimalnom izdašnosti od oko 2 l/s\" (80% coverage; remaining 20% use private springs/wells).",
        "source_name": "Radio Kostajnica (quoting KP Komunalno Kostajnica)",
        "source_url": "https://radiokostajnica.com/vijesti/kostajnica/2624-svjetski-dan-voda-vise-od-40-kilometara-vodotoka-u-kostajnici",
        "year": "2022",
        "status": "found",
        "extra_note": "100% spring/well groundwater (Mraovo polje + Tašli Bunar)",
    },
    "BA-RS-SOKOLAC": {
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": "JP ViK Vrelo Bioštica a.d. Sokolac operates the municipal system named after and based on the Bioštica cave spring: \"Izvorište Pećina, iz koje nastaje vrelo Bioštice, zaštićena je zakonom kao specijalni geomorfološki rezervat\".",
        "source_name": "JP ViK Vrelo Bioštica a.d. Sokolac",
        "source_url": "http://www.vrelobiostica.com/",
        "year": "undated",
        "status": "found",
        "extra_note": "karst cave spring Vrelo Bioštice",
    },
    "BA-RS-ISTOCNA-ILIDZA": {
        "found_category": "Groundwater",
        "confidence": "low",
        "evidence": "KP ViK Istočno Sarajevo operates the Tilava spring (listed in AVP Sava PD 5 Tabela 5 as type 1, spring) and connected the Kasipovac spring to the supply system [\"izdašnost vrela u minimumu 8 l/s\"].",
        "source_name": "Katera News (quoting KP ViK Istočno Sarajevo)",
        "source_url": "https://katera.news/lat/vrelo-kasipovac-privremeno-uvedeno-u-sistem-vodosnabdijevanja",
        "year": "2021",
        "status": "found",
        "extra_note": "utility-level: KP ViK Istočno Sarajevo serves Istočna Ilidža and Istočno Novo Sarajevo; Tilava spring corroborated by AVP Sava PD 5 Tabela 5",
    },
    "BA-RS-ISTOCNO-NOVO-SARAJEVO": {
        "found_category": "Groundwater",
        "confidence": "low",
        "evidence": "KP ViK Istočno Sarajevo operates the Tilava spring (listed in AVP Sava PD 5 Tabela 5 as type 1, spring) and connected the Kasipovac spring to the supply system [\"izdašnost vrela u minimumu 8 l/s\"].",
        "source_name": "Katera News (quoting KP ViK Istočno Sarajevo)",
        "source_url": "https://katera.news/lat/vrelo-kasipovac-privremeno-uvedeno-u-sistem-vodosnabdijevanja",
        "year": "2021",
        "status": "found",
        "extra_note": "utility-level: KP ViK Istočno Sarajevo serves Istočna Ilidža and Istočno Novo Sarajevo; Tilava spring corroborated by AVP Sava PD 5 Tabela 5",
    },
    "BA-RS-PALE": {
        "found_category": "Groundwater",
        "confidence": "medium",
        "evidence": "Princip.news (via SRNA) reports on municipal water pricing in Pale and plans for a filter plant at the collecting reservoir of its two springs: \"izvora Vrelo Miljacke i Vrelo Vlahovići\".",
        "source_name": "Princip.news (SRNA)",
        "source_url": "https://www.princip.news/vijesti/so-pale-voda-skuplja-za-25-odsto",
        "year": "undated",
        "status": "found",
        "extra_note": "springs Vrelo Miljacke and Vrelo Vlahovići",
    },
    "BA-RS-BERKOVICI": {
        "found_category": "Groundwater",
        "confidence": "medium",
        "evidence": "Nešto Više reports on a partnership project with Municipality of Berkovići to rehabilitate and protect its drinking-water spring: \"osposobljavanje i zaštitu izvorišta Trebesinj\".",
        "source_name": "Nešto Više (NGO project notice)",
        "source_url": "https://nestovise.org/2012/01/24/potpisani-ugovori-o-partnerstvu-sa-optinama-berkovii-i-ljubinje/",
        "year": "2012",
        "status": "found",
        "extra_note": "spring Trebesinj",
    },
    "BA-RS-GACKO": {
        "found_category": "Groundwater",
        "confidence": "medium",
        "evidence": "Padrino.ba quoting Vodovod a.d. Gacko states the entire town is supplied from the Vratlo spring/source: \"na izvorištu Vratlo, sa koga se cijelo Gacko snabdijeva vodom za piće\".",
        "source_name": "Padrino.ba (quoting Vodovod a.d. Gacko)",
        "source_url": "https://padrino.ba/vijesti/hapsenje-u-gacku-zbog-nestanka-vode/",
        "year": "2023",
        "status": "found",
        "extra_note": "karst spring Vratlo supplies the whole town of Gacko",
    },
}

with open(CSV_PATH, encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

updated_count = 0
for r in rows:
    r.setdefault("water_body", "")
    r.setdefault("water_body_lat", "")
    r.setdefault("water_body_lon", "")
    lid = r["lau_id"]
    if lid in UPDATES:
        u = UPDATES[lid]
        for k in ("found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "water_body", "water_body_lat", "water_body_lon"):
            if k in u:
                r[k] = u[k]
        if "extra_note" in u:
            old_notes = (r.get("notes") or "").strip()
            extra = u["extra_note"]
            # Preserve geoBoundaries shapeID part if present
            geo_part = ""
            if "geo_shapeID=" in old_notes:
                idx = old_notes.index("geo_shapeID=")
                geo_part = old_notes[idx:].split(";")[0].strip()
            elif "shapeID" in old_notes:
                for p in old_notes.split(";"):
                    if "shapeID" in p:
                        geo_part = p.strip()
                        break
            if geo_part and geo_part not in extra:
                r["notes"] = f"{extra}; {geo_part}"
            elif old_notes and not geo_part and "region-wide" not in extra:
                r["notes"] = f"{extra}; {old_notes}"
            else:
                r["notes"] = extra
        updated_count += 1

with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=NEW_HEADER)
    writer.writeheader()
    writer.writerows(rows)

print(f"Updated {updated_count} rows in {CSV_PATH} (total rows: {len(rows)})")
