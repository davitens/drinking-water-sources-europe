#!/usr/bin/env python3
"""Fifth pass, Suceava part: the county water master plan (cjsuceava.ro, cap. 2
"Analiza situatiei existente", Vol II, 635 p.) has one sheet per UAT
(sections 2.10.1.19-2.10.1.116) with the capture of each commune's system.

The file is served behind a JavaScript WAF; the pages were fetched with a
solved challenge cookie. Only `no source found` rows are touched.

    python data/search/RO_RO21/apply_followup4a_suceava.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)
URL = ("http://www.cjsuceava.ro/documente-nou/MP%20Jud.%20Suceava/Parte%20scrisa/"
       "Capitolul%202/Capitolul%202-Analiza%20situatiei%20existente.pdf")
NAME = "Actualizare Master Plan apa-apa uzata judetul Suceava, cap. 2 (analiza situatiei existente)"
YEAR = "2015"

GW = "Groundwater"
SW = "Surface water"

ROWS = {
    # --- communes with an operating system and a named capture ---------------
    "148426": dict(  # Dumbraveni
        found_category=GW, confidence="medium",
        evidence=("The county master plan records that Dumbraveni village is supplied from the "
                  "Dumbraveni well field (source text: \"Apa bruta este captata din Campul de puturi "
                  "Dumbraveni. Parametrii campului de puturi (sursa subterana) ... 7 puturi, q = 1.9 "
                  "l/s\"), built in 2008."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Well field of 7 boreholes (15 m) in the commune; the second village, Salageni, is not connected."),
    "147134": dict(  # Bosanci
        found_category=GW, confidence="medium",
        evidence=("The county master plan describes Bosanci's system, in service since 2011, with a "
                  "drain and three boreholes in the Suceava floodplain as its source (source text: "
                  "\"Sursa de captare : dren si 3 puturi forate situate in lunca raului Suceava\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Drain plus borehole field; the project covers 65% of the village."),
    "151077": dict(  # Vicovu de Jos
        found_category=GW, confidence="medium",
        evidence=("The county master plan records that Vicovu de Jos is supplied from two drain wings "
                  "and three hillside springs collected in a caisson (source text: \"Alimentarea cu apa "
                  "potabila se face din doua aripi de dren ... si trei izvoare de coasta aflate la o "
                  "distanta de 1.500 m de un camin colector\"), system commissioned in 2012."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Drains and captured springs (groundwater)."),
    "151344": dict(  # Zvoristea
        found_category=GW, confidence="medium",
        evidence=("The county master plan gives Zvoristea's source as a four-well field of 13 m "
                  "boreholes (source text: \"Camp de puturi- 4 puturi, cu o capacitate totala de 6,6l/s; "
                  "Adancimea de 13m\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Only Zvoristea village is connected; the other seven villages of the commune are not."),
    "149753": dict(  # Paltinoasa
        found_category=GW, confidence="medium",
        evidence=("The county master plan records that raw water is taken from the Paltinoasa well "
                  "field of six boreholes on the left bank of the Moldova (source text: \"Apa bruta este "
                  "captata din Campul de puturi Paltinoasa (sursa subterana). Frontul de captare este "
                  "format din 6 puturi forate\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Six boreholes; 4.5% of the commune was connected when the plan was written."),
    "150356": dict(  # Stulpicani
        found_category=GW, confidence="medium",
        evidence=("The county master plan describes Stulpicani's source as a dug well collecting "
                  "groundwater in the granular aquifer under the Negrileasa stream, plus a new borehole "
                  "from the 2014 rehabilitation (source text: \"Apa bruta este captata dintr-un put care "
                  "colecteaza apa subterana din staturile acvifere ... a Paraului Negrileasa\"; \"1 put "
                  "nou Qmed=2,0l/s\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Well capture; only Stulpicani village is connected."),
    "150294": dict(  # Straja
        found_category=GW, confidence="medium",
        evidence=("The county master plan records that Straja's 2012 system takes water from two "
                  "shallow wells beside the Suceava river (source text: \"Sursa de apa este realizata "
                  "din 2 puturi de mica adancime, Φ400mm, H=12m ce sunt amplasate in zona raului "
                  "Suceava\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Two shallow wells in the river floodplain."),
    "148970": dict(  # Granicesti
        found_category=GW, confidence="medium",
        evidence=("The county master plan gives Granicesti's source as three boreholes, one of them a "
                  "reserve (source text: \"Sursa: 3 puturi forate ( 1 put rezerva). Capacitate sursa: "
                  "3 l/s\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Only Granicesti village is connected; the other five villages of the commune are not."),
    "150891": dict(  # Valea Moldovei
        found_category=GW, confidence="medium",
        evidence=("The county master plan records that both villages are supplied from the Belti well "
                  "field (source text: \"Apa bruta este captata din Campul de puturi Belti (sursa "
                  "subterana)\"), two boreholes of 14 m, system of 2003."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Well field; 73% of the commune connected in the plan."),
    "148382": dict(  # Draguseni
        found_category=GW, confidence="medium",
        evidence=("The county master plan gives Draguseni's source as a well field on the right bank of "
                  "the Moldova (source text: \"Apa bruta este captata din Campul de puturi Draguseni ... "
                  "Malul drept al Riului Moldova ... 3 puturi, q = 2,82 l/s\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Three boreholes of 12 m; only Draguseni village is connected."),
    "151503": dict(  # Capu Campului
        found_category=GW, confidence="medium",
        evidence=("The county master plan records the commune's 2013 system as a drain in the meadow "
                  "of the right bank of the Moldova feeding a collector well (source text: \"Sursa de "
                  "apa o constituie captarea apei printr-un dren din lunca de pe malul drept al raului "
                  "Moldova si un put colector\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Drain and collector well."),
    "151157": dict(  # Vulturesti
        found_category=GW, confidence="medium",
        evidence=("The county master plan records the commune's system as fed by one deep borehole "
                  "(source text: \"Sursa de apa: 1 put de adancime (Diametru 300mm ai adancimea= "
                  "110m)\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="One 110 m borehole; the system serves the villages Valea Glodului and Osoi."),
    "151530": dict(  # Balaceana
        found_category=GW, confidence="low",
        evidence=("The county master plan records that Balaceana has no water system and that "
                  "households are supplied from their own wells (source text: \"Aceasta localitate nu "
                  "este conectata la un sistem existent de alimentare cu apa. Pentru moment, apa este "
                  "furnizata din fantani individuale\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="No public system: the plan names individual wells as the source, so households drink groundwater."),
    "149138": dict(  # Iacobeni
        found_category=GW, confidence="low",
        evidence=("The county master plan records that Iacobeni is supplied from three captured springs "
                  "(source text: \"apa fiind asigurata din trei surse de suprafata si anume: Izvor Fundu "
                  "Fierului+Oala, izvor Carausi de Sus si izvor Ionel\"; the same table heads them "
                  "\"captarilor de izvoare (sursa de suprafata)\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes=("Captured springs, which the project's category rule counts as groundwater; the plan "
               "files them under \"sursa de suprafata\". Only Iacobeni village is connected.")),
    "151497": dict(  # Cosna
        found_category=GW, confidence="low",
        evidence=("The county master plan records that Cosna's 2008 system captures four hillside "
                  "springs (source text: \"Sursa de apa o constituie captarea a 4 izvoare de coasta, "
                  "asigurandu-se un debit mediu de 4 l/s\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes=("Captured springs (groundwater). The commune told the plan that the system delivers only "
               "domestic water, not drinking water, and that the chlorination was not working.")),
    "151451": dict(  # Ciocanesti
        found_category=SW, confidence="low",
        evidence=("The county master plan records the commune's project as taking water from the "
                  "Rece-Suhard stream by gravity (source text: \"Sursa : paraul Rece-Suhard -sistem prin "
                  "cadere , captare -inmagazinare, fara statie de pompe\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        water_body="Rece-Suhard stream",
        notes=("Project financed under HG 577/1997, partly commissioned in the village centre; the works "
               "were stopped for lack of funds.")),
    # --- communes whose only capture is the one of a project under way --------
    "150524": dict(  # Todiresti
        found_category=GW, confidence="low",
        evidence=("The county master plan records that no village of Todiresti had a water system and "
                  "that the project under way takes the water from a drain and three wells (source text: "
                  "\"Noua captare - dren DN500mm, lungime 150m si 3 puturi (3x2l/s)\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Project under execution (HG 577/1997); the capture is groundwater. Households use wells meanwhile."),
    "151442": dict(  # Iaslovat
        found_category=GW, confidence="low",
        evidence=("The county master plan records that Iaslovat had no system and that its project takes "
                  "water from the Milisauti well field, two boreholes of 12 m (source text: \"Captarea "
                  "apei brute se face din acelasi front de captare cu orasul Milisauti ... 2 puturi "
                  "forate cu adancimea de 12 m\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Project under execution (HG 577/1997), shared capture with Milisauti town; groundwater."),
    "151512": dict(  # Hantesti
        found_category=GW, confidence="low",
        evidence=("The county master plan records that no village of Hantesti was connected and that "
                  "the project under execution takes the water from the Hantesti well field (source "
                  "text: \"Apa bruta este captata din Campul de puturi Hintesti\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Project under execution (HG 577/1997); the well field was not yet drilled when the plan was written."),
    "148097": dict(  # Dolhesti
        found_category=GW, confidence="low",
        evidence=("The county master plan records that no village of Dolhesti was connected and that "
                  "the project under way takes the water from 100 m of drains (source text: \"apa este "
                  "captata din sursa subterana utilizand 100m de drenuri conectate intr-un put "
                  "colector\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Project under way (OG 6/2007); groundwater from drains."),
    "151433": dict(  # Comanesti
        found_category=GW, confidence="low",
        evidence=("The county master plan records that no village of Comanesti was connected and that "
                  "the project under way captures groundwater through drains, \"La Caprian\" and \"La "
                  "Rozean\" (source text: \"Apa bruta va fi captata din sursa subterana din zonele: "
                  "drenuri La Caprian pentru sat Comanesti si drenuri La Rozean pentru sat Humoreni\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Project under way (HG 577/1997), 300 m and 200 m of drains with collector wells."),
    "149682": dict(  # Panaci
        found_category=GW, confidence="low",
        evidence=("The county master plan records that no village of Panaci was connected and that the "
                  "project under execution takes the water from 100 m of drains (source text: \"Sursa: "
                  "drenuri , L=100 m; Capacitate sursa: Q= 8,44 l/s\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Project under execution (OG 577/1997); groundwater from drains."),
    "149931": dict(  # Pojorata
        found_category=GW, confidence="low",
        evidence=("The county master plan records that no village of Pojorata was connected and that "
                  "the project under execution captures water from collector wells with drains on the "
                  "Frumosu and Carstea streams (source text: \"Pe paraul Frumosu ... captarea apei "
                  "consta in executarea unui put colector cu Φ 3 m; H= 8,50 m si a unei ramure de dren "
                  "cu lungimea de 30 m\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes="Project under execution (OG 7/2006); drainage galleries beside the streams, i.e. groundwater."),
    "148328": dict(  # Dragoiesti
        found_category=GW, confidence="low",
        evidence=("The county master plan records that no village of Dragoiesti had a system and that "
                  "the planned system would pump from the Berchisesti-Suceava drinking-water main "
                  "(source text: \"Sursa captare: pompare din conducta transport de apa potabila "
                  "Berchisesti-Suceava\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes=("utility-level: the planned intake is the Berchisesti well field (75 boreholes, main source of "
               "Suceava). Households use wells meanwhile; the project was submitted for funding in 2011.")),
    "151549": dict(  # Hartop
        found_category=GW, confidence="low",
        evidence=("The county master plan records that Hartop had no system and that the planned system "
                  "would be fed from the Falticeni system's adduction, treated at Baia (source text: "
                  "\"Sursa: sistemul de alimentare cu apa Falticeni, conducta aductiune "
                  "Falticeni-Preutesti ... Statie de tratare: Baia - sistem Falticeni\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="found",
        notes=("utility-level: the Falticeni system runs on the Baia 1-2 well field. Project of 2011, not built "
               "when the plan was written.")),
    # --- unresolved ----------------------------------------------------------
    "149655": dict(  # Ostra
        found_category="", confidence="",
        evidence=("The county master plan records that Ostra village is supplied both from a surface "
                  "intake on the Suha stream and from the Baisescu well field (source text: \"Apa bruta "
                  "este captata din Paraul Suha (sursa de suprafata) si din Campul de puturi Baisescu "
                  "(sursa subterana)\"), the surface intake rated 13.9 l/s."),
        source_name=NAME, source_url=URL, year=YEAR, status="needs check",
        notes=("both kinds with no share in the plan: a 13.9 l/s intake on the Suha and a drain/well field "
               "beside it. Wait for a flow or share for the well field.")),
    "147660": dict(  # Ilisesti
        found_category="", confidence="",
        evidence=("The county master plan records the commune's project as taking water from a mixed "
                  "source, the Ilisasca stream and groundwater (source text: \"Sursa captare: mixt "
                  "(subteran si de suprafata)-raul Ilisasca\")."),
        source_name=NAME, source_url=URL, year=YEAR, status="needs check",
        notes="the plan itself calls the source mixed and gives no share between the stream and the groundwater.",
    ),
    "151567": dict(  # Ciprian Porumbescu
        found_category="", confidence="",
        evidence=("The county master plan records the commune's system as fed from a pumping station "
                  "(source text: \"Sursa de captare: statia de pompare Corlata\") and names no intake."),
        source_name=NAME, source_url=URL, year=YEAR, status="needs check",
        notes="the sheet names the pumping station but not where the water comes from.",
    ),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        new = ROWS.get(r["lau_id"])
        if not new:
            continue
        if r["status"] != "no source found":
            raise SystemExit(f"refusing to overwrite {r['municipality']} ({r['status']})")
        for k, v in new.items():
            r[k] = v
        r["water_body"] = new.get("water_body", "")
        r["water_body_lat"] = r["water_body_lon"] = ""
        n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", n)


if __name__ == "__main__":
    main()
