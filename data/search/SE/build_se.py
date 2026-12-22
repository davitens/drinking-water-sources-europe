"""Sweden: write data/search/SE.csv from the statements below.

    python data/search/SE/build_se.py

Sweden has no open register of waterworks and intakes (SGU's Vattentäktsarkivet and Svenskt Vatten's VASS need an
account; see SE/leads.md). The file is filled from bulk suppliers' and regional plans' statements, each applied to the
municipalities it names as served, and then from municipal and utility pages, one municipality at a time.

Each statement in STATEMENTS gives the category, the quote, the source and the municipalities (by LAU name) it covers.
A municipality named by two statements keeps the first one. Municipalities named by no statement are written as
`no source found` / `not searched (time box)`.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "SE.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

STOCKHOLM_PLAN = "https://www.regionstockholm.se/4a8912/siteassets/regional-utveckling/regional-utveckling/regional-vattenforsorjningsplan.pdf"
ESKER = ("esker groundwater strengthened by artificial infiltration of surface water, no shares given; typed "
         "Groundwater because the source calls the supply groundwater (artificial recharge alone would count as "
         "surface water)")
SYDVATTEN_2025 ="https://sydvatten.se//app/uploads/2026/04/Sydvatten_Hallbarhets_Arsredovisning_2025_lankad.pdf"

# dict keys: names (LAU names), category, confidence, evidence, source_name, source_url, year, status, notes, water_body
STATEMENTS = [
    dict(names=["Upplands Väsby", "Vallentuna", "Österåker", "Värmdö", "Järfälla", "Ekerö", "Huddinge", "Botkyrka",
                "Salem", "Haninge", "Tyresö", "Upplands-Bro", "Nykvarn", "Täby", "Danderyd", "Sollentuna",
                "Stockholm", "Södertälje", "Nacka", "Sundbyberg", "Solna", "Lidingö", "Vaxholm", "Sigtuna",
                "Nynäshamn", "Knivsta"],
         category="Surface water", confidence="low",
         evidence="Regional water-supply plan for Stockholm county: three producers, Norrvatten, Stockholm Vatten och "
                  "Avfall and Telge Nät, account for 95% of production, and 'all 26 municipalities of the county and "
                  "two outside it (Knivsta and Strängnäs) receive drinking water from one of them' (Alla 26 kommuner i "
                  "länet och två kommuner utanför länet (Knivsta och Strängnäs) erhåller dricksvatten från någon av "
                  "dessa). 'The predominant part of the producers' raw water is taken from Östra Mälaren' (En "
                  "övervägande del av vattenproducenternas råvatten tas från Östra Mälaren); a smaller part, from "
                  "Södra Mälaren, is infiltrated into the Malmsjöåsen esker (artificial groundwater).",
         source_name="Region Stockholm, Regional vattenförsörjningsplan för Stockholms län",
         source_url=STOCKHOLM_PLAN, year="2023", status="found",
         notes="region-wide: Regional vattenförsörjningsplan för Stockholms län (2023), section 8.1; utility-level "
               "(bulk producers); the plan notes that some municipalities still produce part of their own water and "
               "that about 5% of the county's people have private wells; artificial groundwater from Mälaren counts "
               "as surface water",
         water_body="Mälaren"),
    dict(names=["Bjuv", "Burlöv", "Båstad", "Eslöv", "Helsingborg", "Höganäs", "Kävlinge", "Landskrona", "Lomma",
                "Lund", "Malmö", "Staffanstorp", "Svalöv", "Svedala", "Vellinge", "Ängelholm"],
         category="Surface water", confidence="low",
         evidence="Sydvatten 'produces drinking water for 17 municipalities in western Skåne' (producerar dricksvatten "
                  "till 17 kommuner i västra Skåne); 'the water is taken from Bolmen in Småland and Vombsjön in Skåne, "
                  "with Ringsjön in Skåne as reserve source' (Vattnet hämtas från Bolmen i Småland och Vombsjön i "
                  "Skåne, med Ringsjön i Skåne som reservvattentäkt). The municipality is listed among the 17 owners "
                  "it supplies.",
         source_name="Sydvatten AB, Hållbarhets- och årsredovisning 2025",
         source_url=SYDVATTEN_2025, year="2025", status="found",
         notes="region-wide: Sydvatten owner municipalities (annual report 2025, p. 5); utility-level (bulk supplier); "
               "some owners also run their own groundwater works, shares per municipality not given",
         water_body="Bolmen; Vombsjön"),
]

# one municipality each: (LAU name, category, confidence, evidence, source_name, source_url, year, notes, water_body)
SINGLE = [
    ("Linköping", "Surface water", "high",
     "Tekniska verken: 'Linköping has two waterworks, Råberga and Berggården, which get their water from two different "
     "water systems, Stångån and Motala ström' (Linköping har två vattenverk – Råberga och Berggården – som får sitt "
     "vatten från två olika vattensystem, Stångån och Motala ström).",
     "Tekniska verken i Linköping (press release 'Dricksvattnet i Linköping 150 år')",
     "https://via.tt.se/pressmeddelande/4379321/dricksvattnet-i-linkoping-150-ar?publisherId=2746664", "2025",
     "the two works supply the city of Linköping", "Stångån; Motala ström"),
    ("Västerås", "Surface water", "medium",
     "Västerås water-services plan (Mälarenergi Vatten): 'the water comes mainly from Mälaren' (Vattnet kommer "
     "huvudsakligen från Mälaren); the raw water 'taken from Mälaren is treated and infiltrated into Badelundaåsen', "
     "where artificial groundwater forms and mixes with natural groundwater.",
     "Mälarenergi Vatten AB, Vattentjänstplan Västerås kommun (samrådsunderlag)",
     "https://www.vasteras.se/download/18.5ceae95819e6328a524cdce/1780485531792/Samr%C3%A5dsunderlag%20Vattentj%C3%A4nstplan%20V%C3%A4ster%C3%A5s%20kommun.pdf",
     "2026", "artificial recharge from Mälaren counts as surface water", "Mälaren"),
    ("Uppsala", "Groundwater", "low",
     "Uppsala Vatten: 'of those with municipal drinking water, more than 95 percent get it from wells in Uppsalaåsen and "
     "Vattholmaåsen' (mer än 95 procent sitt dricksvatten från brunnar i Uppsalaåsen och Vattholmaåsen). Uppsala "
     "municipality's VA 2050 report: 'artificial infiltration corresponds to 40-50% of water production' (Konstgjord "
     "infiltration motsvarar 40-50% av vattenproduktionen), infiltrated from Fyrisån.",
     "Uppsala Vatten, Dricksvattendirektivet page", "https://www.uppsalavatten.se/dricksvatten", "2026",
     "natural esker groundwater about 50-60% and artificial recharge from Fyrisån/Tämnaren 40-50% (share from "
     "https://www.uppsala.se/contentassets/b493ca349da240448a5547f85c6e3a6d/op2016-underlagsrapport-va-2050-i-uppsala-kommun.pdf); "
     "close to Mixed", ""),
    ("Örebro", "Surface water", "high",
     "Örebro municipality: 'Örebro municipality's main waterworks takes in surface water from Svartån for drinking-water "
     "production. We also have three smaller waterworks in the countryside where groundwater is used' (Örebro kommuns "
     "huvudvattenverk tar in ytvatten från Svartån för dricksvattenproduktionen).",
     "Örebro kommun, Ditt dricksvatten", "https://www.orebro.se/dricksvatten", "2026",
     "the county plan says surface water is infiltrated into eskers above all in Örebro, Kumla and Karlskoga", "Svartån"),
    ("Norrköping", "Surface water", "medium",
     "'Norrköping is supplied with drinking water from Borgs vattenverk. Raw water for the waterworks is taken from the "
     "surface-water intake Glan, i.e. from Motala Ström and the lake Glan' (Norrköping förses med dricksvatten från "
     "Borgs vattenverk. Råvatten till vattenverket tas från ytvattentäkt Glan).",
     "Trafikverket, PM Ostlänken Norrköping (fråga 2a), dricksvattenförsörjning",
     "https://bransch.trafikverket.se/contentassets/8490789c802d4f2d87183828d22eb805/pm-fraga-2a-norrkoping.pdf",
     "undated", "", "Motala ström; Glan"),
    ("Borås", "Surface water", "medium",
     "Borås water-services plan: 'drinking-water supply ... in Borås municipality is today mainly from Öresjö with "
     "Ärtingen as reserve source. Both are surface-water sources, while smaller parts of the municipality are supplied "
     "from groundwater sources in Dalsjöfors, Bredared and Rångedala' (sker idag i huvudsak från Öresjö).",
     "Borås Stad, Vattentjänstplan – plan", "https://www.boras.se/download/18.23bdc22d19998e17cfe30443/1759490398352/Vattentj%C3%A4nstplan%20-%20plan.pdf",
     "2025", "", "Öresjö"),
    ("Göteborg", "Surface water", "high",
     "Göteborgs Stad, Kretslopp och vatten: 'there are small amounts of PFAS in our raw water from Göta älv and "
     "Delsjöarna' (vårt råvatten från Göta älv och Delsjöarna).",
     "Göteborgs Stad (press release on PFAS in drinking water)",
     "https://goeteborgs-stad.mynewsdesk.com/pressreleases/goeteborgs-dricksvatten-klarar-kommande-graensvaerde-foer-pfas-med-marginal-3296121",
     "2024", "", "Göta älv; Delsjöarna"),
    ("Mölndal", "Surface water", "medium",
     "Mölndal municipal water-supply plan: 'the ordinary water source is Rådasjön. Rådasjön is part of the Mölndalsån "
     "water system' (Ordinarie vattentäkt är Rådasjön); drinking water bought from Göteborg is about 350,000 m3 a "
     "year, as a complement.",
     "Mölndals stad, Vattenförsörjningsplan för Mölndals stad (remissversion)",
     "https://www4.goteborg.se/prod/intraservice/namndhandlingar/samrumportal.nsf/3FFC21880FF2DAB0C125896D004440B6/$File/9.%20Bilaga%202.%20Vattenforsorjningsplan%20for%20Molndals%20stad%20remissversion.pdf",
     "undated", "Göteborg's water, bought as a complement, is also surface water (Göta älv, Delsjöarna)", "Rådasjön"),
    ("Kungälv", "Surface water", "medium",
     "Kungälv water-supply plan: the council decided 'that Göta älv shall remain the main water source for the ordinary "
     "water supply' (att Göta älv fortsatt ska vara huvudvattentäkt för den ordinarie vattenförsörjningen); 'Dösebacka "
     "waterworks uses water from Göta älv that has undergone artificial infiltration'. Two smaller works (Lysegården, "
     "Marstrand) stay in operation.",
     "Kungälvs kommun, Vattenförsörjningsplan",
     "https://www.kungalv.se/siteassets/dokument/kommun-och-politik/styrdokument/renhallning-och-vatten/vattenforsorjningsplan.pdf",
     "undated", "artificial infiltration of river water counts as surface water", "Göta älv"),
    ("Partille", "Surface water", "medium",
     "Partille kommun: 'Partille municipality produces about 75 percent of its drinking water. The raw water is taken "
     "from Kåsjön ... The remaining water is bought from Göteborgs Stad' (Partille kommun producerar cirka 75 procent av "
     "sitt dricksvatten. Råvattnet tas från Kåsjön).",
     "Partille kommun (news 'Bevattningsförbud i Partille har effekt')",
     "https://www.mynewsdesk.com/se/partillekommun/news/bevattningsfoerbud-i-partille-har-effekt-318357", "undated",
     "Kåsjön is a spring-fed lake (källsjö) with no inflowing streams; the intake is from the lake, so surface water; "
     "the bought water (Göteborg) is surface water too", "Kåsjön"),
    ("Öckerö", "Surface water", "low",
     "Göteborgs Stad, Kretslopp och vatten: the new contracts 'are based on Öckerö buying all its drinking water from "
     "Göteborg' (Avtalsförslagen bygger på att Öckerö köper allt dricksvatten från Göteborg); Göteborg's raw water is "
     "from Göta älv and Delsjöarna.",
     "Göteborgs Stad, Kretslopp och vatten, tjänsteutlåtande: nya avtal för dricksvattenförsäljning till grannkommuner",
     "https://www4.goteborg.se/prod/intraservice/namndhandlingar/samrumportal.nsf/60F4E7D13683C373C1258C7C00428A88/$File/12.%20Information%20om%20forslag%20till%20nya%20avtal%20for%20dricksvattenforsaljning%20till%20grannkommuner.pdf",
     "2025", "utility-level (bulk supplier Göteborg)", "Göta älv; Delsjöarna"),
    ("Halmstad", "Groundwater", "high",
     "Halmstad plan for water and sewerage: 'In Halmstad today 100% of the drinking water comes from groundwater' (I "
     "Halmstad idag kommer 100 % av dricksvattnet från grundvatten).",
     "Halmstads kommun, Plan för vatten och VA (kommunfullmäktige, anpassad version)",
     "https://www.halmstad.se/download/18.2c1c1ff017db93c146b269de/1787671227033/plan-for-vatten-och-va-kommunfullmaktige-halmstads-kommun-anpassad.pdf",
     "2022", "", ""),
    ("Eskilstuna", "Groundwater", "low",
     "Eskilstuna council minutes 2021-02-04: 'Hyndevad water source is Eskilstuna municipality's main water source and "
     "supplies about 85,000 people ... drinking-water supply at Hyndevad is based on abstraction of groundwater in "
     "Strömsholmsåsen from several wells. The natural groundwater is strengthened by artificial infiltration with "
     "surface water from Hyndevadsån' (baseras på uttag av grundvatten i Strömsholmsåsen ... Det naturliga "
     "grundvattnet förstärks genom konstgjord infiltration).",
     "Eskilstuna kommun, kommunfullmäktiges protokoll 2021-02-04 (§1, grundvattenskydd Hyndevad)",
     "https://www.eskilstuna.se/download/18.5d6370d1784af9360f1d18f/1619185925878/Kommunfullm%C3%A4ktiges%20sammantr%C3%A4desprotokoll%202021-02-04%20-%20omedelbar%20justering.pdf",
     "2021", ESKER, ""),
    ("Sundsvall", "Groundwater", "medium",
     "MittSverige Vatten & Avfall: 'Sundsvall and Timrå have a unique nature that gives lots of naturally clean "
     "groundwater via the large flows of Indalsälven and Ljungan. It is purified through gravel eskers ... The water is "
     "then pumped up from the ground through groundwater wells' (massor av naturligt rent grundvatten via Indalsälvens "
     "och Ljungans stora flöden).",
     "MittSverige Vatten & Avfall (MSVA), 'Ett av Europas bästa vatten finns i kranen'",
     "https://msva.se/vatten-och-avlopp/ett-av-europas-basta-vatten-finns-i-kranen", "undated",
     "utility-level (MSVA serves Sundsvall and Timrå); river-induced groundwater in eskers", ""),
    ("Timrå", "Groundwater", "low",
     "MittSverige Vatten & Avfall: 'Sundsvall and Timrå have a unique nature that gives lots of naturally clean "
     "groundwater via the large flows of Indalsälven and Ljungan ... pumped up from the ground through groundwater "
     "wells'.",
     "MittSverige Vatten & Avfall (MSVA), 'Ett av Europas bästa vatten finns i kranen'",
     "https://msva.se/vatten-och-avlopp/ett-av-europas-basta-vatten-finns-i-kranen", "undated",
     "utility-level (MSVA serves Sundsvall and Timrå)", ""),
    ("Växjö", "Groundwater", "medium",
     "Växjö kommun: 'Bergaåsen supplies not only Växjö town with drinking water, but also Gemla, Ingelstad, Nöbbele, "
     "Åby, Vederslöv and Tävelsås' (Bergaåsen förser inte bara Växjö stad med dricksvatten); 'groundwater levels in "
     "Bergaåsen are very low, which strains drinking-water production'.",
     "Växjö kommun (press release 13 Nov 2026, 'Låga grundvattennivåer kräver åtgärder')",
     "https://via.tt.se/pressmeddelande/4640455/laga-grundvattennivaer-kraver-atgarder-dricksvatten-far-inte-anvandas-till-naturisar-i-vinter?publisherId=3236898",
     "2026", "", ""),
    ("Luleå", "Groundwater", "low",
     "Luleå VA plan 2040: '9 water sources together supply about 72,000 people, i.e. 90% of residents; Gäddvik "
     "waterworks supplies about 68,500 people; 97% of subscribers receive drinking water based on groundwater' (97% av "
     "abonnenterna erhåller ett dricksvatten baserat på grundvatten).",
     "Luleå kommun, VA-plan 2040 – Plan för allmän VA-anläggning",
     "https://gymnasieskola.lulea.se/download/18.6d41d463192b543575016b8a/1731426951907/VA-plan%202040%20-%20Plan%20f%C3%B6r%20allm%C3%A4n%20VA-anl%C3%A4ggning.pdf",
     "2024", ESKER + "; Gäddvik is strengthened by artificial infiltration of Luleälven water (protection-area "
     "decision https://www.lulea.se/download/18.2b7bdc7f183d5df682e480f2/1641810349534/2014%20Beslut%20om%20skyddsf%C3%B6reskrifter%20f%C3%B6r%20G%C3%A4ddviks%20grundvattent%C3%A4kt%20i%20Lule%C3%A5%20kommun.pdf)", ""),
    ("Umeå", "Groundwater", "low",
     "Vakin/Umeå: 'if the groundwater in Vindelälvsåsen became polluted or unfit, about 90% of Umeå municipality' would "
     "be without water (Om grundvattnet i Vindelälvsåsen blir förorenat eller otjänligt skulle cirka 90% av Umeå "
     "kommun...); 'river water is pumped up to infiltration ponds on the esker to avoid groundwater lowering'.",
     "Vakin / Umeå kommun, brochure 'Vindelälvens vattenskyddsområde'",
     "https://www.vakin.se/download/18.c0155ee182c49336f08bd6/1520350493062/Vindel%C3%A4lvens%20vattenskyddsomr%C3%A5de.pdf",
     "undated", ESKER, ""),
    ("Karlskrona", "Surface water", "medium",
     "Länsstyrelsen Blekinge: 'Lyckebyån is a surface-water source used for the water supply of Karlskrona town and for "
     "artificial infiltration' (Lyckebyån är en ytvattentäkt som används för vattenförsörjning av Karlskrona tätort).",
     "Länsstyrelsen Blekinge, limnisk värdetrakt KC0010 Lyckebyån",
     "https://ext-dokument.lansstyrelsen.se/Blekinge/GI/limnisk/KC0010_Lyckebyan.pdf", "undated",
     "the town is most of the municipality's population", "Lyckebyån"),
    ("Kalmar", "Surface water", "medium",
     "Region Kalmar län: 'Kalmar Vatten AB – takes water from Ljungbyån and reserve from Värnanäs', a surface-water works "
     "'central for Kalmar town' (Kalmar Vatten AB – Tar vatten från Ljungbyån ... Ytvattenverk ... Centralt för Kalmar "
     "tätort).",
     "Region Kalmar län, Livsmedelsstrategi bilaga 1: Vatten",
     "https://utveckling.regionkalmar.se/globalassets/utvecklingsomraden/naringsliv-och-innovation/livsmedelsstrategin/bilaga-1.-vatten.pdf",
     "undated", "", "Ljungbyån"),
    ("Trollhättan", "Surface water", "medium",
     "Trollhättan detailed plan for Överby waterworks: 'The waterworks has existed since 1962 and produces drinking "
     "water for about 50,000 people with water taken from Göta älv' (producerar dricksvatten till cirka 50 000 personer "
     "med vatten som hämtas från Göta älv); a new works will take raw water from Vänern.",
     "Trollhättans Stad / Trollhättan Energi, Detaljplan för Överby 7:9 m.fl., planbeskrivning (antagandehandling)",
     "https://www.trollhattan.se/globalassets/dokument/bygga-bo-och-miljo/stadsbyggnad/detaljplaner/overby-vattenverk/d2_2023-a.planbeskrivning.pdf",
     "2023", "", "Göta älv"),
    ("Skövde", "Surface water", "high",
     "Skövde audit 2023: 'Skövde municipality has no waterworks of its own but is a member of the municipal federation "
     "Skaraborgsvatten, which delivers drinking water from Borgunda waterworks (surface-water source from Vättern). The "
     "source supplies all communities except Tidan' (levererar dricksvatten från Borgunda vattenverk (ytvattentäkt från "
     "Vättern)).",
     "Skövde kommun, revisionsrapport: granskning av beredskap för säkerställd dricksvattenproduktion 2023",
     "https://static.skovde.se/contentassets/790c9bf504c74741a08fb3d20be0fee2/2023/granskning-av-beredskap-for-sakerstalld-dricksvattenproduktion-samt-granskning-av-underhall-av-va-infrastrukturen-2023.pdf",
     "2023", "bulk supplier Skaraborgsvatten", "Vättern"),
    ("Falun", "Groundwater", "high",
     "Falu kommun: 'Falu municipality gets its drinking water from groundwater' (Falu kommun får sitt dricksvatten från "
     "grundvattnet).",
     "Falu kommun, PM Påverkan av skyfall på den allmänna VA-anläggningen",
     "https://www.falun.se/download/18.157641df1992cb9948fbf2e8/1758634337341/PM%20P%C3%A5verkan%20av%20skyfall%20p%C3%A5%20den%20allm%C3%A4nna%20VA-anl%C3%A4ggningen.pdf",
     "2025", "SGU RR 2025:01 figure 8 classes Falun as mostly surface water (5-25% groundwater dependence), "
     "probably artificial recharge; the municipality's own statement is kept", ""),
    ("Örnsköldsvik", "Groundwater", "medium",
     "Miva: 'Gerdal waterworks, which supplies the whole central town of Örnsköldsvik with drinking water'; 'the "
     "groundwater is pumped up from the ground and on in a pipe to Gerdal waterworks'; Gerdal is the largest of 29 "
     "waterworks, about 3.9 million m3 a year.",
     "Miva (Örnsköldsviks kommun), 'Så produceras och renas vatten'",
     "https://miva.se/download/18.54f6f67017d0e18071c3d8c6/1716553532193/S%C3%A5%20produceras%20och%20renas%20vatten.pdf",
     "undated", "the other 28 works are small; their kinds not checked", ""),
    ("Uddevalla", "Surface water", "high",
     "Uddevalla water-services plan: 'In Uddevalla municipality there are four public waterworks, of which three are "
     "smaller groundwater works and one a larger surface-water works. The surface-water works, Mariebergs vattenverk, "
     "accounts for more than 99% of the total drinking water produced' (står för mer än 99 % av total mängd producerat "
     "dricksvatten).",
     "Uddevalla kommun / Västvatten, Vattentjänstplan för Uddevalla kommun",
     "https://www.uddevalla.se/download/18.22ff2cfe197a1daf5922cc1/1751274104170/Vattentj%C3%A4nstplan%20f%C3%B6r%20Uddevalla%20kommun.pdf",
     "2025", "", ""),
    ("Gävle", "Groundwater", "low",
     "Regional water-supply plan for Gävleborg county: 'The most important drinking-water resource for Gävle town will "
     "remain Gävle-Valboåsen' (Den viktigaste dricksvattenresursen för Gävle tätort kommer även i fortsättningen att "
     "vara Gävle-Valboåsen); the plan lists Gavleån, Testeboån and Hamrångefjärden for induced or artificial "
     "infiltration.",
     "Länsstyrelsen Gävleborg, Regional vattenförsörjningsplan för Gävleborgs län (2023)",
     "https://www.lansstyrelsen.se/download/18.8cd5a1b19362fb4fc226d5/1732537499256/Regional%20vattenf%C3%B6rs%C3%B6rjningsplan%20f%C3%B6r%20G%C3%A4vleborgs%20l%C3%A4n.pdf",
     "2023", ESKER + "; section 4.7 and table B4-1", ""),
    ("Kungsbacka", "Groundwater", "low",
     "SGU: 'At Kungsbacka municipality's main water source in the northern part of the aquifer [Fjärås Bräcka] "
     "groundwater is abstracted and strengthened with water from Lygnern through both induced infiltration and "
     "artificial groundwater recharge via infiltration basins' (Vid Kungsbacka kommuns huvudvattentäkt ... tas "
     "grundvatten ut och förstärkning sker av vatten från Lygnern); it 'supplies among others Kungsbacka town'.",
     "SGU, K 609 Grundvattenmagasinet Fjärås Bräcka (rapport)",
     "https://resource.sgu.se/dokument/publikation/k/k609karta/k609-rapport.pdf", "undated", ESKER, ""),
    ("Karlstad", "Surface water", "medium",
     "Karlstads kommun: 'Sörmoverket takes its raw water from Vänern, but turns it into artificial groundwater' "
     "(Sörmoverket tar råvattnet från Vänern, men omvandlar det till konstgjort grundvatten); Sörmoverket, the "
     "municipality's largest waterworks, 'delivers water to Karlstad town, Alster, Skattkärr, Väse and Hammarö "
     "municipality'. The other works are small groundwater works for villages.",
     "Karlstads kommun, Vattenverk", "https://karlstad.se/bygga-bo-och-leva-hallbart/vatten-och-avlopp/dricksvatten/vattenverk", "2026",
     "artificial recharge from Vänern counts as surface water; the works supply about 90% of residents", "Vänern"),
    ("Hammarö", "Surface water", "medium",
     "Hammarö kommun: 'The water distributed within Hammarö municipality is produced at Sörmon waterworks in "
     "Karlstad' (Vattnet som distribueras inom Hammarö kommun produceras vid Sörmons vattenverk i Karlstad); Karlstad: "
     "'Sörmoverket takes its raw water from Vänern, but turns it into artificial groundwater'.",
     "Hammarö kommun, Kommunalt dricksvatten",
     "https://hammaro.se/bygga-bo-och-miljo/vatten-och-avlopp/dricksvatten/kommunalt-dricksvatten", "2026",
     "utility-level (bulk supplier Karlstad, Sörmoverket, https://karlstad.se/bygga-bo-och-leva-hallbart/vatten-och-avlopp/dricksvatten/vattenverk); artificial recharge from Vänern counts as "
     "surface water", "Vänern"),
    ("Nyköping", "Surface water", "medium",
     "SGU K 220: the water delivered by Högåsen waterworks (Nyköping-Oxelösunds vattenverksförbund) 'is a mixture of "
     "natural groundwater and water created by infiltration of surface water from Yngaren'; 'total production is "
     "about 180 l/s, of which natural groundwater is about 40 l/s. The addition by infiltrated surface water is thus "
     "80%' (Tillskottet genom infiltrerat ytvatten är alltså 80 %).",
     "SGU, K 220 Grundvattenmagasinet Nyköping-Stigtomta (rapport)", "https://resource.sgu.se/dokument/publikation/k/k220rapport/k220-rapport.pdf", "undated",
     "artificial recharge from Yngaren counts as surface water; Högåsen supplies the towns of Nyköping and Oxelösund "
     "(Nyköping VA strategy: https://nykoping.se/globalassets/nykoping.se/dokument/styrande-dokument/aktiverande/strategi-for-vatten-och-avlopp.pdf)",
     "Yngaren"),
    ("Oxelösund", "Surface water", "low",
     "SGU K 220: Högåsen waterworks, owned jointly by Nyköping and Oxelösund (NOVF), produces about 180 l/s, 'of which "
     "natural groundwater is about 40 l/s. The addition by infiltrated surface water is thus 80%'.",
     "SGU, K 220 Grundvattenmagasinet Nyköping-Stigtomta (rapport)", "https://resource.sgu.se/dokument/publikation/k/k220rapport/k220-rapport.pdf", "undated",
     "utility-level (Nyköping-Oxelösunds vattenverksförbund); artificial recharge from Yngaren counts as surface water",
     "Yngaren"),
    ("Gotland", "Groundwater", "low",
     "Uppsala University, Blått Centrum Gotland: 'The supply of raw water for public drinking-water supply on Gotland "
     "depends mainly on groundwater, as surface-water resources are limited' (Tillgången på råvatten för allmän "
     "dricksvattenförsörjning på Gotland är i huvudsak beroende av grundvatten då ytvattentillgångarna är "
     "begränsade).",
     "Uppsala universitet, Blått Centrum Gotland, Fokusområde: Vattenförsörjning",
     "https://www.uu.se/centrum/blatt-centrum-gotland/fokusomrade-vattenforsorjning", "2026",
     "Region Gotland also uses Tingstäde träsk and desalination; SGU RR 2025:01 classes Gotland as dependent on both "
     "(25-75% groundwater)", ""),
    # pass 3 (2026-12-22): SGU class-3 kommuner with an own statement
    ("Jokkmokk", "Surface water", "medium",
     "Jokkmokk water-services plan, appendix 1, table per waterworks: raw-water type 'Ytvatten' for Tjalmejaur "
     "(Jokkmokk, 1 025 connected) and Porjus (136); 'Grundvatten - jord/berg' for Vuollerim (397), Kvikkjokk (78), "
     "Kåbdalis (144) and Murjek (73). Surface water serves 1 161 of 1 853 connected people (63%).",
     "Jokkmokks kommun, Vattentjänstplan bilaga 1 (sammanställning skyfallsanalys)",
     "https://jokkmokk.se/media/caclho1p/bilaga-1-sammansta-llning-skyfallsanalys.pdf", "2024",
     "share computed from the table's 'Antal anslutna (p)' row", "Tjalmejaure"),
    ("Strängnäs", "Surface water", "low",
     "Regional water-supply plan for Stockholm county: 'all 26 municipalities of the county and two outside it "
     "(Knivsta and Strängnäs) receive drinking water from one of them' (Alla 26 kommuner i länet och två kommuner "
     "utanför länet (Knivsta och Strängnäs) erhåller dricksvatten från någon av dessa); the producers' raw water is "
     "mainly taken from Östra Mälaren.",
     "Region Stockholm, Regional vattenförsörjningsplan för Stockholms län", STOCKHOLM_PLAN, "2023",
     "utility-level (bulk supply from Stockholm Vatten och Avfall's Norsborg works); SGU class 3 because the "
     "Gorsingeholm groundwater works remains as reserve", "Mälaren"),
    ("Kumla", "Surface water", "medium",
     "Kumla VA annual report 2021: 'Kumla kommun producerar dricksvatten från Tisaren, Kumlas enda vattentäkt. Detta "
     "råvatten pumpas till Blacksta vattenverk för att beredas innan det distribueras till abonnenterna.'",
     "Kumla kommun, Årsredovisning 2021 Va-enheten",
     "https://www.kumla.se/download/18.a6134ef18061e087a51d74/1651224930802/%C3%85rsredovisning%20va-enheten.pdf",
     "2021", "", "Tisaren"),
    ("Hallsberg", "Surface water", "low",
     "Kumla VA annual report 2021: Kumla produces its water from Tisaren at Blacksta vattenverk; 'Dricksvatten "
     "distribueras även till Hallsbergs kommun. Varje år producerar Blacksta vattenverk totalt cirka 2,8 miljoner m3 "
     "dricksvatten varav cirka 1,0 miljon m3 levereras till Hallsberg.'",
     "Kumla kommun, Årsredovisning 2021 Va-enheten",
     "https://www.kumla.se/download/18.a6134ef18061e087a51d74/1651224930802/%C3%85rsredovisning%20va-enheten.pdf",
     "2021", "utility-level (bulk supply from Blacksta); Hallsberg's own works, if any, not quantified", "Tisaren"),
    ("Mjölby", "Groundwater", "low",
     "Mjölby water-services plan: 'Dricksvattenförsörjningen i Mjölby kommun sker från fem grundvattenverk. Det "
     "största är Högby som försörjer orterna Mjölby, Mantorp, Spångsholm, Sya, Skänninge, Väderstad, Hogstad och "
     "Öjebro.' 'I Högby sker förstärkning av grundvattnet med infiltration av råvatten från Svartån.'",
     "Mjölby kommun, Vattentjänstplan (antagen 2024-03-19)",
     "https://www.mjolby.se/download/18.4d3871fd18e636e367e1918f/1714046079406/Vattentj%C3%A4nstplan-antagen%202024-03-19.pdf",
     "2024", ESKER, "Högbyåsen"),
    ("Eksjö", "Surface water", "low",
     "Eksjö Energi permit application: 'Dricksvatten för Eksjö stad produceras idag vid vattenverket i Ränneslätt.' "
     "The permit allows groundwater at Ränneslätt ('grundvattentillgången beräknad till i medeltal 13 l/s') and "
     "'rätt att bortleda 40 l/s i årsmedeltal från sjön Norra Vixen för konstgjord infiltration till "
     "grundvattenmagasinet i Ränneslätt'.",
     "Eksjö Energi, Bilaga A Teknisk beskrivning (ansökan, 2025-05-12)",
     "https://eksjoenergi.se/app/uploads/2025/05/bilaga-a-tb-2025-05-12-inkl-bilagor.pdf", "2025",
     "artificial recharge from Norra Vixen (40 l/s permitted) exceeds natural recharge (13 l/s), so surface water "
     "under the project rule; covers Eksjö town, the other localities' works not quantified", "Norra Vixen"),
    ("Årjäng", "Surface water", "high", "Årjäng VA-översikt, table of the kommun's six waterworks: 'Backa 1200 m³ /d 2300 m³ /d Årjängs tätort Ytvatten Mossvattnet' … 'Töcksfors 310 m³/d 380 m³ /d Töcksfors tätort Ytvatten Sundsvattnet' … 'Tenvik 14 m³ /d 46 m³ /d Tenvik Grundvatten Djupborrad brunn' … 'Holmedal Ca 6 m³/d 80 m³/d Holmedal Grundvatten Grävd brunn'; 'Backa Vattenverket är ett ytvattenverk (konstgjord infiltration)'.", "Årjängs kommun, VA-översikt", "https://www.arjang.se/download/18.6b8233917a75a7b42cef18d/1630569897245/VA-%C3%B6versikt%20%C3%85rj%C3%A4ngs%20kommun.pdf", "2018", "surface-water works produce about 1,620 of 1,640 m³/d (Backa, Töcksfors, Sandaholm, Lennartsfors); Backa infiltrates lake water, which counts as surface water under the project rule", "Mossvattnet"),
    ("Surahammar", "Groundwater", "low", "Surahammar water-services plan: 'Tätorterna Surahammar, Ramnäs och Virsbo förses med dricksvatten från Rävnäs vattenverk. Rävnäs vattentäkt är en grundvattentäkt. Vatten tas först upp i en brunn, där vattnet delvis har' [page break] 'bildats genom inducerad infiltration från Kolbäcksån/Magsjön. Vattnet återinfiltreras sedan i åsen i två steg.'", "Surahammars kommun, Vattentjänstplan (antagen 2026-02-16)", "https://surahammar.se/download/18.6a73a8e19d24d2cc4590f3/1775044331510/Vattentj%C3%A4nstplan%20Surahammar%20antagen%202026-02-16%20KF%20%C2%A7%208%20(1).pdf", "2026", "one works for all three towns; the plan calls it a groundwater intake, but part of the water comes from induced infiltration of Kolbäcksån/Magsjön and is re-infiltrated in the esker, no shares given, hence low", ""),
    ("Ånge", "Bank filtration", "low", "Ånge planning basis for water and sewerage: the kommun has 11 waterworks ('Produktionsanläggningar för Vatten (Vattenverk) - 11 stycken'); 'Vid de flesta vattentäkterna sker inducering av ytvatten bland annat från Ljungan'.", "Ånge kommun, Planeringsunderlag – Vatten- och avloppshantering", "https://invanare.ange.se/download/18.7d9c738218a831ec75b5ee88/1694776795646/Planeringsunderlag%20-%20Vatten-%20och%20avloppshantering.pdf", "2023", "most intakes are wells drawing induced river water (bank filtration); no volumes per works, hence low", "Ljungan"),
    ("Söderköping", "Surface water", "medium", "Regional water-supply plan for Östergötland, table 1 (regionally important water resources): 'Hällaån Husby/ Söderköping Söderköping Ytvatten/konstgjord infiltration Nej 0,75 m3/s 2,36 miljoner m3/år 9000 (A)', i.e. about 9,000 connected persons.", "Länsstyrelsen Östergötland, Regional vattenförsörjningsplan för Östergötland (2018)", "https://www.lansstyrelsen.se/download/18.2887c5dd16488fe880d671de/1538569615332/Regional%20vattenf%C3%B6rs%C3%B6rjningsplan%20f%C3%B6r%20%C3%96sterg%C3%B6tland.pdf", "2018", "Hällaån water infiltrated at Husby serves about 9,000 of the kommun's 14,600 residents; artificial recharge from a river counts as surface water under the project rule", "Hällaån"),
    ("Gnesta", "Groundwater", "medium", "Gnesta water-services plan: 'Grundvattentäkten till det befintliga vattenverket har idag en begränsad möjlighet att förse Gnestas abonnenter med efterfrågad mängd vatten' … 'Det nya vattenverket kommer att använda råvatten i form av ytvatten från sjön Klämmingen.' … 'Vattenverket planeras att kunna tas i drift år 2027.'", "Gnesta kommun, Vattentjänstplan (2026)", "https://www.gnesta.se/download/18.7a2eddd519d865a1632734/1776082470060/Vattentj%C3%A4nstplan.pdf", "2026", "current supply is the existing groundwater works; switches to mainly Klämmingen surface water when the new works opens (planned 2027)", ""),
]
SYD_CONFLICT = ("Sydvatten names the municipality among its 17 owners supplied from Bolmen and Vombsjön (surface "
                "water), but SGU RR 2025:01 figure 8 classes it as almost wholly dependent on groundwater (95-100%), "
                "so its own groundwater works may supply most people.")
NEEDS_CHECK = [
    ("Skurup", SYD_CONFLICT, "Sydvatten AB, Hållbarhets- och årsredovisning 2025", SYDVATTEN_2025, "2025",
     "Sydvatten owner, conflicting with SGU class 5; share of Sydvatten water not found"),
    ("Båstad", SYD_CONFLICT, "Sydvatten AB, Hållbarhets- och årsredovisning 2025", SYDVATTEN_2025, "2025",
     "Sydvatten owner, conflicting with SGU class 5; share of Sydvatten water not found"),
]
for n, cat, conf, ev, sn, url, yr, nt, wb in SINGLE:
    STATEMENTS.append(dict(names=[n], category=cat, confidence=conf, evidence=ev, source_name=sn, source_url=url,
                           year=yr, status="found", notes=nt, water_body=wb))
for n, ev, sn, url, yr, nt in NEEDS_CHECK:
    STATEMENTS.append(dict(names=[n], category="", confidence="low", evidence=ev, source_name=sn, source_url=url,
                           year=yr, status="needs check", notes=nt, water_body=""))


SGU_URL = "https://resource.sgu.se/dokument/publikation/rr/rr202501rapport/RR2501.pdf"
SGU_NAME = "SGU, Rapport RR 2025:01, figur 8 (bedömning av grundvattenberoende för allmän vattenförsörjning)"
# SGU table 4: class -> (Swedish label, calculated groundwater dependence)
SGU_CLASS = {1: ("Helt eller nästan helt beroende av ytvatten", "0-5%"),
             2: ("Till största del beroende av ytvatten", "5-25%"),
             3: ("Beroende av både ytvatten och grundvatten", "25-75%"),
             4: ("Till största del beroende av grundvatten", "75-95%"),
             5: ("Helt eller nästan helt beroende av grundvatten", "95-100%")}
MIN_SHARE = 0.75  # share of the kommun's pixels in the modal class; below it the read is left unused


def sgu_rows(done):
    """Region-wide pass: SGU's groundwater-dependence class per kommun (RR 2025:01, figure 8), read from the figure
    by read_sgu_fig8.py into sgu_rr2501_fig8_classes.csv. SGU computes it from Vattentäktsarkivet abstraction volumes
    plus transfers between kommuner, counting artificial groundwater as 50% groundwater. So classes 1-2 (at most 25%)
    leave at least 75% surface or artificial water, a surface majority under the project rule; classes 4-5 (at least
    75%) need natural groundwater over 50% even if all the rest is artificial recharge; class 3 has no majority."""
    c = pd.read_csv(HERE / "sgu_rr2501_fig8_classes.csv", dtype={"lau_id": str})
    rows = {}
    for r in c.itertuples():
        if r.lau_id in done:
            continue
        label, rng = SGU_CLASS.get(r.sgu_class, ("", ""))
        read = (f"class read from the figure by script (SE/read_sgu_fig8.py; {r.class_share:.0%} of the kommun's "
                f"pixels in this class); SGU warns that values for single kommuner are uncertain")
        if not label or r.class_share < MIN_SHARE:
            rows[r.lau_id] = dict(found_category="", confidence="", evidence="", source_name="", source_url="",
                                  year="", status="no source found", water_body="",
                                  notes="SGU RR 2025:01 figure 8 class unclear at the figure's scale; not searched "
                                        "further (time box)")
            continue
        ev = (f"SGU's assessment of groundwater dependence for public water supply classes the kommun as '{label}' "
              f"(calculated groundwater dependence {rng}; artificial groundwater counted as 50% groundwater).")
        if r.sgu_class == 3:
            rows[r.lau_id] = dict(found_category="", confidence="low", evidence=ev, source_name=SGU_NAME,
                                  source_url=SGU_URL, year="2025", status="needs check", water_body="",
                                  notes="SGU class 3 (both ground and surface water): no majority; " + read)
            continue
        cat = "Surface water" if r.sgu_class <= 2 else "Groundwater"
        rows[r.lau_id] = dict(found_category=cat, confidence="low", evidence=ev, source_name=SGU_NAME,
                              source_url=SGU_URL, year="2025", status="found", water_body="",
                              notes=f"region-wide: SGU RR 2025:01 figure 8, class {r.sgu_class} ({rng} groundwater "
                                    f"dependence); " + read)
    return rows


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    by_name = dict(zip(m["LAU_NAME"], m["LAU_ID"]))
    rows = {}
    for s in STATEMENTS:
        for n in s["names"]:
            if n not in by_name:
                raise SystemExit(f"unknown LAU name: {n}")
            lau = by_name[n]
            if lau in rows:
                continue
            rows[lau] = {"found_category": s["category"] if s["status"] == "found" else s.get("category", ""),
                         "confidence": s["confidence"], "evidence": s["evidence"], "source_name": s["source_name"],
                         "source_url": s["source_url"], "year": s["year"], "status": s["status"],
                         "notes": s["notes"], "water_body": s.get("water_body", "")}
    rows.update(sgu_rows(set(rows)))
    out = []
    for r in m.itertuples():
        base = {"country": "SE", "lau_id": r.LAU_ID, "municipality": r.LAU_NAME,
                "population": int(r.POP_2021) if pd.notna(r.POP_2021) else "", "current_category": "",
                "current_value_type": "", "water_body_lat": "", "water_body_lon": ""}
        base.update(rows.get(r.LAU_ID, {"found_category": "", "confidence": "", "evidence": "", "source_name": "",
                                        "source_url": "", "year": "", "status": "no source found",
                                        "notes": "not searched (time box)", "water_body": ""}))
        out.append(base)
    pd.DataFrame(out, columns=COLS).to_csv(OUT, index=False)
    d = pd.DataFrame(out)
    print(d["status"].value_counts().to_string())
    print("found population share:", round(d.loc[d.status == "found", "population"].sum() / d["population"].sum(), 3))


if __name__ == "__main__":
    main()
