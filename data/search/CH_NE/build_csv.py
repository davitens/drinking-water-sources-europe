#!/usr/bin/env python3
"""Write data/search/CH_NE.csv (Canton de Neuchâtel, one row per LAU 2021 unit).

Every value was read on the page/PDF named in `source_url` (opened by hand on 2026-12-10); the quotes
are the source's own words, translated where useful, with the original wording in brackets when it is
short. The reading rules are those of BRIEF.md / CONTRIBUTING.md:

* spring water and wells/boreholes count as Groundwater; lake and river water as Surface water;
* a kind above 50 % wins, "principalement / majoritairement / en moyenne N %" counts as a majority;
* a standby or emergency supply does not count (SIVAMO and CEN describe themselves as "eau d'appoint
  et de secours");
* a supplier's statement applies only to the communes it is shown to serve ("utility-level").

Population is GISCO LAU 2021 POP_2021 (data/search/CH_NE/municipalities.csv).
"""
import csv
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "CH_NE.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
        "notes", "water_body", "water_body_lat", "water_body_lon"]

VITEOS = "Viteos SA — « Qualité de votre eau potable », fiche info 2025"
ELI10 = "Eli10 SA — « Qualité de votre eau potable », fiche info 2025 (Boudry, Cressier, Le Landeron, Milvignes, St-Blaise)"
GRBER = "Commune de La Grande Béroche — Eau, fiches « Qualité de l'eau » 2025 des six villages"
LANDERON = "Commune du Landeron — Eau (origine de l'eau)"
CORTAILLOD = "Commune de Cortaillod — Rapport du Conseil général du 22.06.2023 (captages des Auges et de la Chevalière)"
ROCHEFORT = "Commune de Rochefort — Réseau d'eau potable, résumé des analyses 2025"
PONTS = "Commune des Ponts-de-Martel — Eau (provenance)"
BROT = "Commune de Brot-Plamboz — Fiche info qualité de l'eau potable 2025"
CAF = "Commune de La Côte-aux-Fées — Devoir d'information réseau d'eau potable 2023"
MILVIGNES_PGA = "Commune de Milvignes — Plan général d'approvisionnement en eau potable (PGA), rapport technique 27.05.2020"
VDT = "Commune de Val-de-Travers — Plan général d'approvisionnement en eau (PGA)"
NEO = "Ville de Neuchâtel — Rapport du Conseil communal au Conseil général 23-015 (28.06.2023), domaine de l'eau"
SAGNE = "Commune de La Sagne — Eau (provenance)"

V = "https://www.viteos.ch/wp-content/uploads/2026/03/"
E = "https://eli10.ch/wp-content/uploads/2026/02/"

ROWS = [
    # ---------------------------------------------------------------- Montagnes
    dict(lau_id="CH6421", municipality="La Chaux-de-Fonds", status="found", cat="Groundwater", conf="high",
         year="2025", source=VITEOS, url=V + "O_Qualite_2025_CdF.pdf",
         evidence="The supplier's annual water sheet: the town's water comes from \"Captages dans les Gorges de "
                  "l'Areuse (88% de l’approvisionnement)\" (catchments in the Areuse gorges, 88% of the supply) and "
                  "from \"SIVAMO (en moyenne 12% en 2025)\" (the intercommunal reserve network, 12% on average in "
                  "2025). The gorges intakes are spring catchments — the treatment plant \"centralise les eaux des "
                  "captages situés sur la rive gauche de l'Areuse\" — so 88% is groundwater and about 8% is lake water.",
         notes="SIVAMO's own trinkwasser.ch reading is spring 34% / lake 66%, so the 12% it supplies is mostly lake "
               "water; spring water stays far above 50%. 37'844 people supplied in 2025 (figure of the sheet)."),
    dict(lau_id="CH6458", municipality="Neuchâtel", status="found", cat="Groundwater", conf="high", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_Ne.pdf",
         evidence="The supplier's annual sheet for Neuchâtel, Peseux, Corcelles-Cormondrèche and Valangin: "
                  "\"Neuchâtel : Eau des captages dans les Gorges de l'Areuse (72% en moyenne annuelle) et du lac "
                  "(28%). Valangin: 100% captages propres.\" The Areuse-gorge intakes are spring catchments, so 72% "
                  "of the city's water is groundwater against 28% lake water.",
         notes="current_category/current_value_type repeat the existing data/places_ch_communes.csv value "
               "(trinkwasser.ch, spring 81% / lake 19% for 2024, recorded as Mixed); the row was not re-researched. "
               "The supplier's own 2025 sheet puts the Areuse springs at 72% and the lake at 28%, i.e. Groundwater. "
               "45'455 people supplied in 2025 on the four-commune network."),
    dict(lau_id="CH6487", municipality="Val-de-Ruz", status="found", cat="Groundwater", conf="high", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_VdR.pdf",
         evidence="\"Captages propres (75% de l’approvisionnement en 2025), Neuchâtel (13%) et SIVAMO (en moyenne "
                  "12%)\" — 75% from the commune's own spring catchments, 13% from Neuchâtel (72% Areuse springs, "
                  "28% lake) and 12% from the SIVAMO lake reserve.",
         notes="Lake share about 11% (13% × 28% + 12% × 66%); springs and wells above 80%. The separate "
               "'La Vue-des-Alpes' sheet of the same supplier states \"100% Sources de la Vue-des-Alpes, traitées et "
               "acheminées par Renan\" for that hamlet."),
    dict(lau_id="CH6512", municipality="Val-de-Travers", status="found", cat="Groundwater", conf="high", year="undated",
         source=VDT, url="https://www.val-de-travers.ch/page/plan-general-dapprovisionnement-en-eau-pga",
         evidence="The commune's PGA page on its water supply: \"Les neuf localités de la commune ainsi que le "
                  "secteur du Mont-de-Travers possèdent chacun leur propre système d'approvisionnement en eau. Onze "
                  "ressources, composées de quatre groupes de puits et de cinq groupes de sources alimentent treize "
                  "réservoirs\" — eleven resources made of four groups of wells and five groups of springs, i.e. "
                  "groundwater only.",
         notes="The page names no lake or river intake. The PGA (framework credit of CHF 20 million) was adopted by "
               "the Conseil général on 20.11.2023."),
    dict(lau_id="CH6436", municipality="Le Locle", status="found", cat="Groundwater", conf="high", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_LL.pdf",
         evidence="\"L'eau du Locle et des Brenets vient des captages exploités en propre et du SIVAMO. En moyenne "
                  "annuelle, l'eau du Locle a contribué pour 93% … de l'approvisionnement en 2025\" — 93% from the "
                  "town's own catchments and 7% from the SIVAMO lake reserve.",
         notes="The town's own intakes are springs and wells (trinkwasser.ch reading of 2024 for Le Locle: spring "
               "35%, ground 60%, bought in 5%)."),
    dict(lau_id="CH6431", municipality="Les Brenets", status="found", cat="Groundwater", conf="medium", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_LL.pdf",
         evidence="The same sheet, for the network of Le Locle and Les Brenets: \"L'eau du Locle et des Brenets "
                  "vient des captages exploités en propre et du SIVAMO. En moyenne annuelle, l'eau du Locle a "
                  "contribué pour 93% et celle des Brenets ont répondu pour 70% de l'approvisionnement en 2025\" — "
                  "Les Brenets covered 70% of its demand from its own catchments, the rest from the SIVAMO lake "
                  "reserve.",
         notes="Les Brenets is a separate LAU 2021 unit although it merged into Le Locle; the sheet treats its "
               "network separately. 30% SIVAMO water (66% lake) leaves groundwater above 70%. confidence medium: the "
               "sentence is condensed and gives no separate share for the village's intakes."),
    dict(lau_id="CH6432", municipality="La Brévine", status="found", cat="Groundwater", conf="medium", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_Sev.pdf",
         evidence="SEVAB's annual sheet (Vallée de la Brévine network, which Viteos runs): \"Secteur Brévine: Puits de "
                  "la Brévine, Porte-des-Chaux et le Locle … Approvisionnement moyen en 2025: 30% Puits de la "
                  "Brévine, 51% Porte-des-Chaux et 19% par Le Locle\" — two well fields and Le Locle's groundwater, "
                  "all groundwater.",
         notes="utility-level: the sheet covers the syndicate's whole network (1'421 people in 2025), not the village "
               "alone; La Brévine, La Chaux-du-Milieu and Le Cerneux-Péquignot founded SEVAB in 1987 with Les Bayards "
               "(now Val-de-Travers)."),
    dict(lau_id="CH6422", municipality="Les Planchettes", status="no source found", cat="", conf="", year="",
         source="", url="", evidence="",
         notes="No public water supply to type: the commune's president told RTN in July 2026 that \"le village n'est "
               "pas relié à un réseau d'eau courante\" (the village is not connected to a mains water network); "
               "households and farms live on private springs and cisterns. Source of the statement (not used as a "
               "value): https://www.rtn.ch/rtn/Actualite/Region/20260706-Les-Planchettes-ont-soif.html. Neither the "
               "commune's website nor the canton's pages name a municipal resource."),
    dict(lau_id="CH6423", municipality="La Sagne", status="needs check", cat="", conf="", year="undated",
         source=SAGNE, url="https://www.lasagne.ch/vie-quotidienne/services-industriels/eau/eau",
         evidence="\"Le réseau d'eau est propriété de la commune. Lorsque la commune manque d'eau, elle s'en procure "
                  "auprès de la Ville de La Chaux-de-Fonds. Cette eau provient de la centrale hydroélectrique des "
                  "Moyats\" — the commune owns its network and buys La Chaux-de-Fonds water (Areuse spring water, "
                  "plant at Les Moyats) when short, but names no resource of its own.",
         notes="The annual quality sheets linked on the same page (Qualite_eau_La_Sagne.pdf, "
               "Qualite_eau_Corbatiere_Marmoud.pdf) are image-only PDFs with no readable text, so the village's own "
               "resource could not be read. needs check because the type of its own source is unknown."),
    dict(lau_id="CH6433", municipality="Brot-Plamboz", status="found", cat="Groundwater", conf="high", year="2025",
         source=BROT, url="https://www.brot-plamboz.ch/fileadmin/SICO/Brot-Plamboz/user_upload/BP_Fiche_eau_2025.pdf",
         evidence="\"Provenance: Réseau de la ville de La Chaux-de-Fonds. Traitement: Chloration au chlore "
                  "électrolytique à l'usine des Moyats\" — the commune is supplied by La Chaux-de-Fonds' network, "
                  "whose water is spring water from the Areuse gorges chlorinated at the Moyats plant.",
         notes="297 consumers at 31.12.2024 (sheet). The kind is that of La Chaux-de-Fonds (88% Areuse springs, "
               "12% SIVAMO)."),
    dict(lau_id="CH6435", municipality="La Chaux-du-Milieu", status="found", cat="Groundwater", conf="low", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_Sev.pdf",
         evidence="SEVAB's annual sheet: \"Secteur Brévine: Puits de la Brévine, Porte-des-Chaux et le Locle. Secteur "
                  "Porte-des-Chaux: Puits de la Porte-des-Chaux et le Locle. Approvisionnement moyen en 2025: 30% "
                  "Puits de la Brévine, 51% Porte-des-Chaux et 19% par Le Locle\" — two well fields and Le Locle's "
                  "groundwater, all groundwater.",
         notes="utility-level: the syndicate's network serves the commune (founding member 1987) but the sheet gives "
               "no per-village sentence. 1'421 people supplied on the whole SEVAB network in 2025."),
    dict(lau_id="CH6434", municipality="Le Cerneux-Péquignot", status="found", cat="Groundwater", conf="low", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_Sev.pdf",
         evidence="SEVAB's annual sheet names only wells and Le Locle groundwater: \"Secteur Brévine: Puits de la "
                  "Brévine, Porte-des-Chaux et le Locle … Approvisionnement moyen en 2025: 30% Puits de la Brévine, "
                  "51% Porte-des-Chaux et 19% par Le Locle\"; the sheet's analysis of 18.02.2025 was taken at the "
                  "École du Cerneux-Péquignot.",
         notes="utility-level: the syndicate serves the commune (founding member 1987); the sample was taken in the "
               "village but no per-village share is given. 1'421 people supplied on the whole SEVAB network in 2025."),
    dict(lau_id="CH6511", municipality="Les Verrières", status="needs check", cat="", conf="", year="2023",
         source=CAF,
         url="https://www.lacote-aux-fees.ch/fileadmin/SICO/LaCote-aux-Fees/Service_des_eaux/DI_Cote_aux_Fees_2023.pdf",
         evidence="The SEMVER network's annual sheet (Mont-des-Verrières, run from the neighbouring commune of La "
                  "Côte-aux-Fées) reports \"En 2023, l'eau délivrée dans le réseau de La Côte-aux-Fées provenait en "
                  "intégralité des sources de l'Areuse via le SEMVER\" and that of its 14 samples \"4 au Mont des "
                  "Verrières\" were taken at Mont-des-Verrières, on Les Verrières territory — Areuse spring water. "
                  "The village's own communal network is described nowhere found.",
         notes="The village has its own communal network — RTN and Arcinfo reported a bacteriological alert on "
               "\"tout le réseau d'eau communal\" on 19.09.2025 — but neither the commune's website nor the canton's "
               "pages name its resource, so only the hamlet part (SEMVER, springs) is sourced. needs check rather "
               "than found."),
    dict(lau_id="CH6504", municipality="La Côte-aux-Fées", status="found", cat="Groundwater", conf="high", year="2023",
         source=CAF,
         url="https://www.lacote-aux-fees.ch/fileadmin/SICO/LaCote-aux-Fees/Service_des_eaux/DI_Cote_aux_Fees_2023.pdf",
         evidence="\"En 2023, l'eau délivrée dans le réseau de La Côte-aux-Fées provenait en intégralité des sources "
                  "de l'Areuse via le SEMVER\" — all the water came from the Areuse springs through the SEMVER "
                  "syndicate, and \"Les eaux des sources sont traitées par floculation et filtration sur filtre à "
                  "sable puis traitées aux UV\".",
         notes="SEMVER is the Mont-des-Verrières network, whose intake is the Areuse spring at St-Sulpice (the "
               "commune's own budget documents describe it). No lake or river water."),
    # ---------------------------------------------------------------- Littoral
    dict(lau_id="CH6416", municipality="Milvignes", status="found", cat="Groundwater", conf="high", year="2025",
         source=ELI10, url=E + "MS_Fiche_eau_2025_eli10.pdf",
         evidence="\"L'eau distribuée sur la commune de Milvignes provient d'une part de la nappe phréatique de la "
                  "plaine d'Areuse, d'autre part des sources des gorges de l'Areuse livré par l'aqueduc de la ville de "
                  "Neuchâtel ainsi que des sources des Bregots à Colombier\" — the Areuse-plain water table, the "
                  "Areuse-gorge springs and the Bregots springs, i.e. groundwater only.",
         notes="The commune's 2020 PGA describes the same works (intercommunal Areuse-plain pumping station shared "
               "with Boudry, source des Bregots, Areuse-gorge aqueduct): " + MILVIGNES_PGA + "."),
    dict(lau_id="CH6417", municipality="La Grande Béroche", status="found", cat="Groundwater", conf="high", year="2025",
         source=GRBER, url="https://www.lagrandeberoche.ch/vie-quotidienne/services-industriels/eau",
         evidence="The commune publishes one water sheet per village and every one names wells or springs: Bevaix "
                  "\"provient en intégralité du puits de Treytel foré dans les calcaires du Malm\"; Saint-Aubin-Sauges "
                  "\"est alimenté par l'eau pompée à 300 mètres de profondeur, au puits du Pontet\"; Montalchez by "
                  "\"l'eau du puits d'Onnens\" and \"en appoint l'eau des sources de Ste-Croix\".",
         notes="Six village sheets (Bevaix, Fresens, Gorgier, Montalchez, Saint-Aubin-Sauges, Vaumarcus-Vernéaz), "
               "e.g. https://eli10.ch/wp-content/uploads/2026/03/Eau-potable-Bevaix-2025-DI.pdf and https://www."
               "lagrandeberoche.ch/fileadmin/SICO/LaGrandeBeroche/Documents/Services_industriels/"
               "Eau_potable_Montalchez_2025_DI.pdf. The tracing test on the Nalière springs (April 2026) and the "
               "summer 2026 restrictions concern these same springs and water tables."),
    dict(lau_id="CH6404", municipality="Boudry", status="found", cat="Groundwater", conf="high", year="2025",
         source=ELI10, url=E + "BY_Fiche_eau_2025_eli10.pdf",
         evidence="\"Le réseau de Boudry est alimenté principalement par les sources communales de Treymont, de la "
                  "Brûlée et du Plan des Fosses située dans la montagne de Boudry. L'aqueduc de la ville de Neuchâtel "
                  "complète ces apports avec l'eau des sources des gorges de l'Areuse dans le réservoir de "
                  "Chambrelien. En cas de besoin l'eau de la nappe phréatique de la plaine d'Areuse, pompée à -13 m à "
                  "la station intercommunale, aliment Boudry\" — mainly its own springs, completed by Areuse-gorge "
                  "springs; the Areuse-plain wells are the standby.",
         notes="Boudry and Milvignes share the intercommunal Areuse-plain pumping station; every resource named is "
               "groundwater."),
    dict(lau_id="CH6412", municipality="Peseux", status="found", cat="Groundwater", conf="high", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_Ne.pdf",
         evidence="The sheet is issued for \"Neuchâtel, Peseux, Corcelles-Cormondrèche et Valangin\" and gives one "
                  "provenance for the Neuchâtel network: \"Eau des captages dans les Gorges de l'Areuse (72% en "
                  "moyenne annuelle) et du lac (28%)\". Peseux is supplied by that network.",
         notes="The four communes have been one city since 2021; the LAU 2021 list still separates them. 72% Areuse "
               "springs against 28% lake water."),
    dict(lau_id="CH6407", municipality="Corcelles-Cormondrèche", status="found", cat="Groundwater", conf="high",
         year="2025", source=VITEOS, url=V + "O_Qualite_2025_Ne.pdf",
         evidence="Same sheet, same network: \"Neuchâtel : Eau des captages dans les Gorges de l'Areuse (72% en "
                  "moyenne annuelle) et du lac (28%)\" for Neuchâtel, Peseux, Corcelles-Cormondrèche and Valangin.",
         notes="Part of the city of Neuchâtel since 2021; the LAU 2021 list still has it as a unit. 72% springs, "
               "28% lake."),
    dict(lau_id="CH6408", municipality="Cortaillod", status="found", cat="Groundwater", conf="high", year="2023",
         source=CORTAILLOD,
         url="https://www.cortaillod.ch/fileadmin/SICO/Cortaillod/Documents/Politique/Conseil_general/Seances_du_Conseil_general/2023/22.06.2023/2.Rapp_Credit-RenovationSourcesAugesChevaliere_20230620_jmp.pdf",
         evidence="\"L'alimentation en eau de la Commune est assurée d'une part par le captage de la Tertillière et "
                  "d'autre part par des sources situées dans la forêt de la Montagne de Boudry\" — the Tertillière "
                  "well in the water table (\"la nappe phréatique de La Tertillière\", about 80% of the population) "
                  "and springs in the Boudry mountain forest.",
         notes="The commune's 2022 pollution report calls La Tertillière \"la ressource principale en eau de la "
               "Commune\"; its revised master plan says the well \"alimente en eau potable le 80% de la population "
               "carcoise\". Springs and a well, all groundwater."),
    dict(lau_id="CH6454", municipality="Hauterive (NE)", status="found", cat="Groundwater", conf="high", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_LT.pdf",
         evidence="The Laténa sheet gives the provenance village by village: \"Hauterive – captages à Valangin et eau "
                  "de Neuchâtel.\" Both are groundwater — Valangin draws \"puits du Sorgereux : environ 80%\" and "
                  "\"sources des Huitains-du-Haut : environ 20%\", Neuchâtel 72% Areuse springs.",
         notes="Laténa (La Tène, St-Blaise, Hauterive, Enges) is one commune since 2025; the LAU 2021 list keeps the "
               "four villages as units. 11'743 people supplied on the Laténa network in 2025."),
    dict(lau_id="CH6461", municipality="La Tène", status="found", cat="Groundwater", conf="high", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_LT.pdf",
         evidence="\"La Tène - Sources du Vigner.\" — the village network is fed by the Vigner springs (Laténa sheet, "
                  "provenance village by village).",
         notes="Marin-Epagnier, Thielle and Wavre are the villages of La Tène (footnote of the same sheet)."),
    dict(lau_id="CH6459", municipality="Saint-Blaise", status="found", cat="Groundwater", conf="medium", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_LT.pdf",
         evidence="\"St-Blaise – Sources du Ruau, du Vigner et eau de la CEN.\" The Ruau and Vigner are springs; the "
                  "CEN (Communauté des eaux neuchâteloises) is the syndicate's reserve supply of Neuchâtel water, "
                  "\"lui-même alimenté par les sources de l'Areuse et du lac de Neuchâtel\".",
         notes="The lake share of the CEN is not quantified and the CEN was created \"afin de fournir de l'eau "
               "d'appoint et de secours\" (Le Landeron council report 2025), so it does not set the category; the "
               "village's own springs are the base supply. confidence medium for that reason."),
    dict(lau_id="CH6451", municipality="Cornaux", status="found", cat="Groundwater", conf="high", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_Cor.pdf",
         evidence="\"Eau des sources de la Prévôté.\" — the whole network is fed by the Prévôté springs.",
         notes=""),
    dict(lau_id="CH6453", municipality="Enges", status="found", cat="Groundwater", conf="high", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_LT.pdf",
         evidence="\"Enges – Puits des Breuils et captages du Rafour.\" — the Breuils well and the Rafour catchments, "
                  "both groundwater.",
         notes="Enges joined Laténa in 2025; the LAU 2021 list keeps it as a unit. The canton's report 24.016 names "
               "Enges among the communes with supply difficulties."),
    dict(lau_id="CH6456", municipality="Lignières", status="found", cat="Groundwater", conf="high", year="2025",
         source=VITEOS, url=V + "O_Qualite_2025_Lig.pdf",
         evidence="\"Eau des sources de Chemeneau et du puits de Fèves.\" — the Chemeneau springs and the Fèves well.",
         notes=""),
    dict(lau_id="CH6455", municipality="Le Landeron", status="found", cat="Groundwater", conf="medium", year="2025",
         source=ELI10, url=E + "LN_Fiche_eau_2025_eli10.pdf",
         evidence="\"Eaux provenant de la WAGROM, de la CEN ainsi que du TLN (Twann, Ligerz, Neuveville).\" The "
                  "commune's own page adds \"Les sources de la Baume … fournissent environ le 20% de la consommation "
                  "communale\", the CEN water comes \"des sources de l'Areuse et du lac de Neuchâtel\" and the WAGROM "
                  "network is kept up \"par des apports de sources et avec l'eau souterraine provenant des deux "
                  "stations de pompage\".",
         notes="Every named resource is spring or well water except the CEN, whose lake share is not quantified (it "
               "is the syndicate's reserve supply); the TLN delivers the Brunnmüli spring and the Prés de La Tour "
               "water table. confidence medium because no share is given. Commune page: "
               "https://www.landeron.ch/vie-quotidienne/services-industriels/eau"),
    dict(lau_id="CH6452", municipality="Cressier (NE)", status="found", cat="Groundwater", conf="high", year="2025",
         source=ELI10, url=E + "CR_Fiche_eau_2025_eli10.pdf",
         evidence="\"L'Est et l'ancien village sont desservis par les eaux des sources de l'Écluse. La partie Ouest … "
                  "est desservie par l'eau pompée dans une nappe au lieu-dit « Les Gouilles ». De plus, en cas de "
                  "nécessité, nous utilisons de l'eau d'appoint provenant de la CEN (Neuchâtel).\" — the Écluse "
                  "springs, a pumped water table at Les Gouilles, and the CEN only as backup.",
         notes="Springs and a well, both groundwater; the CEN is explicitly \"eau d'appoint\" (reserve)."),
    dict(lau_id="CH6413", municipality="Rochefort", status="found", cat="Groundwater", conf="high", year="2025",
         source=ROCHEFORT,
         url="https://www.rochefort.ch/index.php?eID=dumpFile&t=f&f=111795&token=d66835135a54634ffbc076b190233532305fb13f",
         evidence="\"Brot-Dessous, Fretereules et Champ-du-Moulin sont reliés au réservoir des Brayons qui est "
                  "alimenté par ses propres sources … Rochefort, Les Grattes et Chambrelien sont desservis par le "
                  "réservoir du Balizet qui est alimenté par trois groupes de sources … Un apport complémentaire "
                  "provient des sources des gorges de l'Areuse via le réservoir de Rochefort\" — own springs, three "
                  "groups of springs and the Areuse-gorge springs of the Neuchâtel aqueduct.",
         notes="All resources are springs; the commune is also a beneficiary of the city of Neuchâtel's aqueduct "
               "(Ville de Neuchâtel, Rapport 23-015). The 2025 summary is linked from https://www.rochefort.ch/"
               "vie-quotidienne/services-industriels/eau."),
    dict(lau_id="CH6437", municipality="Les Ponts-de-Martel", status="found", cat="Groundwater", conf="high",
         year="undated", source=PONTS,
         url="https://www.lesponts-de-martel.ch/vie-quotidienne/services-industriels/eau",
         evidence="\"Le réseau d'eau est propriété de la commune. L'eau provient de sources situées aux "
                  "Combes-Dernier. Lorsque la commune manque d'eau, elle s'en procure auprès de la Ville de La "
                  "Chaux-de-Fonds. Cette eau provient de la centrale hydroélectrique des Moyats\" — its own spring "
                  "catchments, completed by La Chaux-de-Fonds spring water.",
         notes="The Moyats plant \"centralise les eaux des captages situés sur la rive gauche de l'Areuse\" (La "
               "Chaux-de-Fonds council report 2023), so the bought water is spring water too."),
    dict(lau_id="CH6485", municipality="Valangin", status="found", cat="Groundwater", conf="high", year="2023",
         source=NEO,
         url="https://www.neuchatelville.ch/fileadmin/sites/ne_ville/fichiers/votre_commune/CG_NEO/CG_NEO_rapports_objets/23-015_Rapport_concernant_les_demandes_de_credit_d_investissement_pour_divers_projets_dans_le_domaine_de_l_eau_et_l_harmonisation_des_reglementations_sur_l_eau_et_l_assainissement.pdf",
         evidence="\"Valangin: puits du Sorgereux : environ 80% - sources des Huitains-du-Haut : environ 20%\" "
                  "(Rapport 23-015 of the Ville de Neuchâtel, which has run Valangin's water since the 2021 merger) "
                  "— a well and springs, all groundwater. The supplier's 2025 sheet confirms \"Valangin: 100% "
                  "captages propres\".",
         notes=""),
]


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    seen = [r["lau_id"] for r in ROWS]
    assert len(seen) == len(set(seen)), "duplicate lau_id in ROWS"
    missing = set(m["LAU_ID"]) - set(seen)
    extra = set(seen) - set(m["LAU_ID"])
    assert not missing, f"municipalities without a row: {sorted(missing)}"
    assert not extra, f"rows not in the municipality list: {sorted(extra)}"

    pop = dict(zip(m["LAU_ID"], m["POP_2021"]))
    out = []
    for lau in m["LAU_ID"]:
        r = next(x for x in ROWS if x["lau_id"] == lau)
        out.append({
            "country": "CH", "lau_id": lau, "municipality": r["municipality"],
            "population": int(pop[lau]),
            "current_category": "Mixed" if lau == "CH6458" else "",
            "current_value_type": "original" if lau == "CH6458" else "",
            "found_category": r["cat"], "confidence": r["conf"], "evidence": r["evidence"],
            "source_name": r["source"], "source_url": r["url"], "year": r["year"],
            "status": r["status"], "notes": r["notes"],
            "water_body": "", "water_body_lat": "", "water_body_lon": "",
        })
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    print(f"wrote {OUT} ({len(out)} rows)")


if __name__ == "__main__":
    main()
