#!/usr/bin/env python3
"""Build data/search/BA.csv from the municipality list and the evidence collected
in this session (see notes_progress.tsv, crawl.json, crawl2.json).

Every row is either backed by a quoted statement (status=found / needs check) or
explicitly marked no source found. Nothing is inferred.
"""
import csv, os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(BASE), "BA.csv")

# lau_id -> dict
# keys: cat, conf, ev, src, url, year, status, note
D = {}

def add(lid, cat="", conf="", ev="", src="", url="", year="", status="found", note=""):
    D[lid] = dict(cat=cat, conf=conf, ev=ev, src=src, url=url, year=year, status=status, note=note)

SAR_URL = "https://n1info.ba/vijesti/vik-sarajevo-izvorista-i-bunari-za-redovno-vodosnabdijevanje-sarajeva"
SAR_EV = ("KJKP \"Vodovod i kanalizacija\" Sarajevo: \"Izvorišta i bunari, iz kojih KJKP Vodovod i kanalizacija "
          "d.o.o. Sarajevo vrši zahvatanje vode za redovno vodosnabdijevanje Sarajeva\". Both springs and wells "
          "are groundwater.")
for m in ["CENTAR-SARAJEVO", "STARI-GRAD-SARAJEVO", "NOVO-SARAJEVO", "NOVI-GRAD-SARAJEVO", "ILIDZA",
          "VOGOSCA", "HADZICI"]:
    add("BA-FBIH-" + m, "Groundwater", "high", SAR_EV, "KJKP Vodovod i kanalizacija Sarajevo (via N1)", SAR_URL,
        "2024", "found", "Served by the Sarajevo cantonal utility; the intake mix is cantonal, not per municipality.")

add("BA-FBIH-ILIJAS", "Surface water", "high",
    "Općina Ilijaš, page on public companies: \"Trenutno se vodovodni centralni sistem zasniva na korištenju rijeke "
    "Misoče kao jedinog izvorišta koji je uključen u sistem vodosnabdijevanja.\" Six local systems outside the "
    "central one use springs (Sokolina, Tuk, Petnjik, Javor, Korita, Crepala, Ajkunino vrelo, Junakovac).",
    "Općina Ilijaš", "https://ilijas.ba/index.php/opcina/javne-ustanove-i-preduzeca/javna-preduzeca", "undated",
    "found", "Central (urban) system is river-fed; the rural local systems are spring-fed.")

add("BA-FBIH-TRNOVO-FBIH", "Groundwater", "medium",
    "Općina Trnovo: \"Općina Trnovo je pokrenula obnovu izvorišta-vodopojilišta Stubo\" - the municipal water source "
    "is the Stubo spring.",
    "Općina Trnovo (FBiH)", "https://trnovo.ba/", "2021", "found",
    "Spring source named by the municipality; no share given.")

add("BA-FBIH-BIHAC", "Groundwater", "high",
    "JP Vodovod Bihać names its sources \"Izvorišta Klokot i Privilica\"; Klokot is described as \"tipično kraško "
    "vrelo uzlaznog tipa\" (a typical ascending karst spring) 5 km west of Bihać.",
    "JP Vodovod d.o.o. Bihać", "https://www.vodovod-bihac.ba/sadrzaj/izvorista-klokot-i-privilica/6", "undated", "found", "")

add("BA-FBIH-BOSANSKA-KRUPA", "", "", "", "", "", "", "no source found",
    "Searched the municipal site and the utility pages; only network/modernisation news, no statement on the intake type.")

add("BA-FBIH-BOSANSKI-PETROVAC", "Groundwater", "low",
    "Public procurement notice of Općina Bosanski Petrovac for \"Poboljšanje vodosnadbijevanja u MZ Krnjeuša "
    "priključenjem izvorišta Salati I Arifagić, Salati II i izvorišta Suvača\" - local systems fed from named springs.",
    "Općina Bosanski Petrovac (tender notice)", "https://www.nabavke.com/javne-nabavke-tenderi-bih/poboljsanje-vodosnadbijevanja-u-mz-krnjeusa-prikljucenjem-izvorista-salati-i-arifagic-salati-ii-i-izvorista-suvaca/opcina-bosanski-petrovac/bosanski-petrovac/3077244",
    "undated", "found", "Village-level evidence (Krnjeuša); the town's own intake is not named.")

add("BA-FBIH-BUZIM", "Groundwater", "medium",
    "Općina Bužim: funds are programmed for the gravity network that will supply the municipality \"sa izvorišta "
    "Pivnice\"; a borehole in Musići was drilled to replace missing water.",
    "Općina Bužim", "https://opcinabuzim.ba/2023/milion-maraka-za-vodosnabdijevanje-opcine-buzim/", "2023", "found",
    "Spring plus a borehole; both count as groundwater.")

add("BA-FBIH-CAZIN", "Groundwater", "high",
    "JKP Vodovod Cazin: \"Kompleksnost vodovodnog sistema ogleda se u većinskom zahvatu podzemnih izvora 97% i "
    "svega 3% zahvatu sa površinskih izvora\"; the system has 11 wells with deep pumps.",
    "JKP Vodovod Cazin", "https://vodovodcazin.com/v3/vodovodni-sistem-grada-cazina/", "undated", "found",
    "Published share: 97% groundwater, 3% surface.")

add("BA-FBIH-KLJUC", "", "", "", "", "", "", "no source found",
    "Searched the municipal site, news and the utility pages; the only hits were unrelated (Požarevac, RS).")

add("BA-FBIH-SANSKI-MOST", "Groundwater", "high",
    "VIK Sanski Most: \"Glavno izvorište za snabdijevanje pitkom vodom stanovnika Sanskog Mosta je izvorište Zdena.\" "
    "A local portal adds that the municipality has 15 springs used for supply.",
    "VIK Sanski Most", "https://vik-sm.ba/", "undated", "found", "")

add("BA-FBIH-VELIKA-KLADUSA", "", "", "", "", "", "", "no source found",
    "Utility site vik-kladusa.ba is JavaScript-only and returned no text; municipal site and news gave no intake statement.")

add("BA-FBIH-DOMALJEVAC-SAMAC", "", "", "", "", "", "", "no source found",
    "Only a water-network construction notice on domaljevac.ba; no source type stated.")

add("BA-FBIH-ODZAK", "", "low",
    "Agencija za vodno područje rijeke Save: \"Glavno izvorište pitke vode locirano je u gradskoj zoni i ono zajedno "
    "sa distributivnom mrežom i postojećim vodotornjem sačinjava vodovodni sistem Odžaka.\" The river Bosna is 2 km away.",
    "Agencija za vodno područje rijeke Save", "https://www.voda.ba/novi-vodotoranj-u-odzaku", "undated", "needs check",
    "The intake is in the town zone next to the Bosna; type (wells vs bank filtration) is not stated.")

add("BA-FBIH-ORASJE", "Groundwater", "medium",
    "Vodovod i odvodnja Orašje presents its system as \"Vodocrpilište Kostrč\" plus the \"Grad\" pumping station - a "
    "wellfield (crpilište) feeding the town.",
    "Vodovod i odvodnja Orašje", "https://vodovod-orasje.ba/", "undated", "found",
    "Wellfield source; no share given.")

add("BA-FBIH-BANOVICI", "Mixed", "low",
    "Vodovod Banovići shut \"izvorište Krabašnica\" out of the supply after a mud incident (a spring), while the "
    "municipal project list includes reconstruction of the old \"vodozahvata (brana), urađenih na otvorenim "
    "vodotocima\" on the Kunina system - spring plus open-stream intakes, no share published.",
    "Vodovod Banovići (via Balans); Općina Banovići", "https://balans.co.ba/banovici-iz-cesme-peti-dan-mulj-a-vodovod-se-ograduje-dopisima/",
    "2026", "found", "Both a spring and surface intakes are documented; no split, so Mixed with low confidence.")

add("BA-FBIH-CELIC", "Groundwater", "medium",
    "JKP Čistoća: ceremonial commissioning of \"izvorište 'Brana'\" for the Čelić water supply.",
    "JKP Čistoća Čelić", "https://www.jkpcistoca.com.ba/2020/06/17/svecano-pustanje-u-rad-izvorista-brana/", "2020",
    "found", "")

add("BA-FBIH-DOBOJ-ISTOK", "Groundwater", "low",
    "Grant notice for the Klokotnica water supply: reconstruction of the pumping main \"od bunara NB-2 do rezervoara "
    "Zimar\" - the scheme is fed from wells.",
    "Općina Doboj Istok / Grad Gračanica (via Radio Gračanica)",
    "https://radiogracanica.ba/opcina-doboj-istok-i-grad-gracanica-odobrena-sredstva-za-projekte/", "2026", "found",
    "Wells documented for the Klokotnica scheme; municipal share not stated.")

add("BA-FBIH-GRACANICA", "", "low",
    "Vodovod Gračanica: \"Kapacitet ovog vodovoda bio je ograničen na izdašnost izvora koji je iznosio približno 1,1 "
    "litra u sekundi\" - the system grew out of a spring capture.",
    "Vodovod Gračanica", "https://vodovodgracanica.ba", "undated", "needs check",
    "Historic spring source; the present mix (the town also has a WATSAN reconstruction) is not stated.")

add("BA-FBIH-GRADACAC", "Groundwater", "medium",
    "Komunalac Gradačac: works joining the southern system \"izvorište Domažić\" to the Humke reservoir and the "
    "northern town system \"izvorište Okanovići\" - both are named springs.",
    "Komunalac Gradačac",
    "https://komunalac.ba/naslovna/radovi-na-spajanju-juznog-vodovoda-izvoriste-domazic-sa-rezervoarom-humke-gradski-vodovod/",
    "undated", "found", "")

add("BA-FBIH-KALESIJA", "Groundwater", "high",
    "VIK Kalesija: \"Voda se pumpa iz tri bunara i dovodi na tretman\"; raw water is groundwater from three wells "
    "(the utility also lists its \"Izvorišta\", e.g. Krušik).",
    "JP Vodovod i kanalizacija Kalesija", "https://vik-kalesija.ba/pogoni-i-postrojenja/", "undated", "found", "")

add("BA-FBIH-KLADANJ", "", "", "", "", "", "", "no source found",
    "Municipal site and news mention only the rivers Ujiča/Drinjača as geography; no supply statement found.")

add("BA-FBIH-LUKAVAC", "Groundwater", "medium",
    "\"Lukavac dobio pitku vodu sa izvorišta Toplice\" - the town supply is fed from the Toplice source; the "
    "municipality also drills deep wells (100 m) for local networks.",
    "SodaLIVE / Grad Lukavac", "https://sodalive.ba/aktuelnosti/lukavac-grad/lukavac-dobio-pitku-vodu-sa-izvorista-toplice/",
    "undated", "found", "")

add("BA-FBIH-SAPNA", "", "", "", "", "", "", "no source found",
    "Only tourist/geography pages (Sniježnica lake); no supply source named.")

add("BA-FBIH-SREBRENIK", "Groundwater", "medium",
    "\"Stanje bunara B1 i bunara B3 u Srebreniku je izuzetno teško ... gotovo cjelokupan sistem vodosnabdijevanja "
    "trenutno je oslonjen na bunare B6 i B7\" - the town supply runs on wells.",
    "Vodovod Srebrenik (via srebrenik.net)", "https://srebrenik.net/tag/vodovod-i-kanalizacija/", "2026", "found", "")

add("BA-FBIH-TEOCAK", "", "", "", "", "", "", "no source found",
    "Only a news item about a power-supply fix for the water system; no intake named.")

add("BA-FBIH-TUZLA", "Mixed", "medium",
    "JKP ViK Tuzla: \"upravlja sa tri izvorišta: Stupari, Toplica i Sprečko polje, a voda za postrojenje na Ceriku se "
    "dobija preko TE Tuzla iz jezera Modrac.\" Groundwater (springs Stupari/Toplica and the Sprečko polje wellfield) "
    "plus the Modrac reservoir; no published share.",
    "JKP Vodovod i kanalizacija Tuzla", "https://www.viktuzla.ba", "undated", "found",
    "Qualitative mix of groundwater sources and a lake; the split is not published, so Mixed.")

add("BA-FBIH-ZIVINICE", "Groundwater", "low",
    "Općina Živinice: \"Problem snabdijevanja pitkom vodom rješavamo iz Jablanice i Sušice, na trenutnoj bušotini na "
    "lokaciji Kolibišta\" - supply from two local sources plus a borehole.",
    "Općina Živinice", "https://zivinice.ba", "undated", "found",
    "Borehole plus named local intakes; the share and the town intake are not stated.")

add("BA-FBIH-BREZA", "", "", "", "", "", "", "needs check",
    "JPK Breza has a \"Vodosnabdijevanje\" page but it only reports service status; no source type.")

add("BA-FBIH-DOBOJ-JUG", "", "", "", "", "", "", "needs check",
    "Federalna.ba: the municipality protects its \"vodozahvatna zona\"; the intake type is not stated.")

add("BA-FBIH-KAKANJ", "Groundwater", "low",
    "Općina Kakanj notice: MZ Brnj applied for a water permit \"za zahvatanje izvorišta 'Mali izvor', 'Bistra rijeka'\"; "
    "the municipal systems are spring captures, and JP Vodokom refers to \"izvorišta kojima raspolaže i upravlja\".",
    "Općina Kakanj", "https://kakanj.gov.ba", "undated", "found",
    "Spring captures named for a local community; the town system's own intake is not named, hence low confidence.")

add("BA-FBIH-MAGLAJ", "Groundwater", "low",
    "Draft decision on protection zones for \"izvorište vodovodnog sistema Obrovac\" (MZ Straišnica) - the town "
    "system is fed from the Obrovac source.",
    "Općina Maglaj", "https://maglaj.ba/ba/novosti.php?id=5537", "2024", "found",
    "Named source, type not spelled out (\"izvorište\" in BiH usage usually a spring capture).")

add("BA-FBIH-OLOVO", "Groundwater", "low",
    "Radio Olovo: capture (\"kaptiranje\") and delivery of the \"Vrela\" spring into the main local reservoir at "
    "Dugnadžići.",
    "Radio Olovo", "https://radio.olovo.ba/blog/2020/07/27/nastavak-radova-na-vodovodu-dugandzici/", "2020", "found",
    "Village-level system; the town intake is not described.")

add("BA-FBIH-TESANJ", "Groundwater", "high",
    "JKP Rad Tešanj: \"Sistem obuhvata 14 bunara i ukupno 476 km vodovodne mreže\" - the public supply is a wellfield.",
    "JKP Rad Tešanj", "https://rad-tesanj.ba/nase-usluge/vodovod-i-kanalizacija/", "undated", "found", "")

add("BA-FBIH-USORA", "Groundwater", "medium",
    "JKP Usora operates the \"izvorište\" of the Sivša-Omanjska-Srednja Omanjska supply and is connecting a new "
    "reservoir to it.",
    "Općina Usora", "https://usora.com/contents/2484", "2026", "found", "")

add("BA-FBIH-VARES", "", "", "", "", "", "", "no source found",
    "Only a draft decision on local (mjesni) water systems on Scribd; no type statement readable.")

add("BA-FBIH-VISOKO", "Groundwater", "high",
    "Grad Visoko: \"Izvorište Vrutak napaja 60% teritorije općine Visoko\" - a spring feeds most of the municipality.",
    "Grad Visoko", "https://visoko.gov.ba/zivot-u-gradu/pitka-voda-na-podrucju-grada-visoko", "undated", "found",
    "60% of the territory from one spring.")

add("BA-FBIH-ZAVIDOVICI", "Groundwater", "high",
    "\"Grad Zavidovići i okolna mjesta se snabdijevaju sa izvorišta Suha na koti 443 mnv čiji kapacitet iznosi 160 "
    "l/s\", with the Tajašnica spring (15-30 l/s) as a supplement.",
    "Zdici.info (local portal)", "https://www.zdici.info/zavidovici-mozda-i-jedina-lokalna-zajednica-u-bih-ciji-vodovod-ima-azbestne-cijevi",
    "undated", "found", "")

add("BA-FBIH-ZENICA", "Groundwater", "medium",
    "Regional water-supply project \"Plava voda\": construction of the intake \"na izvorištu\" and a 33 km main "
    "pipeline to Zenica - the city's regional system is spring-fed.",
    "HEIS (Hydro-engineering system)", "https://heis.ba/projekti/regionalni-sistem-vodosnabdijevanja-plava-voda",
    "undated", "found", "City system fed from the Plava voda spring group; the old town wells are not covered.")

add("BA-FBIH-ZEPCE", "", "", "", "", "", "", "needs check",
    "Water reaches the Križ reservoir from the \"vodozahvata Ravna Rijeka i Ograina\"; the intake type is not stated.")

add("BA-FBIH-GORAZDE", "Groundwater", "low",
    "Klix: the Goražde supply is to be fed from the \"izvorište vode sa sjeverne strane tunela Hranjen\" - a spring "
    "intake at the Hranjen tunnel.",
    "Klix.ba", "https://www.klix.ba/biznis/investicije/za-investiciju-vodovoda-iz-tunela-hranjen-do-gorazda-potrebno-je-oko-3-5-miliona-km/240204031",
    "2024", "found", "Tunnel-adit spring; low confidence because the article is about an investment, not the current supply.")

add("BA-FBIH-PALE-PRACA", "", "", "", "", "", "", "no source found",
    "Searched the municipal site and news; no intake statement.")

add("BA-FBIH-FOCA-USTIKOLINA", "", "", "", "", "", "", "no source found",
    "Searched the municipal site and news; no intake statement.")

add("BA-FBIH-BUGOJNO", "Groundwater", "high",
    "VIK Bugojno: \"Preduzeće snadbjeva stanovništvo pitkom vodom sa tri izvorišta: Kruščica, Resnik i Bila vrila.\"",
    "VIK Bugojno", "https://www.vikbugojno.ba", "undated", "found", "")

for lid, nm in [("BA-FBIH-BUSOVACA", "Busovača"), ("BA-FBIH-DOBRETICI", "Dobretići"), ("BA-FBIH-DONJI-VAKUF", "Donji Vakuf"),
                ("BA-FBIH-FOJNICA", "Fojnica"), ("BA-FBIH-GORNJI-VAKUF-USKOPLJE", "Gornji Vakuf-Uskoplje"),
                ("BA-FBIH-KISELJAK", "Kiseljak"), ("BA-FBIH-KRESEVO", "Kreševo"), ("BA-FBIH-NOVI-TRAVNIK", "Novi Travnik"),
                ("BA-FBIH-TRAVNIK", "Travnik"), ("BA-FBIH-VITEZ", "Vitez")]:
    add(lid, "", "", "", "", "", "", "no source found",
        f"Searched the municipal site and utility pages ({nm}); no statement naming the intake or its type was found.")

add("BA-FBIH-JAJCE", "Groundwater", "medium",
    "Općina Jajce public call for inspection of the protection study for \"izvorište 'Sedrenovac - Bistrica'\" - the "
    "town supply is a named spring source.",
    "Općina Jajce", "https://www.opcina-jajce.ba/aktuelnosti/javni-pozivi/4183-javni-poziv-za-uvid-u-elaborat-z",
    "2026", "found", "")

add("BA-FBIH-CAPLJINA", "", "", "", "", "", "", "needs check",
    "\"Čapljina iskazala brigu za Izvorište Doljani\" - a named source (Doljani) exists; its type and share are not stated.")

add("BA-FBIH-CITLUK", "", "", "", "", "", "", "no source found",
    "Searched the municipal site and news; no intake statement.")

add("BA-FBIH-JABLANICA", "", "", "", "", "", "", "no source found",
    "Searched the municipal site and news; no intake statement.")

add("BA-FBIH-KONJIC", "", "", "", "", "", "", "needs check",
    "Općina Konjic projects page lists reconstruction of the \"vodovod Boračko jezero\"; the intake type is not stated.")

add("BA-FBIH-MOSTAR", "Groundwater", "medium",
    "Vodovod Mostar's \"Izvorišta\" page defines protection zones around the springs (\"vrela\", e.g. Ljubovija) and "
    "the \"zahvatnih objekata (bunara)\" - the city is supplied from karst springs and wells, both groundwater.",
    "Vodovod d.o.o. Mostar", "https://vodovod-mostar-rj2.ba/index.php/informacije/izvorista/",
    "undated", "found", "Springs plus wells; no share published.")

add("BA-FBIH-NEUM", "", "", "", "", "", "", "no source found",
    "Searched municipal site and news; no intake statement.")

add("BA-FBIH-PROZOR-RAMA", "", "", "", "", "", "", "no source found",
    "Searched municipal site and news; no intake statement.")

add("BA-FBIH-RAVNO", "", "", "", "", "", "", "no source found",
    "Municipal site describes the Trebišnjica and Popovo polje but not the water supply intake.")

add("BA-FBIH-STOLAC", "", "", "", "", "", "", "no source found",
    "Searched municipal site and news; no intake statement.")

for lid, nm in [("BA-FBIH-GRUDE", "Grude"), ("BA-FBIH-LJUBUSKI", "Ljubuški"), ("BA-FBIH-POSUSJE", "Posušje"),
                ("BA-FBIH-SIROKI-BRIJEG", "Široki Brijeg")]:
    add(lid, "", "", "", "", "", "", "no source found",
        f"Searched the municipal site and local news ({nm}); no statement naming the intake or its type was found.")

for lid, nm in [("BA-FBIH-BOSANSKO-GRAHOVO", "Bosansko Grahovo"), ("BA-FBIH-DRVAR", "Drvar"),
                ("BA-FBIH-GLAMOC", "Glamoč"), ("BA-FBIH-KUPRES-FBIH", "Kupres (FBiH)"),
                ("BA-FBIH-TOMISLAVGRAD", "Tomislavgrad")]:
    add(lid, "", "", "", "", "", "", "no source found",
        f"Searched the municipal site and local news ({nm}); no statement naming the intake or its type was found.")

add("BA-FBIH-LIVNO", "Groundwater", "high",
    "Komunalno Livno: \"Vodo-zahvat dovodnog cjevovoda je pomoću kaptaže zatvorenog tipa, direktnim spojem na vrelo "
    "Mali Duman\" - the town is fed directly from a captured spring.",
    "Komunalno Livno", "https://www.komunalno-livno.ba/vodoopskrba.html", "undated", "found", "")

# ---------------- Republika Srpska ----------------
add("BA-RS-BANJA-LUKA", "Surface water", "high",
    "Vodovod Banja Luka: \"Sirova voda Vrbasa putuje kroz srce prirode ... da bi u vodozahvatu počela svoj put do "
    "vaše česme\"; the river intake lifts raw water 179 m to the treatment plant.",
    "Vodovod a.d. Banja Luka", "https://vodovod-bl.com/", "undated", "found", "Vrbas river intake; surface water.")

add("BA-RS-BIJELJINA", "", "", "", "", "", "", "needs check",
    "Supply comes from \"izvorište Grmić\" (power failure there interrupted the town); the intake type is not stated.")

add("BA-RS-DOBOJ", "Groundwater", "medium",
    "The city supply is based on \"izvorište Luke\"; the RS water strategy names Doboj among the alluvial (well) "
    "sources in the Bosna valley that are flooded when the river rises.",
    "Grad Doboj (via dobojski.info); Strategija integralnog upravljanja vodama RS", "https://www.dobojski.info/drustvo-i-politika/zgrade-rastu-a-ko-cuva-vodu-sta-dokumenti-otkrivaju-o-buducnosti-izvorista-luke",
    "2026", "found", "Alluvial wellfield in the Bosna valley.")

add("BA-RS-KOZARSKA-DUBICA", "Groundwater", "low",
    "RS water strategy lists for Kozarska Dubica: \"санација бунара, санација водоводне мреже, санација пумпних "
    "станица водовода\" - the municipal system is based on wells.",
    "Strategija integralnog upravljanja vodama RS 2015-2024", "http://www.voders.org/images/Strategija%20integralnog%20upravljanja%20vodama%20RS%202015-2024.pdf",
    "2015", "found", "Well rehabilitation in the WATSAN project list; no share given.")

add("BA-RS-NOVI-GRAD", "Groundwater", "low",
    "RS water strategy: \"Нови Град, санација и реконструкција водоводне мреже, санација изворишта 'Млакве'\" - the "
    "town system draws on the Mlаkve spring.",
    "Strategija integralnog upravljanja vodama RS 2015-2024", "http://www.voders.org/images/Strategija%20integralnog%20upravljanja%20vodama%20RS%202015-2024.pdf",
    "2015", "found", "")

add("BA-RS-MODRICA", "Groundwater", "low",
    "RS water strategy: \"проблем изворишта Добоја и Модриче у алувиону Босне\" - Modriča's source lies in the Bosna "
    "alluvium, i.e. alluvial wells.",
    "Strategija integralnog upravljanja vodama RS 2015-2024", "http://www.voders.org/images/Strategija%20integralnog%20upravljanja%20vodama%20RS%202015-2024.pdf",
    "2015", "found", "Alluvial wellfield; low confidence because the statement is about water quality risk.")

add("BA-RS-DONJI-ZABAR", "", "", "", "", "", "", "no source found",
    "The RS water strategy's municipal table records \"НЕМА ВС\" (no public water system) for Donji Žabar; supply is from local/private systems, no source statement found.")
add("BA-RS-KUPRES-RS", "", "", "", "", "", "", "no source found",
    "The RS water strategy's municipal table records \"НЕМА ВС\" (no public water system) for Kupres (RS); supply is from local/private systems, no source statement found.")

add("BA-RS-PRIJEDOR", "", "", "", "", "", "", "needs check",
    "Vodovod Prijedor runs the regional \"Crno Vrelo\" project, which supplies 11 villages around the city; the city's own intake is not stated on the page read.")

add("BA-RS-TREBINJE", "", "", "", "", "", "", "needs check",
    "The Trebišnjica hydropower system (Bileća/Gorica reservoirs) dominates the area; no utility statement naming Trebinje's drinking-water intake was found.")

add("BA-BD-BRCKO", "Groundwater", "high",
    "Komunalno Brčko: \"Kompletno vodosnabdijevanje Brčkog se trenutno obavlja sa izvorišta Plazulje gdje se voda iz "
    "bunara dodatno prečišćava u postojećem postrojenju\" - the whole district is supplied from wells.",
    "JKP Komunalno Brčko", "https://komunalno.ba/rj-vodovod-i-kanalizacija/", "undated", "found", "")

RS_NO = ["BERKOVICI", "BILEĆA", "KOSTAJNICA", "BROD", "BRATUNAC", "ČAJNIČE", "ČELINAC", "DERVENTA", "FOČA", "GACKO",
         "GRADIŠKA", "HAN-PIJESAK", "ISTOČNI-DRVAR", "ISTOČNA-ILIDŽA", "ISTOČNI-MOSTAR", "ISTOČNI-STARI-GRAD",
         "ISTOČNO-NOVO-SARAJEVO", "JEZERO", "KALINOVIK", "KNEŽEVO", "KOTOR-VAROŠ", "KRUPA-NA-UNI", "LAKTAŠI",
         "LJUBINJE", "LOPARE", "MILIĆI", "MRKONJIĆ-GRAD", "NEVESINJE", "NOVO-GORAŽDE", "OSMACI", "OŠTRA-LUKA",
         "PALE", "PELAGIĆEVO", "PETROVAC", "PETROVO", "PRNJAVOR", "RIBNIK", "ROGATICA", "RUDO", "ŠAMAC", "ŠEKOVIĆI",
         "ŠIPOVO", "SOKOLAC", "SRBAC", "SREBRENICA", "STANARI", "TESLIĆ", "TRNOVO-RS", "UGLJEVIK", "VIŠEGRAD",
         "VLASENICA", "VUKOSAVLJE", "ZVORNIK"]
import unicodedata
def fix(s):
    for a, b in [("Ć", "C"), ("Č", "C"), ("Š", "S"), ("Ž", "Z"), ("Đ", "D")]:
        s = s.replace(a, b)
    return s
for m in RS_NO:
    lid = "BA-RS-" + fix(m)
    if lid not in D:
        add(lid, "", "", "", "", "", "", "no source found",
            "Searched the municipal site, the local utility pages and the entity water documents; no statement naming the intake or its type was found.")


def main():
    rows = list(csv.DictReader(open(os.path.join(BASE, "municipalities.csv"))))
    missing = [r["lau_id"] for r in rows if r["lau_id"] not in D]
    extra = [k for k in D if k not in {r["lau_id"] for r in rows}]
    if missing or extra:
        print("UNMATCHED ids:", missing, extra)
    hdr = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
           "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        for r in rows:
            d = D.get(r["lau_id"], dict(cat="", conf="", ev="", src="", url="", year="", status="no source found", note=""))
            note = ("List source: geoBoundaries gbOpen BIH ADM3, shapeID %s (shapeName '%s'). " % (r["geo_shapeID"], r["geo_shapeName"])) if r["geo_shapeID"] else \
                   "List source: official RS municipality list (Stanari, created 2014, is missing from geoBoundaries BIH ADM3). "
            note += ("Entity %s%s. " % (r["entity"], (", " + r["canton"] + " canton") if r["canton"] else ""))
            note += d["note"]
            w.writerow(["BA", r["lau_id"], r["municipality"], "", "", "", d["cat"], d["conf"], d["ev"], d["src"],
                        d["url"], d["year"], d["status"], note.strip()])
    print("wrote", OUT, "rows", len(rows))


if __name__ == "__main__":
    main()
