#!/usr/bin/env python3
"""Third pass (follow-up 3) for RO_RO21: add the rows sourced in this session.

The CSV is edited in place: every existing row is kept untouched, and only
lau_ids listed in NEW are replaced/filled. Rows that already have status
"found" are never overwritten (the script refuses).

    python data/search/RO_RO21/apply_followup3.py
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parents[3]
CSV = BASE / "data/search/RO_RO21.csv"

NEAMT_MP = ("https://www.adiaquaneamt.ro/wp-content/uploads/2014/07/"
            "REV.-Cap-2-Analiza-situatiei-existente.pdf")
NEAMT_OP = "https://www.apaserv.eu/sistemele-publice-de-alimentare-cu-apa-si-de-canalizare/"
SV2025 = ("https://campulungmoldovenesc.ro/files/infoPHCL/"
          "Anexa_2025-11-17-091156_qvts.pdf")
BACAU_MP = "https://adibacau.ro/wp-content/uploads/bsk-pdf-manager/2022/03/Cap_2_Rev1.pdf"
BT_MP = ("https://www.apabotosani.ro/documente/masterplan/"
         "Cap%202%20-%20Analiza%20situatiei%20existente_febr%202016.pdf")
PSA_TATARUSI = "https://dspiasi.ro/wp-content/uploads/2025/01/REZUMAT-PSA-TATARUSI-.pdf"
PSA_CIORTESTI = "https://dspiasi.ro/wp-content/uploads/2025/01/REZUMAT-PSA-CIORTESTI.pdf"

NEAMT_MP_NAME = "Master Plan județul Neamț, cap. 2 (analiza situației existente)"
NEAMT_OP_NAME = ("Compania Județeană APA SERV S.A. (Neamț regional water operator), "
                 "public systems page")
SV_NAME = ("Studiu de specialitate – serviciul de alimentare cu apă și canalizare "
           "(ACET Suceava, update 2025)")
BACAU_NAME = "Actualizare Master Plan, județul Bacău, cap. 2"
BT_NAME = "Actualizare Master Plan, județul Botoșani, cap. 2"
PSA_NAME = "Direcția de Sănătate Publică Iași, water-safety plan summaries (PSA)"

NEAMT_COUNTY = (
    "Apele subterane reprezinta principala sursa de alimentare cu apa pentru populatia "
    "judetului; apa subterana este folosita ca sursa centralizata pentru zonele urbane "
    "si ca sursa locala – fantani, fronturi de captare – pentru zonele rurale.")

NEW = {}


def add(lau, name, cat, conf, evidence, source_name, url, year, notes):
    NEW[lau] = dict(municipality=name, category=cat, confidence=conf, evidence=evidence,
                    source_name=source_name, url=url, year=year, notes=notes)


# ---------------------------------------------------------------- Neamț: no network
# One statement per commune that the 2014 master plan gives it no centralised system,
# plus the same chapter's county statement that the rural population without a network
# uses local wells on the phreatic aquifer. Two steps of one document, confidence low.
WELLS = [
    ("121340", "Bicazu Ardelean",
     "Comuna Bicazu Ardelean nu detine un sistem de alimentare cu apa."),
    ("121297", "Bicaz-Chei",
     "Comuna Bicaz Chei nu detine un sistem de alimentare cu apa."),
    ("121153", "Bahna",
     "Comuna Bahna nu detine sistem centralizat de alimentare cu apa in satele Aramesti, "
     "Bahna, Bahnisoara, Brosteni, Izvoare, Liliac, Tutcanii din Deal, Tutcanii din Vale"),
    ("122613", "Făurei",
     "Comuna Faurei nu detine un sistemul de alimentare cu apa in satele Budesti, "
     "Climesti, Faurei, Micsunesti"),
    ("122249", "Dămuc",
     "Comuna Damuc nu detine un sistem de alimentare cu apa."),
    ("123424", "Petricani",
     "Comuna Petricani nu detine un sistemul de alimentare cu apa in satele Boistea, "
     "Petricani, Tarpesti si Tolici"),
    ("124233", "Secuieni",
     "Comuna Secuieni nu detine un sistemul de alimentare cu apa in satele Barjoveni, "
     "Basta, Bogzesti, Butnaresti, Giulesti, Prajesti, Secuieni, Secuienii Noi, Uncesti"),
    ("124723", "Trifeşti",
     "Comuna Trifesti nu detine un sistem centralizat de alimentare cu apa in satele "
     "Trifesti si Miron Costin."),
    ("123013", "Icuşeşti",
     "Comuna Icusesti nu detine un sistemul de alimentare cu apa in satele Balausesti, "
     "Batranesti, Icusesti, Mesteacan, Rocna, Spiridonesti si Tabara"),
    ("123102", "Ion Creanga",
     "Comuna Ion Creanga nu detine un sistemul de alimentare cu apa in satele Averesti, "
     "Ion Creanga, Izvoru, Muncelu, Recea si Stajaru"),
    ("123255", "Oniceni",
     "Comuna Oniceni nu detine un sistem centralizat de alimentare cu apa in satele "
     "Ciornei, Gorun, Linsesti, Lunca, Marmureni, Oniceni, Pietrosu, Poiana Humei, "
     "Pustieta, Solca, Valea Enei"),
    ("125141", "Pânceşti",
     "Comuna Pancesti nu detine un sistemul de alimentare cu apa in satele Ciurea, Holm, "
     "Pancesti, Patrichesti si Talpalai"),
    ("123709", "Poienari",
     "Comuna Poienari nu detine un sistemul de alimentare cu apa in satele Bunghi, "
     "Poienari si Sacaieni."),
    ("125178", "Boghicea",
     "Comuna Boghicea nu detine un sistemul de alimentare cu apa in satele Boghicea, "
     "Slobozia, Nistria si Causesti."),
    ("121732", "Borleşti",
     "Comuna Borlesti nu detine un sistemul de alimentare cu apa in satele Borlesti, "
     "Mastacan, Nechit, Ruseni si Sovoaia."),
    ("123479", "Piatra Şoimului",
     "Comuna Piatra Soimului nu detine un sistemul de alimentare cu apa in satele "
     "Luminis, Negulesti, Piatra Soimului si Poieni."),
    ("124153", "Sagna",
     "Comuna Sagna nu detine un sistemul de alimentare cu apa"),
    ("125150", "Gadinţi",
     "Comuna Gadinti nu detine un sistem de alimentare cu apa"),
]

for lau, name, quote in WELLS:
    if quote is None:
        continue
    add(lau, name, "Groundwater", "low",
        f"The county master plan states that the commune has no centralised water supply "
        f"(source text: \"{quote}\"), and in the same chapter that the county's rural "
        f"population drinks from local wells on the groundwater table (source text: "
        f"\"{NEAMT_COUNTY}\"). The commune's drinking water is therefore from local wells.",
        NEAMT_MP_NAME, NEAMT_MP, "2014",
        "Two-step reading of one document: no public network in 2014, and the county's "
        "rural supply from local wells/springs; not a per-commune intake, hence low "
        "confidence. A system may have been built since 2014. Reverse to no source found "
        "if only supply evidence is wanted.")

add("125098", "Dochia", "Groundwater", "low",
    "The operator names the commune in its Southern operational zone, whose raw water is "
    "groundwater from 12 capture stations with 78 boreholes plus one surface intake "
    "(source text: \"Infrastructura de alimentare cu apă din zona SUD asigură alimentarea "
    "cu apă potabilă în orașele Piatra-Neamț, Roznov și Bicaz, comunele Alexandru cel Bun, "
    "Ștefan cel Mare, Gârcina, Bodești, Dobreni, Girov, Dochia, Dumbrava Roșie, Săvinești, "
    "Zănești, Dragomirești, Tașca\"; \"Surse de adâncime: apa brută este captată din "
    "stratul freatic prin 12 staţii de captare cu un număr de 78 puţuri\"; \"O sursă de "
    "suprafaţă: captarea Bâtca\").",
    NEAMT_OP_NAME, NEAMT_OP, "undated",
    "utility-level: the commune is named in the operator's zone list; the zone draws 78 "
    "boreholes against one surface capture. The 2014 master plan names the Piatra Neamț "
    "system as its supplier (Vaduri wells 678 l/s against the Bâtca Doamnei lake 185 l/s).")

add("122392", "Dragomireşti", "Groundwater", "medium",
    "The county master plan states the commune's source is groundwater (source text: "
    "\"Sursa de apa este subterana.\"); the operator lists Dragomirești among the communes "
    "of its Southern zone with the local Hlăpești system (source text: \"Prin sistemul "
    "local Dragomireşti se asigură alimentarea cu apă potabilă a utilizatorilor din satul "
    "Hlăpeşti.\").",
    NEAMT_MP_NAME, NEAMT_MP, "2014",
    "Two documents of the same county: the master plan gives the kind, the operator the "
    "system.")

# ---------------------------------------------------------------- Suceava (ACET 2025)
add("148612", "Oraş Frasin", "Groundwater", "medium",
    "The town's system is a capture front of four caisson wells on the Suha (source text: "
    "\"Sistemul de alimentare cu apa a Orasului Frasin este amplasata in satul Bucsoaia pe "
    "malul drept al raului Suha si consta intr-un front de captare cu 4 puturi tip cheson, "
    "avand adancimea de 12 m\").",
    SV_NAME, SV2025, "2025", "Wells only; no surface intake described for the town.")

add("146931", "Oraş Milişăuţi", "Groundwater", "medium",
    "The town's system is a well field of four 100 m boreholes in the Suceava floodplain "
    "(source text: \"Câmpul de puțuri este amplasat în terasa externă a albiei majore a "
    "râului Suceava, în aval de Orașul Milișăuți. Acesta este format din 4 puțuri forate "
    "cu adâncimea de 100 m\").",
    SV_NAME, SV2025, "2025", "Wells only.")

add("150766", "Vadu Moldovei", "Groundwater", "medium",
    "The villages with a network are supplied from a groundwater capture of four "
    "boreholes (source text: \"Alimentarea cu apa a satelor Vadu Moldovei si Ciumulesti "
    "este asigurata printr-o captare subterana, compusa din 4 foraje\").",
    SV_NAME, SV2025, "2025",
    "Only Vadu Moldovei, Ciumulești and Dumbravița have a network; the row applies to the "
    "commune's public supply.")

add("149780", "Pârteştii de Jos", "Groundwater", "medium",
    "Raw water is taken from the Păltinoasa well field (source text: \"Apa bruta este "
    "captata din Campul de puturi Paltinoasa si transportata printr-o conducta de "
    "aductiune DN 200 la Rezervorul de 450 m3\").",
    SV_NAME, SV2025, "2025", "Well field only.")

add("151120", "Volovăţ", "Groundwater", "low",
    "The commune is connected to the Rădăuți system, whose source is the Măneuți well "
    "field on the Suceava (source text: \"Asigurarea debitului necesar pentru consumatori "
    "si pentru incediu se realizeaza din sistemul de alimentare cu apa al municipiului "
    "Radauti.\").",
    SV_NAME, SV2025, "2025",
    "utility-level: the commune buys from Rădăuți; the same study gives Rădăuți's source "
    "as the Măneuți well field (36 wells).")

add("147465", "Buneşti", "Groundwater", "low",
    "The commune is connected to the Fălticeni system, whose sources are the Baia well "
    "fields (source text: \"Sistemul de alimentare cu apa al comunei Bunesti este conectat "
    "la sistemul existent de alimentare cu apa al orasului Falticeni.\").",
    SV_NAME, SV2025, "2025",
    "utility-level: the commune buys from Fălticeni; the same study gives Fălticeni's "
    "supply as the Baia 1 and Baia 2 well fields, the Baia 3 surface plant being in "
    "conservation.")

add("146860", "Arbore", "Groundwater", "medium",
    "The commune's system, received in 2023, is a capture front of six 100 m boreholes "
    "(source text: \"Recepția lucrărilor ce au fost executate prin acest proiect a fost "
    "realizata in anul 2023.\"; \"se va realiza un front de captare compus din 6 puturi "
    "forate la adancimea de 100 m\").",
    SV_NAME, SV2025, "2025",
    "The same section opens by saying the commune was not connected to any existing "
    "system, so the sentence describes the newly built system it now runs.")

add("149370", "Mănăstirea Humorului", "Groundwater", "medium",
    "The commune has no public network and its households use captured springs (source "
    "text: \"Niciuna din localitatile comunei nu sunt conectate la un sistem de alimentare "
    "cu apa. Peste 100 de izvoare de coasta au fost captate de locuitorii comunei si sunt "
    "utilizate ca surse individuale de apa.\").",
    SV_NAME, SV2025, "2025",
    "Springs, counted as groundwater; a public system is planned but not built, so this "
    "is the population's own supply.")

add("147633", "Oraş Cajvana", "Groundwater", "low",
    "Neither part of the town has a network today; the system under construction (90% "
    "built) draws on six 100 m boreholes (source text: \"Niciunul dintre aceste cartiere "
    "nu dispune in prezent de un sistem de alimentare cu apa.\"; \"Sursa de apa: 6 puturi "
    "forate, cu adancimea de 100 m fiecare\").",
    SV_NAME, SV2025, "2025",
    "No centralised supply in 2025, so households use their own wells (groundwater) and "
    "the system being delivered is groundwater too; low confidence for that reason.")

# ---------------------------------------------------------------- Bacău
DARMANESTI = ("Sistemul de alimentare cu apă Dărmănești deserveşte localităţile "
              "Darmanesti, Darmaneasca, Lapos, Plopu, Salatruc, Moinesti, Gazarie, Casin, "
              "Dofteana, Cucuieti, Haghiac, Seaca, Stefan Voda, Bogata, Larga, Poduri, "
              "Prohozesti, Valea Sosii, Bucsesti, Gura Vaii, Capata, Dumbrava, Motocesti, "
              "Paltinata, Temelia, Targu Ocna, Poieni, Valcele, Targu Trotus, Tuta, "
              "Viisoara, Ardeoani, Leontinesti, Magiresti, Prajesti, Stanesti, Sesuri, "
              "Valea Arinilor, Pagubeni, Curita, Cernu, Cornet, Negreni, Oneşti, Borzesti, "
              "Slobozia, Buciumi, Pârgăreşti, Pârâu Boghii.")
DARMANESTI_SRC = ("Apa brută este captată din lacul Poiana Uzului şi este transportată "
                  "gravitaţional către staţia de tratare Cărăboaia.")
for lau, name in [("21098", "Ardeoani"), ("23387", "Măgireşti"), ("26338", "Buciumi"),
                  ("21720", "Caşin"), ("24631", "Poduri")]:
    add(lau, name, "Surface water", "low",
        "The county master plan lists the commune among the localities served by the "
        f"Dărmănești water system (source text: \"{DARMANESTI}\"), whose raw water is the "
        f"Poiana Uzului reservoir (source text: \"{DARMANESTI_SRC}\").",
        BACAU_NAME, BACAU_MP, "2022",
        "system-level: the plan names the locality as served and gives the system's "
        "single source; not a plant-by-plant confirmation for this village.")

add("21123", "Asău", "Surface water", "medium",
    "The commune is served by the Comănești system, whose raw water is the Ciobănuș stream "
    "(source text: \"Sistemul de alimentare cu apă deserveşte în prezent localităţile "
    "Comănesti, Podei, Vermeşti, Asău, Ciobănuș, Lunca Asău şi Straja.\"; \"Apa brută din "
    "pârâul Ciobanuş este captată prin intermediul captării de suprafaţă de capacitate "
    "300 l/s\").",
    BACAU_NAME, BACAU_MP, "2022", "Surface intake on the Ciobănuș stream.")

add("22718", "Ghimeş-Făget", "Groundwater", "medium",
    "The commune is supplied from two groundwater sources (source text: \"Sistemele de "
    "alimentare cu apă sunt alimentate prin intermediul a două surse subterane: Sursă "
    "Bolovăniş Q=4.12 l/s aferentă localităților Bolovaniș și Făget; Sursă Tărhăuşi Q=8-9 "
    "l/s aferentă localitățile Tărhăuși și Ghimeș\").",
    BACAU_NAME, BACAU_MP, "2022", "No surface intake for the commune.")

add("23289", "Livezi", "Groundwater", "medium",
    "The commune's system captures groundwater (source text: \"Capacitatatea instalaţiei "
    "de captare a apei subterane este de 9.16 l/s, dar în prezent debitul pompat este de "
    "4.16 l/s\").",
    BACAU_NAME, BACAU_MP, "2022", "Groundwater capture only.")

# ---------------------------------------------------------------- Iași (PSA summaries)
add("99478", "Tătăruşi", "Groundwater", "medium",
    "The zone's water-safety plan describes a groundwater capture of eight boreholes "
    "180-230 m deep (source text: \"Captare subterana de apă din 8 foraje, prevazute "
    "fiecare cu pompă, cu adâncimi cuprinse între 180 m şi 230 m\").",
    PSA_NAME, PSA_TATARUSI, "2025", "Zone-level (ZAP Tătăruși).")

add("96192", "Ciorteşti", "Groundwater", "medium",
    "The zone's water-safety plan describes two captured springs (source text: "
    "\"Captarea de apa Ciortesti este formata din două izvoare de coastă (izvoarele "
    "Rotaria şi Rece)\"). Springs count as groundwater.",
    PSA_NAME, PSA_CIORTESTI, "2025", "Zone-level (ZAP Ciortești); springs.")

# ---------------------------------------------------------------- Botoșani
BT_COUNTY = ("Mare parte din populația rurală folosesc apa din fântâni. Aceste fântâni au "
             "adâncimi maxime de 12–15 m, și exploatează acviferul freatic")
BT = [("38161", "Mihăileni",
       "Localitățile componente ale comunei Mihaileni (localitătile Mihaileni, Paraul Negru "
       "și Rogojesti) nu dispun de sisteme centralizate de alimentare cu apă potabilă."),
      ("38456", "Nicşeni",
       "Localitățile componente ale comunei Nicseni (localitătile Nicseni, Dacia, "
       "Dorobanți) nu dispun de sisteme centralizate de alimentare cu apă potabilă."),
      ("39220", "Ştiubieni",
       "Localitatile componente ale comunei Stiubieni nu dispun în prezent, de sisteme "
       "centralizate de alimentare cu apă.")]
for lau, name, quote in BT:
    add(lau, name, "Groundwater", "low",
        f"The county master plan states that the commune has no centralised water supply "
        f"(source text: \"{quote}\"), and in the same chapter that much of the rural "
        f"population drinks from shallow wells on the phreatic aquifer (source text: "
        f"\"{BT_COUNTY}\"). The commune's drinking water is therefore from local wells.",
        BT_NAME, BT_MP, "2016",
        "Two-step reading of one document, as for the 15 Botoșani communes of the previous "
        "pass: no public network and the county's rural supply from phreatic wells; not a "
        "per-commune intake, hence low confidence. Reverse to no source found if only "
        "supply evidence is wanted.")


def main():
    rows = list(csv.DictReader(CSV.open(newline="")))
    fieldnames = list(rows[0].keys())
    seen = set()
    added = []
    for r in rows:
        lau = r["lau_id"]
        if lau in NEW:
            if r["status"] == "found":
                raise SystemExit(f"refusing to overwrite found row {lau} {r['municipality']}")
            n = NEW[lau]
            r.update(found_category=n["category"], confidence=n["confidence"],
                     evidence=n["evidence"], source_name=n["source_name"],
                     source_url=n["url"], year=n["year"], status="found",
                     notes=n["notes"], water_body="", water_body_lat="",
                     water_body_lon="")
            added.append((lau, r["municipality"]))
            seen.add(lau)
    missing = set(NEW) - seen
    if missing:
        raise SystemExit(f"lau_ids not in the file: {sorted(missing)}")
    with CSV.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"filled {len(added)} rows")
    for lau, name in added:
        print(" ", lau, name)


if __name__ == "__main__":
    main()
