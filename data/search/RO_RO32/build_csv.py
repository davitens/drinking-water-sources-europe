#!/usr/bin/env python3
"""Build data/search/RO_RO32.csv (București-Ilfov) from the researched rows below.

    python data/search/RO_RO32/build_csv.py

Population comes from data/search/RO_RO32/municipalities.csv (GISCO LAU 2021,
POP_2021). Evidence strings quote the source in translation, with the original
Romanian wording in brackets.
"""
import csv
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[0]
OUT = BASE / "RO_RO32.csv"

DSPB25 = ("Direcția de Sănătate Publică a Municipiului București, raport privind calitatea apei potabile 2025",
          "https://www.dspb.ro/pdf/sanatate-publica/monitorizare-calitate-apa/Raport%20calitate%20apa%20potabila%202025.pdf", "2025")
DSPIF22 = ("Direcția de Sănătate Publică Ilfov, raport județean privind calitatea apei potabile 2022",
           "https://dspilfov.ro/assets/site/compartimente/evaluarea-factorilor-de-risc/raportcalitateapa2022.pdf", "2022")
SF18 = ("Apă-Canal Ilfov / ADIA Ilfov, proiect regional de apă și apă uzată, studiu de fezabilitate, vol. I cap. 1",
        "https://primaria-clinceni.ro/wp-content/uploads/2018/08/01.SF_V1_Cap.1_Rev.09.pdf", "2018")
RIM16 = ("Apă-Canal Ilfov, proiect regional de apă și apă uzată, raport privind impactul asupra mediului",
         "https://anmap.gov.ro/documents/22999/18551586/RIM_AC%20Ilfov_APM%20Ilfov.pdf", "2016")
APAVOL23 = ("Euro Apavol, proiect regional Ilfov–Giurgiu–Ialomița, prezentare studiu de fezabilitate",
            "https://apavol.ro/wp-content/uploads/2023/08/Prezentare-Seminar-Studiu-Fezabilitate-8.08.2023.pdf", "2023")
APAVOL22 = ("Euro Apavol, studiu de evaluare adecvată pentru proiectul regional de apă și apă uzată",
            "https://apavol.ro/wp-content/uploads/2022/09/STUDIU-DE-EVALUARE.pdf", "2022")
DOMNESTI = ("ADIA Ilfov, „Apă potabilă de calitate, la Domnești”",
            "https://www.adiailfov.ro/apa-potabila-de-calitate-la-domnesti/", "undated")
STEF = ("Comuna Ștefăneștii de Jos, notă conceptuală și temă de proiectare",
        "https://primariastefanesti.ro/wp-content/uploads/2026/04/N.C.-T.P.pdf", "2026")
VIDRA = ("Primăria Vidra, memoriu de prezentare pentru extinderea sistemului de alimentare cu apă",
         "https://djmif.anmap.gov.ro/wp-content/uploads/sites/43/2026/02/Memoriu-de-prezentare-Vidra-final_dec-2025.pdf", "2025")
DASCALU = ("Jurnalul de Ilfov, „Investițiile continuă la Dascălu”",
           "https://jurnaluldeilfov.ro/investitiile-continua-la-dascalu-aproape-800-de-gospodarii-vor-beneficia-de-apa-potabila-de-calitate-si-retea-de-canalizare/", "2023")
COPACENI = ("Primăria Copăceni, „Lucrări de execuție puț forat pentru apă”",
            "https://primariacopaceniilfov.ro/2024/06/lucrari-de-executie-put-forat-pentru-apa/", "2024")
SNAGOV = ("Apă-Canal Ilfov, proiectul de dezvoltare a infrastructurii în aglomerarea Snagov, contractul IF-CL-01",
          "https://pdd-snagov.acilfov.ro/contracte/if-cl-01/", "undated")
CHIAJNA = ("Primăria Chiajna, HCL 65/2025, anexa cu bilanțul apei al operatorului Veolia România Soluții Integrate (2024)",
           "https://hotarari.ro/chiajna/hcl-65-2025", "2025")
NUCI = ("Comuna Nuci, strategia de dezvoltare locală 2023-2028 (HCL 67/2023)",
        "https://primarianuciilfov.ro/storage/formidable/77/HCL-NR.-67.pdf", "2023")
DRAGOMIRESTI = ("Jurnalul de Ilfov, „Comuna Dragomirești Vale, campioană la Apă și Canal”",
                "https://jurnaluldeilfov.ro/comuna-dragomiresti-vale-campioana-la-apa-si-canal/", "2016")
CORBEANCA = ("DSP Ilfov, plan de management al riscului — sistemul de alimentare cu apă Corbeanca",
             "https://dspilfov.ro/assets/site/compartimente/evaluarea-factorilor-de-risc/plan_siguranta_apa_corbeanca_2023.pdf", "2023")

# (lau_id, found_category, confidence, evidence, (source_name, url, year), notes)
ROWS = [
    ("179132", "Surface water", "high",
     "The capital's public-health directorate reports that all six large supply zones are surface water, "
     "fed from the Dâmbovița and Argeș rivers (source text: „Sursa de apă ZAP mari: 100% de suprafață”; "
     "„Sursa de apa: suprafață - râurile Dâmbovița și Argeș”). Together they supply 1,879,831 people.",
     DSPB25,
     "10 supply zones (6 large, 4 small); 24 public fountains and 3 springs exist but are not the public supply. "
     "The former well fields (Bragadiru, Arcuda, Ulmi; 862 boreholes) are in conservation."),
    ("179551", "Surface water", "medium",
     "The county public-health report lists two supply zones in Voluntari: one on deep boreholes (11 wells, 14,261 "
     "people) and one on the Argeș river (25,401 people), so the surface-water zone serves about 64% of the "
     "supplied population (source text: „ZAP 10 ... VOLUNTARI 1 ... categorie: profunzime ... (11 Foraje)”; "
     "„ZAP 11 ... VOLUNTARI 2 ... categorie: suprafață ... (Râul Argeș)”).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022; surface zone 25,401 of 39,662 supplied (64%), majority rule. "
     "The two zones are separate networks."),
    ("179533", "Mixed", "medium",
     "The county public-health report classifies the town's supply zone as mixed, fed from the Argeș river and "
     "14 boreholes (source text: „ZAP 2 ... POPEȘTI-LEORDENI ... SURSA DE APA: categorie: mixtă; Numele sursei "
     "(Râul Argeș și 14 Foraje)”). The 2023 water-safety plan describes 16 wells plus 8 connections to the "
     "Bucharest network.",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022; the register's own category is „mixtă” and it gives no shares, "
     "so Mixed follows the source's classification rather than a computed majority."),
    ("179249", "Surface water", "medium",
     "Veolia's 2024 water balance for Chiajna, annexed to local decision 65/2025, describes two metered supply "
     "points and states that their source is the Apa Nova Bucharest network (source text: „Sursa fiind rețeaua "
     "Apa Nova București”).",
     CHIAJNA,
     "The commune has no wells of its own; before 2022 more than 90% of homes used private wells. Apa Nova's "
     "water is surface water from the Argeș and Dâmbovița."),
    ("179515", "Groundwater", "high",
     "The county public-health report gives the town's supply zone as deep groundwater from 8 boreholes "
     "(source text: „ZAP 3 ... PANTELIMON ... SURSA DE APA: categorie: profunzime; Numele sursei (8 Foraje)”).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022. A Bucharest-network interconnection is listed for the system in "
     "the 2016/2018 regional project, but the 2022 register records the zone as groundwater only."),
    ("179221", "Groundwater", "high",
     "The county public-health report gives the town's supply zone as deep groundwater from 8 boreholes "
     "(source text: „ZAP 8 ... NUME: BRAGADIRU ... categorie: profunzime; Numele sursei (8 Foraje)”).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022."),
    ("100576", "Groundwater", "high",
     "The county public-health report gives Buftea's supply zone as deep groundwater from 39 boreholes "
     "(source text: „ZAP 1: NUME: BUFTEA ... SURSA DE APA: categorie: profunzime; Numele sursei (39 Foraje)”).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022."),
    ("179481", "Mixed", "medium",
     "The county public-health report classifies Otopeni's supply zone as mixed, fed from the Argeș river and "
     "13 boreholes (source text: „ZAP 4 ... OTOPENI ... SURSA DE APA: categorie: mixtă; Numele sursei "
     "(Râul Argeș și 13 Foraje)”). The 2023 water-safety plan describes a 13-well capture front plus an "
     "adduction from the Bucharest system (Apa Nova).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022; the register's own category is „mixtă” and it gives no shares."),
    ("179285", "Mixed", "medium",
     "The county public-health report classifies Chitila's supply zone as mixed, fed from the Argeș river and "
     "18 boreholes (source text: „SURSA DE APA: categorie: mixtă; Numele sursei (Râul Argeș și 18 Foraje)”). "
     "The 2023 water-safety plan describes four 220–225 m wells plus a DN400 connection to Apa Nova for reserve "
     "and topping up.",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022; the register's own category is „mixtă” and it gives no shares. "
     "Borehole count differs between the 2022 register (18) and the 2023 plan (4)."),
    ("179409", "Groundwater", "high",
     "The county public-health report gives the town's supply zone as deep groundwater from 8 boreholes "
     "(source text: „ZAP 5 ... NUME: MAGURELE ... categorie: profunzime; Numele sursei (8 Foraje)”).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022."),
    ("179310", "Surface water", "high",
     "The county public-health report gives Dobroești's supply zone as surface water from the Argeș river "
     "(source text: „ZAP 9: NUME: DOBROESTI ... SURSA DE APA: categorie: suprafață; Numele sursei (Râul Argeș)”).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022."),
    ("101742", "Groundwater", "medium",
     "The Ilfov regional water project puts the Cernica supply system among those with their own deep "
     "groundwater source (source text: „Sisteme zonale de alimentare cu apa cu sursa proprie ... sursa subterana "
     "(foraje de adancime) ... Cernica”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study, not a Cernica-specific "
     "measurement."),
    ("179383", "Surface water", "low",
     "The 2023 regional project takes treated water for 1 Decembrie from the Jilava water works, which is fed "
     "from the Bucharest network (source text: „Realizarea unei conducte de aducțiune apa tratata din Gospodaria "
     "de apa Jilava la GA 1Decembrie”; the 1 Decembrie system's source is „Regionala, branșare la rețeaua de "
     "distribuție a Municipiului Bucuresti”).",
     APAVOL23,
     "In 2016 Jilava had a distribution network without its own source; the treated-water main from the Jilava "
     "works implies Bucharest (surface) water. Not confirmed by a Jilava-specific statement."),
    ("102570", "Groundwater", "high",
     "The county water association reports that Domnești's treatment plant draws on five deep boreholes "
     "(source text: „Apa este extrasă din 5 foraje subterane, cu o adâncime de 180 m”).",
     DOMNESTI,
     "Locality-specific statement by the Apă-Canal Ilfov operations manager."),
    ("105419", "Groundwater", "high",
     "The commune's 2026 design brief states that the public supply is captured underground through six "
     "boreholes (source text: „Captarea se face din subteran prin intermediul a 6 foraje”).",
     STEF,
     "Boreholes 220–250 m deep (Frătești aquifer). The regional project plans a Bucharest-network adduction for "
     "the Voluntari–Ștefănești–Dascălu system, not yet the commune's source."),
    ("101298", "Groundwater", "medium",
     "The Ilfov regional water project lists the Brănești system among the 17 systems supplied from their own "
     "deep boreholes (source text: „un numar de 17 sisteme de alimentare cu apa beneficiaza de surse locale "
     "subterane: Branesti, Cernica ...”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("100969", "Groundwater", "medium",
     "The Ilfov regional water project lists the Balotești system among the 17 systems supplied from their own "
     "deep boreholes (source text: „17 sisteme ... surse locale subterane: ... Balotesti, Tunari ...”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("179463", "Groundwater", "high",
     "The county public-health report gives Mogoșoaia's supply zone as deep groundwater from 8 boreholes "
     "(source text: „ZAP 12: NUME: MOGOSOAIA ... categorie: profunzime; Numele sursei (8 Foraje)”).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022."),
    ("102160", "Groundwater", "low",
     "The county water-safety plan for the Corbeanca system refers to the borehole as the raw-water source, "
     "with wellhead protection and the instruction to stop the borehole on contamination (source text: "
     "„Asigurarea igienizării perimetrului de protecție sanitară și în camera puțului”; „Oprirea forajului”).",
     CORBEANCA,
     "The plan describes a well field but does not name the aquifer or the number of wells; category read from "
     "the wellhead/borehole wording."),
    ("105936", "Groundwater", "high",
     "The environmental documentation for Vidra's water project states that the raw water comes from underground "
     "through four boreholes (source text: „sursa de alimentare cu apa bruta din subteran, prin intermediul a "
     "patru foraje F1 cu H = 77 m si F2-4 cu H = 85 m”).",
     VIDRA,
     "System operated by Apă-Canal Ilfov; the four wells also appear in the operator's well inventory."),
    ("101145", "Groundwater", "low",
     "The regional project's environmental assessment describes Berceni's existing source as an underground "
     "capture front of two boreholes and plans a connection to the Bucharest network (source text: „Sursa de apă "
     "brută: front de captare apă brută subterană Berceni, 2 foraje”; „Apa va fi furnizata din reteaua de "
     "distributie a municipiului Bucuresti”).",
     APAVOL22,
     "The 2023 study gives the system's source as the Bucharest network; whether that connection is in service is "
     "not confirmed, so the existing boreholes are used for the category."),
    ("102543", "Groundwater", "high",
     "The county public-health report gives 1 Decembrie's supply zone as deep groundwater from 7 boreholes "
     "(source text: „ZAP 7. NUME: 1 DECEMBRIE ... categorie: profunzime; Numele sursei (7 Foraje)”).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022. A treated-water main from the Jilava works (Bucharest network) was "
     "under construction in 2023, so the commune may now be partly or wholly surface-water fed."),
    ("179347", "Surface water", "high",
     "The county public-health report lists Glina among the small supply zones with a surface source, the Argeș "
     "river (source text: „Listare ZAPm cu sursa de potabilizare sursă de apă de suprafață: Nume ZAPm: GLINA; "
     "nume sursa (Râul Argeș)”).",
     DSPIF22,
     "region-wide: DSP Ilfov ZAP register 2022; Glina is the only small zone in the county recorded with a surface "
     "source."),
    ("100834", "Groundwater", "medium",
     "The regional project lists the Afumați system among those with their own borehole source, with new wells "
     "planned to 2045 (source text: „Sisteme de alimentare cu apa cu sursa proprie (foraje): ... Afumati ..."
     " pentru a satisface necesarul sursei de apă pentru sistemului Afumați, la etapa anului 2045”).",
     RIM16,
     "utility-level: system-level statement from the regional project."),
    ("105160", "Groundwater", "low",
     "The Snagov water-project contract covers the rehabilitation and extension of the capture facilities and "
     "the drilling of new deep boreholes for the Snagov agglomeration (source text: „realizarea unor noi foraje "
     "de mare adâncime”).",
     SNAGOV,
     "utility-level: the page describes the works on the existing well-based system; it does not state the "
     "number of wells or the aquifer."),
    ("102035", "Groundwater", "medium",
     "The Ilfov regional water project lists the Clinceni system among the 17 systems supplied from their own "
     "deep boreholes (source text: „17 sisteme ... surse locale subterane: ... Clinceni ...”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("105570", "Groundwater", "medium",
     "The Ilfov regional water project lists the Tunari system among the 17 systems supplied from their own deep "
     "boreholes (source text: „17 sisteme ... surse locale subterane: ... Balotesti, Tunari ...”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("104546", "Groundwater", "medium",
     "The Ilfov regional water project describes the Periș system as supplied by a groundwater source made up "
     "of eight boreholes (source text: „Sistemul de alimentare cu apa Peris ... Sursa subterana - constituita din "
     "8 foraje – fara deficiente”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("103513", "Groundwater", "medium",
     "The feasibility study describes the Gruiu system as supplied by five wells, with three more proposed "
     "(source text: „Sistemul de alimentare cu apa Gruiu ... sursa subterana, constituita din 5 foraje”; "
     "„Extinderea sursei subterane prin execuția a 3 foraje noi”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("104243", "Groundwater", "medium",
     "The Ilfov regional water project lists the Moara Vlăsiei system among the 17 systems supplied from their "
     "own deep boreholes (source text: „17 sisteme ... surse locale subterane: ... Moara Vlasiei, Gradistea ...”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("102213", "Groundwater", "medium",
     "The Ilfov regional water project lists the Cornetu system among the 17 systems supplied from their own deep "
     "boreholes (source text: „17 sisteme ... surse locale subterane: ... Cornetu, Ciorogarla, Domnesti ...”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("101957", "Groundwater", "medium",
     "The Ilfov regional water project lists the Ciorogârla system among the 17 systems supplied from their own "
     "deep boreholes (source text: „17 sisteme ... surse locale subterane: ... Cornetu, Ciorogarla, Domnesti ...”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("102605", "Groundwater", "medium",
     "The commune's mayor reports that the centralised supply was built on four deep wells (source text: „au fost "
     "forate 4 puțuri de mare adâncime”).",
     DRAGOMIRESTI,
     "Local news quoting the mayor; the four wells also appear in the operator's well inventory."),
    ("103130", "Groundwater", "medium",
     "The regional project lists the Găneasa system among those with their own borehole source for the villages "
     "Găneasa, Moara Domnească and Cozieni (source text: „Sisteme de alimentare cu apa cu sursa proprie (foraje): "
     "... Ganeasa, va deservi localitatile Ganeasa, Moara Domneasca si Cozieni”).",
     RIM16,
     "utility-level: system-level statement from the regional project."),
    ("101902", "Groundwater", "medium",
     "The Ilfov regional water project lists the Ciolpani system among the 17 systems supplied from their own "
     "deep boreholes, with two existing and four new wells (source text: „Reabilitare sursă subterana existentă "
     "(2 foraje) ... Extinderea sursei subterane prin execuția a 4 foraje noi”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("104582", "Groundwater", "medium",
     "The regional project lists the Petrăchioaia system among those with their own borehole source for "
     "Petrăchioaia, Surlari, Vânători and Măineasca (source text: „Sisteme de alimentare cu apa cu sursa proprie "
     "(foraje): ... Petrachioaia, va deservi localitatile Perachioaia, Surlari, Vanatori, Maineasca”).",
     RIM16,
     "utility-level: system-level statement from the regional project. In 2018 the commune still had connected "
     "households without a working source."),
    ("103443", "Groundwater", "medium",
     "The Ilfov regional water project lists the Grădiștea system among the 17 systems supplied from their own "
     "deep boreholes (source text: „17 sisteme ... surse locale subterane: ... Moara Vlasiei, Gradistea ...”).",
     SF18,
     "utility-level: system-level statement from the operator's feasibility study."),
    ("102473", "Groundwater", "high",
     "The newspaper report on the commune's new water works states that the water house is formed of two deep "
     "wells, at 100 m and 150 m (source text: „gospodăria de apă, formată din două puțuri de mare adâncime, unul "
     "la 100 metri adâncime, iar cel de-al doilea la 150 de metri adâncime”).",
     DASCALU,
     "Villages Dascălu and Gagu; the works were finished in 2023."),
    ("179588", "Groundwater", "medium",
     "The commune's page on the water works states that the centralised supply is made up of three "
     "hydrogeological boreholes, with a fourth deep borehole planned (source text: „Comuna Copaceni dispune de un "
     "sistem centralizat de alimentare cu apa a gospodariilor constituita din 3 foraje hidrogeologice”).",
     COPACENI,
     "The 2023 regional project also plans a partial feed from the Bucharest network through the 1 Decembrie "
     "system."),
    ("104421", "Groundwater", "medium",
     "The commune's development strategy states that there is no centralised water supply and that drinking "
     "water comes from traditional wells (source text: „In prezent in comuna Nuci nu exista un sistem centralizat "
     "de alimentare cu apa. Aprovizionarea cu apa potabila se face din fantani clasice”).",
     NUCI,
     "Household wells, not a public network: the category describes the drinking-water source actually used. A "
     "centralised system is planned by 2028."),
    ("102525", "Groundwater", "medium",
     "The 2023 feasibility study gives the Dărăști system a local groundwater capture front as its source "
     "(source text: „ZO.01- 1.4: Sistem de alimentare cu apa Darasti ... Sursa de apa: Locala, front de captare "
     "apa subterana”).",
     APAVOL23,
     "utility-level: system-level statement from the regional project."),
]

m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
pop = dict(zip(m["LAU_ID"], m["POP_2021"]))
name = dict(zip(m["LAU_ID"], m["LAU_NAME"]))

header = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
          "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]

with OUT.open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(header)
    for lau_id, cat, conf, ev, (sname, url, year), notes in ROWS:
        w.writerow(["RO", lau_id, name[lau_id], int(pop[lau_id]), "", "", cat, conf, ev, sname, url, year,
                    "found", notes])
    missing = [i for i in m["LAU_ID"] if i not in {r[0] for r in ROWS}]
    for lau_id in missing:
        w.writerow(["RO", lau_id, name[lau_id], int(pop[lau_id]), "", "", "", "", "", "", "", "",
                    "no source found", "not searched (time box)"])

print(f"wrote {OUT}: {len(ROWS)} found, {len(missing)} not searched (of {len(m)})")
