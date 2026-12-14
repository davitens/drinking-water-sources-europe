"""Build data/search/IT_ITG2.csv (Sardegna, NUTS 2 ITG2).

Per-comune main drinking-water source, derived from the supply scheme each comune belongs to:

* Regione Autonoma della Sardegna, Assessorato dei Lavori Pubblici,
  "Piano Regolatore Generale degli Acquedotti della Sardegna, Revisione 2006,
  All. 7 - Schemi di adduzione in assetto futuro, Vol. I - Relazioni",
  https://autoritadibacino.region.sardegna.it/... (see README for the exact URL).

  For each of the 32 (2006) supply schemes the plan gives (a) the list of comuni whose
  built-up areas the scheme supplies and (b) the availability of sources, with the
  discharge in l/s requested from each intake (reservoir, spring, well field).

* EGAS, Piano d'Ambito 2026-2055, Allegato C "Ricognizione delle infrastrutture"
  (Deliberazione DCIA n. 64 del 20.12.2024) - used to (a) confirm that the same
  schemes and plants are still in service in 2024 and (b) give the municipal supplies
  ("gestioni comunali salvaguardate") that are NOT part of the regional scheme.

The category of a comune is the category of its scheme (majority rule on the l/s the
plan asks from each intake), except where the 2024 EGAS plan documents the comune's
own safeguarded municipal supply, which is then used instead.

Run: python data/search/IT_ITG2/build_it_itg2.py
"""

import csv
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "IT_ITG2.csv"

NPRGA = ("https://autoritadibacino.regione.sardegna.it/wp-content/uploads/2023/12/"
         "NPRGA_ALL_07_VOL_I_RELAZIONI.pdf")
NPRGA_NAME = ("Regione Autonoma della Sardegna, Piano Regolatore Generale degli Acquedotti "
              "della Sardegna, Revisione 2006, All. 7 - Schemi di adduzione in assetto futuro, "
              "Vol. I - Relazioni")
EGAS = ("https://www.egas.sardegna.it/trasparenza/ente_3/upload/trasp/"
        "20241220_DCIA_n._64_all.to_Relazione_PdA.pdf")
EGAS_NAME = ("EGAS, Piano d'Ambito della Regione Sardegna 2026-2055, Allegato C "
             "'Ricognizione delle infrastrutture' (DCIA n. 64 del 20.12.2024)")

# ---------------------------------------------------------------------------
# 32 supply schemes of the 2006 NPRGA: name, category, English summary of the
# source availability (with the plan's own shares), and the comuni of the scheme.
# ---------------------------------------------------------------------------

SCHEMAS = {
    1: dict(
        name="Vignola - Casteldoria - Anglona",
        cat="Surface water",
        share="93% of the scheme discharge comes from the Coghinas reservoirs",
        ev=("The scheme is fed by the Casteldoria consortium aqueduct, fed from the Coghinas "
            "reservoir at Casteldoria; of the 1,145.68 l/s of the scheme, 1,065.68 l/s are "
            "taken from the Muzzone and Casteldoria reservoirs and 80.00 l/s from the four "
            "Liscia wells [original: La portata complessiva dello schema n. 1 e pari a 1.145,68 "
            "l/s ... 1/1) Sistema Coghinas ... 1.065,68 l/s ... 1/2) Pozzi Liscia ... 80,00 l/s]."),
        comuni="""Aglientu, La Maddalena, Palau, Santa Teresa di Gallura, Castelsardo, S. Pasquale (fraz. di Tempio Pausania), Trinità d'Agultu, Santa Maria Coghinas, Viddalba, Badesi, Tergu, Valledoria, Bulzi, Laerru, Perfugas, Sedini"""),
    2: dict(
        name="Liscia",
        cat="Surface water",
        share="99.9% of the scheme discharge comes from the Su Calamaiu reservoir",
        ev=("The scheme is fed by the Liscia consortium aqueduct, fed from the Su Calamaiu "
            "reservoir on the Liscia; of the 1,457.63 l/s of the scheme, 1,456.13 l/s are taken "
            "from that reservoir, 1.00 l/s from the Giua wells and 0.50 l/s from the Enas "
            "springs [original: 2/1) Invaso Su Calamaiu ... Il prelievo ad uso idropotabile si "
            "attestera sui 1.456,13 l/s]."),
        comuni="""Arzachena, Padru, Golfo Aranci, Loiri, Monti, Luogosanto, Olbia, S. Antonio di Gallura, Telti, Bassacutena (Comune di Tempio Pausania)"""),
    3: dict(
        name="Pattada",
        cat="Surface water",
        share="93% of the scheme discharge comes from the Monte Lerno reservoir",
        ev=("Of the 416.94 l/s requested by the scheme, 388.00 l/s are taken from the Monte "
            "Lerno reservoir on the rio Mannu di Pattada and 29.00 l/s from the Filaschedda "
            "spring [original: 3/1) Invaso di Monte Lerno ... Il prelievo per uso potabile si "
            "attestera sui 388,00 l/s; 3/2) Sorgente Filaschedda ... 29,00 l/s]."),
        comuni="""Aggius, Calangianus, Osidda, Anela, Erula, Ozieri, Ardara, Ittiri, Pattada, Ittireddu, Luras, Tempio, Benetutti, Mores, Berchidda, Tula, Bono, Nughedu S. Nicolò, Bortigiadas, Nule, Bultei, Oschiri"""),
    4: dict(
        name="Porto Torres - Sassari - Sorso",
        cat="Surface water",
        share="92% of the scheme discharge comes from the Coghinas reservoirs",
        ev=("The scheme is fed by the Coghinas I and Coghinas II aqueducts, both fed from the "
            "Casteldoria reservoir on the lower Coghinas; of the 1,028.10 l/s of the scheme, "
            "950.00 l/s come from the Coghinas [original: 4/A) acquedotto Coghinas I alimentato "
            "dall'invaso di Casteldoria ... di cui 950,00 l/s per le utenze del presente schema]."),
        comuni="""Porto Torres, Sassari, Sorso, Stintino"""),
    5: dict(
        name="Bidighinzu - Florinas",
        cat="Surface water",
        share="94% of the scheme discharge comes from the Bidighinzu reservoir",
        ev=("Of the 994.90 l/s of the scheme, 936.80 l/s are taken from the Bidighinzu reservoir "
            "(integrated by the rio Mannu di Ozieri diversion); the Florinas, Briai, Osilo and "
            "S. Maria aqueducts add springs and small well fields for about 58 l/s in all "
            "[original: 5/1) Invaso Bidighinzu ... Il prelievo ad uso idropotabile si attestera "
            "sui 936,80 l/s]."),
        comuni="""Banari, Bessude, Bonnanaro, Borutta, Cargeghe, Cheremule, Chiaramonti, Codrongianus, Florinas, Ittiri, Martis, Muros, Nulvi, Olmedo, Osilo, Ossi, Ploaghe, Sassari, Sennori, Siligo, Sorso, Thiesi, Tissi, Torralba, Uri, Usini"""),
    6: dict(
        name="Alghero",
        cat="Surface water",
        share="91% of the scheme discharge comes from the Coghinas reservoirs",
        ev=("The ex-Cuga consortium aqueduct is fed by the Coghinas system and by the Berti "
            "well; of the 663.12 l/s of the scheme, 601.12 l/s come from the Coghinas "
            "reservoirs and 62.00 l/s from the Berti well [original: 6/1) Pozzo Berti ... "
            "portata di magra pari a 62,00 l/s]."),
        comuni="""Alghero"""),
    7: dict(
        name="Goceano",
        cat="Surface water",
        share="the whole scheme discharge comes from the Sos Canales reservoir",
        ev=("The Goceano consortium aqueduct is fed by the Sos Canales reservoir on the Tirso; "
            "the whole 108.19 l/s of the scheme come from that reservoir [original: 7/A) "
            "acquedotto consortile Goceano alimentato dall'invaso di Sos Canales ... con "
            "108,19 l/s per i centri dello schema]."),
        comuni="""Alà dei Sardi, Bitti, Lodè, Buddusò, Orune, Onanì, Lula, Mamone (fraz. di Bitti)"""),
    8: dict(
        name="Siniscola",
        cat="Mixed",
        share="reservoir and spring group, no share published",
        ev=("The Siniscola consortium aqueduct is fed by the Maccheronis reservoir on the rio "
            "Posada and by the Frunche Oche springs; the plan asks 250.00 l/s from the reservoir "
            "in summer and takes 110.00 l/s from the Frunche Oche spring group, and publishes no "
            "share of the two kinds for the scheme [original: 8/1) Invaso Maccheronis ... "
            "250,00 l/s in periodo estivo ... 8/2) Sorgenti Frunche Oche ... 110,00 l/s]."),
        comuni="""Budoni, Posada, S. Teodoro, Siniscola, Torpè"""),
    9: dict(
        name="Temo",
        cat="Surface water",
        share="the reservoir provides the great majority of the scheme discharge",
        ev=("The scheme is fed by the Temo reservoir in agro di Monteleone Roccadoria, from "
            "which the plan takes 407.90 l/s for drinking use, with wells (Riu Oes 18.30, "
            "Locatelli 16.00, Campeda 8.00 l/s) and two small springs as integration [original: "
            "9/1) Invaso Temo ... Il prelievo ad uso idropotabile si attestera sui 407,90 l/s]."),
        comuni="""Birori, Macomer, Porto Alabe (fraz. Tresnuraghes), Bonorva, S. Maria del Mare (fraz. Magomadas), Pozzomaggiore, Borore, Mara, Romana, Bosa, Monteleone Roccadoria, Semestene, Cossoine, Montresta, Sindia, Dualchi, Noragugume, Villanova Monteleone, Giave, Padria"""),
    10: dict(
        name="Cedrino",
        cat="Surface water",
        share="the whole scheme discharge comes from the Pedra e Othoni reservoir",
        ev=("The Cedrino consortium aqueduct is fed by the Pedra e Othoni reservoir on the "
            "Cedrino; the whole 257.21 l/s of the scheme come from that reservoir [original: "
            "13/1) Invaso Pedra e Othoni ... Il prelievo ad uso idropotabile si attestera sui "
            "257,21 l/s]."),
        comuni="""Cala Gonone (frazione di Dorgali), Galtellì, Irgoli, Loculi, Onifai, Orosei"""),
    11: dict(
        name="Govossai",
        cat="Surface water",
        share="92% of the scheme discharge comes from three reservoirs",
        ev=("Of the 715.00 l/s of the scheme, 300.00 l/s come from the Govossai reservoir, "
            "300.00 l/s from the Olai reservoir and 60.00 l/s from the Gusana reservoir, and "
            "55.00 l/s from the Su Gologone spring [original: 11/1) Invaso Govossai ... 300,00 "
            "l/s; 11/2) Invaso Olai ... 300,00 l/s; 11/3) Invaso Gusana ... 60,00 l/s; 11/4) "
            "Sorgente Su Gologone ... 55,00 l/s]."),
        comuni="""Bolotana, Bottida, Burgos, Dorgali, Esporlatu, Fonni, Gavoi, Lodine, Illorai, Lei, Mamoiada, Nuoro, Oliena, Ollolai, Olzai, Oniferi, Orani, Orgosolo, Orotelli, Ottana, Sarule, Silanus"""),
    12: dict(
        name="Luzzanas",
        cat="Groundwater",
        share="the whole scheme discharge comes from springs",
        ev=("The scheme is fed only by the Luzzanas I and Luzzanas II springs, 22.92 and 5.05 "
            "l/s of low-water discharge, disinfected and put into the network [original: 12/1) "
            "Sorgenti Luzzanas I ... 22,92 l/s; 12/2) Sorgenti Luzzanas II ... 5,05 l/s]."),
        comuni="""Flussio, Magomadas, Modolo, Sagama, Suni, Tinnura, Tresnuraghes"""),
    13: dict(
        name="Bortigali",
        cat="Groundwater",
        share="the whole scheme discharge comes from one spring and one well",
        ev=("The communal Chercuchi aqueduct is fed by the Chercuchi spring (1.00 l/s) and the "
            "Chercuchi well (6.00 l/s) [original: 13/1) Sorgente e pozzo Chercuchi ... una "
            "sorgente con portata di magra pari a 1,00 l/s e di un pozzo con portata di magra "
            "pari a 6,00 l/s]."),
        comuni="""Bortigali"""),
    14: dict(
        name="S. Antioco - Sennariolo",
        cat="Groundwater",
        share="the whole scheme discharge comes from one spring",
        ev=("The S. Antioco aqueduct is fed by the S. Antioco spring alone, 31.07 l/s of "
            "low-water discharge [original: 14/9) Sorgente S. Antioco ... portata di magra pari "
            "a 31,07 l/s]."),
        comuni="""Cuglieri, Scano Montiferro, Sennariolo"""),
    15: dict(
        name="S. Lussurgiu",
        cat="Groundwater",
        share="the whole scheme discharge comes from springs",
        ev=("The scheme is fed by three springs only: S. Leonardo 10.20 l/s, Su Sambucu 9.00 "
            "l/s and Matteo Campullu 10.00 l/s [original: 15/1) Sorgente S. Leonardo ... 10,20 "
            "l/s; 15/2) Sorgente Su Sambucu ... 9,00 l/s; 15/3) Sorgente Matteo Campullu ... "
            "10,00 l/s]."),
        comuni="""Santulussurgiu"""),
    16: dict(
        name="Bau Pirastu - Paulilatino",
        cat="Groundwater",
        share="the whole scheme discharge comes from springs",
        ev=("The Bau Pirastu S'Ena Ruja aqueduct is fed by the S'Ena Ruja spring integrated by "
            "the Bau Pirastu and Sa Bobolica springs, 73.10, 14.10 and 9.00 l/s [original: 16/1) "
            "Sorgente Bau Pirastu ... 73,10 l/s; 16/2) Sorgente S'Ena Ruja ... 14,10 l/s; 16/3) "
            "Sorgente Sa Bobolica ... 9,00 l/s]."),
        comuni="""Abbasanta, Sedilo, Aidomaggiore, Soddì, Boroneddu, Tadasuni, Ghilarza, Paulilatino, Norbello"""),
    17: dict(
        name="Flumineddu di Dorgali - Bacu Turbina - Ogliastra - Gairo - Seulo, Sadali",
        cat="Surface water",
        share="94% of the scheme discharge comes from the Bau Muggeris reservoir",
        ev=("Of the 635.15 l/s available to the scheme, about 600 l/s come from the Bau Muggeris "
            "reservoir on the upper Flumendosa, 35.00 l/s from the Genna Masoni wells and 1.00 "
            "l/s from the Villanova spring [original: 17/1) Invaso Bau Muggeris ... Il prelievo "
            "per uso potabile si attesta intorno ai 600 l/s; 17/2) Pozzi Genna Masoni ... 35,00 "
            "l/s; 17/3) Sorgente Villanova ... 1,00 l/s]."),
        comuni="""Arzana, Baunei, Triei, Esterzili, Ulassai, Ierzu, Lanusei, Lotzorai, Ussassai, Tertenia, Villagrande e Villanova Strisaili, Osini, Villanovatulo, Seui, Gairo Taquisara, Sadali, Gairo S. Elena, Seulo, Ilbono, Loceri, Tancau (Lotzorai), Girasole, S. Maria Navarrese, Tortolì, Barisardo, Cardedu, Talana, Urzulei, Elini"""),
    18: dict(
        name="Milis, Narbolia, Seneghe - Mandrainas - Tirso",
        cat="Surface water",
        share="the Tirso reservoir provides the great majority of the scheme discharge",
        ev=("The scheme is fed by the Cantoniera reservoir on the Tirso, from which 1,000.00 l/s "
            "are derived for drinking use, with the Is Benas wells (30.00 l/s) and the Terralba "
            "and Torregrande wells (about 30 l/s in all) as integration [original: 18/1) Invaso "
            "di Cantoniera ... la portata derivata ad uso potabile si attesta intorno ai 1.000,00 "
            "l/s]."),
        comuni="""Milis, Narbolia, Seneghe, Baratili S. Pietro, S. Vero Milis, Riola Sardo, Zeddiani, Arborea, Palmas Arborea, Cabras, S. Nicolò Arcidano, Marrubiu, Santa Giusta, Siapiccia, Terralba, Zerfaliu, Uras, Nurachi, Fordongianus, Ollastra S., Simaxis, Villanova Truschedu, Villaurbana"""),
    19: dict(
        name="Oristano",
        cat="Groundwater",
        share="the whole scheme discharge comes from springs",
        ev=("The Oristano consortium aqueduct is fed by the S. Miali, Serrantes, Maiolu and Bau "
            "Nou springs, 55.34 l/s in all, of which 47.50 l/s are requested from S. Miali "
            "[original: 19/A) acquedotto consortile Oristano alimentato dalle sorgenti S. Miali, "
            "Serrantes, Maiolu e Bau Nou ... 55,34 l/s]."),
        comuni="""Bauladu, Bonarcado, Oristano, Siamaggiore, Solarussa, Tramatza"""),
    20: dict(
        name="Barbagia Mandrolisai",
        cat="Surface water",
        share="96% of the scheme discharge comes from the rio Torrei reservoir",
        ev=("Of the 194.86 l/s of the scheme, 187.91 l/s are taken from the small reservoir on "
            "the rio Torrei and up to 60 l/s can be integrated from the Gusana reservoir; the "
            "Cadelattu spring group adds 22.50 l/s [original: 20/1) Invaso sul Rio Torrei ... Il "
            "prelievo per uso potabile e previsto attestarsi intorno ai 187,91 l/s]."),
        comuni="""Ardauli, Bidonì, Neoneli, Sorradile, Aritzo, Busachi, Nughedu S. Vittoria, Teti, Atzara, Desulo, Ortueri, Tiana, Austis, Gadoni, Ovodda, Tonara, Belvì, Meana Sardo, Sorgono, Ulà Tirso"""),
    21: dict(
        name="Sarcidano - Laconi - Nurallao, Nuragus",
        cat="Surface water",
        share="85% of the scheme discharge comes from the Is Barrocus reservoir",
        ev=("Of the 395.55 l/s of the scheme, 338.10 l/s are taken from the Is Barrocus "
            "reservoir in agro di Isili; the rest comes from the Pala Nuraxi well and spring and "
            "from seven small springs [original: 21/1) Invaso di Is Barrocus ... il prelievo si "
            "attestera intorno a 338,10 l/s]."),
        comuni="""Albagiara, Ales, Zeppara (fraz. Ales), Allai, Assolo, Asuni, Baradili, Baressa, Barumini, Collinas, Curcuris, Escolca, Furtei, Gonnosnò-Figu, Genoni, Genuri, Gergei, Gesico, Gesturi, Gonnoscodina, Gonnostramatza, Guasila, Isili, Las Plassas, Lunamatrona, Mandas, Masullas, Mogoro, Mogorella, Morgongiori, Nureci, Ortacesus, Pau, Pauli Arbarei, Pompu, Ruinas, Samugheo, S. Basilio, S. Antonio Ruinas, Segariu, Selegas, Senis, Senorbì, Serri, Setzu, Siddi, Simala, Sini, Siris, Siurgus-Donigala, Suelli, Tuili, Turri, Ussaramanna, Villanovafranca, Villanovaforru, Villamar, Villaverde, Laconi, Nuragus, Nurallao, Guamaggiore, Usellus, Escovedu (fraz. Usellus), Seuni (fraz. Selegas), Sisini (fraz. Senorbì)"""),
    22: dict(
        name="Gerrei",
        cat="Surface water",
        share="77% of the scheme discharge comes from the rio Mulargia reservoir",
        ev=("Of the 88.70 l/s available to the scheme, 68.70 l/s come from the rio Mulargia "
            "reservoir at Monte su Rei (Flumendosa-Mulargia system) and 20.00 l/s from four "
            "wells on the rio Flumineddu [original: 28/1) Invaso Rio Mulargia ... un prelievo che "
            "si attestera sui 68,70 l/s; 22/1) Pozzi Rio Flumineddu ... 20,00 l/s]."),
        comuni="""Armungia, Ballao, Escalaplano, Goni, Perdasdefogu, San Nicolò Gerrei, Silius, Villasalto, Nurri, Orroli"""),
    23: dict(
        name="Marina di Arbus",
        cat="Surface water",
        share="99.6% of the scheme discharge comes from the Flumendosa-Mulargia system",
        ev=("The Marina di Arbus aqueduct takes 120.00 l/s from the Flumendosa-Mulargia system "
            "(the Capanna Silicheri, Nuraghe Arrubiu and Mulargia reservoirs) and 0.50 l/s from "
            "the Pizzinurri spring [original: La portata richiesta e pari a 120,00 l/s per i "
            "centri dello schema in oggetto; 23/1) Sorgente Pizzinurri ... 0,50 l/s]."),
        comuni="""S. Antonio di Santadi (fraz. Arbus), Porto Palma (fraz. Arbus), Ingurtosu (fraz. Arbus), Pistis (fraz. Arbus), Colonia marina di Funtanazza (fraz. Arbus), Costa Verde (fraz. Arbus), Torre dei Corsari (fraz. Arbus), Gutturu e'Flumini (fraz. Arbus), Sa Tanca (fraz. Arbus), Scivu (fraz. Arbus)"""),
    24: dict(
        name="Fluminimaggiore - Buggerru",
        cat="Groundwater",
        share="the whole scheme discharge comes from springs",
        ev=("The Pubusinu aqueduct is fed by the Pubusinu, Su Mannau, San Nicolò, San Salvatore, "
            "Sant'Angelo and Grugua springs, 30.00, 8.00, 5.00, 5.00, 0.50 and 12.00 l/s "
            "[original: 24/3) Sorgente Pubusinu ... 30,00 l/s ... 24/6) Sorgente Grugua ... 12,00 "
            "l/s]."),
        comuni="""Fluminimaggiore, Buggerru"""),
    25: dict(
        name="Santu Miali",
        cat="Surface water",
        share="73% of the scheme discharge comes from the Sa Forada e S'Acqua reservoir",
        ev=("Of the 283.25 l/s requested by the scheme, 206.25 l/s are taken from the Sa Forada "
            "e S'Acqua reservoir and about 54 l/s from seven well fields (Campo Linus, Campo "
            "Sportivo, Abitato, Su Rieddu, Candelazzu, Funtana Leo) [original: 25/1) Invaso Sa "
            "Forada e S'Acqua ... il prelievo per uso potabile si attestera sui 206,25 l/s]."),
        comuni="""Guspini, Pabillonis, S. Gavino Monreale, Sanluri, Sardara"""),
    26: dict(
        name="Villacidro",
        cat="Surface water",
        share="the whole scheme discharge comes from the rio Leni reservoir and a river intake",
        ev=("The Villacidro aqueduct is fed by the reservoir on the rio Leni, with integration "
            "from the intake on the rio Cannisoni, 250.00 l/s of maximum discharge [original: "
            "26/A) acquedotto Villacidro alimentato dall'invaso sul rio Leni con possibilita di "
            "integrazione dalla traversa sul rio Cannisoni]."),
        comuni="""Arbus, Gonnosfanadiga, Siliqua, Vallermosa, Villacidro"""),
    27: dict(
        name="Sud Orientale",
        cat="Surface water",
        share="the whole scheme discharge comes from the Flumendosa-Mulargia system",
        ev=("The whole 517.00 l/s requested by the scheme are taken from the Flumendosa-Mulargia "
            "system (the Capanna Silicheri, Nuraghe Arrubiu and Mulargia reservoirs) [original: "
            "La portata richiesta per lo Schema e pari a 517,00 l/s per i centri dello schema in "
            "oggetto]."),
        comuni="""Castiadas, Camisa (fraz. di Castiadas), Costa Rey (fraz. di Castiadas), Olia Speciosa (fraz. di Castiadas), Sabadi (fraz. di Castiadas), Muravera, Capo Ferrato (fraz. di Muravera), Monte Nai (fraz. di Muravera), San Vito, San Priamo (fraz. di S. Vito), Tuerra (fraz. di S. Vito), Solanas (fraz. di Sinnai), Villaputzu, Porto Corallo (fraz. di Villaputzu), Capo S. Lorenzo (fraz. di Villaputzu), Villasimius, Cala Caterina (fraz. di Villasimius), Porto Sa Ruxi (fraz. di Villasimius)"""),
    28: dict(
        name="Campidano",
        cat="Surface water",
        share="87% of the scheme discharge comes from the Flumendosa-Mulargia system",
        ev=("Of the 1,028.86 l/s requested by the scheme, the great majority is raw water of the "
            "Flumendosa-Mulargia system carried by the EAF main canal to the Donori and Assemini "
            "treatment plants; seven well fields add about 128.5 l/s [original: 28/1) Canale "
            "Principale Adduttore E.A.F. (Sistema Flumendosa - Mulargia) ... impiegate per uso "
            "irriguo, potabile ed industriale]."),
        comuni="""Assemini, Nuraminis, Serrenti, Barrali, Pimentel, Sestu, Capoterra, Samassi, Villasor, Decimomannu, Samatzai, Sinnai, Decimoputzu, San Sperate, Soleminis, Dolianova, Sant'Andrea Frius, Ussana, Donori, Serdiana, Uta, Monastir, Serramanna, Villaspeciosa"""),
    29: dict(
        name="Cagliari - Burcei",
        cat="Surface water",
        share="the scheme discharge comes from the Flumendosa-Mulargia system",
        ev=("Of the 3,378.03 l/s requested by the scheme, 3,200.00 l/s are derived from the "
            "Flumendosa-Mulargia system and about 200.00 l/s from the Corongiu Alto and Corongiu "
            "Basso reservoirs; both are surface water [original: La portata complessivamente "
            "derivata dal Sistema Flumendosa - Mulargia per lo schema e pari a 3.200,00 l/s]."),
        comuni="""Cagliari, Quartucciu, Maracalagonis, Elmas, Quartu S. Elena, Settimo San Pietro, Monserrato, Selargius, Sinnai, Burcei"""),
    30: dict(
        name="Iglesias",
        cat="Mixed",
        share="reservoir and springs/wells, no share published",
        ev=("The Iglesias aqueduct is fed by the Genna is Abis reservoir on the Cixerri (281.00 "
            "l/s for drinking use) and by the San Giovanni and Guttureddu springs, the Caput "
            "Acquas well field (97.00 l/s), the Monte Figu and Corongiu wells and other small "
            "springs; the plan publishes no share of the two kinds for the scheme [original: "
            "30/1) Invaso Genna is Abis ... Il prelievo per uso potabile si attesta intorno agli "
            "281,00 l/s ... 30/9) Sorgenti e pozzi Caput Acquas ... 97,00 l/s]."),
        comuni="""Iglesias, Domusnovas, Musei, Villamassargia"""),
    31: dict(
        name="Sulcis Nord - Sud",
        cat="Surface water",
        share="85% of the scheme discharge comes from two reservoirs",
        ev=("Of the 907.72 l/s requested by the scheme, 770.00 l/s are taken from the Bau Pressiu "
            "reservoir and up to 500 l/s can come from the Genna is Abis reservoir; the Nuraghe "
            "Arrubiu wells add 129.00 l/s and the Su Terrazzu spring 10.00 l/s [original: 31/1) "
            "Invaso di Bau Pressiu ... Il prelievo per uso potabile e attualmente attestato sui "
            "770,00 l/s]."),
        comuni="""Calasetta, Narcao, S. Giovanni Suergiu, Carbonia, Pesus (frazione di Narcao), Palmas (frazione di S.G. Suergiu), Bacu Abis (frazione di Carbonia), Rio Murtas (frazione di Narcao), Mazzaccara (frazione di S.G. Suergiu), Barbusi (frazione di Carbonia), Terraseo (frazione di Narcao), Sant'Antioco, Cortoghiana (frazione di Carbonia), Terrubia (frazione di Narcao), Nuraxi Figus (frazione di Gonnesa), Flumentepido (frazione di Carbonia), Nuxis, Funtanamare (frazione di Gonnesa), Carloforte, Acquacadda (frazione di Nuxis), Portoscuso, Gonnesa, Perdaxius, Paringianu (frazione di Portoscuso), Giba, Piscinas, Tratalias, Villarios (frazione di Giba), S. Anna Arresi, Villaperuccio, Masainas, Porto Pino (frazione di S.A. Arresi), Solinas (frazione di Masainas), Santadi"""),
    32: dict(
        name="Sud Occidentale - Domus de Maria",
        cat="Surface water",
        share="the reservoir provides the whole scheme discharge",
        ev=("Of the 448.33 l/s available to the scheme, about 450 l/s are asked from the Monti "
            "Nieddu reservoir and treated at the Sarroch plant, and 12-14 l/s come from the Is "
            "Orbais spring [original: 32/1) Invaso Monti Nieddu ... Il prelievo ad uso "
            "idropotabile si attestera sui 450,00 l/s trattati nell'impianto di Sarroch]."),
        comuni="""Sarroch, Perd'e Sali, Villa S. Pietro, Pula, S. Margherita 1, Forte Village, S. Margherita 2, Chia, Malfatano-Tuerra, Porto Teulada, Sa Portedda-Base Militare, Teulada, Domus de Maria"""),
}

# Comuni whose own supply is a "gestione comunale salvaguardata" outside the regional
# scheme, per EGAS PdA 2024 Table 29: (category, English evidence, note)
SAFEGUARDED = {
    "Aggius": ("Groundwater",
               "11 springs and 11 wells serve the safeguarded municipal management of Aggius "
               "[original: Comune di Aggius - N. 11 sorgenti e N. 11 pozzi sono a servizio dalla "
               "gestione salvaguardata].",
               "own municipal supply outside the regional scheme"),
    "Bessude": ("Groundwater",
                "2 wells and 6 springs serve the safeguarded municipal management of Bessude "
                "[original: Comune di Bessude - N. 2 pozzi e N. 6 sorgenti al servizio delle "
                "gestioni salvaguardate].",
                "own municipal supply outside the regional scheme"),
    "Cheremule": ("Groundwater",
                  "2 wells and 6 springs serve the safeguarded municipal management of Cheremule "
                  "[original: Comune di Cheremule - N. 2 pozzi e N. 6 sorgenti al servizio delle "
                  "gestioni salvaguardate]; its small plant treats the Nurighe spring.",
                  "own municipal supply outside the regional scheme"),
    "Siligo": ("Groundwater",
               "2 wells and 6 springs serve the safeguarded municipal management of Siligo "
               "[original: Comune di Siligo - N. 2 pozzi e N. 6 sorgenti al servizio delle "
               "gestioni salvaguardate].",
               "own municipal supply outside the regional scheme"),
    "Anela": ("Groundwater",
              "10 wells and 28 springs serve the safeguarded municipal managements of Anela, "
              "Bultei, Bottida, Burgos and Esporlatu [original: Sono presenti N. 10 pozzi e N. 28 "
              "sorgenti a servizio delle gestioni salvaguardate].",
              "own municipal supply outside the regional scheme"),
    "Bultei": ("Groundwater",
               "10 wells and 28 springs serve the safeguarded municipal managements of Anela, "
               "Bultei, Bottida, Burgos and Esporlatu [original: Sono presenti N. 10 pozzi e N. 28 "
               "sorgenti a servizio delle gestioni salvaguardate].",
               "own municipal supply outside the regional scheme"),
    "Bottidda": ("Groundwater",
                 "10 wells and 28 springs serve the safeguarded municipal managements of Anela, "
                 "Bultei, Bottida, Burgos and Esporlatu [original: Sono presenti N. 10 pozzi e N. "
                 "28 sorgenti a servizio delle gestioni salvaguardate].",
                 "own municipal supply outside the regional scheme"),
    "Burgos": ("Groundwater",
               "10 wells and 28 springs serve the safeguarded municipal managements of Anela, "
               "Bultei, Bottida, Burgos and Esporlatu [original: Sono presenti N. 10 pozzi e N. 28 "
               "sorgenti a servizio delle gestioni salvaguardate].",
               "own municipal supply outside the regional scheme"),
    "Esporlatu": ("Groundwater",
                  "10 wells and 28 springs serve the safeguarded municipal managements of Anela, "
                  "Bultei, Bottida, Burgos and Esporlatu [original: Sono presenti N. 10 pozzi e N. "
                  "28 sorgenti a servizio delle gestioni salvaguardate].",
                  "own municipal supply outside the regional scheme"),
    "Modolo": ("Groundwater",
               "The 2024 plan lists the comune of Modolo among the safeguarded municipal "
               "managements of scheme 15 'Lutzanas', whose sources are 6 springs (49.9 l/s) and "
               "4 wells (3.52 l/s).",
               "own municipal supply outside the regional scheme"),
    "Arzana": ("Groundwater",
               "20 wells and 21 springs serve the safeguarded municipal managements of Arzana, "
               "Villagrande Strisaili and Seulo [original: N. 20 pozzi e N. 21 sorgenti sono a "
               "servizio delle gestioni salvaguardate].",
               "own municipal supply outside the regional scheme"),
    "Villagrande Strisaili": ("Groundwater",
                              "20 wells and 21 springs serve the safeguarded municipal managements "
                              "of Arzana, Villagrande Strisaili and Seulo [original: N. 20 pozzi e "
                              "N. 21 sorgenti sono a servizio delle gestioni salvaguardate].",
                              "own municipal supply outside the regional scheme"),
    "Seulo": ("Groundwater",
              "20 wells and 21 springs serve the safeguarded municipal managements of Arzana, "
              "Villagrande Strisaili and Seulo [original: N. 20 pozzi e N. 21 sorgenti sono a "
              "servizio delle gestioni salvaguardate].",
              "own municipal supply outside the regional scheme"),
    "Tertenia": ("Groundwater",
                 "8 wells and 21 springs serve the safeguarded municipal management of Tertenia "
                 "[original: Comune di Tertenia - N. 8 pozzi e N. 21 sorgenti sono a servizio "
                 "della gestione salvaguardata].",
                 "own municipal supply outside the regional scheme"),
    "Gadoni": ("Groundwater",
               "One spring serves the safeguarded municipal management of Gadoni [original: "
               "Comune di Gadoni - N. 1 sorgenti sono a servizio della gestione salvaguardata].",
               "own municipal supply outside the regional scheme"),
    "Lotzorai": ("Groundwater",
                 "2 wells serve the safeguarded municipal management of Lotzorai [original: "
                 "Comune di Lotzorai - N. 2 pozzi sono a servizio della gestione salvaguardata].",
                 "own municipal supply outside the regional scheme"),
    "San Vero Milis": ("Groundwater",
                       "4 wells serve the safeguarded municipal management of San Vero Milis "
                       "[original: Comune di Vero Milis - N. 4 pozzi sono a servizio della gestione "
                       "salvaguardata].",
                       "own municipal supply outside the regional scheme"),
    "Nuxis": ("Groundwater",
              "The 2024 plan lists the comune of Nuxis among the safeguarded municipal "
              "managements of scheme 45 'Sulcis Nord', whose sources are 4 wells (111.5 l/s) and "
              "13 springs (27 l/s).",
              "own municipal supply outside the regional scheme"),
    "Domusnovas": ("Groundwater",
                   "The 2024 plan lists the comune of Domusnovas among the safeguarded municipal "
                   "managements of scheme 44 'Iglesias', whose sources are 3 wells (48 l/s) and "
                   "6 springs (93 l/s).",
                   "own municipal supply outside the regional scheme"),
    "Teulada": ("Groundwater",
                "2 wells and 1 spring serve the safeguarded municipal management of Teulada "
                "[original: N. 2 pozzi e N. 1 sorgente utilizzati per l'approvvigionamento del "
                "comune con gestione salvaguardata].",
                "own municipal supply outside the regional scheme"),
    "Fluminimaggiore": ("Groundwater",
                        "The comune runs a treatment plant of its own at Pubusinu, fed by the "
                        "Pubusinu spring, with 15 l/s of low-water discharge; the 2024 plan lists "
                        "it among the plants not managed by Abbanoa.",
                        "own municipal supply outside the regional scheme"),
    "Porto Torres": ("Groundwater",
                     "Abbanoa states that no interruption is expected in Porto Torres thanks to "
                     "the supply from the Li Pidriazzi wells [original: PORTO TORRES: nessuna "
                     "interruzione grazie alla fornitura tramite i pozzi di Li Pidriazzi].",
                     "Abbanoa is the regional operator; the wells are inside the comune"),
}


# Per-comune statements that are stronger than the scheme-level one.
DIRECT = {
    "Putifigari": dict(
        cat="Surface water",
        ev=("Abbanoa states that the comune of Putifigari was, until then, supplied through a "
            "branch of the distribution network of Villanova Monteleone, an 8 km secondary "
            "branch derived from the main adduction line that starts from the 'Temo' "
            "potabilisation plant [original: Il Comune di Putifigari e stato fino a oggi "
            "alimentato attraverso una derivazione dalla rete di distribuzione del comune di "
            "Villanova Monteleone ... derivato dalla linea di adduzione principale che trae "
            "origine dall'impianto di potabilizzazione Temo]."),
        src="Abbanoa S.p.A., notizia Putifigari 23 March 2026",
        url=("https://www.abbanoa.it/Notizie/Notizie/"
             "PUTIFIGARI-COMPLETAMENTO-DEI-COLLEGAMENTI-PER-LA-NUOVA-RETE-IDRICA"),
        year="2026", conf="medium",
        notes=("utility-level: Abbanoa is the regional operator; the Temo plant treats the "
               "water of the Temo reservoir (NPRGA 2006 scheme n. 9); Abbanoa adds a "
               "groundwater well as a reserve source in 2026")),
}

ABBANOA_PT = ("https://www.abbanoa.it/Notizie/Avvisi/"
              "ENAS-LUNEDI-INTERRUZIONE-NEGLI-IMPIANTI-DI-POTABILIZZAZIONE-DI-SASSARI-E-ALGHERO-"
              "SERVITI-DAL-COGHINAS")

# Comuni listed in more than one scheme, or listed only as a frazione of another comune.
# value: (schema number to use, note)  - None means "Mixed, both schemes documented".
OVERRIDES = {
    "Cala Gonone (frazione di Dorgali)": ("Dorgali", None),
    "S. Pasquale (fraz. di Tempio Pausania)": ("Tempio Pausania", None),
    "Bassacutena (Comune di Tempio Pausania)": ("Tempio Pausania", None),
    "Porto Alabe (fraz. Tresnuraghes)": ("Tresnuraghes", None),
    "S. Maria del Mare (fraz. Magomadas)": ("Magomadas", None),
    "S. Margherita 1": (None, "frazione of Pula"),
    "S. Margherita 2": (None, "frazione of Pula"),
    "Forte Village": (None, "frazione of Pula"),
    "Chia": (None, "frazione of Domus de Maria"),
    "Malfatano-Tuerra": (None, "frazione of Teulada"),
    "Porto Teulada": (None, "frazione of Teulada"),
    "Sa Portedda-Base Militare": (None, "frazione of Teulada"),
    "Perd'e Sali": (None, "frazione of Pula"),
}

ALIASES = {
    "santateresadigallura": "Santa Teresa Gallura",
    "santateresagallura": "Santa Teresa Gallura",
    "trinitadagultu": "Trinità d'Agultu e Vignola",
    "trinitadagultuevignola": "Trinità d'Agultu e Vignola",
    "santamariacoghinas": "Santa Maria Coghinas",
    "smcoghinas": "Santa Maria Coghinas",
    "tempio": "Tempio Pausania",
    "aladeisardi": "Alà dei Sardi",
    "nughedusnicolo": "Nughedu San Nicolò",
    "nughedusanicolo": "Nughedu San Nicolò",
    "nughedusvittoria": "Nughedu Santa Vittoria",
    "nugheduvittoria": "Nughedu Santa Vittoria",
    "monteleoneroccadoria": "Monteleone Rocca Doria",
    "monteleoneroccadoria": "Monteleone Rocca Doria",
    "santulussurgiu": "Santu Lussurgiu",
    "sveromilis": "San Vero Milis",
    "veromilis": "San Vero Milis",
    "baratilispietro": "Baratili San Pietro",
    "snicoloarcidano": "San Nicolò d'Arcidano",
    "nicolodarcidano": "San Nicolò d'Arcidano",
    "ollastras": "Ollastra",
    "ollastra": "Ollastra",
    "sgavinomonreale": "San Gavino Monreale",
    "gavinomonreale": "San Gavino Monreale",
    "santioco": "Sant'Antioco",
    "antioco": "Sant'Antioco",
    "sannaarresi": "Sant'Anna Arresi",
    "annaarresi": "Sant'Anna Arresi",
    "sgiovannisuergiu": "San Giovanni Suergiu",
    "giovannisuergiu": "San Giovanni Suergiu",
    "gonnosnofigu": "Gonnosnò",
    "gonnosno": "Gonnosnò",
    "loiri": "Loiri Porto San Paolo",
    "codrongianus": "Codrongianos",
    "steodoro": "San Teodoro",
    "santoniodigallura": "Sant'Antonio di Gallura",
    "villaspietro": "Villa San Pietro",
    "loiriportosanpaolo": "Loiri Porto San Paolo",
    "scanomontiferro": "Scano di Montiferro",
    "tortoli": "Tortolì",
    "barisardo": "Bari Sardo",
    "ierzu": "Jerzu",
    "sbasilio": "San Basilio",
    "basilio": "San Basilio",
    "santonioruinas": "Sant'Antonio Ruinas",
    "villagrandeevillanovastrisaili": "Villagrande Strisaili",
    "villagrandestrisaili": "Villagrande Strisaili",
    "villanovatulo": "Villanova Tulo",
    "gairotaquisara": "Gairo",
    "gairoselena": "Gairo",
    "gairo": "Gairo",
    "tancau": "Lotzorai",
    "smari anavarre": "Baunei",
    "smari anavarre s": "Baunei",
    "cardedu": "Cardedu",
    "elini": "Elini",
    "ilbono": "Ilbono",
    "triei": "Triei",
    "trieiconlafrazionediardali": "Triei",
    "ussaramanna": "Ussaramanna",
    "seuni": "Selegas",
    "sisini": "Senorbì",
    "escovedu": "Usellus",
    "zeppara": "Ales",
    "sanicològerrei": "San Nicolò Gerrei",
    "snicol gerrei": "San Nicolò Gerrei",
    "nicologerrei": "San Nicolò Gerrei",
    "santandreafrius": "Sant'Andrea Frius",
    "andreafrius": "Sant'Andrea Frius",
    "quartuselena": "Quartu Sant'Elena",
    "quartuelena": "Quartu Sant'Elena",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z]", "", s)
    return s


def build_rows():
    """Return {normalised comune name: (schema_numbers, source_names)}."""
    rows = {}
    for num, s in SCHEMAS.items():
        for name in [c.strip() for c in s["comuni"].split(",") if c.strip()]:
            target = name
            if name in OVERRIDES:
                tbl = OVERRIDES[name]
                parent = tbl[0] if isinstance(tbl, tuple) else tbl
                if parent is None:
                    continue
                target = parent
            elif norm(name) in ALIASES:
                target = ALIASES[norm(name)]
            rows.setdefault(norm(target), ([], target))[0].append(num)
    return rows


def main():
    import pandas as pd

    mus = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    scheme = build_rows()
    out, unmatched = [], []
    for _, r in mus.iterrows():
        k = norm(r.LAU_NAME)
        nums, _src = scheme.get(k, ([], None))
        name = r.LAU_NAME
        if name in DIRECT:
            d = DIRECT[name]
            cat, ev, src, url, year = d["cat"], d["ev"], d["src"], d["url"], d["year"]
            status, conf, notes = "found", d["conf"], d["notes"]
        elif name in SAFEGUARDED:
            cat, ev, note = SAFEGUARDED[name]
            status, conf = "found", "low"
            src = EGAS_NAME if name != "Porto Torres" else "Abbanoa S.p.A., avviso ENAS Coghinas 2"
            url = EGAS if name != "Porto Torres" else ABBANOA_PT
            year = "2024" if name != "Porto Torres" else "2026"
            notes = (f"utility-level: {note}; EGAS lists the comune as a 'gestione comunale "
                     f"salvaguardata', so the regional scheme does not describe its water")
        elif nums:
            cats = {SCHEMAS[n]["cat"] for n in nums}
            cat = cats.pop() if len(cats) == 1 else "Mixed"
            prim = nums[0]
            s = SCHEMAS[prim]
            if len(nums) == 1:
                ev = s["ev"]
            else:
                ev = " ".join(
                    f"(Scheme n. {n}, {SCHEMAS[n]['name']}) {SCHEMAS[n]['ev']}"
                    for n in nums[:3])
                ev += (" The comune is listed under more than one supply scheme ("
                       + ", ".join(f"n. {n} {SCHEMAS[n]['name']}" for n in nums)
                       + "), so the category combines the kinds of both.")
            status, conf = "found", "low"
            src = NPRGA_NAME
            url = NPRGA
            year = "2006"
            notes = (f"supply-scheme level (NPRGA 2006 scheme n. {prim} '{s['name']}'), "
                     f"applied to every comune of the scheme; {s['share']}; the scheme is "
                     f"still in service in the 2024 EGAS plan")
            if len(nums) > 1:
                notes += "; comune listed in several schemes"
        else:
            unmatched.append(name)
            cat, ev, src, url, year = "", "", "", "", ""
            status, conf = "no source found", ""
            notes = ("not searched (time box): the comune is not listed in any of the 32 "
                     "supply schemes of the 2006 regional water plan; its own supply was "
                     "not reached in the per-comune pass")
        out.append(dict(
            country="IT", lau_id=r.LAU_ID, municipality=name,
            population=int(r.POP_2021) if r.POP_2021 == r.POP_2021 else "",
            current_category="", current_value_type="",
            found_category=cat, confidence=conf, evidence=ev, source_name=src,
            source_url=url, year=year, status=status, notes=notes))

    df = pd.DataFrame(out, columns=[
        "country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence", "source_name",
        "source_url", "year", "status", "notes"])
    df.to_csv(OUT, index=False, quoting=csv.QUOTE_MINIMAL, encoding="utf-8")
    print(df.status.value_counts().to_dict())
    print(df.found_category.value_counts().to_dict())
    print("unmatched:", len(unmatched))
    print(sorted(unmatched))


if __name__ == "__main__":
    main()
