#!/usr/bin/env python3
"""Fifth pass, Suceava: the county water master plan, chapter 2 "Analiza situatiei
existente" (Consiliul Judetean Suceava), which has one water-system sheet per UAT
(2.10.1.3-2.10.1.116). Only rows that are not `found` are touched; two `needs check`
rows (Adancata) are upgraded, the rest of the `no source found` ones get a documented
negative from the same chapter.

The site serves a JavaScript WAF challenge; the chapter was downloaded with the
`res=` cookie the challenge sets (see data/search/RO/leads.md).

    python data/search/RO_RO21/apply_followup4_suceava.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)
URL = ("http://www.cjsuceava.ro/documente-nou/MP%20Jud.%20Suceava/Parte%20scrisa/"
       "Capitolul%202/Capitolul%202-Analiza%20situatiei%20existente.pdf")
NAME = ("Consiliul Județean Suceava, Actualizare Master Plan județul Suceava, "
        "cap. 2 „Analiza situației existente”, vol. II")
YEAR = "2012"

# sheet number in the chapter, for the notes
SHEET = {}


def row(**kw):
    d = dict(found_category="", confidence="", water_body="", water_body_lat="",
             water_body_lon="")
    d.update(dict(source_name=NAME, source_url=URL, year=YEAR))
    d.update(kw)
    return d


ROWS = {
    # ---------------- operating systems, groundwater capture ----------------
    "148426": row(  # Dumbraveni 2.10.1.51
        found_category="Groundwater", confidence="medium",
        evidence=("The county master plan's sheet for Dumbrăveni gives the capture as the Dumbrăveni "
                  "well field, which it calls an underground source (source text: \"Apa bruta este "
                  "captata din Campul de puturi Dumbraveni … (sursa subterana)\"), with seven "
                  "boreholes of 15 m and a capacity of 13.3 l/s (\"7 puturi, q = 1.9 l/s\")."),
        status="found",
        notes=("commune-level: 7-borehole field built in 2008; only the village of Dumbrăveni is "
               "connected. Master plan data year 2012, PDF of 2022.")),
    "147134": row(  # Bosanci 2.10.1.28
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Bosanci sheet describes the capture as a drain and three "
                  "boreholes in the Suceava river meadow (source text: \"Sursa de captare : dren si "
                  "3 puturi forate situate in lunca raului Suceava\"), and the treatment section says "
                  "the water is taken from the phreatic aquifer (\"Apa preluata din panza freatica\")."),
        status="found",
        notes=("system commissioned 2011, covering 65% of the village. The wells and the drain sit "
               "in the river meadow but the plan describes a phreatic capture, not bank filtration. "
               "Master plan data year 2012.")),
    "151077": row(  # Vicovu de Jos 2.10.1.111
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Vicovu de Jos sheet gives two drain wings and three hillside "
                  "springs as the supply (source text: \"Alimentarea cu apa potabila se face din doua "
                  "aripi de dren Φ110mm, L=10m fiecare si trei izvoare de coasta\"), collected in a "
                  "caisson and stored in a 300 m³ reservoir; system commissioned 2012."),
        status="found",
        notes="drains plus captured springs; both count as groundwater. Master plan data year 2012."),
    "151344": row(  # Zvoristea 2.10.1.116
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Zvoriștea sheet gives a four-well field as the capture (source "
                  "text: \"Camp de puturi- 4 puturi, cu o capacitate totala de 6,6l/s; Adancimea de "
                  "13m\"), each well fitted with a submersible pump."),
        status="found",
        notes=("commune system of the village of Zvoriștea (HG 687/1997); the other seven villages "
               "of the commune are not connected. Master plan data year 2012.")),
    "149753": row(  # Paltinoasa 2.10.1.82
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Păltinoasa sheet gives the Păltinoasa well field as the capture "
                  "and calls it an underground source (source text: \"Apa bruta este captata din "
                  "Campul de puturi Paltinoasa (sursa subterana)\"), six boreholes on the left bank of "
                  "the Moldova river, about 5 l/s each."),
        status="found",
        notes=("the same Păltinoasa field also supplies Botoșana and other UATs of the Păltinoasa "
               "system; the sheet gives its capacity as 30.13 l/s for the whole system. Master plan "
               "data year 2012.")),
    "150356": row(  # Stulpicani 2.10.1.101
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Stulpicani sheet gives one dug well as the capture (source text: "
                  "\"Apa bruta este captata dintr-un put care colecteaza apa subterana din staturile "
                  "acvifere constituite din roci granulare aflate sub directa influenta a apelor de "
                  "suprafata a Paraului Negrileasa\"), 2 m wide and 7 m deep."),
        status="found",
        notes=("the well is under the direct influence of the Negrileasa stream but the plan calls "
               "the abstracted water groundwater (aquifer in granular rocks), so it is typed "
               "groundwater, not bank filtration. Only Stulpicani village is connected. Master plan "
               "data year 2012.")),
    "150294": row(  # Straja 2.10.1.99
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Straja sheet gives two shallow wells near the Suceava river as "
                  "the source (source text: \"Sursa de apa este realizata din 2 puturi de mica "
                  "adancime, Φ400mm, H=12m ce sunt amplasate in zona raului Suceava, cu un debit de "
                  "2.2 l/s fiecare\"); system commissioned in 2012."),
        status="found",
        notes="two shallow boreholes in the river's neighbourhood, typed groundwater. Master plan data year 2012."),
    "148970": row(  # Granicesti 2.10.1.61
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Grănicești sheet gives three drilled wells as the source (source "
                  "text: \"Sursa: 3 puturi forate ( 1 put rezerva) Capacitate sursa: 3 l/s\")."),
        status="found",
        notes=("only Grănicești village is connected (SAPARD works); the other five villages of the "
               "commune are not. Master plan data year 2012.")),
    "150891": row(  # Valea Moldovei 2.10.1.107
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Valea Moldovei sheet gives the Belti well field as the capture "
                  "and calls it an underground source (source text: \"Apa bruta este captata din "
                  "Campul de puturi Belti (sursa subterana)\"), 4.2 l/s, built in 2003."),
        status="found",
        notes=("both villages of the commune are connected (73% coverage in 2012). Master plan data "
               "year 2012.")),
    "148382": row(  # Draguseni 2.10.1.50
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Drăgușeni sheet gives the Drăgușeni well field as the capture and "
                  "calls it an underground source (source text: \"Apa bruta este captata din Campul de "
                  "puturi Draguseni … (sursa subterana)\"), three boreholes of 12 m on the right bank "
                  "of the Moldova."),
        status="found",
        notes=("only Drăgușeni village is connected; Broșteni and Gara Leu are not. Master plan data "
               "year 2012.")),
    "151157": row(  # Vulturesti 2.10.1.114
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Vulturești sheet gives one deep well as the source (source text: "
                  "\"Sursa de apa: 1 put de adancime (Diametru 300mm ai adancimea= 110m)echipat cu "
                  "electropompe submersibile Q=5,1 l/s\"), serving Valea Glodului and Osoi."),
        status="found",
        notes=("the system built under PNDR measure 322 covers two of the commune's eight villages. "
               "Master plan data year 2012.")),
    "151503": row(  # Capu Campului 2.10.1.36
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Capu Câmpului sheet gives a drain in the meadow on the right bank "
                  "of the Moldova and a collector well as the source (source text: \"Sursa de apa o "
                  "constituie captarea apei printr-un dren din lunca de pe malul drept al raului "
                  "Moldova si un put colector\"); system commissioned in 2013."),
        status="found",
        notes="the drain collects groundwater in the river meadow; the plan does not call it bank filtration. Master plan data year 2012."),
    "151497": row(  # Cosna 2.10.1.42
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Coșna sheet gives four hillside springs as the source (source "
                  "text: \"Sursa de apa o constituie captarea a 4 izvoare de coasta, asigurandu-se un "
                  "debit mediu de 4 l/s\"), built in 2008; the works were being commissioned."),
        status="found",
        notes=("spring capture, count as groundwater; the sheet says \"in faza de PIF\" (being "
               "commissioned) in 2012, so the coverage of the commune was partial. Master plan data "
               "year 2012.")),
    "149138": row(  # Iacobeni 2.10.1.67
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Iacobeni sheet lists three captured springs — Fundu Fierului, "
                  "Cărăuși de Sus and Ionel — as the town's supply (source text: \"apa fiind asigurata "
                  "din trei surse de suprafata si anume: Izvor Fundu Fierului+Oala, izvor Carausi de "
                  "Sus si izvor Ionel\") and gives capacities of 12, 3 and 2 l/s."),
        status="found",
        notes=("the plan labels the three spring captures \"surse de suprafață\"; they are hillside "
               "springs (\"izvoare\"), which this dataset counts as groundwater, so the category "
               "follows the intake type and not the plan's label. Only Iacobeni village is connected. "
               "Master plan data year 2012.")),
    "151530": row(  # Balaceana 2.10.1.22
        found_category="Groundwater", confidence="medium",
        evidence=("The master plan's Bălăceana sheet records that the commune has no water system and "
                  "that households use individual wells (source text: \"Aceasta localitate nu este "
                  "conectata la un sistem existent de alimentare cu apa. Pentru moment, apa este "
                  "furnizata din fantani individuale\")."),
        status="found",
        notes=("no public system in 2012; the plan states the water comes from individual wells, which "
               "is a groundwater source. A deep-well system was planned (\"puturi de mare "
               "adancime\"). Master plan data year 2012.")),
    # ---------------- mixed or surface ----------------
    "149655": row(  # Ostra 2.10.1.80
        found_category="Mixed", confidence="low",
        evidence=("The master plan's Ostra sheet gives two captures of comparable size: the Suha "
                  "stream intake, called a surface source, 13.9 l/s (source text: \"Apa bruta este "
                  "captata din Paraul Suha (sursa de suprafata) si din Campul de puturi Baisescu "
                  "(sursa subterana)\"), and the Băisescu well field, 15 l/s, whose current maximum "
                  "daily flow is given as 13.9 l/s (\"Debit maxim zilnic 13,9 l/s\")."),
        status="found", water_body="Pârâul Suha",
        notes=("no volume share is published; the two captures have the same order of capacity "
               "(13.9 l/s stream, 15 l/s wells), so neither is above 50% and the row is Mixed. The "
               "well field runs only occasionally, when the stream is turbid. Master plan data year "
               "2012.")),
    "147660": row(  # Ilisesti 2.10.1.70
        found_category="Mixed", confidence="low",
        evidence=("The master plan's Ilișești sheet gives the project's capture as mixed, underground "
                  "and surface, on the Ilișasca river (source text: \"Sursa captare: mixt (subteran si "
                  "de suprafata)-raul Ilisasca\"), 4–5 l/s, and says no locality of the commune was "
                  "connected when the sheet was written."),
        status="found", water_body="Râul Ilișasca",
        notes=("the operator calls the capture mixed without giving a share; the system was under "
               "construction in 2012, so this is the project's source, not a per-commune operating "
               "intake. Master plan data year 2012.")),
    "149931": row(  # Pojorata 2.10.1.87
        found_category="Surface water", confidence="low",
        evidence=("The master plan's Pojorâta sheet gives two streams as the sources for the village "
                  "(source text: \"s-au ales două surse de apă şi anume: pârâul Frumosu şi pârâul "
                  "Cîrstea\") and the Cârjoiu stream for Valea Putnei, each captured through a "
                  "collector well and a drain in the streambed."),
        status="found", water_body="Pârâul Frumosu; Pârâul Cîrstea; Pârâul Cârjoiu",
        notes=("the system was under execution in 2012 (OG 7/2006); the intake is a riverbed drain and "
               "collector well fed by the streams the plan names, so it is typed surface water. Not a "
               "per-commune operating intake. Master plan data year 2012.")),
    "151451": row(  # Ciocanesti 2.10.1.39
        found_category="Surface water", confidence="low",
        evidence=("The master plan's Ciocănești sheet gives the Rece-Suhard stream as the source of the "
                  "system built for Ciocănești and Botoș (source text: \"Sursa : paraul Rece-Suhard – "
                  "sistem prin cadere , captare –inmagazinare, fara statie de pompe\")."),
        status="found", water_body="Pârâul Rece-Suhard",
        notes=("works stopped for lack of funds and the system was only partly in service (\"dat "
               "partial in exploatare in centrul comunei\") in 2012. Master plan data year 2012.")),
    # ---------------- projects: capture named, works not finished in 2012 ----------------
    "151433": row(  # Comanesti 2.10.1.40
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Comănești sheet records that no locality was connected and that "
                  "the system being built takes groundwater through two drained fields (source text: "
                  "\"Apa bruta va fi captata din sursa subterana din zonele: drenuri „La Caprian‖ "
                  "pentru sat Comanesti si drenuri „La Rozean‖ pentru sat Humoreni\"), 300 m and 200 m "
                  "of drains with collector wells."),
        status="found",
        notes=("the works were under construction in 2012 (HG 577/1997); drains are groundwater. Not a "
               "per-commune operating intake. Master plan data year 2012.")),
    "150524": row(  # Todiresti 2.10.1.103
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Todirești sheet records no connected locality and describes the "
                  "capture of the system under construction (source text: \"Noua captare – dren "
                  "DN500mm, lungime 150m si 3 puturi (3x2l/s)\")."),
        status="found",
        notes=("project under execution in 2012 (HG 577/1997); drain plus three wells, groundwater. Not "
               "a per-commune operating intake. Master plan data year 2012.")),
    "149682": row(  # Panaci 2.10.1.81
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Panaci sheet records no connected locality and gives the capture "
                  "of the project under execution as drains (source text: \"Sursa: drenuri , L=100 m\" "
                  "with \"Capacitate sursa: Q= 8,44 l/s\")."),
        status="found",
        notes=("works under execution in 2012 (OG 577/1997) for the villages of Panaci and Coverca. Not "
               "a per-commune operating intake. Master plan data year 2012.")),
    "148097": row(  # Dolhesti 2.10.1.45
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Dolhești sheet records no connected locality and gives the "
                  "capture of the project under way as an underground source through 100 m of drains "
                  "(source text: \"Captarea: apa este captata din sursa subterana utilizand 100m de "
                  "drenuri conectate intr-un put colector\")."),
        status="found",
        notes=("works under way in 2012 (OG 6/2007). Not a per-commune operating intake. Master plan "
               "data year 2012.")),
    "151512": row(  # Hintesti 2.10.1.65
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Hânțești sheet gives the Hânțești well field as the capture of the "
                  "project under construction (source text: \"Apa bruta este captata din Campul de "
                  "puturi Hintesti … Capacitatea Cimpului de puturi (l/s): 10 l/s\") and notes that the "
                  "wells were not yet drilled (\"Puturile nu sunt executate\")."),
        status="found",
        notes=("project under construction in 2012 (HG 577/1997), no locality connected then. Not a "
               "per-commune operating intake. Master plan data year 2012.")),
    "151442": row(  # Iaslovat 2.10.1.68
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Iaslovăț sheet records that the commune was not connected and that "
                  "its project uses the same well field as Milișăuți (source text: \"Captarea apei "
                  "brute se face din acelasi front de captare cu orasul Milisauti\"), two boreholes of "
                  "12 m in the Suceava river terrace."),
        status="found",
        notes=("project under way in 2012 (HG 577/1997); the well field is the Milișăuți one, in the "
               "Suceava river terrace. Not a per-commune operating intake. Master plan data year "
               "2012.")),
    "146799": row(  # Adancata 2.10.1.19
        found_category="Groundwater", confidence="low",
        evidence=("The master plan's Adâncata sheet records no connected locality and describes the "
                  "capture of the project under way: a new well field 1.8 km south-east of the village "
                  "with 220 m of drains (source text: \"Apa bruta este captata dintr-un camp nou de "
                  "puturi … Apa este captata prin intermediul a unui sistem de drenuri cu lungimea de "
                  "220m\")."),
        status="found",
        notes=("the works were unfinished in 2012 for lack of funds (HG 577/1997), so the intake is "
               "built but not yet the commune's operating supply; the 2025 ACET study still has no "
               "system and expects a connection to Suceava. Not a per-commune operating intake. Master "
               "plan data year 2012.")),
    "151567": row(  # Ciprian Porumbescu 2.10.1.37
        evidence=("The master plan's Ciprian Porumbescu sheet names the Corlata pumping station as the "
                  "capture and says nothing about the water's origin (source text: \"Sursa de "
                  "captare: statia de pompare Corlata\"), with a 5,203 m adduction."),
        status="needs check",
        notes=("a system is in service (FEADR measure 3.2.2) but the sheet names only a pumping "
               "station, not the intake or its kind. Master plan data year 2012.")),
}

# Communes the same chapter records as having no water system and no intake of their
# own: the row keeps `no source found`, with the documented negative in `notes`.
NO_SYSTEM = {
    "150588": ("Udești", "2.10.1.104", "Nici una din localitatile comunei nu este in prezent conectata la un sistem de alimentare cu apa existent"),
    "148667": ("Frătăuții Noi", "2.10.1.55", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa. Alte informatii nu au fost furnizate"),
    "147937": ("Dărmănești", "2.10.1.44", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "150258": ("Slatina", "2.10.1.98", "Nici una din localitatile comunei nu este in prezent conectata la un sistem de alimentare cu apa existent"),
    "151479": ("Horodnic de Sus", "2.10.1.64", "Aceasta localitate nu este conectata la un sistem de alimentare cu apa"),
    "149539": ("Moldovița", "2.10.1.77", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "148453": ("Fântânele", "2.10.1.53", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "150196": ("Satu Mare", "2.10.1.94", "Nici una din localitatile comunei nu este in prezent conectata la un sistem de alimentare cu apa existent"),
    "150980": ("Vatra Moldoviței", "2.10.1.109", "Nici una din localitatile comunei nu este in prezent conectata la un sistem de alimentare cu apa existent"),
    "149049": ("Horodniceni", "2.10.1.62", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "148729": ("Frumosu", "2.10.1.57", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "150310": ("Stroiești", "2.10.1.100", "Nici una din localitatile comunei nu este in prezent conectata la un sistem de alimentare cu apa existent"),
    "151460": ("Șerbăuți", "2.10.1.96", "Nici una din localitatile comunei nu este in prezent conectata la un sistem de alimentare cu apa existent"),
    "146995": ("Bălcăuți", "2.10.1.23", "Nici una din aceste localitati nu este conectata la un sistem existent de alimentare cu apa"),
    "151246": ("Zamostea", "2.10.1.115", "Nici una din localitatile comunei nu este in prezent conectata la un sistem de alimentare cu apa existent"),
    "148131": ("Dorna-Arini", "2.10.1.46", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "148916": ("Grămești", "2.10.1.60", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "151549": ("Hartop", "2.10.1.66", "Aceasta localitate nu este conectata la un sistem de alimentare cu apa"),
    "149101": ("Horodnic de Jos", "2.10.1.63", "Aceasta localitate nu este conectata la un sistem de alimentare cu apa"),
    "150702": ("Ulma", "2.10.1.105", "Nici una din localitatile comunei nu este in prezent conectata la un sistem de alimentare cu apa existent"),
    "151585": ("Poieni-Solca", "2.10.1.86", "Aceasta comuna nu este in prezent conectata la un sistem existent de alimentare cu apa"),
    "149183": ("Izvoarele Sucevei", "2.10.1.71", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "149502": ("Moldova-Sulița", "2.10.1.76", "nici una din localitatile acestei comune nu este in prezent conectata la un sistem de alimentare cu apa existent"),
    "147713": ("Cârlibaba", "2.10.1.38", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "149584": ("Mușenița", "2.10.1.79", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
    "147205": ("Breaza", "2.10.1.30", "Nici una din localitatile comunei nu sunt conectate la un sistem de alimentare cu apa"),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        new = ROWS.get(r["lau_id"])
        if new:
            if r["status"] == "found":
                raise SystemExit(f"refusing to overwrite {r['municipality']} ({r['status']})")
            for k, v in new.items():
                r[k] = v
            n += 1
            continue
        neg = NO_SYSTEM.get(r["lau_id"])
        if neg and r["status"] == "no source found":
            name, sheet, quote = neg
            r["status"] = "no source found"
            r["found_category"] = r["confidence"] = ""
            r["evidence"] = (
                f"The county water master plan's sheet for {name} (§{sheet}) records that the "
                f"commune has no water system (source text: \"{quote}\") and names no intake "
                f"of its own.")
            r["source_name"] = NAME
            r["source_url"] = URL
            r["year"] = YEAR
            r["notes"] = (
                f"documented negative: §{sheet} of the county water master plan (data year 2012) "
                "has no capture for this commune, and the 2025 ACET study covers only the 53 UATs of "
                "the operator's area. No later source read here names a source.")
            n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", n)


if __name__ == "__main__":
    main()
