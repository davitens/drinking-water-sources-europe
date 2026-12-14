#!/usr/bin/env python3
"""Build data/search/RO_RO11.csv from the evidence collected for Nord-Vest (RO11).

Every row comes from one of the documents in data/search/RO/leads.md. The facts are written
out below as (name, county, category, confidence, evidence, source_name, url, year, notes).
Names are matched to data/search/RO_RO11/municipalities.csv by name (with the GISCO
"Municipiul "/"Oraş " prefix removed) and county (counties.csv, NUTS-3 spatial join).

    python data/search/RO_RO11/build_csv.py

Units not present in FACTS are written as `no source found` / "not searched (time box)".
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]

COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes"]

# --- sources (all opened and read, see leads.md) -------------------------------------------
ABAST = "https://somes-tisa.rowater.ro/wp-content/uploads/2024/07/Sinteza-calitatii-CA-ABAST_2023.pdf"
CRISURI = "https://crisuri.rowater.ro/wp-content/uploads/2024/04/SINTEZA-APE-DE-SUPRAFATA_2021.pdf"
CASSA_INFO = "https://casomes.ro/wp-content/uploads/2026/08/Informatii-de-interes-public-07_2026-1.pdf"
CASSA_PAGE = "https://casomes.ro/despre-noi/alimentare-cu-apa/"
CASSA_SUST = "https://casomes.ro/wp-content/uploads/2026/05/Raport-Durabilitate-CASSA-2025.pdf"
CAO_PLANTS = "https://www.apaoradea.ro/pages/statiipompare.html"
CAO_PERMIT = ("https://djmbh.anmap.gov.ro/wp-content/uploads/sites/15/2026/07/"
              "AM-95-din-03.05.2011-rev.-06.02.2026-COMPANIA-DE-APA-ORADEA.pdf")
VITAL_PAGE = ("https://www.vitalmm.ro/ro/servicii/apa/"
              "sistemul-de-alimentare-cu-apa-al-municipiului-baia-mare")
VITAL_SIM = ("https://anmap.gov.ro/documents/23445/76754038/"
             "MMDPA_2022.06.14_DezbaterePublicaAcord%20VITAL%20SA%20-%20StudiuIMPACT.pdf")
DSPMM = "http://dspmm.ro/RaportSanatateSiMediu2022.pdf"
DSPBH = "https://dspbihor.gov.ro/2025/03/Monitorizare%20apa/Raport_apa_potabila_Bihor_2024.pdf"
MARGHITA_ZAP = "https://dspbihor.gov.ro/2024/02/Monitorizare%20apa/Marghita_ZAP.pdf"
SALONTA_ZAP = "https://dspbihor.gov.ro/2024/02/Monitorizare%20apa/Salonta_ZAP.pdf"
ARIES_PDF = "https://adiava.ro/wp-content/uploads/2024/08/Anexa-CS-Descriere-apa-canal-CAA-2023.pdf"
ARIES_PAGE = "https://caaries.ro/despre/"
APASERV = "https://www.apaservsm.ro/media/images/Memoriu%20de%20prezentare.pdf"
CAPLENI = "https://anmap.gov.ro/documents/26567/34406884/proiect%20aut%20Apaserv%20Capleni.pdf"
DOBA = "https://anmap.gov.ro/documents/26567/3625186/proiect%20aut%20Apaserv%20Doba.pdf"
DJMCLUJ = ("https://djmcj.anmap.gov.ro/wp-content/uploads/sites/26/2025/08/"
           "RAPORT-ANUAL-PRIVIND-STAREA-MEDIULUI-IN-JUDETUL-CLUJ-PENTRU-ANUL-2024.pdf")
AQUABIS = "https://www.aquabis.ro/apa-izvor-de-sanatate/"
SALONTA_MEM = "https://anmap.gov.ro/documents/14457/156386376/04.06--Menoriu%20Salonta%20Anexa%205E.pdf"

FACTS = []


def f(name, county, cat, conf, ev, src, url, year, notes, status="found"):
    FACTS.append(dict(name=name, county=county, cat=cat, conf=conf, ev=ev, src=src,
                      url=url, year=year, notes=notes, status=status))


# ============================== BIHOR =======================================================
# Basin authority: surface intakes in the Crișuri basin (Table 11, 2021).
def cris(name, intake, river, pop, extra=""):
    f(name, "Bihor", "Surface water", "medium",
      f"The Crișuri basin authority's 2021 table of potabilisation sections lists the intake "
      f"\"{intake}\" on the {river}, serving {pop} inhabitants. The section is monitored as water "
      f"used for drinking-water production, so this commune's public supply is surface water."
      + ((" " + extra) if extra else ""),
      "Administrația Bazinală de Apă Crișuri, Sinteza apelor de suprafață 2021 (Table 11)",
      CRISURI, "2021",
      "Surface intake named after the commune; population served is the table's figure, which may include "
      "neighbouring villages.")


cris("Aleşd", "am. Aleşd", "Crișul Repede", "8,660")
cris("Ştei", "Ştei - Aleu", "Valea Mare Cărpinoasa", "8,035")
cris("Tinca", "Tinca", "Crișul Negru", "7,793")
cris("Dobreşti", "capt. Dobrești", "valea Holod", "5,175")
cris("Vadu Crişului", "av. Șuncuiuș", "Crișul Repede", "4,009")
cris("Lugaşu de Jos", "capt. Lugașu de Jos", "Mnierea (canal Lugaș)", "3,580")
cris("Suplacu de Barcău", "capt. OMW Suplac", "Barcău", "3,386")
cris("Remetea", "am. Remetea", "Valea Meziad", "2,863")
cris("Budureasa", "Cohu - capt. Budureasa", "pârâul Cohu", "2,581")
cris("Derna", "am. Budoi", "valea Bistra", "2,555")
cris("Popeşti", "am. Budoi / capt. Vărzari", "valea Bistra / Vărvizel", "7,091 + 271")
cris("Criştioru de Jos", "capt. Criștiorul de Jos", "Valea Mare (Crișul Negru)", "1,236")

# Oradea: drains in the Criș floodplain, artificially recharged from the river.
f("Oradea", "Bihor", "Surface water", "medium",
  "The five Oradea water plants take raw water from the phreatic layer through drains beside the "
  "Crișul Repede, and the aquifer is deliberately enriched by 23 infiltration basins fed from the "
  "river (\"Apa brută este captată din stratul freatic prin intermediul drenurilor. Pentru îmbogăţirea "
  "stratului de apă subteran se utilizează cele 23 de bazine ... alimentate din Crișul Repede\"). "
  "The plant that takes river water directly (no. 5) is kept in reserve and does not run "
  "(\"Uzina de apă nr. 5 ... utilizează exclusiv apă de suprafaţă ... nu funcţionează\").",
  "Compania de Apă Oradea, water plants page", CAO_PLANTS, "undated",
  "River water infiltrated into the aquifer (artificial recharge) counts as surface water under the "
  "project rules, although the operator draws it from the phreatic layer and calls the resource "
  "groundwater. The basin authority's 2021 table lists the Oradea intake on the Crișul Repede with "
  "212,471 inhabitants served.")

f("Sânmartin", "Bihor", "Surface water", "medium",
  "The Crișuri basin table lists the Oradea intake on the Crișul Repede as supplying the municipality "
  "of Oradea and \"comuna Sânmartin (cu localitățile Sânmartin, Felix, 1 Mai, Cordău, Haieu, Betfia, "
  "Cihei, Rontău)\", 212,471 inhabitants in all. The Oradea plants take that water through drains "
  "recharged from the river.",
  "Administrația Bazinală de Apă Crișuri, Sinteza apelor de suprafață 2021 (Table 11)",
  CRISURI, "2021",
  "Utility-level: supplied by the Oradea system; the same artificial-recharge caveat as Oradea applies.")

f("Oşorhei", "Bihor", "Surface water", "medium",
  "The Crișuri basin table names the Oradea intake on the Crișul Repede as supplying \"comuna Oșorhei "
  "(cu localitățile Oșorhei, Alparea, Fughiu, Felcheriu, Cheriu)\"; the Oradea plants take the water "
  "through drains recharged from the river.",
  "Administrația Bazinală de Apă Crișuri, Sinteza apelor de suprafață 2021 (Table 11)",
  CRISURI, "2021", "Utility-level: supplied by the Oradea system.")

f("Bratca", "Bihor", "", "", "The Crișuri table lists a surface intake at Pădurea Neagră on the Bistra "
  "supplying only that village (553 inhabitants). Nothing was found for the rest of Bratca commune.",
  "Administrația Bazinală de Apă Crișuri, Sinteza apelor de suprafață 2021", CRISURI, "2021",
  "Village-level only: Pădurea Neagră is surface-fed; the commune as a whole is not documented.",
  "needs check")

# The 11 rural communes of the Oradea system, named in the operator's environmental permit.
for nm in ["Sântandrei", "Girişu de Criş", "Paleu", "Hidişelu de Sus", "Drăgeşti", "Ceica",
           "Ineu", "Copăcel", "Nojorid"]:
    f(nm, "Bihor", "Surface water", "low",
      "The Oradea operator's environmental permit states that raw water for Oradea and for the "
      "communes Sânmartin, Oșorhei, Sântandrei, Girișu de Criș, Paleu, Hidișelu de Sus, Drăgești, "
      "Ceica, Ineu, Copăcel and Nojorid is taken \"din râul Crișul Repede și din pânza freatică, prin "
      "intermediul celor 5 uzine de apă\" (from the Crișul Repede and from the phreatic layer, through "
      "the five water plants).",
      "Compania de Apă Oradea, environmental permit 95/2011 (rev. 2026)", CAO_PERMIT, "2026",
      "Utility-level: the permit names the commune as supplied by the Oradea plants but gives no share "
      "between river and phreatic water; the river feeds the infiltration basins of the same plants.")

# Bihor towns and communes with an explicit source type in the county health report.
for nm, zap, pop in [("Salonta", "Salonta", "15,050"),
                     ("Buduslău", "Buduslău, Albiș", "1,578"),
                     ("Sâniob", "Sâniob", "1,500"),
                     ("Sălacea", "Sălacea - Otomani", "2,719"),
                     ("Holod", "Holod-Hodiș-Vintere-Dumbrăvița", "1,465"),
                     ("Tăuteu", "Tăuteu-Bogei-Poiana", "2,277"),
                     ("Pocola", "Pocola", "1,067"),
                     ("Pomezeu", "Pomezeu", "965"),
                     ("Sălard", "Sălard", "702"),
                     ("Ţeţchea", "Țețchea", "830"),
                     ("Curtuişeni", "Curtuișeni", "2,098"),
                     ("Abrămuţ", "Abrămuț-Crestur-Făncica", "1,248")]:
    f(nm, "Bihor", "Groundwater", "medium",
      f"The Bihor county drinking-water report for 2024 lists the supply zone \"{zap}\" with "
      f"\"Sursa de apă: adâncime\" (deep groundwater) and {pop} consumers affected by a parameter "
      f"exceedance. The zone's water is therefore groundwater from deep boreholes.",
      "Direcția de Sănătate Publică Bihor, Raport județean calitatea apei potabile 2024",
      DSPBH, "2024",
      "Source type is stated for the zone; the report lists only zones with non-compliances, so this is "
      "evidence of the source kind, not of the full supply of every village in the commune.")

f("Salonta", "Bihor", "Groundwater", "high",
  "The municipality's own project memorandum states that Salonta's water source is a capture front of "
  "21 medium-depth boreholes (H = 85–117 m) west of the town, in two branches along the Salonta–Oradea/"
  "Tinca and Salonta–Tulca roads, and the county health report's zone sheet gives \"Sursa de apă: 21 "
  "foraje de medie adâncime (H = 85 – 103 m)\".",
  "Primăria Salonta, Memoriu de prezentare: 12 foraje pentru alimentarea cu apă a municipiului Salonta",
  SALONTA_MEM, "2025",
  "Deep boreholes in the Crișul Negru / Crișul Repede plain; the DSP zone sheet is at "
  "https://dspbihor.gov.ro/2024/02/Monitorizare%20apa/Salonta_ZAP.pdf")

f("Marghita", "Bihor", "Groundwater", "high",
  "The county health report's zone sheet for Marghita gives \"Sursa de apă: apă subterană (12 puncte de "
  "captare)\", and the operator's environmental permit describes a capture front of 23 medium-depth "
  "boreholes (H = 120–320 m, 18 in service) in and around the town.",
  "Direcția de Sănătate Publică Bihor, ZAP Marghita; SPAACS Marghita environmental permit 134/2019",
  MARGHITA_ZAP, "2024",
  "Deep groundwater; the permit is at https://anmap.gov.ro/documents/14457/159477363/AM%20134%20din%2021.08.2019%20rev.%2026.08.2024%20SERVICIUL%20PUBLIC%20DE%20ALIMENTARE%20CU%20APA%20CANALIZARE%20SI%20SALUBRIZARE%20MARGHITA.pdf")

# ============================== SĂLAJ ======================================================
f("Zalău", "Sălaj", "Surface water", "high",
  "The regional operator states that in Sălaj the zonal system Vârșolț supplies Zalău and Șimleu "
  "Silvaniei and their villages from the Vârșolț reservoir (\"municipiul Zalău, orașul Șimleu Silvaniei "
  "și localitățile rurale arondate (32 localități) sunt aprovizionate din sursa lac Vârșolț\").",
  "Compania de Apă Someș, public information on drinking water (2026)", CASSA_INFO, "2026",
  "Zonal system; the basin authority gives the Vârșolț lake intake 96,665 inhabitants served (ABAST 2023).")
f("Şimleu Silvaniei", "Sălaj", "Surface water", "high",
  "The regional operator states that the Vârșolț reservoir supplies Zalău and Șimleu Silvaniei "
  "(\"orașul Șimleu Silvaniei ... aprovizionate din sursa lac Vârșolț\").",
  "Compania de Apă Someș, public information on drinking water (2026)", CASSA_INFO, "2026",
  "Zonal system; Vârșolț lake intake.")

for nm in ["Bocşa", "Crişeni", "Vârşolţ", "Pericei", "Hereclean"]:
    f(nm, "Sălaj", "Surface water", "medium",
      f"The Someș-Tisa basin authority describes the Vârșolț reservoir as \"sursa de alimentare cu apă "
      f"potabilă pentru: municipiul Zalău, orașul Șimleu Silvaniei și localitățile rurale Bocșa, Crișeni, "
      f"Vârșolț, Pericei și Hereclean\" (the drinking-water source for Zalău, Șimleu Silvaniei and the "
      f"rural localities Bocșa, Crișeni, Vârșolț, Pericei and Hereclean).",
      "Administrația Bazinală de Apă Someș-Tisa, Sinteza calității apelor 2023",
      ABAST, "2023", "Named rural locality on the Vârșolț zonal system.")

f("Jibou", "Sălaj", "Groundwater", "high",
  "The operator states that Jibou is supplied from the local Jibou source and that its local system "
  "uses wells at Lunca Someșului (\"Jibou, și câteva localități rurale aferente sunt alimentate din "
  "sursa Jibou\"; \"sistemele locale ... Jibou (17 localități) ... sunt aprovizionate din surse locale "
  "(puțuri în Sălsig și respectiv Lunca Someșului)\").",
  "Compania de Apă Someș, public information on drinking water (2026)", CASSA_INFO, "2026",
  "Local well system, chlorine disinfection only.")

f("Cehu Silvaniei", "Sălaj", "Groundwater", "high",
  "The operator states that Cehu Silvaniei and 16 villages are supplied from the local Sălsig well "
  "source (\"Cehu Silvaniei și alte localități rurale sunt alimentate din sursa Sălsig\"; \"sistemele "
  "locale Cehu Silvaniei (16 localități) ... aprovizionate din surse locale (puțuri în Sălsig)\").",
  "Compania de Apă Someș, public information on drinking water (2026)", CASSA_INFO, "2026",
  "Local well system, chlorine disinfection only.")

# Sălaj: Crișuri surface intakes
for nm, intake in [("Nuşfalău", "am Nușfalău pe Barcău"),
                   ("Ip", "am Nușfalău pe Barcău"),
                   ("Boghis", "am Nușfalău pe Barcău")]:
    f(nm, "Sălaj", "Surface water", "medium",
      f"The Crișuri basin authority's 2021 table lists the intake \"am Nușfalău pe Barcău\" as supplying "
      f"\"comuna Ip (cu localitățile Ip și Zăuan), comunei Boghiș (cu localitățile Boghiș și Bozieș) și a "
      f"comunei Nușfalău\", 5,376 inhabitants in all.",
      "Administrația Bazinală de Apă Crișuri, Sinteza apelor de suprafață 2021 (Table 11)",
      CRISURI, "2021", "Surface intake on the Barcău serving three communes.")

# Sălaj: local sources named in the operator's sustainability report
for nm in ["Şărmăşag", "Ileanda", "Lozna", "Letca", "Gâlgău"]:
    f(nm, "Sălaj", "Groundwater", "low",
      f"The operator's sustainability report lists its water sources in Sălaj by place: \"sursele "
      f"subterane Sărmășag, Ileanda, Răstoci, Lozna, Letca, Toplița, Gălgău-Poiana Blenchi\" (the "
      f"groundwater sources Sărmășag, Ileanda, ... Lozna, Letca, ... Gâlgău-Poiana Blenchi), the sources "
      f"where drought reduces the available flow for consumers.",
      "Compania de Apă Someș, Raport de durabilitate 2025", CASSA_SUST, "2025",
      "Utility-level: the report names the sources by locality but does not say that the whole commune is "
      "served by them. Răstoci and Toplița are villages, not communes, and were not used.")

# ============================== CLUJ ========================================================
f("Cluj-Napoca", "Cluj", "Surface water", "high",
  "The county environment agency states that the Gilău treatment plant treats water from the Tarnița "
  "reservoir (\"sursă principală\", 3,000 l/s), with Gilău and Someșul Cald as reserve, and that the "
  "treated water is distributed \"consumatorilor din Gherla, Dej, Cluj–Napoca şi zona rurală\". The "
  "operator adds the Florești groundwater source.",
  "Direcția Județeană de Mediu Cluj, Raport privind starea mediului 2024", DJMCLUJ, "2024",
  "Surface water is the main source (Tarnița 3,000 l/s against Florești 800 l/s).")
f("Dej", "Cluj", "Surface water", "medium",
  "The county environment agency states that the Gilău plant, fed mainly from the Tarnița reservoir, "
  "supplies Gherla, Dej and Cluj-Napoca and the rural zone (\"apa potabilă este distribuită "
  "consumatorilor din Gherla, Dej, Cluj–Napoca şi zona rurală\").",
  "Direcția Județeană de Mediu Cluj, Raport privind starea mediului 2024", DJMCLUJ, "2024",
  "Zonal system; surface water is the main source, the Florești well field the secondary one.")
f("Gherla", "Cluj", "Surface water", "medium",
  "The county environment agency states that the Gilău plant, fed mainly from the Tarnița reservoir, "
  "supplies Gherla, Dej and Cluj-Napoca and the rural zone.",
  "Direcția Județeană de Mediu Cluj, Raport privind starea mediului 2024", DJMCLUJ, "2024",
  "Zonal system; surface main, Florești groundwater secondary.")

f("Huedin", "Cluj", "Groundwater", "high",
  "The Huedin zonal system is fed from a groundwater source at Bologa, comuna Poieni, through capture "
  "drains on both banks of the Henț river: \"Sursa de apă subterană este amplasată pe valea Săcuieu în "
  "extravilanul localității Bologa ... Alimentarea cu apă potabilă de realizează prin drenuri de captare "
  "dispunse pe ambele maluri ale râului Henț\".",
  "Direcția Județeană de Mediu Cluj, Raport privind starea mediului 2024", DJMCLUJ, "2024",
  "Spring/drain-fed groundwater in the Vlădeasa foothills.")

# Arieș: Turda system (groundwater)
for nm, conf, extra in [("Turda", "high", ""),
                        ("Mihai Viteazu", "high", ""),
                        ("Sănduleşti", "medium", "")]:
    f(nm, "Cluj", "Groundwater", conf,
      "The operator's description of the Turda branch states that its water comes from 76 shallow "
      "boreholes and dug wells (51 in service, 8–14 m deep) in the Arieș floodplain at Cornești, Mihai "
      "Viteazu, Ciucaș and Balastieră, and names Turda, Mihai Viteazu, Cornești, Cheia, Bogata, "
      "Săndulești and Copăceni as the localities supplied (\"extrag apa din stratul acvifer\").",
      "Compania de Apă Arieș, Sistemul public de alimentare cu apă (ADI Arieș, 2023)",
      ARIES_PDF, "2023",
      "Phreatic water in the Arieș floodplain; only chlorination is needed.")

f("Câmpia Turzii", "Cluj", "Surface water", "high",
  "The operator states that Câmpia Turzii and its villages are supplied from the Hășdate stream: "
  "\"Locuitorii din Câmpia Turzii și localitățile arondate sunt alimentați cu apă potabilă captată din "
  "pârâul Hășdate\". The branch also has two drains, but the surface intake is the large one (300 l/s "
  "installed, 150 l/s average, against a 18 l/s drain).",
  "Compania de Apă Arieș, Sistemul public de alimentare cu apă (ADI Arieș, 2023)",
  ARIES_PDF, "2023",
  "Surface water is the largest of the three sources of the Câmpia Turzii system.")

for nm in ["Luna", "Viişoara"]:
    f(nm, "Cluj", "Surface water", "medium",
      f"The operator's description of the Câmpia Turzii branch names this commune among the localities "
      f"supplied by that system (\"asigura serviciul de alimentare cu apa potabila pentru municipiul "
      f"Campia Turzii si localitatile Viisoara, Urca, Luna, Calarasi Gara, Calarasi\"), whose largest "
      f"source is the Hășdate surface intake.",
      "Compania de Apă Arieș, Sistemul public de alimentare cu apă (ADI Arieș, 2023)",
      ARIES_PDF, "2023", "Utility-level: named locality of the Câmpia Turzii system.")

for nm in ["Petreştii de Jos", "Ciurila", "Tureni", "Aiton"]:
    f(nm, "Cluj", "Groundwater", "medium",
      f"The World Bank's assessment of the Cluj metropolitan water systems states that this commune's "
      f"supply comes from local groundwater: Aiton \"collects water from several drains (3 springs) and "
      f"one drilling\", Ciurila has plants \"that process the raw water collected from underground "
      f"springs\", Petreștii de Jos has \"catchments of springs and drains\" and Tureni's supply \"relies "
      f"on spring catchments\". The same report lists these four communes as served by Compania de Apă "
      f"Arieș, not by the Tarnița system.",
      "World Bank, Cluj-Napoca Urban Development Program, assessment report (2021)",
      "https://documents1.worldbank.org/curated/en/099845410282227674/pdf/P17238409778dd0b408fc405989b85ba237.pdf",
      "2021", "Local spring/drain systems, chlorine disinfection only.")

for nm in ["Apahida", "Baciu", "Floreşti", "Feleacu"]:
    f(nm, "Cluj", "Surface water", "medium",
      f"The World Bank assessment states that \"the water supply for Cluj-Napoca City and for most of the "
      f"communes that are part of the CMA [Cluj Metropolitan Area] is achieved mainly from the basic "
      f"surface source of Tarnița Lake\", with the Florești underground source as the addition. This "
      f"commune is one of the four metropolitan UATs of the operator's CL10 contract (Florești, Baciu, "
      f"Apahida, Feleacu) on that system.",
      "World Bank, Cluj-Napoca Urban Development Program, assessment report (2021)",
      "https://documents1.worldbank.org/curated/en/099845410282227674/pdf/P17238409778dd0b408fc405989b85ba237.pdf",
      "2021",
      "Utility-level: the metropolitan system's main source is Tarnița (3,000 l/s) against Florești "
      "groundwater (800 l/s); no per-commune share is published.")

f("Câmpani", "Bihor", "Groundwater", "medium",
  "The Bihor county drinking-water report for 2025 lists the supply zone \"Câmpani - Fânațe\" with "
  "\"Sursa de apă: adâncime\" (deep groundwater) and 435 consumers on a parameter exceedance.",
  "Direcția de Sănătate Publică Bihor, Raport județean calitatea apei potabile 2025",
  "https://dspbihor.gov.ro/2026/02/Monitorizare%20apa/Raport_apa_potabila_Bihor_2025.pdf", "2025",
  "Source type stated for the zone; the report lists zones with non-compliances, not the full supply.")

f("Beiuş", "Bihor", "Groundwater", "high",
  "The Bihor county drinking-water report for 2022 lists the Beiuș supply zone (Beiuș and Delani) with "
  "\"Sursa de apa: categorie: profunzime; numele sursei: izvor captat\" (deep, a captured spring), and the "
  "zone's water-safety sheet names the raw-water capture \"izvoare Feredeu\".",
  "Direcția de Sănătate Publică Bihor, Raport județean calitatea apei potabile 2022", 
  "https://dspbihor.gov.ro/2023/03/Monitorizare%20apa/Raport_apa_potabila_Bihor_2022.pdf", "2022",
  "Captured karst springs (Feredeu) in the Codru Moma foothills.")


f("Măguri-Răcătău", "Cluj", "Surface water", "medium",
  "The Someș-Tisa basin table lists the potabilisation sections \"Loc. Măguri\" (432 mc/day, 720 "
  "inhabitants) and \"am. loc. Măguri Răcătău\" on the Păltinița/Bulbuc streams, water used for "
  "drinking-water production.",
  "Administrația Bazinală de Apă Someș-Tisa, Sinteza calității apelor 2023", ABAST, "2023",
  "Small surface intakes on the Someșul Rece headwaters.")

# ============================== BISTRIȚA-NĂSĂUD =============================================
f("Bistriţa", "Bistriţa-Năsăud", "Surface water", "high",
  "The Someș-Tisa basin table lists the potabilisation intake \"priza Bistrița\" on the Bistrița river "
  "with a mean abstraction of 33,555 mc/day and 110,632 inhabitants served, the largest supply in the "
  "county. The operator confirms that its sources are the Colibița reservoir and the Someșul Mare.",
  "Administrația Bazinală de Apă Someș-Tisa, Sinteza calității apelor 2023", ABAST, "2023",
  "Surface water (Bistrița/Colibița system).")

for nm, intake, pop in [("Bistriţa Bârgăului", "priza Bistrița Bârgăului", "12,235"),
                        ("Ilva Mică", "priza Ilva Mică", "1,742"),
                        ("Romuli", "am. loc. Romuli", "1,600")]:
    f(nm, "Bistriţa-Năsăud", "Surface water", "medium",
      f"The Someș-Tisa basin table lists the potabilisation section \"{intake}\" with {pop} inhabitants "
      f"served, water used for drinking-water production after treatment.",
      "Administrația Bazinală de Apă Someș-Tisa, Sinteza calității apelor 2023", ABAST, "2023",
      "Surface intake named after the commune.")

for nm, syst in [("Năsăud", "Năsăud"), ("Beclean", "Beclean"), ("Sângeorz-Băi", "Sîngeorz-Băi")]:
    f(nm, "Bistriţa-Năsăud", "Surface water", "low",
      f"The county operator Aquabis runs six zonal systems, including the \"Sistemul {syst}\", and "
      f"states that its supply sources are the rivers Bistrița Ardeleană, Anieș, Rebra, Someșul Mare and "
      f"the Colibița reservoir (\"sursele de alimentare sunt râurile Bistrița Ardeleană, Anieșul, Rebra, "
      f"Someșul Mare și Lacul de acumulare de la Colibița\"); its director says the county's tap water "
      f"comes from Colibița and the Someșul Mare.",
      "Aquabis S.A., Apa, izvor de sănătate; Despre noi", AQUABIS, "undated",
      "Utility-level: the town is the seat of a named Aquabis zonal system, but no page states the source "
      "of that individual system. Aquabis serves 44 of the 62 communes of the county.")

# ============================== MARAMUREȘ ==================================================
f("Baia Mare", "Maramureş", "Surface water", "high",
  "The county health report's table of large supply zones gives Baia Mare \"Tipul sursei de "
  "aprovizionare: Suprafață\". The operator states that the town's treatment plant is fed from the "
  "Strâmtori–Firiza reservoir.",
  "Direcția de Sănătate Publică Maramureș, Raportul pentru sănătate și mediu 2022 (Table 2)",
  DSPMM, "2022", "Surface water from the Firiza/Strâmtori reservoir.")

# Rural Baia Mare zones: communes named in the DSP table and the operator's list
for nm in ["Groşi", "Dumbrăviţa", "Copalnic-Mănăştur", "Coltău", "Săcălăşeni", "Coas", "Recea",
           "Satulung"]:
    f(nm, "Maramureş", "Surface water", "medium",
      "The Maramureș county health report's supply-zone table gives the two \"Zona rurală Baia Mare\" "
      "zones the source type \"Suprafață\" and lists their communes (Groși, Dumbrăvița, Copalnic "
      "Mănăștur, Coltău, Săcălășeni, Coaș, Recea, Satulung). The operator lists the same communes among "
      "those fed from the Baia Mare treatment plant on the Firiza reservoir.",
      "Direcția de Sănătate Publică Maramureș, Raportul pentru sănătate și mediu 2022 (Table 2)",
      DSPMM, "2022",
      "Utility-level: village/zone-level supply from the Baia Mare surface plant.")

f("Tăuţii-Măgherăuş", "Maramureş", "Surface water", "medium",
  "The county health report's large-zone table gives Tăuții Măgherăuș the source type \"Suprafață\" "
  "(6,032 inhabitants, 1,105 mc/day), and the operator lists the town among the localities fed from the "
  "Baia Mare plant on the Firiza reservoir.",
  "Direcția de Sănătate Publică Maramureș, Raportul pentru sănătate și mediu 2022 (Table 2)",
  DSPMM, "2022", "Surface water from the Baia Mare system.")

f("Sighetu Marmaţiei", "Maramureş", "Groundwater", "high",
  "The county health report's table gives Sighetu Marmației \"Tipul sursei de aprovizionare: Profunzime\" "
  "(30,247 inhabitants). The operator describes the source as a capture front at Crăciunești on the left "
  "bank of the Tisa, about 50 boreholes and 6 drains, average 180 l/s.",
  "Direcția de Sănătate Publică Maramureș, Raportul pentru sănătate și mediu 2022 (Table 2)",
  DSPMM, "2022",
  "Riverbank well field in the Tisa floodplain: the operator calls it a groundwater front (boreholes and "
  "drains), not a surface intake.")

f("Vişeu de Sus", "Maramureş", "Groundwater", "high",
  "The county health report's table gives Vișeu de Sus \"Tipul sursei de aprovizionare: Profunzime\". The "
  "operator describes the source as seven wells (4 dug, 3 drilled) on the right bank of the Vișeu, 63 l/s "
  "in all.",
  "Direcția de Sănătate Publică Maramureș, Raportul pentru sănătate și mediu 2022 (Table 2)",
  DSPMM, "2022", "Well field in the Vișeu floodplain.")

f("Borşa", "Maramureş", "Groundwater", "medium",
  "The county health report's table gives Borșa \"Tipul sursei de aprovizionare: Profunzime\" (11,000 "
  "inhabitants). The basin authority separately lists a surface intake at Borșa on the Bălășina/Cislișoara "
  "streams serving only 2,100 inhabitants, a minority of the town.",
  "Direcția de Sănătate Publică Maramureș, Raportul pentru sănătate și mediu 2022 (Table 2)",
  DSPMM, "2022",
  "Deep groundwater is the main source; the surface intake (ABAST 2023, 2,100 served) is secondary.")

f("Târgu Lăpuş", "Maramureş", "Groundwater", "high",
  "The county health report's table gives Târgu Lăpuș \"Tipul sursei de aprovizionare: Profunzime\". The "
  "operator describes two drain capture fronts, Râoaia and Lupoaia, on the Râoaia and Suciu rivers.",
  "Direcția de Sănătate Publică Maramureș, Raportul pentru sănătate și mediu 2022 (Table 2)",
  DSPMM, "2022", "Drain-fed groundwater; the drains are in the river banks but the water is abstracted "
                  "from the aquifer.")

f("Baia Sprie", "Maramureş", "Surface water", "high",
  "The county health report's table gives Baia Sprie \"Tipul sursei de aprovizionare: Suprafață\". The "
  "operator says the surface source is the main one (21.7 l/s from the Stânișoara, Pescariei, Podu 9, "
  "Podu 10 and Săcădat intakes), with 8.3 l/s from drains as the secondary source.",
  "Direcția de Sănătate Publică Maramureș, Raportul pentru sănătate și mediu 2022 (Table 2)",
  DSPMM, "2022", "Surface water is the main source, groundwater secondary.")

f("Cavnic", "Maramureş", "Surface water", "medium",
  "The operator describes Cavnic's supply as four surface sources — the Berbincioara (16.4 l/s), Valea "
  "Albă (17 l/s) and Valea Șuior (9 l/s) intakes and the Roata springs — feeding two treatment plants.",
  "Vital S.A., Studiu de impact asupra mediului, proiect regional Maramureș (2022)", VITAL_SIM, "2022",
  "Three stream intakes are the largest sources; the Roata springs are minor.")

for nm, intake, pop in [("Poienile de Sub Munte", "captarea de suprafață Socolau", "6,080"),
                        ("Vişeu de Jos", "priza Vișeul de Jos", "3,100"),
                        ("Săliştea de Sus", "am. Săliștea de Sus", "1,827"),
                        ("Săpânţa", "capt. Comuna Săpânța", "865"),
                        ("Strâmtura", "am. Strâmtura", "1,330"),
                        ("Băiuţ", "izvorul Alb Negru", "932"),
                        ("Repedea", "priza Repedea", "2,100"),
                        ("Cupşeni", "priza Cupșeni", "2,314")]:
    f(nm, "Maramureş", "Surface water", "medium",
      f"The Someș-Tisa basin table lists the potabilisation section \"{intake}\" with {pop} inhabitants "
      f"served. The operator's impact study describes the same intake as a surface capture on the "
      f"stream, used for drinking-water production.",
      "Administrația Bazinală de Apă Someș-Tisa, Sinteza calității apelor 2023", ABAST, "2023",
      "Surface intake named after the commune; the served population is the basin table's figure.")

f("Rona de Jos", "Maramureş", "Surface water", "medium",
  "The operator describes Rona de Jos's supply as a surface intake on the Lalu stream about 3.5 km up "
  "the valley, plus five springs near the stream; the basin authority lists the Lalu intake with 1,500 "
  "inhabitants served.",
  "Vital S.A., Studiu de impact asupra mediului, proiect regional Maramureș (2022)", VITAL_SIM, "2022",
  "Surface water is the main source, the captured springs secondary.")

f("Remeţi", "Maramureş", "Surface water", "medium",
  "The operator states that Remeți's system is supplied from a surface intake on the Valea Mare stream, "
  "6.94 l/s.",
  "Vital S.A., Studiu de impact asupra mediului, proiect regional Maramureș (2022)", VITAL_SIM, "2022",
  "Small surface intake on a mountain stream.")

for nm, src_txt in [("Sarasău", "a capture front of four boreholes 50–60 m deep in the Tisa floodplain"),
                    ("Vadu Izei", "two shallow boreholes (35 m and 42 m)"),
                    ("Groşii Ţibleşului", "two drains on the Minghet stream"),
                    ("Ulmeni", "three boreholes 15 m deep in the Someș floodplain"),
                    ("Seini", "two shallow dug wells (S1 and S2)"),
                    ("Remetea Chioarului", "three boreholes 7 m deep and one dug well"),
                    ("Ardusat", "a single deep borehole (250 m)"),
                    ("Cicârlău", "two boreholes at Ilba, administered by REMIN")]:
    f(nm, "Maramureş", "Groundwater", "medium",
      f"The operator's impact study describes this system's source as {src_txt}, used for the public "
      f"drinking-water supply.",
      "Vital S.A., Studiu de impact asupra mediului, proiect regional Maramureș (2022)", VITAL_SIM,
      "2022", "Well/borehole field in the river floodplain; groundwater by the operator's own description.")

f("Şomcuţa Mare", "Maramureş", "", "", "The operator describes Șomcuța Mare's source as \"3 fronturi de "
  "captare: doua pe valea Barsaului si unul pe Valea Cioltului\" with a capacity of 10 l/s, without "
  "saying whether these are surface intakes or drains.",
  "Vital S.A., Studiu de impact asupra mediului 2022", VITAL_SIM, "2022",
  "The word \"front de captare\" is used both for surface intakes and for drains in the same document, "
  "so the kind cannot be decided.", "needs check")

for nm, txt in [("Şişeşti", "comuna Şişeşti nu are sistem centralizat de alimentare cu apa potabila"),
                ("Câmpulung la Tisa", "Localitatea Câmpulung la Tisa nu detine in prezent un sistem "
                                      "centralizat de alimentare cu apa, alimentarea gospodariilor "
                                      "facandu-se individual, cu ajutorul unor surse private")]:
    f(nm, "Maramureş", "", "", "", "Vital S.A., Studiu de impact asupra mediului 2022", VITAL_SIM,
      "2022", f"Documented negative: the operator states that \"{txt}\" (no centralised public supply; "
              f"households use private sources).", "no source found")

# ============================== SATU MARE ==================================================
f("Satu Mare", "Satu Mare", "Groundwater", "high",
  "Apaserv's project memorandum states that the main source of the Satu Mare zonal system is the "
  "Mărtinești–Micula capture front, \"60 de foraje situate ... intre raurile Somes si Micula\" (60 "
  "boreholes between the Someș and Micula, 100–125 m deep), with the Botiz borehole as a second "
  "groundwater source (\"Sursa subterana\"); the surface intakes serve only Negrești-Oaș.",
  "Apaserv Satu Mare, Memoriu de prezentare, proiect regional 2014–2020", APASERV, "2018",
  "Deep groundwater; the system serves Satu Mare and about 30 communes/villages.")

# Communes of the Satu Mare zonal system, named in the same memorandum's list of localities.
for nm in ["Ardud", "Odoreu", "Medieşu Aurit", "Beltiug", "Bogdand", "Craidorolţ", "Vetiş", "Lazuri",
           "Botiz", "Micula", "Dorolţ", "Culciu", "Păuleşti", "Apa", "Terebeşti", "Supur"]:
    f(nm, "Satu Mare", "Groundwater", "medium",
      "Apaserv's memorandum lists this commune among the localities of the Satu Mare zonal system "
      "(\"Zona de alimentare cu apa Satu Mare va cuprinde urmatoarele localitati: ...\") and states that "
      "the system's main source is the Mărtinești–Micula borehole field (60 boreholes) with the Botiz "
      "borehole, both groundwater.",
      "Apaserv Satu Mare, Memoriu de prezentare, proiect regional 2014–2020", APASERV, "2018",
      "Utility-level: the commune is named as part of the zonal system, not measured individually.")

f("Carei", "Satu Mare", "Groundwater", "high",
  "Apaserv's memorandum states that the Carei zonal system was rehabilitated at the Doba capture front "
  "and treatment plant (\"a beneficiat de investitii in reabilitarea frontului de captare si statia de "
  "tratare de la Doba\"). The Doba permit describes that source as a 120 m borehole.",
  "Apaserv Satu Mare, Memoriu de prezentare; APM Satu Mare permit for Doba", APASERV, "2018",
  "Groundwater; Doba's permit is at https://anmap.gov.ro/documents/26567/3625186/proiect%20aut%20Apaserv%20Doba.pdf")

for nm, why in [("Tiream", "the Carei zonal system is extended to Tiream and Ghenci and Tiream is to be "
                            "connected to Carei by a new adduction"),
                ("Căuaş", "the Carei zonal system is extended to Ghenci (Căuaș commune) and the Tășnad "
                          "system to Căuaș, both groundwater systems"),
                ("Doba", "the Carei system's capture front and treatment plant are at Doba, fed by a 120 m "
                         "borehole"),
                ("Căpleni", "the locality's adduction is connected to the drinking-water network of Carei")]:
    f(nm, "Satu Mare", "Groundwater", "medium",
      f"Apaserv's memorandum and the APM Satu Mare permits show that {why}; the Carei and Tășnad systems "
      f"are fed from underground capture fronts (boreholes).",
      "Apaserv Satu Mare, Memoriu de prezentare; APM Satu Mare permits", APASERV, "2018",
      "Utility-level: groundwater via the Carei/Tășnad borehole systems.")

f("Tăşnad", "Satu Mare", "Groundwater", "medium",
  "Apaserv's memorandum lists for Tășnad the investment \"Reabilitarea/construirea/echiparea fronturilor "
  "de captare subterana\" (rehabilitation of the underground capture fronts) and extends the Tășnad "
  "system to Sântău and Căuaș.",
  "Apaserv Satu Mare, Memoriu de prezentare, proiect regional 2014–2020", APASERV, "2018",
  "Underground capture fronts (boreholes).")

f("Santău", "Satu Mare", "Groundwater", "medium",
  "Apaserv's memorandum states that the Tășnad zonal system, fed from underground capture fronts, is "
  "extended to Sântău, where an existing borehole supplies the locality.",
  "Apaserv Satu Mare, Memoriu de prezentare, proiect regional 2014–2020", APASERV, "2018",
  "Utility-level: named locality of the Tășnad groundwater system.")

f("Negreşti-Oaş", "Satu Mare", "Surface water", "high",
  "Apaserv's memorandum states that Negrești-Oaș is supplied from three surface intakes — Valea Rea "
  "(50 l/s), Valea Albă (10 l/s) and Tur (15 l/s) — treated at the Negrești-Oaș plant; the Someș-Tisa "
  "basin table gives the \"amonte Negrești\" intake 11,303 inhabitants served.",
  "Apaserv Satu Mare, Memoriu de prezentare, proiect regional 2014–2020", APASERV, "2018",
  "Surface water from the Oaș country streams.")

f("Certeze", "Satu Mare", "Surface water", "medium",
  "Apaserv's memorandum describes the Certeze subsystem as fed from the same surface captures as "
  "Negrești-Oaș (\"subsistemele Certeze (19 l/s) si Negresti Oas (70 l/s)\", with the Valea Rea, Valea "
  "Albă and Tur intakes as the existing sources).",
  "Apaserv Satu Mare, Memoriu de prezentare, proiect regional 2014–2020", APASERV, "2018",
  "Utility-level: subsystem of the Negrești-Oaș surface system.")

for nm, txt in [("Halmeu", "Extindere front de captare Halmeu (3 foraje)"),
                ("Turţ", "Frontul de captare Turt (5 foraje)"),
                ("Târşolţ", "Front de captare Tarsolt (10 foraje)")]:
    f(nm, "Satu Mare", "Groundwater", "low",
      f"Apaserv's memorandum lists for this locality the construction/extension of a borehole capture "
      f"front (\"{txt}\") among the water-source investments of the regional project, i.e. the public "
      f"supply is from boreholes.",
      "Apaserv Satu Mare, Memoriu de prezentare, proiect regional 2014–2020", APASERV, "2018",
      "Utility-level: the investment names the commune's capture front but the memorandum does not give "
      "the share of the supply it covers.")

f("Tarna Mare", "Satu Mare", "Surface water", "medium",
  "The Someș-Tisa basin table lists the surface captures of the Tarna Mare commune (\"captare Primăria "
  "Tarna Mare 1\" and 2, on the Valea Frasinului and Valea Sloiului) serving 1,951 inhabitants of "
  "Bocicău and Valea Seacă; the operator's memorandum also plans three boreholes there.",
  "Administrația Bazinală de Apă Someș-Tisa, Sinteza calității apelor 2023", ABAST, "2023",
  "Surface water is the existing source; boreholes are a proposed addition.")

f("Vama", "Satu Mare", "Surface water", "medium",
  "The Someș-Tisa basin table lists the potabilisation section \"captare Vama\" on the Someș stream, "
  "1,950 inhabitants served.",
  "Administrația Bazinală de Apă Someș-Tisa, Sinteza calității apelor 2023", ABAST, "2023",
  "Surface intake on the Someș.")

# ============================== build ======================================================
m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
cty = pd.read_csv(HERE / "counties.csv", dtype=str)
m = m.merge(cty, on="LAU_ID", how="left")


def base(name):
    for p in ("Municipiul ", "Oraş ", "Oras "):
        if name.startswith(p):
            return name[len(p):]
    return name


m["base"] = m["LAU_NAME"].map(base)
m["norm"] = m["base"].str.replace("  ", " ").str.replace(" - ", "-").str.strip()

unmatched = []
rows = []
by_name = {}
for fact in FACTS:
    by_name.setdefault((fact["county"], fact["name"]), []).append(fact)

seen = set()
for r in m.itertuples():
    key = (r.county, r.norm)
    fact = by_name.get(key)
    if not fact:
        # tolerate hyphen/space differences
        cand = [k for k in by_name if k[0] == r.county and
                k[1].replace("-", " ").replace(" ", "") == r.norm.replace("-", " ").replace(" ", "")]
        fact = by_name[cand[0]] if len(cand) == 1 else None
    if fact:
        fa = fact[0]
        seen.add((fa["county"], fa["name"]))
        rows.append(dict(country="RO", lau_id=r.LAU_ID, municipality=r.LAU_NAME,
                         population=int(r.POP_2021) if pd.notna(r.POP_2021) else "",
                         current_category="", current_value_type="",
                         found_category=fa["cat"] or "", confidence=fa["conf"] or "",
                         evidence=fa["ev"] or "", source_name=fa["src"] or "",
                         source_url=fa["url"] or "", year=fa["year"] or "",
                         status=fa["status"], notes=fa["notes"] or ""))
    else:
        rows.append(dict(country="RO", lau_id=r.LAU_ID, municipality=r.LAU_NAME,
                         population=int(r.POP_2021) if pd.notna(r.POP_2021) else "",
                         current_category="", current_value_type="", found_category="",
                         confidence="", evidence="", source_name="", source_url="", year="",
                         status="no source found", notes="not searched (time box)"))

for k in by_name:
    if k not in seen:
        unmatched.append(k)

out = pd.DataFrame(rows)[COLS].sort_values(["population", "municipality"], ascending=[False, True])
out.to_csv(HERE.parent / "RO_RO11.csv", index=False)
print(f"rows {len(out)} | found {(out.status=='found').sum()} | needs check "
      f"{(out.status=='needs check').sum()} | no source found {(out.status=='no source found').sum()}")
pop = pd.to_numeric(out["population"], errors="coerce").fillna(0)
print(f"population {int(pop.sum()):,} | found share {pop[out.status=='found'].sum()/pop.sum():.1%}")
print(out[out.status == "found"].found_category.value_counts().to_string())
print("\nUNMATCHED FACTS:", unmatched)
print(out[out.population.astype(str) != ""].head(5)[["lau_id", "municipality", "status"]].to_string(index=False))
