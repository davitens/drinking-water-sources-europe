#!/usr/bin/env python3
"""Write data/search/CH_TI.csv from the evidence collected by hand (see CH_TI_README.md).

    python data/search/CH_TI/build_ch_ti.py

Every `found` / `needs check` row carries the page that was opened for that comune (the URL in
`source_url` was fetched and its wording quoted in `evidence`). Rows for comuni that already have a
trinkwasser.ch value in data/places_ch_communes.csv only record that existing value
(`current_category` / `current_value_type`) and are not re-researched.

The municipality list (lau_id, name, population) comes from CH_TI/municipalities.csv, built by
CH_TI/build_municipalities.py.
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "CH_TI.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
        "notes", "water_body", "water_body_lat", "water_body_lon"]

# name -> (found_category, confidence, evidence, source_name, source_url, year, status, notes)
F = {}

F["Ascona"] = ("Groundwater", "high",
    "In 2025 Ascona produced about 1,400,000 m3 of drinking water, of which about 850,000 m3 from 8 "
    "springs in the Mulino del Brumo area and 550,000 m3 from 2 groundwater wells in the Boscioredo "
    "area — 61% spring water and 39% groundwater, no surface water "
    "[«850'000mc di acqua da sorgente e di 550'000mc si acqua di falda»].",
    "Comune di Ascona — Azienda Acqua Potabile",
    "https://www.ascona.ch/Azienda-Acqua-Potabile", "2025", "found",
    "Own figures for the comune's water utility (8 springs, 2 wells). Springs count as groundwater.")

F["Capriasca"] = ("Groundwater", "high",
    "The commune's water service distributes 650,000 m3 a year: «60% di essa è costituita da acqua di "
    "sorgente e l'altro 40% da acqua di falda» — 60% spring water and 40% groundwater, from 60 springs "
    "along the Bigorio–Caval Drossa–Monte Bar ridge and one capture well at Dosso di Taverne (Sigirino). "
    "No surface water.",
    "Comune di Capriasca — Servizio approvvigionamento idrico",
    "https://www.capriasca.ch/AAP", "undated", "found",
    "Shares given by the utility itself (60/40); both kinds are groundwater, so the category is unchanged.")

F["Gordola"] = ("Groundwater", "high",
    "The Gordola water utility works 12 springs in the Carcale valley and supplies the whole municipality "
    "plus the airport area in Locarno: «Tutta l'acqua erogata proviene dalle sorgenti» (all the water "
    "supplied comes from the springs). Annual output about 450,000 m3.",
    "Comune di Gordola — Azienda Acqua Potabile",
    "https://www.gordola.ch/Approvvigionamento-idrico-3b232300", "undated", "found",
    "Springs only, stated by the utility.")

F["Cevio"] = ("Groundwater", "high",
    "«L'acqua erogata è esclusivamente di provenienza sorgiva» (the water supplied comes exclusively from "
    "springs); the main source is the Chial spring in Valle Bavona, minimum 3,180 l/min, maximum "
    "6,790 l/min. The networks of Bignasco, Cavergno and Cevio were joined in 2012.",
    "Comune di Cevio — Azienda Acqua Potabile",
    "https://cevio.ch/istituzionali/azienda-acqua-potabile/", "undated", "found",
    "Explicit 'exclusively spring' statement for the whole comune.")

F["Airolo"] = ("Groundwater", "medium",
    "«L'azienda comunale di Airolo (ACA) fornisce acqua potabile di ottima qualità ai cittadini del comune "
    "di Airolo grazie a numerose sorgenti di propria proprietà» (the municipal utility supplies Airolo "
    "thanks to numerous springs of its own) and runs the aqueducts of Airolo-Valle, Madrano, Nante, "
    "Fontana, Brugnasco, Albinasca and the Gotthard pass.",
    "Comune di Airolo — Azienda Comunale Airolo (ACA)",
    "https://www.comuneairolo.ch/azienda-acqua-potabile/", "undated", "found",
    "Springs are the only kind named; no share published, hence medium (no other source is mentioned).")

F["Faido"] = ("Groundwater", "high",
    "«L'acqua erogata nella rete di distribuzione soddisfa i requisiti legali di potabilità ed è "
    "esclusivamente di provenienza sorgiva» (the water delivered in the network comes exclusively from "
    "springs). The same page also writes that water is taken from two systems, springs and water pumped "
    "from water tables — both are groundwater.",
    "Comune di Faido — Servizio approvvigionamento idrico",
    "https://www.faido.ch/Acqua-e-elettricita", "undated", "found",
    "Faido runs the aqueducts of Rossura-Tengia, Chiggiogna-Lavorgo, Calonico, Chironico, Campello, "
    "Calpiogna, Faido, Mairengo, Molare, Osco, Cavagnago, Anzonico and Sobrio.")

F["Lumino"] = ("Groundwater", "medium",
    "The municipal aqueduct is fed by the Tariee, Albero Grosso and Alme springs plus the overflow of the "
    "Consorzio Brogoldone aqueduct; the intake from the stream («presa riale») is kept only as a reserve. "
    "Four springs (Gaggio, Viga, Gerbone, Parrocchia) are not mentioned here — see notes.",
    "Comune di Lumino — Azienda acqua potabile",
    "https://www.lumino.ch/Azienda-acqua-potabile-d8581900", "undated", "found",
    "Springs are the working sources per the comune's own account; the stream intake is a reserve only "
    "and is not counted. Medium because the page is a history of the works, not a share table.")

F["Mergoscia"] = ("Groundwater", "medium",
    "Mergoscia has two aqueducts: 'zona paese', fed by springs at Fontai, Monda and Fontanedo into the "
    "Perdel and Revera reservoirs, and 'zona monti', which «raccoglie 5 sorgenti in località Corte Nuovo» "
    "(collects 5 springs at Corte Nuovo).",
    "Comune di Mergoscia — Servizio approvvigionamento idrico",
    "http://www.comune-mergoscia.ch/Servizio-approvvigionamento-idrico-43c1f900", "undated", "found",
    "Springs only; no share table, hence medium.")

F["Canobbio"] = ("Groundwater", "high",
    "Canobbio's water is supplied by AIL and, per the commune, «proviene dalla falda freatica ca. 75% e da "
    "sorgenti ca. 25% (le percentuali possono oscillare)» — about 75% from the water table and 25% from "
    "springs.",
    "Comune di Canobbio — Azienda Acqua Potabile",
    "https://canobbio.ch/il-comune/tematiche/edilizia/azienda-acqua-potabile/", "undated", "found",
    "Share given by the commune for the water it receives; both kinds are groundwater.")

F["Aranno"] = ("Groundwater", "high",
    "«L'acqua distribuita proviene perlopiù da sorgenti proprie, da sorgenti di proprietà del CAIM, ed "
    "anche, in minima parte, da acqua captata dal sottosuolo fornitaci dalle AIL» — the water comes "
    "mostly from its own springs and from CAIM's springs, and to a very small extent from underground "
    "water supplied by AIL.",
    "Comune di Aranno — Servizio approvvigionamento idrico",
    "https://www.aranno.ch/Azienda-Acqua-potabile-6c106700", "undated", "found",
    "'Perlopiù' (mostly) is a majority statement; every kind named is groundwater.")

F["Vacallo"] = ("Groundwater", "high",
    "«L'Azienda comunale attinge dalla falda dai pozzi in zona 'Prà Grand' e dalla sorgenti in 'Valle "
    "della Crotta' nell'ambito del Consorzio Piazzoo» — the municipal utility draws from the Prà Grand "
    "wells and the Valle della Crotta springs. AGE's 2025 label attachment names the same Prà Grand wells "
    "(Pozzo Vecchio, Pozzo Nuovo) as the source of Vacallo's lower network.",
    "Comune di Vacallo — SIBM / AGE SA",
    "https://www.vacallo.ch/Servizio-approvvigionamento-idrico-SIBM-cfe30a00", "2025", "found",
    "Wells plus springs, both groundwater. AGE attachment for the same wells: "
    "https://www.cca-lab.ch/wp-content/uploads/2025/04/2025-Vacallo-Allegato-etichettatura.pdf")

F["Balerna"] = ("Groundwater", "medium",
    "AGE's 2025 label attachment for the Prà Tiro well field: «Questa falda alimenta, in maniera totale "
    "oppure parziale e in quantità variabili i comuni di Balerna, Chiasso e Novazzano» — this aquifer "
    "supplies Balerna wholly or partly. It is a groundwater well field; AGE publishes no share.",
    "AGE SA — Etichettatura 2025 (Pozzo del Prà Tiro)",
    "https://www.cca-lab.ch/wp-content/uploads/2025/04/2025-Pra-Tiro-Allegato-etichettatura.pdf", "2025",
    "found",
    "utility-level: AGE/SIBM supplies the Basso Mendrisiotto; the source named for Balerna is a well "
    "field. No share, so medium.")

F["Chiasso"] = ("Groundwater", "medium",
    "AGE's 2025 labels name two sources that reach Chiasso: the Rovagina spring, which «alimenta, in "
    "maniera totale oppure parziale e in quantità variabili i comuni di Chiasso, Morbio Inferiore e "
    "Novazzano», and the Prà Tiro well field, which supplies Balerna, Chiasso and Novazzano. Both are "
    "groundwater; no share is published.",
    "AGE SA — Etichettatura 2025 (Sorgente Rovagina, Pozzo del Prà Tiro)",
    "https://www.cca-lab.ch/wp-content/uploads/2025/04/2025-Rovagina-Allegato-etichettatura.pdf", "2025",
    "found",
    "utility-level: AGE/SIBM. Two groundwater sources named for the comune, no surface water named; "
    "medium because neither the shares nor the complete source list are published.")

F["Morbio Inferiore"] = ("Groundwater", "medium",
    "AGE's 2025 label attachment for the Rovagina spring (Muggio valley): «Questa sorgente alimenta, in "
    "maniera totale oppure parziale e in quantità variabili i comuni di Chiasso, Morbio Inferiore e "
    "Novazzano.» Its water is treated at the San Giorgio filters in Morbio Inferiore.",
    "AGE SA — Etichettatura 2025 (Sorgente Rovagina)",
    "https://www.cca-lab.ch/wp-content/uploads/2025/04/2025-Rovagina-Allegato-etichettatura.pdf", "2025",
    "found",
    "utility-level: AGE/SIBM; spring water (groundwater). No share published, hence medium.")

F["Castel San Pietro"] = ("Groundwater", "high",
    "«L'acqua distribuita a Castel San Pietro proviene da: sorgente Valle della Crotta; Pozzi di Vernora; "
    "Sorgenti del Paolaccio di Mendrisio (acqua di soccorso e per il Monte Generoso); Serbatoio Croce di "
    "Balerna (acqua di soccorso); Serbatoio Colle degli Ulivi di Coldrerio (acqua di soccorso)» — springs "
    "and wells for the supply, the rest emergency water.",
    "Comune di Castel San Pietro — Servizio acqua potabile",
    "https://www.castelsanpietro.ch/Acqua-potabile-24f96100", "undated", "found",
    "Springs and wells only; the emergency sources (rescue water from Balerna and Coldrerio) are not "
    "counted. Since 2024 the service is run by the Aziende Industriali di Mendrisio, the commune remains "
    "the owner.")

F["Manno"] = ("Groundwater", "high",
    "«Un terzo circa dell'acqua erogata proviene dai pozzi di captazione esistenti sul piano, in "
    "territorio di Manno e di Bioggio (acqua di falda); i restanti due terzi provengono dalle sorgenti di "
    "proprietà del Comune» — about a third from the plain wells, two thirds from the commune's springs.",
    "Comune di Manno — Ufficio tecnico",
    "https://www.manno.ch/manno/Amministrazione/Ufficio-tecnico/Acqua-potabile.html", "undated", "found",
    "AIL runs the network, the commune owns it and states the shares; both kinds are groundwater.")

F["Cadempino"] = ("Groundwater", "high",
    "AIL's water label for Cadempino (Etichettatura 2026) gives the origin as «acqua di falda» "
    "(groundwater) only.",
    "AIL SA — Etichettatura 2026, Cadempino",
    "https://www.cca-lab.ch/wp-content/uploads/2026/06/28.-Etichettatura-Cadempino-2.pdf", "2026", "found",
    "Label of the utility (AIL SA, Lugano) for this comune; groundwater only.")

F["Arogno"] = ("Groundwater", "high",
    "AIL's water label for Arogno (Etichettatura 2026) gives the origin as «acqua di sorgente» "
    "(spring water) only.",
    "AIL SA — Etichettatura 2026, Arogno",
    "https://www.cca-lab.ch/wp-content/uploads/2026/06/26.-Etichettatura-Arogno-2.pdf", "2026", "found",
    "Label of the utility (AIL SA) for this comune; spring water only, i.e. groundwater.")

F["Pura"] = ("Groundwater", "medium",
    "AIL's water label for Pura (Etichettatura 2026) gives the origin as «miscela di acque di sorgenti e "
    "falda» — a mixture of spring water and groundwater; both kinds are groundwater.",
    "AIL SA — Etichettatura 2026, Pura",
    "https://www.cca-lab.ch/wp-content/uploads/2026/06/32.-Etichettatura-Pura-2.pdf", "2026", "found",
    "No share between the two kinds, but both are groundwater, so the category is unaffected. The "
    "commune's own page lists AIL reports (some 2018-2022 reports were for water bought from Caslano).")

F["Vernate"] = ("Groundwater", "medium",
    "«L'acqua distribuita proviene perlopiù dalle sorgenti di proprietà del CAIM e da sorgenti proprie. In "
    "caso di siccità l'acqua viene fornita sempre dal CAIM, ma captata dai pozzi di falda di proprietà "
    "delle AIL» — mostly CAIM and own springs; in drought the CAIM water comes from AIL's groundwater "
    "wells. Vernate has 7 springs of its own (Piazzana, Sparavera, Ronco di Sara, St. Maria).",
    "Comune di Vernate — Servizio acqua potabile (SAI)",
    "https://www.vernate.ch/servizi/azienda-acqua-potabile/", "undated", "found",
    "'Perlopiù' (mostly) is a majority statement; springs and the drought wells are all groundwater.")

F["Bioggio"] = ("Groundwater", "high",
    "«L'acqua distribuita proviene perlopiù da sorgenti proprie, da sorgenti di proprietà del CAIM, ed "
    "anche, in minima parte, da acqua captata dal sottosuolo fornitaci dalle AIL» — mostly its own "
    "springs and CAIM's springs, and to a very small extent underground water supplied by AIL. Bioggio "
    "counts 4 springs of its own (Gaggio, Viga, Gerbone, Parrocchia) and 8 reservoirs.",
    "Comune di Bioggio — Servizio approvvigionamento idrico",
    "https://www.bioggio.ch/Servizio-approvvigionamento-idrico?vis=2", "undated", "found",
    "'Perlopiù' (mostly) is a majority statement; every kind named is groundwater.")

F["Locarno"] = ("Groundwater", "medium",
    "The cantonal committee report on the subsidy for the new Morettina wells (30.10.2025) says LEA "
    "«subentra così all'ex Azienda acqua potabile di Locarno, occupandosi della produzione e distribuzione "
    "dell'acqua potabile ai Comuni di Locarno, Losone e Muralto», that its present wells «captano l'acqua "
    "dallo strato superiore della falda freatica» (draw water from the upper phreatic aquifer) and that "
    "they are «l'indispensabile fonte di approvvigionamento» of the Locarnese.",
    "Repubblica e Cantone Ticino — Rapporto 8617 R (Locarnese Ente Acqua, pozzi della Morettina)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/rapporti/29491_8617%20R.pdf", "2025", "found",
    "utility-level: LEA produces and distributes the water of Locarno, Losone and Muralto. Its works, per "
    "LEA's 2024 annual report, are the Morettina wells and the Remo/Cusorina spring group "
    "(https://lea-ti.ch/media/1k3jgcd5/rendiconto-esercizio-2024.pdf); no lake or river intake, no share "
    "published, hence medium.")

F["Losone"] = ("Groundwater", "medium",
    "Losone's municipal message no. 055 (12.09.2023) on the mandate to LEA names, among the main "
    "weaknesses of the urban sector that includes Losone, «Assoluta dipendenza dai pozzi di captazione "
    "alla Morettina» (absolute dependence on the Morettina capture wells); the cantonal report 8617 R adds "
    "that those wells draw from the phreatic aquifer and that LEA supplies Locarno, Losone and Muralto.",
    "Comune di Losone — Messaggio municipale no. 055 (mandato di prestazione a LEA)",
    "https://www.losone.ch/MM-no-055-Mandato-di-prestazione-concessione-a-Locarnese-Ente-Acqua-LEA-per-la-"
    "gestione-totale-del-Servizio-di-approvvigionamento-e-distribuzione-dell-acqua-potabile-a-Losone-"
    "fdff9f00", "2023", "found",
    "utility-level: covers Losone except the frazione of Arcegno, which keeps its own small aqueduct "
    "(fed by the Remo and Cusorina springs).")

F["Muralto"] = ("Groundwater", "medium",
    "The cantonal report 8617 R (30.10.2025) states that LEA «si occupa della produzione e distribuzione "
    "dell'acqua potabile ai Comuni di Locarno, Losone e Muralto» and that its Morettina wells, "
    "«l'indispensabile fonte di approvvigionamento», «captano l'acqua dallo strato superiore della falda "
    "freatica».",
    "Repubblica e Cantone Ticino — Rapporto 8617 R (Locarnese Ente Acqua, pozzi della Morettina)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/rapporti/29491_8617%20R.pdf", "2025", "found",
    "utility-level: Muralto is supplied by LEA (Morettina wells plus the Remo/Cusorina springs); no share "
    "published and no surface water named, hence medium.")

F["Stabio"] = ("Groundwater", "high",
    "AMS's quality page gives the origin as «Pozzo Santa Margherita (acqua di falda)», and its network "
    "page states «L'acqua erogata a Stabio è prelevata dalla falda presso il pozzo Santa Margherita», a "
    "well about 15 m deep; the Savoy well is kept as an emergency well and the two San Pietro springs are "
    "«non più in servizio».",
    "Azienda Comunale di Stabio (AMS) — Sezione acqua",
    "https://amstabio.ch/acqua/qualita", "2026", "found",
    "Own label of the municipal utility: one well field in the Stabio plain, no surface water. Network "
    "page: https://amstabio.ch/acqua/rete-distribuzione")

F["Mendrisio"] = ("Groundwater", "medium",
    "The Corriere del Ticino (22.07.2026), quoting AIM's director Giampaolo Pontarolo, reports that "
    "Mendrisio is supplied by «i pozzi in località Prati Maggi» and by the Paolaccio springs above "
    "Salorino, which feed the Monte Generoso side up to the summit, and that «una sola sorgente "
    "approvvigiona i quartieri di Arzo, Tremona e Besazio».",
    "Corriere del Ticino — «Da dove arriva l'acqua del Mendrisiotto?» (AIM Mendrisio)",
    "https://www.cdt.ch/news/ticino/da-dove-arriva-lacqua-del-mendrisiotto-un-labirinto-sotto-i-piedi-434759",
    "2026", "found",
    "utility-level: AIM Mendrisio. The article lists only wells and springs and gives no share, hence "
    "medium.")

F["Coldrerio"] = ("Groundwater", "medium",
    "The commune states «L'acqua erogata proviene dai pozzi di captazione ubicati in zona Manicomio "
    "garantendo il 40% del fabbisogno giornaliero, il restante 60% del volume d'acqua è fornito dal "
    "Consorzio Acquedotto Regionale del Mendrisiotto (CARM)»; the Corriere del Ticino (22.07.2026) reports "
    "that the water reaching Coldrerio today comes from Novazzano — which mixes its own captured water "
    "with water bought from Chiasso — and from Stabio, supplied by the Santa Margherita groundwater well.",
    "Comune di Coldrerio — Servizio Acqua Potabile",
    "https://www.coldrerio.ch/Servizio-Acqua-Potabile-276d8a00", "undated", "found",
    "40% own wells plus consortium water from Novazzano and Stabio, all groundwater (Novazzano's own water "
    "is largely from the three Topione wells, per its row in this file; Chiasso's is the Rovagina spring "
    "and the Prà Tiro well field). The kind of the 60% rests on the 2026 newspaper account "
    "(https://www.cdt.ch/news/ticino/da-dove-arriva-lacqua-del-mendrisiotto-un-labirinto-sotto-i-piedi-434759), "
    "hence medium.")

F["Caslano"] = ("Groundwater", "medium",
    "The cantonal supply plan for the Malcantone (PCAI-MAL, final report of May 2011) divides the region "
    "into four supply areas and states that the Basso Malcantone area — «Caslano, Magliaso, Ponte Tresa e "
    "Pura» — «fa capo alla falda del delta della Magliasina (Golf)», i.e. draws on the Magliasina delta "
    "aquifer.",
    "Cantone Ticino / Regione Malcantone — PCAI Malcantone, rapporto conclusivo 2011",
    "https://bioggio.ch/MM-2012-05-concernente-la-costituzione-del-Consorzio-per-la-realizzazione-e-la-"
    "gestione-delle-opere-di-interesse-regionale-d-approvvigionamento-idrico-per-i-Comuni-di-Agno-Alto-"
    "Malcantone-Aranno-Bedigliora-Bioggio-Cademario-Croglio-Curio-Mi-6ac6ec00?i", "2011", "found",
    "comprensorio-level: the base source of the Basso Malcantone supply area, not a share; no later origin "
    "statement was found for Caslano. The report is published with Bioggio's municipal message 2012-05.")

F["Lavertezzo"] = ("Groundwater", "high",
    "The page of the comune's water commission (ACAP) states «L'acqua fornita all'utenza di Lavertezzo, "
    "proviene dalle sorgenti della Val Pesta, di proprietà del Comune di Cugnasco-Gerra (Comuni "
    "convenzionati: Lavertezzo e Locarno)» — the water supplied to Lavertezzo's users comes from the Val "
    "Pesta springs, owned by Cugnasco-Gerra under the 1964 convention between Cugnasco, Gerra Verzasca, "
    "Lavertezzo and Locarno. Springs only, no other kind named.",
    "Comune di Lavertezzo — ACAP, Commissione amministratrice",
    "https://www.lavertezzo.ch/il-comune-legislativo-ed-esecutivo/acap/commissione-amministratrice",
    "undated", "found",
    "Own statement of the comune's water commission for the water it distributes; the springs belong to "
    "Cugnasco-Gerra and are shared with Locarno. The same site's «Convenzione Cugnasco-Gerra» page dates "
    "the capture convention to 15.06.1964 "
    "(https://www.lavertezzo.ch/il-comune-legislativo-ed-esecutivo/acap/convenzione-cugnasco-gerra).")

F["Ponte Tresa"] = ("Groundwater", "medium",
    "The cantonal supply plan for the Malcantone (PCAI-MAL, final report of 17 May 2011) states that «Il "
    "comprensorio del Basso Malcantone (Caslano, Magliaso, Ponte Tresa e Pura) … fa capo alla falda del "
    "delta della Magliasina (Golf)» — the Basso Malcantone supply area, Ponte Tresa among its four comuni, "
    "draws on the Magliasina delta aquifer. No surface water is named.",
    "Cantone Ticino / Regione Malcantone — PCAI Malcantone, rapporto conclusivo 2011",
    "https://bioggio.ch/MM-2012-05-concernente-la-costituzione-del-Consorzio-per-la-realizzazione-e-la-"
    "gestione-delle-opere-di-interesse-regionale-d-approvvigionamento-idrico-per-i-Comuni-di-Agno-Alto-"
    "Malcantone-Aranno-Bedigliora-Bioggio-Cademario-Croglio-Curio-Mi-6ac6ec00?i", "2011", "found",
    "comprensorio-level: the base source of the Basso Malcantone supply area, named in the plan together with "
    "Caslano, Magliaso and Pura; not a share. Ponte Tresa merged into the new Comune di Tresa in 2022 and the "
    "LAU 2021 unit predates the merger; no origin statement of the successor comune was found.")

F["Monteggio"] = ("Groundwater", "medium",
    "The cantonal supply plan for the Malcantone (PCAI-MAL, final report of 17 May 2011) names one of its four "
    "supply areas after this comune: «Il comprensorio dei Comuni Monteggio-Sessa e Astano che fa capo "
    "essenzialmente alla falda della Pevereggia (piana di Sessa e Monteggio)» — the area draws essentially on "
    "the Pevereggia aquifer in the Sessa and Monteggio plain. «essenzialmente» (essentially) is a majority "
    "statement and the source is a water table, i.e. groundwater.",
    "Cantone Ticino / Regione Malcantone — PCAI Malcantone, rapporto conclusivo 2011",
    "https://bioggio.ch/MM-2012-05-concernente-la-costituzione-del-Consorzio-per-la-realizzazione-e-la-"
    "gestione-delle-opere-di-interesse-regionale-d-approvvigionamento-idrico-per-i-Comuni-di-Agno-Alto-"
    "Malcantone-Aranno-Bedigliora-Bioggio-Cademario-Croglio-Curio-Mi-6ac6ec00?i", "2011", "found",
    "comprensorio-level: the base source of the Monteggio–Sessa–Astano supply area, not a share; the comune is "
    "named in the area's name. Monteggio merged into the new Comune di Tresa in 2022; no origin statement of "
    "the successor comune was found.")

F["Tenero-Contra"] = ("Groundwater", "high",
    "The cantonal report 8611 R (30.10.2025) states that the Valle dei Mulini springs «rappresentano "
    "un'importante fonte di approvvigionamento di acqua sorgiva, in particolare per la rete di "
    "distribuzione della zona alta di Tenero-Contra» and that in wet periods they are «complementare al "
    "pompaggio di acqua di falda dai pozzi di captazione intercomunali Alle Brere», which normally serve "
    "the lower areas.",
    "Repubblica e Cantone Ticino — Rapporto 8611 R (Tenero-Contra, sorgenti Valle dei Mulini)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/rapporti/29488_8611%20R.pdf", "2025", "found",
    "Both supply zones described: springs for the upper network and groundwater wells (Brere) for the "
    "lower one; no surface water is named, so no share is needed for the category.")

F["Melano"] = ("Groundwater", "low",
    "The municipal message of Val Mara no. 9-26 (29.10.2026) states «L'approvvigionamento idrico di Val "
    "Mara si fonda sul pozzo di captazione di Sovaglia, sulle sorgenti di Rovio e Melano e, finché resterà "
    "disponibile, sul pozzo di Maroggia» — the merged comune's supply rests on the Sovaglia well, the Rovio "
    "and Melano springs and the Maroggia well.",
    "Comune di Val Mara — Messaggio municipale no. 9-26 (convenzione ARM)",
    "https://www.valmara.ch/MM-09-26-Approvazione-convenzione-Acquedotto-Regionale-del-Mendrisiotto-"
    "3406ac00?MasterId=g1_229&i=1&vis=3", "2026", "found",
    "utility-level: the statement covers the whole merged comune Val Mara, which since 2022 covers the LAU "
    "units Melano, Rovio and Maroggia; low because it is not a statement per quartiere and the LAU unit "
    "predates the merger. Wells and springs only.")

F["Rovio"] = F["Melano"]
F["Maroggia"] = F["Melano"]

F["Paradiso"] = ("Mixed", "low",
    "The commune's own brochure gives the 2009 production as «Sorgenti di Gardate e Canedo 623'070 mc», "
    "«Sorgenti di Molago 57'093 mc», «Acqua pompata dal lago (San Martino): 792'302 mc» and 95'969 mc "
    "bought from AIL — about half lake water and half spring water; the commune's water page confirms that the lake station ran from 1965 and has just been replaced by a new plant at San Martino, alongside the older catchments of springs and 'filtering meadows' on the Cassarate's left bank in Sonvico, Villa Luganese and Cadro.",
    "Comune di Paradiso — «Guida per conoscere meglio il nostro Comune», capitolo Acquedotto",
    "http://www.paradiso.ch/pdf/pubblicazioni/opuscoloParadiso.pdf", "2009", "found",
    "Shares from the commune's own volumes: lake 50.5%, springs 43.3%, AIL 6.2% — no kind clearly above "
    "half, hence Mixed; low because the volumes are 2009 and the lake plant was replaced in 2024 "
    "(https://www.hfs-aqua.ch/it/post/messa-inservizio-dell-impianto-provvisorio-a-paradiso).")

F["Breggia"] = ("Groundwater", "high",
    "The commune's water service lists its sources: «l'acquedotto di Breggia attualmente fa capo alle "
    "seguenti sorgenti e/o fonti, tutte di natura carsica» — the Rovagina and Piazzöö springs for Morbio "
    "Superiore and Sagno, the Valle della Crotta spring for Bruzella and Caneggio, the Senegia spring for "
    "Cabbio and Muggio, the Mattarello spring for San Giovanni di Tür, and AIM's water for Roncapiano and "
    "Scudellate. Its 2026 drought circular repeats that the commune «dipende in larga misura da fonti "
    "sorgive».",
    "Comune di Breggia — Servizio approvvigionamento idrico",
    "https://www.comunebreggia.ch/Acqua-Potabile", "2026", "found",
    "Karst springs only, plus AIM (Mendrisio) water for the two highest hamlets; no surface water named. "
    "Drought circular: https://www.comunebreggia.ch/Circolare-informativa-SAI-sulle-situazioni-di-crisi-19b5fc00")

F["Sant'Antonino"] = ("Groundwater", "high",
    "The municipal utility states: «Le fonti di approvvigionamento dell'acquedotto comunale sono 2; la "
    "principale fonte, che assicura circa il 95% di acqua potabile, è il pompaggio della falda in zona "
    "Boschetti … In appoggio al pozzo, vi sono le captazioni sorgive, le quali assicurano circa il 5% di "
    "acqua» — about 95% from the Boschetti groundwater well and 5% from spring catchments.",
    "Comune di Sant'Antonino — Azienda Acqua Potabile",
    "https://www.santonino.ch/ambiente-e-territorio/azienda-acqua-potabile", "2026", "found",
    "Own shares of the municipal utility (95% groundwater, 5% springs); both kinds are groundwater.")

F["Torricella-Taverne"] = ("Groundwater", "high",
    "The commune's water service states that «L'ACQUA DEI NOSTRI MONTI sgorga da 16 sorgenti situate "
    "nella zona dei Monti di Torricella» (the water springs from 16 springs in the Monti di Torricella), "
    "stored in the Fontanelle and Val Cagiana reservoirs, with a mean output of about 450,000 m3 a year; "
    "when the springs run low it draws on «l'acqua proveniente dalle sorgenti del Demanio di Cusello "
    "(gestite dalle AIL SA)», which is spring water too.",
    "Comune di Torricella-Taverne — Servizio approvvigionamento acqua potabile",
    "https://www.torricella-taverne.ch/territorio", "undated", "found",
    "The commune's own description of its water; 16 springs plus the Cusello springs of AIL in dry "
    "periods, no well, lake or river named. The same text is in the 2022 etichetta "
    "(https://www.torricella-taverne.ch/wp-content/uploads/2022/03/Info-analisi-acqua-2022-3.pdf), whose "
    "«Provenienza» line reads «Acqua sorgiva».")

F["Cugnasco-Gerra"] = ("Groundwater", "high",
    "The commune's Etichetta qualità dell'acqua anno 2025 gives both distribution zones the same origin: "
    "«Zona di distribuzione Gerra Piano e Agarone — Provenienza: Acqua di sorgente (100%)» and «Zona di "
    "distribuzione Cugnasco Piano e Collina — Provenienza: Acqua di sorgente (100%)».",
    "Comune di Cugnasco-Gerra — Servizio approvvigionamento idrico, Etichetta acqua 2025",
    "https://www.cugnasco-gerra.ch/Etichetta-acqua-2025-70f3a600?G2cid=527&i=1", "2025", "found",
    "Both zones state 100% spring water. The PDF is image-only and was read by rendering and OCR on "
    "2026-12-10. The Val Pesta spring (SO2) is being repaired (MM no. 35 and the 2020 debris-flow damage).")

F["Riva San Vitale"] = ("Groundwater", "high",
    "AIM's consumer information for 2025-2026 (29.06.2026) gives the origin of the Riva San Vitale network "
    "as «Origine dell'acqua: 100% acqua di falda (Pozzi Lümaghera)» — the whole supply is groundwater from "
    "the Lümaghera wells.",
    "Aziende Industriali di Mendrisio (AIM) — Informazione all'utenza sulla qualità dell'acqua potabile di "
    "Riva San Vitale 2025-2026",
    "https://www.rivasanvitale.ch/Avviso-Controllo-qualit-acqua-potabile-46fbeb00?i=1", "2026", "found",
    "Operator-level statement for the whole distribution zone. ARM's lake plant at Riva San Vitale enters "
    "service in 2027 and will change this (see the README).")

F["Maggia"] = ("Groundwater", "medium",
    "The commune's water page lists «Le nostre sorgenti» — one spring per frazione (Riveo: Monte del Piano; "
    "Someo: Selva; Giumaglio: Selva Al Ört; Coglio: Ronchi; Lodano: Galleria Ofima; Moghegno: Valeggia; "
    "Aurigeno: Ronchini, Valegg Canigg) — for the seven municipal aqueducts it runs («i sette acquedotti "
    "comunali»). No other kind of intake is named.",
    "Comune di Maggia — Acqua potabile",
    "https://www.maggia.ch/it/acqua-potabile", "undated", "found",
    "Only springs are named, one per frazione and aqueduct; no share and no well, lake or river intake. "
    "The same page says the analysis results are available from the Ufficio tecnico, so no volume table "
    "was published, hence medium.")

F["Magliaso"] = ("Groundwater", "high",
    "The Etichetta della qualità dell'acqua potabile for 2025 (issued February 2026) gives the origin of "
    "the Magliaso network as «Origine dell'acqua: Acqua di falda» — groundwater only.",
    "Comune di Magliaso — Etichetta della qualità dell'acqua potabile 2025",
    "https://www.magliaso.ch/Informazini-sulla-qualita-dell-acqua-2019-849c6900", "2025", "found",
    "The commune's own label (OPPD art. 5), one distribution zone; deacidification only, no surface water "
    "named. The page title still says 2019, the document inside is the 2025 label.")

F["Porza"] = ("Mixed", "high",
    "Porza's Etichetta qualità dell'acqua anno 2025 (01.06.2025) publishes the origin of the water it buys "
    "from AIL: «Acqua acquistata da AIL … Origine: 26% da sorgenti, 30% da falda, 39% da lago e da fiumi, "
    "5% acquistata da altre aziende produttrici» — no kind reaches 50%.",
    "Comune di Porza — Etichetta qualità dell'acqua 2025",
    "https://www.porza.ch/010625-Etichetta-qualita-acqua-Aquati-20-fd837300?i=1", "2025", "found",
    "Published shares of the comune's own label: lake and river water 39% is the largest single kind, "
    "springs 26% and groundwater 30%, so Mixed. The lake is not named on the label, so water_body is blank.")

F["Cureglia"] = ("Mixed", "high",
    "Cureglia's Etichetta qualità dell'acqua anno 2025 publishes the origin of the water it buys from AIL: "
    "«Acqua acquistata da AIL … Origine: 26% da sorgenti, 30% da falda, 39% da lago e da fiumi, 5% "
    "acquistata da altre aziende produttrici» — no kind reaches 50%.",
    "Comune di Cureglia — Etichetta qualità dell'acqua 2025",
    "https://www.cureglia.ch/Informazione-sulla-qualita-dell-acqua-potabile-01130a00", "2025", "found",
    "Same AIL mix as Porza (the two comuni publish the same label), no kind above 50%, so Mixed. The lake "
    "is not named, so water_body is blank.")

F["Alto Malcantone"] = ("Groundwater", "medium",
    "The commune's quality information gives «Provenienza: Acqua sorgiva» for both distribution zones "
    "(«Frazioni di Arosio/Mugena» and «Frazioni di Breno/Vezio/Fescoggia/…»), with UV disinfection only; "
    "the water service page adds that «L'acqua distribuita proviene da sorgenti proprie e da sorgenti di "
    "proprietà del CAIM» (own springs and CAIM's springs).",
    "Comune di Alto Malcantone — Qualità dell'acqua potabile erogata",
    "https://www.altomalcantone.ch/Qualit-dell-acqua-potabile-erogata-anno-2018-48313800", "2018", "found",
    "Spring water in both zones; the label is the 2018 edition and the current service page names the same "
    "two spring owners (own springs and CAIM), no other kind, hence medium.")

F["Pollegio"] = ("Groundwater", "high",
    "The 2026 consumer information for Pollegio gives «Provenienza: Acqua sorgiva» for the Pollegio "
    "distribution zone, treated by UV disinfection only.",
    "Comune di Pollegio — Qualità dell'acqua erogata dal Comune di Pollegio 2026",
    "https://www.pollegio.ch/Qualit-dell-acqua-erogata-dal-Comune-di-Pollegio-2026-aa589800?i=1", "2026",
    "found",
    "The commune's own label: spring water only. The groundwater the comune uses for watering public green "
    "is explicitly «acqua di falda non potabile» (non-drinking water) and is not part of the supply.")

F["Massagno"] = ("Mixed", "high",
    "AIL's annual analyses for 2024 publish the origin of the Lugano integrated network, whose bacino "
    "explicitly includes «Comune di Massagno»: «Origine: da sorgenti 26%, da falda 30%, da lago e fiumi "
    "39%, acquistata 5%» — no kind reaches 50%.",
    "AIL SA — Analisi annuali 2024 dell'acqua potabile distribuita dalle AIL SA (bacino Lugano Integrata)",
    "https://www.ail.ch/dam/jcr:f7a7a5f7-2dee-4413-a50f-1d7082867aca/2024%20Analisi%20Acqua.pdf", "2024",
    "found",
    "The bacino is «Comune di Lugano, quartieri di … e Comune di Massagno», so the shares are published "
    "for Massagno itself, not only utility-level. This replaces the earlier `needs check`: AIL's 2026 "
    "per-comune label (cca-lab.ch) still says only «miscela di sorgenti, falda, lago e fiume», but the "
    "2024 analysis gives the percentages for the network Massagno belongs to.")

F["Morcote"] = ("Mixed", "medium",
    "AIL's annual analyses for 2024 give the Morcote bacino as «Origine: da sorgenti 43%, da falda 0%, da "
    "lago e fiumi 0%, acquistata 57%»; the 57% is water bought from AIL, whose own published mix for the "
    "Lugano network is 26% springs, 30% groundwater, 39% lake and rivers, 5% bought.",
    "AIL SA — Analisi annuali 2024 dell'acqua potabile distribuita dalle AIL SA (bacino Morcote)",
    "https://www.ail.ch/dam/jcr:f7a7a5f7-2dee-4413-a50f-1d7082867aca/2024%20Analisi%20Acqua.pdf", "2024",
    "found",
    "43% of Morcote's water is its own spring water and 57% is bought from AIL, whose own water is a "
    "spring/groundwater/lake mixture; no kind is above 50% in the comuni's own figures, hence Mixed. "
    "Medium because the kind of the purchased 57% is read from AIL's separate Lugano-network table.")

F["Savosa"] = ("Mixed", "low",
    "Savosa's technical office states that «L'approvvigionamento idrico è garantito dall'Azienda acqua "
    "potabile del Comune di Paradiso», with some houses on Porza's aqueduct and some on AIL's network; "
    "Paradiso's own production is about half lake water (San Martino intake on Lake Lugano) and half "
    "spring water, and Porza and AIL both deliver a spring/groundwater/lake mixture.",
    "Comune di Savosa — Ufficio tecnico comunale (Acqua potabile)",
    "https://www.savosa.ch/Ufficio-tecnico-comunale-85065000", "undated", "found",
    "utility-level: Savosa has no water service of its own and is supplied by the Azienda acqua potabile "
    "di Paradiso, whose 2009 volumes were lake 50.5% / springs 43.3% / AIL 6.2%; low because no share is "
    "published for Savosa and the Paradiso figures are 2009.")

# ---------------------------------------------------------------------------------------------
# Fourth pass (search/ch-ti4, 2026-12-10): the Gran Consiglio subsidy messages of the PCAI
# (one per comprensorio/supply work) and the comuni's own OPPD art. 5 information sheets.
# ---------------------------------------------------------------------------------------------

F["Cadenazzo"] = ("Groundwater", "high",
    "The cantonal message on the PCAI del Gambarogno (17.09.2013) describes the supply of the "
    "comune: «Cadenazzo è approvvigionato dalla sorgente Pianturina e dai due pozzi ‘Scuole’ e ‘Prati "
    "grandi’» — one spring and two wells, all groundwater; the ‘Scuole’ well «viene pompata direttamente "
    "in rete … unicamente in casi eccezionali», while the ‘Prati grandi’ well feeds the Ronchi and "
    "Robasacco reservoirs.",
    "Repubblica e Cantone Ticino — Messaggio 6849 (PCAI del Gambarogno, Cadenazzo e Gambarogno)",
    "https://m4.ti.ch/fileadmin/POTERI/GC/allegati/odg-mes/pdf/M6849.pdf", "2013", "found",
    "Cantonal PCAI message, complete list of the comune's source kinds (spring + two wells); no lake or "
    "river intake. The ‘Scuole’ well is used only exceptionally.")

F["Terre di Pedemonte"] = ("Groundwater", "medium",
    "The cantonal message 8351 (08.11.2023) on the Cavigliano–Intragna connection states the operating "
    "rule of the comune's supply: «Nello spirito del PCAI, i fabbisogni nei Comuni saranno in prima "
    "priorità soddisfatti dalle proprie sorgenti, in seguito dagli scambi sorgivi intercomunali, e solo "
    "quando necessario si farà ricorso a pompaggi», and names «i pompaggi dall'attuale pozzo di "
    "Cavigliano» as the last resort; the comune's energy plan lists «dieci zone sorgive ancora attive per "
    "l'approvvigionamento idrico» and names the spring catchments (Alpetto Pianezzo, Chilasco, Canvetto "
    "Vanoni, Corte della Cima, Cortaccio …), plus the Verscio well.",
    "Repubblica e Cantone Ticino — Messaggio 8351 (condotta Cavigliano–Intragna)",
    "https://www4.ti.ch/user_librerie/php/GC/allegato.php?allid=164821", "2023", "found",
    "Springs first, the existing Cavigliano well only when needed: every kind named is groundwater, so no "
    "share is needed for the category; medium because the message states the PCAI operating rule rather "
    "than a volume split. Ten active supply springs are listed in the comune's Concetto energetico 2015 "
    "(https://www.pedemonte.ch/Rapporto-Peco-c5763100).")

F["Acquarossa"] = ("Groundwater", "high",
    "The cantonal message on the supply works of Acquarossa and Serravalle (22.10.2013) lists the comune's "
    "intakes per Sezione: «L'approvvigionamento idrico del Comune di Acquarossa era garantito dalle "
    "sorgenti Sentida (Sezione di Dongio), Ponzella, Pié, Ciouss e Rusgia (Sezione di Corzoneso), Fontai, "
    "Murin, Barboion (Sezione di Leontica), Crenone (Sezione di Lottigna), Pianezza (Sezioni di Castro e "
    "Prugiasco), Pescia ad'Zura (Sezione di Marolta), Mondra Alta (Sezione di Largario), Canva dru Göbb, "
    "Sasel, Funtana Lesna, Scaioi e Fontana (Sezione di Ponto Valentino)» — springs only.",
    "Repubblica e Cantone Ticino — Messaggio 6863 (opere di approvvigionamento idrico di Acquarossa e "
    "Serravalle)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/odg-mes/pdf/M6863.pdf", "2013", "found",
    "Cantonal PCAI message listing every Sezione's springs, no well, lake or stream intake. The message "
    "also records that Lottigna abandoned its own spring (Crenone) and is now fed from Torre (Blenio).")

F["Blenio"] = ("Groundwater", "medium",
    "The cantonal message on the supply works of Blenio (15.02.2011) states that «L'approvvigionamento in "
    "acqua potabile del Comune di Blenio è garantito dagli acquedotti delle singole Sezioni di Aquila, "
    "Campo Blenio, Ghirone, Olivone e Torre», that Olivone's network «è alimentata principalmente dalle "
    "sorgenti della Val d'Infern nella valle del Lucomagno, e dalle sorgenti Ri d'Com» and that "
    "«Complessivamente le sorgenti coprono il fabbisogno idrico di Olivone»; the 70% figure of the Val "
    "d'Infern springs refers to Olivone only.",
    "Repubblica e Cantone Ticino — Messaggio 6459 (opere di approvvigionamento idrico del Comune di "
    "Blenio)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/odg-mes/pdf/6459M.pdf", "2011", "found",
    "The message details Olivone (springs cover its whole demand) and names the five Sezioni' aqueducts; "
    "no well, lake or stream intake is named for the comune, but the other Sezioni are not described in "
    "detail, hence medium.")

F["Lamone"] = ("Groundwater", "medium",
    "The comune's history of its water supply states that the aqueduct was long fed by the Arosio spring "
    "and that, «non potendo trovare altre sorgenti, si optò per la captazione dell'acqua dal sottosuolo»: "
    "the 1942 well in Bedano territory taps «la falda freatica» 19 m down, and in 1997 the Consiglio "
    "comunale funded «un nuovo pozzo di captazione e il trattamento dell'acqua per ridurne la durezza» "
    "together with Bedano — while «Naturalmente fu mantenuta la sorgente di Arosio».",
    "Comune di Lamone — Acqua potabile (storia dell'acquedotto)",
    "https://www.lamone.ch/servizi/servizi-comunali/acqua-potabile/", "2026", "found",
    "Spring plus phreatic wells, all groundwater; the page is a history, not a volume table, hence medium.")

F["Bedano"] = ("Groundwater", "medium",
    "The comune's page on its acquedotto states that the plant, «realizzato in collaborazione con il "
    "Comune di Lamone, con una nuova stazione di pompaggio, fa capo a un nuovo serbatoio … ubicato in "
    "località \"Bedo\"; inoltre esso consente di sfruttare le sorgenti esistenti», with pumping tests "
    "measuring «una portata di 16'000 litri/minuto»; Lamone's account of the same shared works names the "
    "pumped water as «la falda freatica» of the Bedano plain.",
    "Comune di Bedano — Acquedotto comunale",
    "https://www.bedano.ch/Acquedotto-comunale-fcc18300", "undated", "found",
    "Pumping station over the phreatic aquifer shared with Lamone plus the existing springs; both kinds "
    "are groundwater, no lake or river intake named.")

F["Giornico"] = ("Groundwater", "high",
    "The comune's OPPD art. 5 information for 2025 gives, for the distribution zone «Giornico», the line "
    "«Origine dell'acqua: 100 % acqua di falda», treated with UV only.",
    "Comune di Giornico — Informazione all'utenza sulla qualità dell'acqua potabile 2025 (quartiere di "
    "Giornico)",
    "https://www.giornico.ch/Informazione-all-utenza-sulla-qualit-dell-acqua-potabile-del-Comune-di-"
    "Giornico-per-l-anno-2025-quartiere-di-Giornicopdf-29428e00", "2025", "found",
    "Own label of the comune for the Giornico quartiere. The same series covers the Bodio quartiere "
    "(separate LAU unit, see its row).")

F["Bodio"] = ("Groundwater", "high",
    "The comune's OPPD art. 5 information for 2025 gives, for the distribution zone «Bodio», the line "
    "«Origine dell'acqua: 100 % acqua di sorgente», treated with UV only.",
    "Comune di Giornico — Informazione all'utenza sulla qualità dell'acqua potabile 2025 (quartiere di "
    "Bodio)",
    "https://www.giornico.ch/Informazione-all-utenza-sulla-qualit-dell-acqua-potabile-del-Comune-di-"
    "Giornico-per-l-anno-2025-quartiere-di-Bodiopdf-91167200", "2025", "found",
    "Own label of the comune (Bodio is a quartiere of Giornico since 2016, but the LAU 2021 unit CH5064 is "
    "still separate); spring water only.")

F["Quinto"] = ("Groundwater", "high",
    "The comune's water service states «Tutte le frazioni del Comune di Quinto si forniscono di acqua di "
    "sorgente», and its per-zone quality map gives «Provenienza: Acqua sorgiva» for every one of the "
    "twelve distribution sectors (Giof, Ambrì, Piotta, Deggio, Riva/Altanca/Scruengo, Catto/San Martino, "
    "Lurengo, Varenzo/Serta, Quinto/Morenca …).",
    "Comune di Quinto — Servizio approvvigionamento idrico / Mappa qualità sorgenti idriche",
    "https://www.tiquinto.ch/acqua-potabile/servizio-approvvigionamento-idrico", "2026", "found",
    "Own statement for all frazioni plus the per-zone labels; spring water only, no well, lake or stream "
    "intake named. Zone map: https://www.tiquinto.ch/acqua-potabile/mappa-qualita-sorgenti-idriche")

F["Prato (Leventina)"] = ("Groundwater", "medium",
    "The water service of Quinto also runs «il servizio approvvigionamento idrico … circondario di Quinto "
    "e Prato Leventina», and its quality map for Prato Leventina gives «Provenienza: Acqua sorgiva» for "
    "the zones Rodi-Fiesso and Prato (Leventina).",
    "Comune di Quinto — Mappa qualità sorgenti idriche Prato Leventina",
    "https://www.tiquinto.ch/acqua-potabile/mappa-qualita-sorgenti-idriche-prato-leventina", "2026",
    "found",
    "utility-level: the operator is Quinto's servizio approvvigionamento idrico, which serves both "
    "circondari; spring water only, but the two zone labels are the whole published record, hence medium.")

F["Lavizzara"] = ("Groundwater", "high",
    "The cantonal message on the supply works of Lavizzara (28.02.2012) states that «Gli acquedotti degli "
    "ex Comuni erano indipendenti e senza nessun collegamento tra di loro. L'approvvigionamento idrico in "
    "acqua potabile era garantito unicamente dalle proprie sorgenti», and then lists, per Sezione, the "
    "springs that feed each one (Fusio: Portol Fora, Canedo, Fontanatorta; Peccia: Soveneda, Sgrus; Prato "
    "Sornico: Pian Mosello; Broglio: Lavatoio; Menzonio: Corte; Brontallo: Lör).",
    "Repubblica e Cantone Ticino — Messaggio 6609 (opere di approvvigionamento idrico del Comune di "
    "Lavizzara)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/odg-mes/pdf/6609m.pdf", "2012", "found",
    "«unicamente dalle proprie sorgenti» for all six former comuni (Fusio, Mogno, Peccia, Prato Sornico, "
    "Broglio, Menzonio, Brontallo); no other kind named.")

F["Miglieglia"] = ("Groundwater", "high",
    "The cantonal message on the supply works of Miglieglia (22.02.2011) states «L'approvvigionamento in "
    "acqua potabile del Comune era garantito delle proprie sorgenti Boscone, Fontana Maggiore e "
    "Pellegrina», with the reservoirs fed by Boscone 1 and 2 and Fontana Maggiore; the works subsidised "
    "are the rehabilitation of those same springs.",
    "Repubblica e Cantone Ticino — Messaggio 6464 (opere di approvvigionamento idrico del Comune di "
    "Miglieglia)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/odg-mes/pdf/6464M.pdf", "2011", "found",
    "Own springs only; the Pellegrina 1 and 2 catchments were taken out of service for arsenic, and the "
    "message's works keep the spring supply. No well, lake or river intake named.")

F["Sessa"] = ("Groundwater", "high",
    "The cantonal message on the Sessa/Astano supply works (24.08.2010) states «L'approvvigionamento "
    "idrico in acqua potabile nel Comune di Sessa era garantito dalle proprie sorgenti Bonzaglio, "
    "Mirabello, Messerli e Suino e dal pozzo Campagna, situato nella Piana del Palone, che beneficiava di "
    "una concessione di 600 litri al minuto» — springs plus one well, all groundwater.",
    "Repubblica e Cantone Ticino — Messaggio 6391 (opere di approvvigionamento idrico nei Comuni di Sessa "
    "e Astano)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/odg-mes/pdf/6391M.pdf", "2010", "found",
    "Four springs and the Campagna well; the message also records the water table at Sessa as the "
    "solution adopted for Astano.")

F["Astano"] = ("Groundwater", "high",
    "The cantonal message on the Sessa/Astano supply works (24.08.2010) states «Il Comune di Astano era "
    "approvvigionato dalle proprie sorgenti di Nove Fontane e Froda che alimentano gli omonimi serbatoi», "
    "and that after the 1996 arsenic finding the comune was connected to Sessa's «pozzo Campagna», a "
    "groundwater well in the Piana del Palone.",
    "Repubblica e Cantone Ticino — Messaggio 6391 (opere di approvvigionamento idrico nei Comuni di "
    "Sessa e Astano)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/odg-mes/pdf/6391M.pdf", "2010", "found",
    "Own springs (Nove Fontane, Froda) plus the Sessa groundwater well; no surface water named.")

F["Centovalli"] = ("Groundwater", "high",
    "The comune's OPPD art. 5 label for 2025 (published May 2026) gives, for the distribution zone «Comune "
    "di Centovalli», the line «Provenienza: Acqua sorgiva», with UV disinfection in Intragna, Corcapolo, "
    "Calezzo, Golino, Costa di Intragna, Sassalto, Verdasio, Moneto, Bordei, Palagnedra, Camedo, "
    "Borgnone and Lionza — i.e. the whole comune.",
    "Comune di Centovalli — Etichetta acqua potabile 2026 (OPPD art. 5)",
    "https://centovalli.wodisiba.myhostpoint.ch/wp-content/uploads/2026/05/etichetta-acqua-potabile-"
    "Comune-Centovalli-2026_.pdf", "2025", "found",
    "One label for the whole comune, listing the 13 served places; spring water only. The cantonal message "
    "6866 (2013) describes Intragna's three Ingiustria springs, consistent with this label.")

F["Ponte Capriasca"] = ("Groundwater", "medium",
    "The comune's acquedotto organisation sheet (2017) gives, per distribution zone, «Provenienza: Acqua "
    "sorgiva» (zone Monte Tamaro) and «Provenienza: Acqua sorgiva e di falda» (rete comunale), for the "
    "aqueducts Caiscio, Sala Caprisca/Bossago and the Monte Tamaro/Capriasca connection; both kinds are "
    "groundwater.",
    "Comune di Ponte Capriasca — Organizzazione acquedotti Ponte Capriasca",
    "https://www.pontecapriasca.ch/Organizzazione-acquedotti-caa9c700?i=1", "2017", "found",
    "Spring and groundwater only, no surface water; medium because the origin line is in the 2017 sheet "
    "and the current (2026) analysis sheets no longer print it.")

F["Grancia"] = ("Groundwater", "low",
    "The supply zone «Collina d'Oro e Grancia» of the Comune di Collina d'Oro, published on trinkwasser.ch, "
    "gives «Herkunft und Aufbereitung des Wassers: Grundwasser (100%)» and names Grancia among the served "
    "areas («Valido per: Agra, Carabietta, Gentilino, Montagnola, Grancia»).",
    "trinkwasser.ch (SVGW) — Comune di Collina d'Oro, zona Collina d'Oro e Grancia",
    "https://trinkwasser.ch/de/versorger/1593/comune-di-collina-doro/3500/collina-doro-e-grancia", "2025",
    "found",
    "utility-level: Grancia is served by the Collina d'Oro aqueduct in the same supply zone; the 100% "
    "groundwater statement is the supplier's for the whole zone, hence low.")

# Sixth pass (search/ch-ti6, 2026-12-14): the OPPD art. 5 labels of the single comuni, the AIL water that
# Origlio buys, and the cantonal message for Campo.

F["Sorengo"] = ("Groundwater", "high",
    "The comune's OPPD art. 5 consumer information for the Sorengo zone gives «Provenienza 100% acquisto "
    "AIL» and then the composition of that purchased water: «Origine acqua; da sorgenti 17%, da falda 49%, "
    "da lago 30%, acquistata 4%». Springs and groundwater together are 66 % of the delivered water against "
    "30 % lake water (the last 4 % is the residual 'acquistata' line), so groundwater is the majority kind.",
    "Comune di Sorengo — Informazioni sulla qualità dell'acqua potabile (OPPD art. 5)",
    "https://www.sorengo.ch/Informazioni-sulla-qualita-dell-acqua-novembre-2017-08840b00", "2024", "found",
    "utility-level: Sorengo has no production of its own and buys all its water from AIL SA; the split is "
    "the composition of that purchase, the same 17/49/30/4 figure AIL publishes for the Lugano network. "
    "The URL slug dates from 2017 but the served sheet is the 2024 edition ('Anno 2024'). The label is a "
    "text PDF, read directly.")

F["Gambarogno"] = ("Groundwater", "high",
    "The comune's «Informazione all'utenza sulla qualità dell'acqua erogata nel 2025» gives the origin of "
    "all six distribution zones: Contone, Magadino and Quartino «Acqua sorgiva e acqua di falda», Piazzogna "
    "«Acqua di falda», San Nazzaro «Acqua sorgiva e acqua di falda» and Gerra «Acqua sorgiva». Every zone is "
    "fed by springs, by wells or by both; no lake or river intake is named for any of them.",
    "Comune di Gambarogno — Informazione all'utenza sulla qualità dell'acqua erogata nel 2025 (OPPD art. 5)",
    "https://www.gambarogno.ch/Qualit-acqua-2025-88044e00", "2025", "found",
    "One label per zona for the whole comune; spring and groundwater only, hence high even without a share.")

F["Mezzovico-Vira"] = ("Groundwater", "high",
    "The comune's OPPD art. 5 information for 2025 gives one distribution zone, Mezzovico-Vira, with "
    "«Provenienza: Acqua sorgiva», UV disinfection and 31 samples of which 30 conforming (the one "
    "non-conformity was a sampling error, afterwards all samples conformed).",
    "Comune di Mezzovico-Vira — Informazioni sulla qualità dell'acqua potabile 2025 (OPPD art. 5)",
    "https://www.mezzovico-vira.ch/Informazioni-sulla-qualit-dell-acqua-potabile-Anno-20252026-c3038200",
    "2025", "found",
    "One zone for the whole comune, spring water only. The page serves the PDF directly; read with "
    "pdftotext.")

F["Croglio"] = ("Groundwater", "high",
    "The Comune di Tresa (successor of Croglio, Monteggio, Ponte Tresa and Sessa) publishes its 2026 OPPD "
    "art. 5 label zone by zone. For the former comune of Croglio the sheet reads «Zona di distribuzione "
    "Croglio — Provenienza: Falda 50% Sorgente 50%»: half groundwater (wells) and half spring water, i.e. "
    "groundwater in both halves. The same document gives Monteggio «Falda 100%», Ponte Tresa «Falda 90% "
    "Sorgente 10%», Sessa «Falda 45% Sorgente 55%», Bonzaglio «Sorgente 100%» and Suvino «Sorgente 80% e "
    "falda 20%».",
    "Comune di Tresa — Qualità dell'acqua potabile 2026 (OPPD art. 5, etichette per quartiere)",
    "https://www.tresa.ch/qualita-dellacqua-potabile-2026/", "2026", "found",
    "Per-quartiere label of the merged comune (the LAU unit Croglio predates the 2022 merger into Tresa). "
    "The page links a scanned PDF (Scan_20260414_114112.pdf, 12 pages), read by rendering and OCR. It "
    "confirms the comprensorio-level rows of Monteggio and Ponte Tresa written in the fifth pass.")

F["Onsernone"] = ("Groundwater", "medium",
    "The comune's water utility page states that «Ogni frazione del Comune dispone di un proprio "
    "acquedotto», that «In località Fornaci, in cima alla Valle di Vergeletto, vi è una delle migliori "
    "sorgenti dell'intero Cantone (portata media 900l/min)» which «attualmente serve unicamente la frazione "
    "di Vergeletto e quella di Russo», and that «Per le frazioni di Comologno e Crana, anche in futuro, si "
    "farà capo alle attuali sorgenti». The PGA in progress distributes «l'acqua di sorgente della parte "
    "alta del Comune» down the valley.",
    "Comune di Onsernone — Azienda Acqua potabile",
    "https://www.onsernone.swiss/Azienda-Acqua-potabile-dd578400", "undated", "found",
    "Only springs are named anywhere; no well, lake or river intake. medium because the page gives no "
    "share and describes the sources of the upper frazioni only: the lower ones are covered by the PGA's "
    "«acqua di sorgente della parte alta».")

F["Ronco sopra Ascona"] = ("Groundwater", "high",
    "The Azienda Acqua Potabile Ronco sopra Ascona publishes, under art. 5 OPPD, one sheet for the three "
    "distribution zones (Paese–Porto Ronco, Gruppaldo, Zona Monti) with a single origin line: «Provenienza: "
    "acqua sorgiva», 54 samples, all conforming, UV disinfection outside the mountain zone.",
    "Azienda Acqua Potabile Ronco sopra Ascona — Informazioni sulla qualità dell'acqua potabile 2025 "
    "(OPPD art. 5)",
    "https://ronco-s-ascona.ch/wp-content/uploads/2026/08/Allegato-etichetta-acqua-potabile-2025-ACAP.pdf",
    "2025", "found",
    "One label for all three zones of the comune; spring water only, hence high.")

F["Brusino Arsizio"] = ("Groundwater", "high",
    "The comune's «Qualità dell'acqua potabile anno 2024» gives one distribution zone, Brusino Arsizio, "
    "with «Provenienza: Acqua sorgiva», 'classe OMS' excellent and no potability warning.",
    "Comune di Brusino Arsizio — Qualità dell'acqua potabile anno 2024 (OPPD art. 5)",
    "https://brusinoarsizio.ch/wp-content/uploads/2024/08/Qualit%C3%A0-AP-2024.pdf", "2024", "found",
    "One zone, spring water only. The PDF is a page scan, read by OCR. The spring is the Val Finate one "
    "(the comune's albo carries «Prove di tracciamento sorgente Val Finate», 2023).")

F["Minusio"] = ("Groundwater", "high",
    "Minusio's OPPD art. 5 label for 2025 gives «Provenienza: sorgenti e falda» and explains both: spring "
    "water without UV in the «zona monti» (Chiodo, Monte Cordonico, Monte Baffi, Giorledo, Costa, Sira, "
    "Schivasco, Fontai, Resa di Dentro, Resa di Mezzo, Resa di Fuori), spring water with UV in Ronco di "
    "Bosco, Via Moranda, Brione s/Minusio zona alta fino a Via del Sole, Via Val Resa, Tendrasca and Viona, "
    "and «Acqua di falda estratta dai pozzi presso la stazione intercomunale a Tenero ... distribuita ... nei "
    "periodi di forte consumo, in caso di insufficiente apporto di acqua di sorgente». Both kinds are "
    "groundwater; no lake or river water is named.",
    "Azienda Acqua Potabile di Minusio — Etichetta d'informazione sulla qualità dell'acqua potabile 2025 "
    "(OPPD art. 5)",
    "https://www.minusio.ch/Etichetta-qualit-dell-acqua-2024-573fe300", "2025", "found",
    "The file name says 2024 but the served sheet is the 2025 edition (same document on casarea.ch). The "
    "groundwater share is the drought reserve, not a fixed share, but no other kind exists in the network, "
    "hence high.")

F["Brione sopra Minusio"] = ("Groundwater", "medium",
    "Brione sopra Minusio is served by Minusio's Azienda Acqua Potabile: the comune's quality page is "
    "headed «Qualità dell'acqua potabile a Minusio e Brione s/Minusio» and the 2025 label lists «Brione "
    "s/Minusio zona alta fino a Via del Sole» among the areas supplied with spring water, the rest of the "
    "shared network being «sorgenti e falda» (springs and the Tenero wells).",
    "Azienda Acqua Potabile di Minusio — Etichetta d'informazione sulla qualità dell'acqua potabile 2025 "
    "(OPPD art. 5) e pagina «Qualità acqua distribuita»",
    "https://www.minusio.ch/Qualit-acqua-distribuita-6e23ea00", "2025", "found",
    "utility-level: the comune has no utility of its own and is supplied by Minusio's AAP on a shared "
    "network, so the statement is the operator's for both comuni; no surface water named. medium for that "
    "reason.")

F["Personico"] = ("Groundwater", "medium",
    "The comune's monthly aqueduct bulletin for November 2026 balances the supply: «Portata sorgente 75'426» "
    "m³ against «Consumo Personico paese 8'982» m³ and «Consumo Zona industriale 345» m³, with the "
    "micro-centre using the same water. The spring is the only input line in the balance.",
    "Comune di Personico — Dati generali acquedotto di Personico, novembre 2026",
    "https://www.personico.ch/wp-content/uploads/2026/12/2026-11_Dati_pubblicati.pdf", "2026", "found",
    "A water balance, not an OPPD label: it names the spring ('Portata sorgente') as the only source and "
    "gives no well, lake or river input. Read by OCR (one-page scan). medium because the origin is implied "
    "by the balance rather than stated in a «Provenienza» line.")

F["Avegno Gordevio"] = ("Groundwater", "medium",
    "The comune's OPPD art. 5 sheet publishes «Zona di distribuzione Avegno ... Provenienza: Acqua "
    "sorgiva», and the comune's periodical describes both villages: the Avegno reservoir «è alimentato in "
    "via principale dalle sorgenti al Pörsch zona Cardada ed in via secondaria dalla presa sul Rial "
    "Grande», while Gordevio's Patriziato has drawn «acqua di sorgente montana» since 1958 and built an "
    "emergency pumping «con acqua di falda del fondovalle» from an existing well at Saleggi.",
    "Comune di Avegno Gordevio — Qualità acqua comunale, paese Avegno (OPPD art. 5) e periodico «L'ente "
    "alla lente» no. 5",
    "https://www.avegnogordevio.ch/files/doc210726-21072026100318.pdf", "2026", "found",
    "Comune-level: the label covers the Avegno zone, Gordevio is supplied by its Patriziato from mountain "
    "springs with a groundwater well as drought backup (periodical, 12.2023: "
    "https://www.avegnogordevio.ch/files/enteallalente_12-2023_archivio.pdf). A secondary surface intake "
    "(Rial Grande) exists at Avegno with no share, hence medium and not high. Label read by OCR (page scan).")

F["Origlio"] = ("Groundwater", "high",
    "Origlio buys all its drinking water from AIL and its AAP consuntivo 2025 records the two sources with "
    "their shares: «Totale acquisto acqua 2025 ... 151'041 m³ di cui 21'349 m³ [San Rocco] 14.1% [e] 129'692 "
    "m³ [Cusello] 85.9%», explaining that «L'acqua fornita dal serbatoio San Rocco ... proviene dalla falda "
    "freatica del Piano del Vedeggio» while «L'acqua fornita dalla sorgente del Cusello» is spring water. "
    "Both are groundwater.",
    "Comune di Origlio — MM 2026-5, consuntivo dell'Azienda Acqua Potabile 2025",
    "https://www.origlio.ch/files/133/Consuntivi/792/MM-2026-5-Consuntivo-AAP-2025pdf?preview=1", "2025",
    "found",
    "utility-level: the comune buys 100 % of its water from AIL's wholesale supply; the shares are the "
    "comune's own purchase record (m³ actually bought in 2025), not a canton-wide split. The PDF is 7 MB "
    "and mixed text/image; the quoted table is text.")

F["Dalpe"] = ("Groundwater", "high",
    "The comune's «Rapporto qualità dell'acqua Dalpe 2025» names the works of the supply sector (Sorgenti "
    "Ram to Alpe Géira, Sorgenti Ram to Piumogna, upper and lower reservoirs at Dalpe) and gives the origin "
    "line «origine: 100% acqua sorgiva».",
    "Comune di Dalpe — Rapporto qualità dell'acqua Dalpe 2025",
    "https://dalpe.ch/albo/Diversi/Rapporto%20qualit%C3%A0%20dell%27acqua%20Dalpe%202025.pdf", "2025",
    "found",
    "«100% acqua sorgiva» for the whole sector, springs only. The report adds that the analyses are also "
    "available at the Cooperativa Elettrica di Faido, which runs the aqueduct.")

F["Campo (Vallemaggia)"] = ("Groundwater", "medium",
    "The cantonal message 8274 (19.04.2023) on the subsidy for the comune's water works describes the "
    "source of every section: the «Sorgente Farboi superiore» at Cimalmotto, the «Sorgente Cort Ponton» at "
    "Campo and the «sorgente di Niva» with its S1 protection zone; the only other element is the pumping "
    "from the Campo reservoir, which is itself fed by the Cort Ponton spring. No lake or river intake is "
    "named for any of the four frazioni.",
    "Repubblica e Cantone Ticino — Messaggio 8274 (opere di approvvigionamento idrico del Comune di Campo "
    "Vallemaggia)",
    "https://www4.ti.ch/user_librerie/php/GC/allegato.php?allid=160276", "2023", "found",
    "Per-section springs of Campo, Cimalmotto and Niva (the fourth frazione, Piano di Campo, is on the "
    "Campo network). A subsidy message, not an OPPD label, and no share, hence medium.")

# Water bodies for the rows whose category is not Groundwater (CONTRIBUTING.md, "Surface water").
WB = {"Paradiso": "Lago di Lugano (San Martino intake)"}

N = {}

# Massagno and Morcote are typed from AIL's 2024 analysis (see F above); they are no longer `needs check`.

N["Muzzano"] = ("needs check",
    "AIL's annual analyses for 2024 give the Muzzano bacino as «Origine: da sorgenti 0%, da falda 0%, da "
    "lago e fiumi 0%, acquistata 100%» — the whole supply is bought from AIL, whose own Lugano network is "
    "26% springs, 30% groundwater, 39% lake and rivers and 5% bought. AIL's per-comune label for Muzzano "
    "(Etichettatura 2026) says only «miscela di acque di sorgenti, falda, lago e fiume».",
    "AIL SA — Analisi annuali 2024 dell'acqua potabile distribuita dalle AIL SA (bacino Muzzano)",
    "https://www.ail.ch/dam/jcr:f7a7a5f7-2dee-4413-a50f-1d7082867aca/2024%20Analisi%20Acqua.pdf", "2024",
    "The share table gives no kind for Muzzano's own water (it is all purchased), and AIL publishes no "
    "per-zone mix for the water it delivers to Muzzano, so no kind can be shown to be above 50% for the "
    "comune. AIL's label: https://www.cca-lab.ch/wp-content/uploads/2026/06/31.-Etichettatura-Muzzano-2.pdf")

N["Melide"] = ("needs check",
    "«Il fabbisogno idrico comunale è garantito dalla sorgente denominata 'Colombaio' … e da un "
    "collegamento alla rete idrica delle AIL SA in territorio di Grancia» — the Colombaio spring (average "
    "7 l/s, minimum about 4 l/s) and a connection to AIL's network, which «garantisce un approvvigionamento "
    "di acqua pari a 14 l/s, necessari a sopperire alla ridotta produzione della SO Colombaio, soprattutto "
    "nel periodo estivo». No annual share.",
    "Comune di Melide — Servizio acqua potabile",
    "https://melide.ch/servizi/acqua-potabile.html", "undated",
    "A spring (groundwater) plus purchased AIL water whose origin is itself a four-kind mixture; the two "
    "capacities (7 l/s spring, 14 l/s AIL) are not annual volumes, so no kind can be shown to be above 50%.")

N["Vico Morcote"] = ("needs check",
    "«Il Servizio Acqua Potabile del Comune di Vico Morcote con le Sorgenti al Pizzora e Bottino e la "
    "Captazione a Lago, è in grado di garantire un approvvigionamento idrico a tutto il comprensorio "
    "comunale» — springs (Pizzora, Bottino) plus a lake intake, filtered through quartz sand. No share.",
    "Comune di Vico Morcote — Servizio di approvvigionamento idrico",
    "https://www.vicomorcote.ch/Servizio-di-approvvigionamento-idrico-8ecf0300", "undated",
    "Springs and a lake intake are both named without a share, so neither is shown to be above 50%. The "
    "commune sits in the PCAI della Collina d'Oro and its message 11/2020 records that it defended «la "
    "propria captazione a lago» "
    "(https://www.vicomorcote.ch/Messaggio-municipale-no-112020-accompagnante-la-richiesta-di-un-credito-di-"
    "progettazione-pari-a-CHF-40-00000-per-l-allestimento-del-progetto-esecutivo-per-la-sostituzione-della-"
    "condotta-AP-sul-lungolago-in-ossequio-al-PCAI-8367a700?i=1).")

N["Agno"] = ("needs check",
    "Agno's annual drinking-water information for 2024 gives the origin of all four distribution zones as "
    "«Acqua in rete» (network water) and names no kind; the cantonal PCAI-MAL report says the twelve-comune "
    "Malcantone consortium, Agno among them, must deliver «i quantitativi d'acqua che essi non sono in "
    "grado di coprire con le proprie sorgenti» (the volumes they cannot cover with their own springs).",
    "Comune di Agno — Qualità dell'acqua potabile 2024",
    "https://www.agno.ch/downdoc.php?id_doc=7504&lng=1&rif=7dc92ea03f", "2024",
    "The label names no source kind; own springs plus consortium water are named without a share, so no "
    "majority can be shown. Agno is in the Consorzio per l'approvvigionamento idrico del Malcantone "
    "(PCAI-MAL report: https://bioggio.ch/MM-2012-05-concernente-la-costituzione-del-Consorzio-per-la-"
    "realizzazione-e-la-gestione-delle-opere-di-interesse-regionale-d-approvvigionamento-idrico-per-i-Comuni-"
    "di-Agno-Alto-Malcantone-Aranno-Bedigliora-Bioggio-Cademario-Croglio-Curio-Mi-6ac6ec00?i).")

N["Riviera"] = ("needs check",
    "Riviera's municipal message no. 4/2017 states «L'approvvigionamento è diversificato e assicurato da "
    "captazioni a riale, sorgenti e pozzi in falda, con possibilità di aumentare l'approvvigionamento in "
    "particolare da falda» — stream intakes, springs and groundwater wells — and its table lists the "
    "Osogna stream intake with ultrafiltration (2016), three communal and one patriziale spring at "
    "Cresciano and the Iragna springs.",
    "Comune di Riviera — Messaggio municipale no. 4/2017",
    "https://www.comuneriviera.ch/Messaggio-Municipale-42017-Scioglimento-delle-aziende-comunali-acqua-"
    "potabile-di-Cresciano-Iragna-e-Lodrino-e-integrazione-del-servizio-di-distribuzione-dell-acqua-"
    "potabile-nella-gestione-ordinaria-del-nuovo-Comune-di-Rivierapdf-51347100?i=1", "2017",
    "Three kinds named without any share, so no majority can be shown; the document is scanned and was "
    "read by OCR.")

N["Orselina"] = ("needs check",
    "The cantonal report 8617 R (30.10.2025) says LEA supplies Locarno, Losone and Muralto, "
    "«approvvigionando anche in parte il Comune di Orselina» — Orselina is supplied only in part by LEA, "
    "whose water is wells and springs.",
    "Repubblica e Cantone Ticino — Rapporto 8617 R (Locarnese Ente Acqua, pozzi della Morettina)",
    "https://www4.ti.ch/fileadmin/POTERI/GC/allegati/rapporti/29491_8617%20R.pdf", "2025",
    "Only a part of Orselina's water comes from LEA; the remaining source is not documented, so the comune "
    "cannot be typed.")

N["Comano"] = ("needs check",
    "Comano's OPPD art. 5 information for 2026 gives, for the distribution zone Comano, «Provenienza: "
    "Acquistata al 100% AIL» and «Origine acqua: Sorgenti, falda e lago in percentuali variabili» — the "
    "whole supply is bought from AIL and is a mixture of spring, groundwater and lake water with no share.",
    "Comune di Comano — Informazioni sulla qualità dell'acqua potabile 2026",
    "https://www.comano.ch/Informazioni-2025-eragazione-AP-b3dcce00", "2026",
    "Three kinds named without any share, so no kind can be shown to be above 50%; AIL's own 26/30/39/5 "
    "split is published for the Lugano network, not for the water it sells wholesale to Comano, so it "
    "cannot be copied here. The label also confirms the lake water is treated (ozone, flocculation, sand "
    "and activated-carbon filtration).")

N["Vezia"] = ("needs check",
    "Vezia's OPPD art. 5 information for 2026 gives, for the distribution zone Comune di Vezia, "
    "«Provenienza: Acqua fornita da AIL (Acqua sorgiva, di falda e di superficie)» — spring, groundwater "
    "and surface water from AIL, with no share.",
    "Comune di Vezia — Informazioni sulla qualità dell'acqua potabile 2026",
    "https://vezia.ch/Informazioni-sulla-qualit-acqua-potabile-445a2e00", "2026",
    "The label names three kinds, one of them surface water, without any share, so no majority can be "
    "shown. Vezia's own SAAP page describes only the service and the water meters.")

# Comuni that already carry a trinkwasser.ch value in data/places_ch_communes.csv: recorded, not re-searched.
CURRENT = {
    "Lugano": ("Mixed", "original",
               "Already has a trinkwasser.ch value (Aziende Industriali di Lugano AIL, 2025: Mixed). Not "
               "re-searched; AIL's own 2026 labels for the Lugano quartieri give «miscela di acque di "
               "sorgenti, falda, lago e fiume», i.e. no majority either."),
    "Bellinzona": ("Mixed", "original",
                   "Already has a trinkwasser.ch value (Azienda Multiservizi Bellinzona, 2025: Mixed). Not "
                   "re-searched. Note for the merge: AMB's own per-zone labels say «Provenienza: Acqua "
                   "sorgiva e acqua di falda» (spring and groundwater), i.e. Groundwater, which conflicts "
                   "with the trinkwasser.ch Mixed value."),
    "Collina d'Oro": ("Groundwater", "original",
                      "Already has a trinkwasser.ch value (Comune di Collina d'Oro, 2025: Groundwater). "
                      "Not re-searched."),
    "Monteceneri": ("Groundwater", "original",
                    "Already has a trinkwasser.ch value (Servizio di approvvigionamento acqua potabile, "
                    "2025: Groundwater). Not re-searched."),
    "Novazzano": ("Groundwater", "original",
                  "Already has a trinkwasser.ch value (Azienda acqua potabile Novazzano, 2022: "
                  "Groundwater). Not re-searched; the commune's own page also says the demand is "
                  "«in gran parte garantito dai tre pozzi del Topione» (largely met by the three Topione "
                  "wells), consistent with Groundwater."),
    "Brissago": ("Groundwater", "original",
                 "Already has a trinkwasser.ch value (Servizio di approvvigionamento acqua potabile, "
                 "2025: Groundwater). Not re-searched; the commune's own page also says «L'acqua "
                 "distribuita è esclusivamente di origine sorgiva» (exclusively spring water), consistent."),
}

# Sixth pass (search/ch-ti6): rows with a published origin that names more than one kind without a share.
N["Arbedo-Castione"] = ("needs check",
    "The comune's «Informazione sulla qualità dell'acqua potabile per l'anno 2026» answers «Da dove "
    "proviene la nostra acqua?» with «La rete idrica comunale è alimentata da acqua proveniente dalle "
    "Sorgenti e dalla captazione diga Traversagna (1951). Le aree di rifornimento sono suddivise in due "
    "zone: Arbedo 'Alta' fornita prevalentemente dalle sorgenti e Arbedo 'Bassa' Castione fornita dalla diga "
    "1951»; the zone table gives «Acqua sorgiva» for the upper zone and «Acqua sorgiva e di prelievo "
    "(diga)» for the lower one, and warns that «Il rapporto tra le diverse fonti varia sensibilmente a "
    "dipendenza della produzione e dell'utilizzo».",
    "Comune di Arbedo-Castione — Informazione sulla qualità dell'acqua potabile per l'anno 2026",
    "https://www.arbedocastione.ch/Qualit-dell-acqua-2026-7a2ba700?i=1", "2026",
    "Springs plus a dam intake on the Traversagna (surface water) with no share; the lower zone, where most "
    "inhabitants live, is fed by the dam. The share is what decides between Mixed and Groundwater.")

LEMA_NOTE = ("Lema is a member of CAIM (16.23 % of the running costs, preventivo 2027) and one of the twelve "
             "comuni of the PCAI Malcantone, whose report states that «Il Consorzio dovrà fornire ai Comuni "
             "interessati, i quantitativi d'acqua che essi non sono in grado di coprire con le proprie "
             "sorgenti»; CAIM's own 2025 accounts describe its works as «tutte le diverse prese di sorgenti "
             "sul Gradiccioli» and, for the whole consortium, an «acquisto acqua dalle AIL SA» that «fornisce "
             "il Comune di Agno e di Bioggio e, quando necessario, viene pompata fino al Monte Cervello per "
             "poi ridiscendere su Cademario e gli altri successivi Comuni». Own springs plus CAIM springs and "
             "Gerre wells are groundwater, but the AIL purchase adds lake water (AIL's Lugano network is 39 % "
             "lake and rivers) with no share, so no category can be set.")

N["Novaggio"] = ("needs check",
    "Novaggio's own springs are topped up by the Consorzio Approvvigionamento Idrico del Malcantone: the "
    "PCAI Malcantone report allocates it «130'438» m³ a year from the consortium, out of the «989'526» m³ "
    "the consortium must supply because the comuni cannot cover their need «con le proprie sorgenti». "
    + LEMA_NOTE,
    "Piano cantonale d'approvvigionamento idrico del Malcantone — Rapporto conclusivo (17.05.2011) e CAIM, "
    "Messaggio consortile 34/2026 (consuntivo 2025)",
    "https://www.vernate.ch/files/2018/07/201231_mm-01-2012-pcai-mal-rapporto-conclusivo.pdf", "2011",
    "comprensorio-level: the volume is the consortium's, not the comune's own supply, and the Lema water "
    "page (lema.ch/Acqua-potabile) publishes no OPPD art. 5 label. CAIM accounts: "
    "https://www.malcantoneh2o.ch/allegati_news_caim/Messaggio%2034.2026%20Consuntivo%202025.pdf")

N["Bedigliora"] = ("needs check",
    "Bedigliora's own springs (the «gruppo di sorgenti 'Mondini'», rehabilitated for the comune) are topped "
    "up by the Consorzio Approvvigionamento Idrico del Malcantone, which the PCAI Malcantone report "
    "allocates «9'770» m³ a year. " + LEMA_NOTE,
    "Piano cantonale d'approvvigionamento idrico del Malcantone — Rapporto conclusivo (17.05.2011) e CAIM, "
    "Messaggio consortile 34/2026 (consuntivo 2025)",
    "https://www.vernate.ch/files/2018/07/201231_mm-01-2012-pcai-mal-rapporto-conclusivo.pdf", "2011",
    "comprensorio-level; the Mondini springs are named on the engineering firm's reference page "
    "(lucchini-canepa.ch/referenze/acquedotti/), the CAIM volume in the PCAI table. No per-comune OPPD "
    "label found on lema.ch.")

N["Curio"] = ("needs check",
    "Curio draws on its own springs and on the Consorzio Approvvigionamento Idrico del Malcantone, which "
    "the PCAI Malcantone report allocates «29'057» m³ a year and whose works reach the comune through the "
    "Gheggio reservoir (the comune's 2027 budget carries the «Rinnovamento serbatoio Gheggio» and the "
    "«Sost. condotte Gheggio-nucleo e v. Ronchetto Curio PGA fase 1»). " + LEMA_NOTE,
    "Piano cantonale d'approvvigionamento idrico del Malcantone — Rapporto conclusivo (17.05.2011) e CAIM, "
    "Messaggio consortile 34/2026 (consuntivo 2025)",
    "https://www.vernate.ch/files/2018/07/201231_mm-01-2012-pcai-mal-rapporto-conclusivo.pdf", "2011",
    "comprensorio-level; the Gheggio works are in Lema's preventivo 2027 "
    "(https://www.lema.ch/MM08-2026-Preventivo-2027-09507800). No per-comune OPPD label found.")

# Comuni whose water page was opened and states no origin (documented negative).
NOSRC = {
    "Serravalle": "Searched without a usable origin statement: the comune's water service page "
                  "(serravalle.ch, Servizio acqua potabile) publishes only the analytical tables of the "
                  "three sections (Ludiano, Malvaglia, Semione), with sampling points «prima UV/dopo UV», "
                  "never the provenance; the cantonal messages only describe the Ludiano section (its "
                  "Cascinella spring, messaggio 6863, and the Ludiano aqueduct rehabilitation, messaggio "
                  "7420), so the other two sections cannot be typed.",
    "Biasca": "The comune's water page (biasca.ch, Ufficio tecnico / Azienda Acqua comunale) describes the "
              "service and its regulations but states no origin of the water.",
    "Bissone": "The comune's 'Acqua potabile' page (bissone.ch/acqua) is the text of the water-supply "
               "regulation — definitions, connection and disconnection rules, fees — and states no origin "
               "of the water. No etichetta OPPD art. 5 and no water page with a «Provenienza» line was "
               "found on the site.",
    "Cademario": "The Azienda Acqua Potabile page (cademario.ch, 'Azienda Acqua Potabile') describes who "
                 "runs the utility — the capodicastero AAP, the fontaniere and the cancelleria — with the "
                 "address and opening hours, and states no origin of the water. No etichetta OPPD art. 5 "
                 "was found on the site.",
    "Neggio": "The Azienda Acqua Potabile page (neggio.ch/aap) describes production, storage and "
              "distribution, the sampling by the cantonal laboratory and the 150 connections, and states "
              "no origin of the water.",
    "Isone": "The 'Acqua potabile' page (isone.ch/Acqua-potabile-18024600) was opened; the served HTML "
             "carries only the section menu and no origin of the water. No etichetta OPPD art. 5 was found "
             "on the site.",
    "Gravesano": "The 'Acqua potabile' page (gravesano.ch/Acqua-potabile-43c1f900) was opened; the served "
                 "HTML carries only the section menu and no origin of the water. No etichetta OPPD art. 5 "
                 "was found on the site.",
    "Bosco/Gurin": "Searched: the cantonal message 7192 (18.05.2016) subsidies the comune's «Risanamento "
                   "sorgenti» (rehabilitation of its springs, fr. 586'000) within the PCAI della Rovana, "
                   "which points to spring water, but the message describes the work and not the comune's "
                   "whole supply, and the comune's own site publishes no origin. A category cannot be "
                   "established from it.",
    "Verzasca": "Searched in this pass: verzasca.swiss publishes the «Servizio acqua potabile» as an office "
                "and contact block, its albo and the 2025 «Regolamento distribuzione acqua potabile» "
                "(adopted 16.06.2025), but no OPPD art. 5 label, no «Provenienza» line and no analysis with "
                "an origin; the cantonal PCAI status sheet names the Valle Verzasca comprensorio without "
                "its sources.",
    "Bedretto": "Searched in this pass: bedretto.ch publishes the «Etichettatura dell'energia elettrica» "
                "(electricity, not water) and its albo; neither the site nor the regulations carry a water "
                "quality sheet or an origin of the drinking water.",
    "Linescio": "Searched in this pass: the comune's site (shindesign CMS) has no water page and no water "
                "document — the menu is Home, Comune, Dati generali, Istituzioni, Albo, Sportello — and the "
                "albo lists no OPPD art. 5 sheet.",
    "Cerentino": "Searched in this pass: the comune's site (shindesign CMS) has no water page and no water "
                 "document — the menu is Home, Comune, Dati generali, Istituzioni, Albo, Sportello — and the "
                 "albo lists no OPPD art. 5 sheet.",
}

NOT_SEARCHED = ("not searched (time box)")


def main():
    m = pd.read_csv(BASE / "municipalities.csv", dtype={"lau_id": str})
    rows = []
    for _, r in m.iterrows():
        name = r["lau_name"]
        rec = dict.fromkeys(COLS, "")
        rec.update(country="CH", lau_id=r["lau_id"], municipality=name,
                   population=int(r["population"]))
        if name in CURRENT:
            cat, vt, note = CURRENT[name]
            rec.update(current_category=cat, current_value_type=vt, status="no source found",
                       notes="already covered by data/places_ch_communes.csv (trinkwasser.ch); not "
                             "re-researched in this pass. " + note)
        elif name in F:
            cat, conf, ev, src, url, year, status, notes = F[name]
            rec.update(found_category=cat, confidence=conf, evidence=ev, source_name=src,
                       source_url=url, year=year, status=status, notes=notes,
                       water_body=WB.get(name, ""))
        elif name in N:
            status, ev, src, url, year, notes = N[name]
            rec.update(found_category="", confidence="", evidence=ev, source_name=src,
                       source_url=url, year=year, status="needs check", notes=notes)
        elif name in NOSRC:
            rec.update(status="no source found", notes=NOSRC[name],
                       source_name="", source_url="", evidence="")
        else:
            rec.update(status="no source found", notes=NOT_SEARCHED)
        rows.append(rec)
    d = pd.DataFrame(rows, columns=COLS)
    d = d.sort_values("population", ascending=False, kind="stable")
    d.to_csv(OUT, index=False)
    print(f"wrote {OUT}: {len(d)} rows")
    print(d["status"].value_counts().to_string())
    pop = d["population"].sum()
    found_pop = d.loc[d.status == "found", "population"].sum()
    print(f"population {pop:,}; found {found_pop:,} ({found_pop / pop:.0%})")
    print(d.loc[d.status == "found", "found_category"].value_counts().to_string())


if __name__ == "__main__":
    main()
