"""Large cities outside the national registers, one by one, from the utility's or city's own statement.

    python scripts/build_cities.py

Each city lists the LAU units it covers (by exact LAU name, or by LAU_ID prefix where the city is split into parishes),
the category, the wording it rests on and the URL. Category rule as in build_de_cities.py: with shares, the kind above
50%; one kind only, that kind; several kinds without shares, "Mixed". Springs count as groundwater.
Output: data/places_cities_communes.csv.
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
G, S, B, M = "Groundwater", "Surface water", "Bank filtration", "Mixed"

# (country, city, how, key, category, wording, URL); how = "name" (exact LAU_NAME), "id" (LAU_ID prefix),
# "prefix" (LAU_NAME prefix) or "names" (Belgrade districts, "|"-separated)
CITIES = [
    ("IT", "Roma", "name", "Roma", G,
     "Peschiera-Le Capore and Marcio spring systems are the main supply infrastructure of Rome",
     "https://sostenibilitaaceaato2.gruppo.acea.it/2022/sites/default/files/documents/"
     "ATO2-Resilienza-Servizio-idrico-integrato.pdf"),
    ("PL", "Warszawa", "name", "Warszawa", M,
     "Water from under the Vistula bed (Gruba Kaśka infiltration) and from Lake Zegrze; the Vistula covers over 70%",
     "https://warszawa19115.pl/-/warszawska-kranowka"),
    ("AT", "Wien", "name", "Wien", G,
     "Mountain spring water mains about 97% of supply, groundwater about 3%",
     "https://www.wien.gv.at/video/403/Viennas-Water-short"),
    ("HU", "Budapest", "name", "Budapest", B,
     "Drinking water supply of Budapest is completely built on bank filtration wells along the Danube",
     "https://www.vizmuvek.hu/files/public/new/fovarosi-vizmuvek/jelentesek/uzleti-tajekoztato-2025-en.pdf"),
    ("CZ", "Praha", "name", "Praha", S,
     "Želivka reservoir about 69-76%, Káraný (groundwater and Jizera infiltration) about 25%, Podolí (Vltava) small",
     "https://praha.eu/web/portalzp/w/drinking_water_supply_through_the_public_1_1742459"),
    ("EL", "Athina", "name", "Ψευδοκοινοτητα Αθηναιων", S,
     "Supplied by the Mornos, Evinos, Yliki and Marathon reservoirs; Mornos is the main source",
     "https://en.protothema.gr/2025/11/01/from-marathon-and-mornos-to-the-evrytos-project-the-new-battle-to-prevent-"
     "attica-from-going-thirsty/"),
    ("PT", "Lisboa", "id", "1106", S,
     "EPAL: Castelo do Bode reservoir 83%, Tejo at Valada 11%, 20 boreholes 6% of water produced (2015)",
     "https://ordemdosengenheiros.pt/fotos/editor2/regioes/regiaocentro/sessoestecnicas/ordemengenheiros13_10_2015.pdf"),
    ("RO", "Bucureşti", "name", "Municipiul Bucureşti", S,
     "Water taken from the Argeș and Dâmbovița rivers, treated at Arcuda, Roșu and Crivina",
     "https://apanovabucuresti.ro/assets/pdf/Raport-anual-an-2019.pdf"),
    ("BG", "Sofia", "name", "Столична", S,
     "Iskar dam about 80% and Beli Iskar dam about 20% of the city's water",
     "https://sofiyskavoda.bg/en/about-us/activity"),
    ("FI", "Helsinki", "name", "Helsinki", S,
     "Public water comes from Lake Päijänne through a tunnel over 120 km long",
     "https://www.hel.fi/en/news/domestic-water-in-helsinki-is-of-good-quality-0"),
    # Round 2 (wording from the search result, not yet checked on the page)
    ("IT", "Milano", "name", "Milano", G, "All water captured comes from the aquifer (about 400 active wells)",
     "https://www.regione.lombardia.it/content/dam/rl/canali-tematici-servizi/06-ambiente-e-territorio/"
     "06-bonifica-aree-contaminate/red-seminario-inquinamento--diffuso-2026/allegati/"
     "06_La%20gestione%20delle%20acque%20ad%20uso%20idropotabile.pdf"),
    ("IT", "Torino", "name", "Torino", G, "Water captured and treated by SMAT comes mostly (70%) from the deep aquifer",
     "https://www.camera.it/temiap/2017/10/23/OCD177-3159.pdf"),
    ("IT", "Napoli", "name", "Napoli", G, "ABC receives water from several springs in the Matese and Terminio massifs",
     "https://cnreurafcent.cnic.navy.mil/Portals/78/NSA_Naples/NSA%20NAPLES%20CAPODICHINO%20CCR%202025-ITA.pdf"),
    ("IT", "Palermo", "name", "Palermo", G,
     "AMAP 2024: springs 26.7%, wells 23.7%, five reservoirs 48.2% of about 123 Mm3 withdrawn",
     "https://impiantitrattamentoacque.unibs.it/wp-content/uploads/2026/06/02_Mattei.pdf"),
    ("IT", "Genova", "name", "Genova", M, "Reservoirs, surface-water intakes and well fields supply the city; no split",
     "https://va.mite.gov.it/File/Documento/62482"),
    ("IT", "Bologna", "name", "Bologna", S,
     "Val di Setta plant (Reno and Setta surface water) covers on average over 50% of annual demand",
     "https://arpae.it/it/IMPORT_CMS3_15082020/arparivista-ecoscienza/ecoscienza-3-2014/"
     "autocontrollo-il-piano-del-gruppo-hera"),
    ("IT", "Firenze", "name", "Firenze", S, "Anconella plant on the Arno produces the drinking water of Florence",
     "https://www.lanazione.it/firenze/cronaca/arno-a-portata-ridotta-acqua-a-singhiozzo-cali-di-pressione-tra-"
     "firenze-e-prato-cosa-e-successo-la-spiegazione-x166x8nx"),
    ("IT", "Bari", "name", "Bari", S, "Acquedotto Pugliese: about 58% from five reservoirs, 28% from springs",
     "https://www.aqp.it/sites/default/files/2026-07/Cartella_Stampa_AQP_ITA_2026.07.pdf"),
    ("IT", "Venezia", "name", "Venezia", G,
     "Water from 34 wells in 5 well fields; Sile river water added at peak demand",
     "https://www.gruppoveritas.it/sites/default/files/pubblicazioni/brochure_acqua_vers_19-10-2021.pdf"),
    ("PL", "Kraków", "name", "Kraków", S,
     "Raba plant (Dobczyce reservoir) about 65% of capacity; Rudawa, Dłubnia, Sanka rivers; deep wells minor",
     "https://wodociagi.krakow.pl/lang_change/2/94"),
    ("PL", "Łódź", "name", "Łódź", G, "For Łódź's own needs water is drawn 90% from deep wells",
     "https://www.wios.lodz.pl/files/docs/r10xiixwody.pdf"),
    ("PL", "Wrocław", "name", "Wrocław", S,
     "Water from the Oława and Nysa Kłodzka, infiltrated (Na Grobli) or taken directly (Mokry Dwór)",
     "https://www.wroclaw.pl/dla-mieszkanca/zatruta-odra-prezes-mpwik-wroclaw"),
    ("PL", "Poznań", "name", "Poznań", M,
     "Dębina (artificial infiltration of Warta water) and Mosina-Krajkowo (bank filtration); no split",
     "https://water.put.poznan.pl/images/fullpapers/2014/OCHRONA_JAKOSC_WOD/271_WODA2014_WODA_2014.pdf"),
    ("PL", "Gdańsk", "name", "Gdańsk", M, "Deep intakes and the Straszyn surface intake on the Radunia; no split",
     "https://download.cloudgdansk.pl/gdansk-pl/d/202502245908/komunikat-styczen-2025.pdf"),
    ("PL", "Szczecin", "name", "Szczecin", S,
     "90% from Lake Miedwie, 10% from underground intakes in Pilchowo and Skolwin",
     "https://wiadomosci.szczecin.eu/artykul/english/water-in-our-taps-is-clean-and-safe"),
    ("SE", "Stockholm", "name", "Stockholm", S, "Norsborg and Lovö works take surface water from Lake Mälaren",
     "https://docs.miljo.stockholm.se/vatten/svab_folder_ostra_malarens_vattenskyddsomrade.pdf"),
    ("SE", "Botkyrka", "name", "Botkyrka", S,
     "Botkyrka is wholly dependent on Mälaren as its source and on Stockholm Vatten och Avfall",
     "https://botkyrka.se/download/18.784fb29818f3782be805232d/1715948943758/"
     "Bilaga%203_Kommun%C3%B6vergripande%20dricksvattenutredning.pdf"),
    ("SE", "Göteborg", "name", "Göteborg", S, "Raw water from the Göta älv and the Delsjöarna lakes",
     "https://goeteborgs-stad.mynewsdesk.com/pressreleases/"
     "goeteborgs-dricksvatten-klarar-kommande-graensvaerde-foer-pfas-med-marginal-3296121"),
    ("SE", "Malmö", "name", "Malmö", S, "About 70% from Vombsjön, the rest from Bolmen and Grevie groundwater",
     "https://malmo.se/Aktuellt-om-vattenbristen/Vanliga-fragor-och-svar-om-vattenbristen.html"),
    *[("FI", c, "name", c, S, "Most raw water comes from Lake Päijänne through a tunnel of over 120 km",
       "https://www.hsy.fi/en/water-and-sewers/how-the-water-supply-works/paakaupunkiseudun-vesi-oy/")
      for c in ("Espoo", "Vantaa", "Kauniainen")],
    ("BE", "Brussel", "id", "21", G, "Vivaqua draws about 70% of its water from underground reserves, 30% Meuse",
     "https://environnement.brussels/citoyen/lenvironnement-bruxelles/proteger-sa-sante/leau-du-robinet"),
    ("BE", "Antwerpen", "name", "Antwerpen", S, "Water-link takes all its raw water from surface water",
     "https://publicaties.vlaanderen.be/view-file/35355"),
    ("CZ", "Brno", "name", "Brno", M, "Březová nad Svitavou groundwater and Vír reservoir surface water; no split",
     "https://www.jmk.cz/archiv/ozp/PRVK_JMK/Sucho/SUCHO_02_UC_Brno-mesto.pdf"),
    ("CZ", "Ostrava", "name", "Ostrava", S,
     "Ostrava regional system built on the Morávka, Šance and Kružberk reservoirs; 74% of the region's people get "
     "surface water (read on the page)",
     "https://www.khsova.cz/docs/01_tisk/files/zasobovani_pitnou_vodou_2018.pdf"),
    ("CH", "Zürich", "name", "Zürich", S, "70% of the city's drinking water from the lake, 15% groundwater, 15% springs",
     "https://www.stadt-zuerich.ch/trinkwasser"),
    ("CH", "Genève", "name", "Genève", S, "Léman covers 80-90% of the drinking water consumed in the canton",
     "https://www.ge.ch/dossier/eau-potable-geneve/ressources-naturelles-notre-canton/eaux-surface"),
    ("CH", "Basel", "name", "Basel", M,
     "Groundwater enriched with Rhine water (Lange Erlen and Hard), each about half",
     "https://www.iwb.ch/dam/jcr:ea1eee7b-a147-4734-9dd9-1afbb18d0078/IWB-Trinkwasser-Brosch-re-0320.pdf"),
    ("CH", "Bern", "name", "Bern", G, "Groundwater from the Emmental and the Aaretal, consumed without treatment",
     "https://www.ewb.ch/media/docs/pdf/publikationen/direkt/direkt-2-2023.pdf"),
    ("AT", "Graz", "name", "Graz", G, "Graz covers its water demand exclusively from groundwater",
     "https://holding-graz.at/wp-content/uploads/2024/06/Folder-Weg-des-Grazer-Wassers-2024-barrierefrei.pdf"),
    ("AT", "Linz", "name", "Linz", G, "Four waterworks draw groundwater from 27 wells (Traun valley, Danube bend)",
     "https://www.linz.at/medienservice/2025/files/Zukunftssichere_Trinkwasserversorgung_2050.pdf"),
    ("PT", "Porto", "id", "1312", S,
     "Águas do Douro e Paiva Lever intake in the Crestuma-Lever reservoir on the Douro",
     "https://executivedigest.sapo.pt/?p=754583"),
    ("EL", "Thessaloniki", "name", "Ψευδοκοινοτητα Θεσσαλονικης", M,
     "Aliakmonas river, Aravissos springs (about one third) and boreholes in the plain",
     "https://www.sci.auth.gr/wp-content/uploads/sites/117/2017/10/Κρεστενίτης.pdf"),
    ("HR", "Zagreb", "name", "Grad Zagreb", G, "Water collected at 7 well fields from 30 wells (Mala Mlaka, Petruševec)",
     "https://www.vio.hr/about-us/water-supply/2017"),
    ("RS", "Beograd", "names", "Voždovac|Vračar|Zvezdara|Zemun|Novi Beograd|Palilula|Rakovica|Savski venac|"
     "Stari grad|Čukarica", B,
     "Mostly from ranney wells on both banks of the Sava; Makiš plant treats Sava water",
     "https://www.bvk.rs/wp-content/uploads/2019/12/SEP_Plan-ukljucivanja-zainteresovanih-strana_2019_12-min.pdf"),
    ("SK", "Bratislava", "prefix", "Bratislava - ", G,
     "BVS draws drinking water from groundwater wells, naturally purified in the subsoil",
     "https://www.teraz.sk/bratislavsky-kraj/voda-z-verejneho-vodovodu-je-bezpecna/454781-clanok.html"),
    ("SI", "Ljubljana", "name", "Ljubljana", G, "Ljubljansko polje groundwater provides 90% of the drinking water",
     "https://www.ljubljana.si/assets/Uploads/publication/6067/vodnik-podzemna-voda.pdf"),
    ("LT", "Vilnius", "name", "Vilniaus miesto savivaldybė", G,
     "Vilnius is served by 32 well fields with 301 deep boreholes (40-180 m)",
     "https://www.vle.lt/straipsnis/vandentiekis/"),
    ("LV", "Rīga", "name", "Rīga", M, "About half from Baltezers groundwater, the rest from the Daugava",
     "https://www.lsm.lv/raksts/dzive--stils/tehnologijas-un-zinatne/"
     "rigas-udensapgade-agrak-veda-ar-zirgiem-tagad-attira-ar-bakterijam.a283173/"),
    ("EE", "Tallinn", "name", "Tallinn", S, "About 90% from Lake Ülemiste, 10% regional groundwater",
     "https://www.tallinnavesi.ee/en/water-consumer/drinking-water"),
    ("RO", "Cluj-Napoca", "name", "Municipiul Cluj-Napoca", S,
     "Lake Tarnița is the main raw water source, treated at Gilău; Florești groundwater as backup",
     "https://casomes.ro/wp-content/uploads/2024/03/Informatii-de-interes-public.pdf"),
    ("RO", "Iaşi", "name", "Municipiul Iaşi", M,
     "Prut (Chirița plant) about half of the city, the rest Timișești groundwater",
     "https://www.bzi.ro/statia-chirita-va-functiona-la-capacitate-maxima-dupa-finalizarea-lucrarilor-se-va-produce-"
     "apa-potabila-pentru-jumatate-din-oras-foto-4979958"),
    ("RO", "Timişoara", "name", "Municipiul Timişoara", S, "77% of tap water from the Bega river, 23% from boreholes",
     "https://www.aquatim.ro/media/2031/2025_raport-aquatim_sinteze-activitate-timișoara.pdf"),
    ("IE", "Dublin", "id", "132604", S, "85% of the greater Dublin area water comes from the Liffey",
     "https://www.rte.ie/news/politics/2025/0528/1515291-uisce-eireann"),
    # Round 3 (wording from the search result, not yet checked on the page)
    ("IT", "Catania", "name", "Catania", G, "SIDRA supplies the city from wells; well levels fall in drought",
     "https://www.lasicilia.it/news/catania/2201518/catania-ora-la-sidra-non-esclude-i-turni-dell-acqua-pozzi-quasi-"
     "all-asciutto.html"),
    ("IT", "Padova", "name", "Padova", G, "Dueville aquifer wells north of Vicenza have supplied Padova since 1888",
     "https://www.nutrizionesana.it/wp-content/uploads/2018/03/PD_quaderno_acqua_2012_web.1403618202.pdf"),
    ("FI", "Turku", "name", "Turku", S,
     "Kokemäenjoki river water infiltrated into the Virttaankangas esker (artificial groundwater)",
     "https://turku.fi/en/housing-and-environment/housing/residential-health/water-quality-and-monitoring"),
    ("FI", "Oulu", "name", "Oulu", S, "Oulu uses water from the Oulujoki river",
     "https://www.vesi.fi/en/water-topics/where-does-tap-water-come-from/"),
    ("FI", "Tampere", "name", "Tampere", M, "Four surface-water treatment plants and five groundwater intakes; no split",
     "https://www.tampereenvesi.fi/en/water-quality/"),
    ("HU", "Debrecen", "name", "Debrecen", G, "The city is supplied from deep confined (layered) groundwater",
     "https://dea.lib.unideb.hu/bitstreams/7d511b50-204e-4c1b-a6a1-a460e6637a5a/download"),
    ("RS", "Novi Sad", "name", "Novi Sad", B,
     "Wells and Ranney wells on the Danube islands Ratno ostrvo, Petrovaradinska ada and Štrand",
     "https://www.021.rs/novi-sad/vesti/353937/pokrajinska-vlada-izdvaja-novac-za-obnovu-bunara-na-izvoristu-strand"),
    ("BE", "Liège", "name", "Luik", G, "CILE: 45 km of galleries in the Hesbaye chalk aquifer and the Néblon springs",
     "https://www.cile.be/sites/default/files/2025-08/ZCILE1%20-%20Captages%20de%20Hesbaye.pdf"),
    ("AT", "Salzburg", "name", "Salzburg", G, "90% groundwater from the St. Leonhard and Glanegg works, rest springs",
     "https://www.stadt-salzburg.at/fileadmin/landingpages/stadtplanung/rek2007/n5.10_trinkwasserversorgung.pdf"),
    # Round 4: read on the page (pp. 27-28, 'La gestione dell'acquedotto')
    ("IT", "Brescia", "name", "Brescia", G,
     "The aqueduct is fed by 41 wells tapping deep aquifers (up to 200 m) and 3 springs (Mompiano, Cogozzo)",
     "https://www.comune.brescia.it/s3/906/allegati/docpubbl/amb/osservatorio-acqua-bene-comune/secondo-rapporto-osservatorio-acqua-bene-comune.pdf"),
    # Round 5: Silesian cities without own abstraction, from GPW (the regional bulk supplier). Routes from GPW's own
    # article on its ring system (silesia24.pl, 25 March 2021, written by GPW); station sources read on GPW's station
    # pages (gpw.katowice.pl): Goczałkowice, Czaniec/Kobiernice (Soła), Strumień (Vistula), Kozłowa Góra (reservoir),
    # Maczki (Sztoła river and Kanał Centralny) and Będzin (Czarna Przemsza) are surface water; Bibiela, Miedary,
    # Zawada and Łazy are deep wells. GPW overall: surface water about 80% of production.
    ("PL", "Katowice", "id", "1001241486901", S,
     "GPW: supplied through the Mikołów and Murcki reservoirs from Dziećkowice, Goczałkowice and Kobiernice, and from "
     "Maczki; all surface-water stations",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Ruda Śląska", "id", "1001241487201", S,
     "GPW: supplied through the Mikołów and Murcki reservoirs from Dziećkowice, Goczałkowice and Kobiernice "
     "(surface-water stations)",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Siemianowice Śląskie", "id", "1001241487401", S,
     "GPW: supplied through the Mikołów and Murcki reservoirs from Dziećkowice, Goczałkowice and Kobiernice "
     "(surface-water stations)",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Chorzów", "id", "1001241486301", M,
     "GPW: the Mikołów-Murcki ring (surface water) plus Bibiela (deep wells) and Kozłowa Góra (reservoir); no shares",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Bytom", "id", "1001241456201", M,
     "GPW: Bibiela and Miedary (deep wells); GPW's Kozłowa Góra page (reservoir) also lists Bytom; no shares",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Radzionków", "id", "1001241451303", M,
     "GPW: Bibiela and Miedary (deep wells); GPW's Kozłowa Góra page (reservoir) also lists Radzionków; no shares",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Świętochłowice", "id", "1001241487601", M,
     "GPW: Bibiela and Miedary (deep wells); GPW's Kozłowa Góra page (reservoir) also lists Świętochłowice; no shares",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Piekary Śląskie", "id", "1001241457101", M,
     "GPW: Bibiela (deep wells) and Kozłowa Góra (reservoir); no shares",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Sosnowiec", "id", "1001241507501", S,
     "GPW: Maczki (Sztoła river and Kanał Centralny) and Będzin (Czarna Przemsza), both surface-water stations",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Mysłowice", "id", "1001241487001", S,
     "GPW: the Maczki station (Sztoła river and Kanał Centralny, surface water) supplies Mysłowice",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Jastrzębie-Zdrój", "id", "1001241496701", S,
     "GPW: Goczałkowice and Strumień (surface water) and the Mikołów-Pszów reservoirs",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Wodzisław Śląski", "id", "1001241491504", S,
     "GPW: Goczałkowice and Strumień (surface water) and the Mikołów-Pszów reservoirs",
     "https://silesia24.pl/niezawodni-w-dostawach-wody-czyli-jak-dziala-uklad-pierscieniowy-gpw-sa"),
    ("PL", "Pszczyna", "id", "1001241511005", S,
     "GPW: the Goczałkowice plant (Goczałkowice reservoir and Soła at Czaniec, surface water) lists Pszczyna among the "
     "places it supplies",
     "https://www.gpw.katowice.pl/nasze-uslugi/zaopatrzenie-w-wode/system-zaopatrzenia-w-wode/zaklady-uzdatniania-wody/"
     "zaklad-uzdatniania-wody-goczalkowice"),
    # Round 6 (wording from the search result, not yet checked on the page)
    ("PL", "Białystok", "id", "1006201376101", M,
     "Wodociągi Białostockie run the Jurowce groundwater intake, the Supraśl river surface intake and the Wasilków "
     "infiltration intake (NIK audit); no shares",
     "https://nik.gov.pl/kontrole/wyniki-kontroli-nik/pobierz,lbi~p_16_045_201604221115451461323745~id0~01,typ,kj.pdf"),
    ("PL", "Głogów", "id", "1003021020301", G,
     "PWiK Głogów: drinking water is not from the Odra but from 18 deep wells at Serby, 40-60 m deep",
     "https://miedziowefakty.pl/?p=47445"),
    ("DE", "Rosenheim", "id", "09163000", G,
     "Stadtwerke Rosenheim: about 90% from wells in the lower Mangfall valley near Willing, plus a well near Ellmosen",
     "https://www.swro.de/sites/default/files/documents/2021-02/2020-07.pdf"),
    ("DE", "Passau", "id", "09262000", G,
     "Stadtwerke Passau: wells on the Soldatenau island, groundwater accompanying the Inn",
     "https://energie.stadtwerke-passau.de/files/dateien/energie/daten/wasser/Dokument_Trinkasser-Analyseergebnisse.pdf"),
    ("DE", "Emden", "id", "03402000", G,
     "Stadtwerke Emden: Tergast waterworks, wells of the Tergast and Simonswolde well fields (protection-zone ordinance)",
     "https://landkreis-aurich.de/fileadmin/dateiablage/66-kreisstrassen/PDF/WSG_VO_Tergast.pdf"),
    ("DE", "Amberg", "id", "09361000", G,
     "Stadtwerke Amberg: water from deep wells (Tiefbrunnen), Engelsdorf waterworks",
     "https://www.ropf.bayern.de/mam/allgemein/aktiongrundwasserschutzveranstaltungen/"
     "2019_07_wf_2_prechtl_sw_amberg_sichere_wasserversorgung.pdf"),
    ("DE", "Landkreis Wesermarsch", "id", "03461", G,
     "OOWV supplies the Wesermarsch from the Großenkneten waterworks by a main pipeline to Nordenham; OOWV drinking water "
     "is 100% groundwater",
     "https://oowv.de/assets/media/pressemitteilungen/2024/81-2024-pm-neue-schellen-fur-die-haupttrinkwasserleitung-der-wesermarsch.pdf"),
    ("DE", "Bernburg", "id", "15089030", M,
     "Bernburg gets Fernwasser of FWV Elbaue-Ostharz through the MIDEWA network; FWV water comes from the Rappbode "
     "reservoir and the Elbe floodplain wells at Torgau; no shares",
     "https://lau.sachsen-anhalt.de/fileadmin/Bibliothek/Politik_und_Verwaltung/MLU/LAU/Wasser/Wassertechnik_downloads/"
     "Dateien_Ber_2021/Jahresbericht_OeffWV_2021_Mai_2023_IW.pdf"),
]


def main():
    lau = gpd.read_file(LAU, ignore_geometry=True)
    rows = []
    for cntr, city, how, key, cat, words, url in CITIES:
        c = lau[lau["CNTR_CODE"] == cntr]
        if how == "name":
            hit = c[c["LAU_NAME"] == key]
        elif how == "names":                       # several districts, "Belgrade - <district>"
            hit = c[c["LAU_NAME"].isin([f"Belgrade - {k}" for k in key.split("|")])]
        elif how == "prefix":
            hit = c[c["LAU_NAME"].str.startswith(key)]
        else:
            hit = c[c["LAU_ID"].str.startswith(key)]
        if hit.empty:
            print("not found:", cntr, city)
        for _, h in hit.iterrows():
            rows.append({"country": "GR" if cntr == "EL" else cntr, "lau_id": h["LAU_ID"], "name": h["LAU_NAME"],
                         # `words` may quote the statement, which stays under its source's terms: not released
                         "city": city, "category": cat, "evidence": "", "year": 2026,
                         "basis": "City utility or city statement, found by web search", "source_url": url})
        print(f"{cntr} {city}: {len(hit)} LAU, {int(hit['POP_2021'].sum()):,} people -> {cat}")
    pd.DataFrame(rows).to_csv(ROOT / "data" / "places_cities_communes.csv", index=False)


if __name__ == "__main__":
    main()
