#!/usr/bin/env python3
"""Second Bern pass (2026-12-14): the evidence found after the first time box ran out.

Two blocks, both written to findings2.csv (one row per municipality, same columns as findings.csv):

  A. trinkwasser.ch supplier pages read through their *catchment area* ("Einzugsgebiet").
     The first pass placed every supply area in the municipality that contains its network point,
     so a group supply that serves a dozen communes typed only the one village its point sits in.
     Each area page names the municipalities it supplies, e.g.
     https://trinkwasser.ch/de/versorger/804/seelandische-wasserversorgung-swg/3327/seeland-swg-worben
     "Aegerten, Bellmund, Brügg, …" with "Grundwasser (100%)".  The attribution table below is
     curated: only municipalities the area page names are filled, and a name that also occurs in a
     municipality elsewhere is skipped (Arni (BE) vs Bezirk Affoltern, Scheuren vs Maur,
     Graben vs Grimmialp, …).  Read with read_trinkwasser_einzugsgebiet.py.

  B. per-municipality statements read by hand: the WGB member sheets (read_wgb.py) and 22 commune
     and utility pages.

Run: python3 build_findings2.py   (writes findings2.csv next to this script)
"""

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent

TW = "https://trinkwasser.ch"

# --- A. trinkwasser.ch supply areas attributed through their catchment area -------------------
# area page URL -> (municipalities named by that page, quote of the shares block, year)
AREAS = [
    # Seeländische Wasserversorgung SWG (Worben): the whole group network is groundwater.
    (TW + "/de/versorger/804/seelandische-wasserversorgung-swg/3327/seeland-swg-worben",
     "Seeland / SWG Worben", 2025,
     "Grundwasser (100%)",
     "Einzugsgebiet: Aegerten, Bellmund, Brügg, Bühl, Epsach, Hagneck, Hermrigen, Ipsach, Jens, "
     "Meienried, Merzligen, Mörigen, Orpund, Scheuren, Schwadernau, Studen, Sutz-Lattrigen, Täuffelen, "
     "Walperswil, Worben",
     ["Aegerten", "Bellmund", "Brügg", "Bühl", "Epsach", "Hagneck", "Hermrigen", "Ipsach", "Jens",
      "Meienried", "Merzligen", "Mörigen", "Orpund", "Scheuren", "Schwadernau", "Sutz-Lattrigen",
      "Täuffelen", "Walperswil", "Studen (BE)"],
     "Seeländische Wasserversorgung SWG"),
    # Emmental Trinkwasser: 12 Verbandsgemeinden, spring + groundwater only.
    (TW + "/de/versorger/788/emmental-trinkwasser/3255/emmental-trinkwasser",
     "Emmental Trinkwasser", 2025,
     "Quellwasser (95%), Grundwasser (5%)",
     "12 Verbandsgemeinden … Fraubrunnen … Jegenstorf … Lyssach … Hindelbank … Kirchberg … Aefligen … "
     "Bätterkinden … Kernenried … Rüdtligen-Alchenflüh … Utzenstorf … Oberburg … Rüti b. Lyssach",
     # Oberburg is left out on purpose: its own utility publishes 70 % groundwater / 30 % spring.
     ["Fraubrunnen", "Jegenstorf", "Utzenstorf", "Bätterkinden", "Hindelbank",
      "Rüdtligen-Alchenflüh", "Lyssach", "Aefligen", "Kernenried", "Rüti bei Lyssach"],
     "Emmental Trinkwasser"),
    # Gemeindeverband Wasserversorgung untere Langete (WUL), three pressure zones.
    (TW + "/de/versorger/732/gemeindeverband-wasserversorgung-untere-langete-wul/3330/wul-obere-druckzone",
     "WUL: Obere Druckzone", 2025, "Quellwasser (22%), Grundwasser (78%)",
     "Bleienbach, Langenthal Süd, Lotzwil, Gutenburg (Gemeinde Madiswil), Thunstetten",
     ["Bleienbach", "Thunstetten"],
     "Gemeindeverband Wasserversorgung untere Langete (WUL)"),
    (TW + "/de/versorger/732/gemeindeverband-wasserversorgung-untere-langete-wul/3333/wul-untere-druckzone",
     "WUL: Untere Druckzone", 2025, "Quellwasser (22%), Grundwasser (78%)",
     "Aarwangen Nord, Bannwil, Graben, Roggwil, Schwarzhäusern, Wynau Nord",
     ["Bannwil", "Graben", "Schwarzhäusern"],
     "Gemeindeverband Wasserversorgung untere Langete (WUL)"),
    (TW + "/de/versorger/732/gemeindeverband-wasserversorgung-untere-langete-wul/3332/wul-mittlere-druckzone-roggwil-wynau",
     "WUL: Mittlere Druckzone Roggwil-Wynau", 2025, "Quellwasser (22%), Grundwasser (78%)",
     "Roggwil, Wynau Süd", ["Wynau"],
     "Gemeindeverband Wasserversorgung untere Langete (WUL)"),
    # Evolon AG, two areas.
    (TW + "/de/versorger/706/evolon-ag/2876/aarberg", "Aarberg", 2025, "Grundwasser (100%)",
     "Aarberg, Bargen, Kappelen", ["Kappelen", "Bargen (BE)"], "Evolon AG"),
    (TW + "/de/versorger/706/evolon-ag/2381/lyss", "Lyss", 2025,
     "Quellwasser (40%), Grundwasser (60%)", "Lyss, Busswil, Büetigen, Diessbach",
     ["Büetigen", "Diessbach bei Büren"], "Evolon AG"),
    # Wasserversorgung Laupen BE.
    (TW + "/de/versorger/1122/wasserversorgung-laupen-be/3757/laupen-und-anschlussgemeinden",
     "Laupen und Anschlussgemeinden", 2026, "Grundwasser (100%)",
     "Laupen, Kriechenwil, Gammen (Gemeinde Ferenbalm), Wallenbuch (Gemeinde Gurmels FR)",
     ["Kriechenwil"], "Wasserversorgung Laupen BE"),
    # Gemeindeverband WV Zulgtal, two reservoirs that serve Wachseldorn.
    (TW + "/de/versorger/1084/gemeindeverband-wv-zulgtal/3140/wv-zulgtal-reservoir-farnere-flue-gemeinde-buchholterberg-wachseldorn",
     "WV Zulgtal Reservoir Farnere & Flue", 2025, "Quellwasser (100%)",
     "Gemeinde Buchholterberg und westlicher Teil der Gemeinde Wachseldorn",
     ["Wachseldorn"], "Gemeindeverband WV Zulgtal"),
]

# --- B. per-municipality statements read by hand ---------------------------------------------
WGB_SHEET = "https://www.blattenheid.ch/library/{}.docx"
WGB_PAGE = "https://www.blattenheid.ch/wasserqualitaet-gemeinden/"
WGB_EV = ("Die Wasserversorgung Blattenheid informiert: “Trinkwasserqualität in {c}” — Herkunft: "
          "{shares}. Every share it names is a spring or a groundwater intake, so the municipality "
          "drinks spring and groundwater only.")
WGB_NOTE = ("Per-municipality TBDV Art. 5 information sheet of the member municipality in the "
            "Wasserversorgung Gemeindeverband Blattenheid (WGB), dated 19.8.2024; the WGB page that "
            "links the sheets also lists the spring areas (Blattenheid, Baach, Grundbach) and the "
            "groundwater Oberstocken. Utility-level in the sense that the WGB is a joint board, but "
            "the sheet is the municipality's own notice with its own percentages.")

WGB = [
    ("Blumenstein", "Blumenstein", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Brenzikofen", "Brenzikofen", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Forst-Längenbühl", "Forst-Längenbühl", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Gerzensee", "Gerzensee", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Gurzelen", "Gurzelen", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Herbligen", "Herbligen", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Jaberg", "Jaberg", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Kiesen", "Kiesen", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Oppligen", "Oppligen", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Seftigen", "Seftigen", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Thierachern", "Thierachern", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Uetendorf", "Uetendorf", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Uttigen", "Uttigen", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG)"),
    ("Wattenwil", "Wattenwil", "91.0 % Quellen Blattenheid (Blumenstein), 9.0 % Grundwasser Amerikaegge (Uetendorf, WARET AG); "
                               "the Wattenwil-Grundbach zone: 72.0 % Quellen Staffelalp/Grundbach, 25.5 % Quellen Blattenheid, "
                               "2.5 % Grundwasser Amerikaegge"),
    ("Pohlern", "Pohlern", "85.6 % Quellen Baachalp (Oberstocken), 14.4 % Grundwasser Mühlematt (Oberstocken)"),
    ("Stocken-Höfen", "Stocken-Höfen", "85.6 % Quellen Baachalp (Oberstocken), 14.4 % Grundwasser Mühlematt (Oberstocken)"),
    ("Uebeschi", "Uebeschi", "85.6 % Quellen Baachalp (Oberstocken), 14.4 % Grundwasser Mühlematt (Oberstocken)"),
]

# municipality, category, confidence, evidence, source_name, source_url, year, notes
F = []

for muni, sheet, shares in WGB:
    F.append((muni, "Groundwater", "high", WGB_EV.format(c=muni, shares=shares),
              "Wasserversorgung Gemeindeverband Blattenheid (WGB) — Information zum Trinkwasser " + muni,
              WGB_SHEET.format(sheet), "2024", WGB_NOTE))

F += [
    ("Langnau im Emmental", "Groundwater", "high",
     "The municipality's yearly TBDV Art. 5 notice lists three raw waters, all of them underground: "
     "“Grundwasser Moos” (untreated), “Quellen Grauenstein” (UV) and “Quellen Halden” (untreated). "
     "No lake or river water is used.",
     "Gemeinde Langnau im Emmental — Bakteriologische und chemische Untersuchungen Trinkwasser, 1. Halbjahr 2026",
     "https://www.langnau-ie.ch/public/upload/assets/4700/Bakteriologische%20und%20chemische%20Untersuchungen%20Trinkwasser%201.%20Halbjahr%202026.pdf?fp=1",
     "2026",
     "The commune's own information notice (TBDV Art. 5), published on "
     "https://www.langnau-ie.ch/leben-umwelt/wasserversorgung.html/81. Underground water only."),
    ("Frutigen", "Groundwater", "high",
     "Wasserversorgungsgenossenschaft Frutigen: “Das Trinkwasser der oberen Druckzone stammt von den "
     "Quellen Gungg und Joseli”, “Das Trinkwasser der unteren Druckzone stammt vorwiegend aus den Quellen "
     "Arisberg und Bachli”, and “Bei grossem Wasserverbrauch oder bei längerer Trockenheit wird auch "
     "Grundwasser, vom Pumpwerk Oey Kanderbrück, über eine UV-Anlage ins Verteilnetz eingespeist”. The "
     "third zone, Loo, “stammt von der Quelle Ruedlus”.",
     "Wasserversorgungsgenossenschaft Frutigen (WVG) — Wasser",
     "https://wvgfrutigen.ch/wasser/", "2026",
     "Springs plus a groundwater well as the reserve; nothing but underground water in any of the three zones."),
    ("Saint-Imier", "Groundwater", "high",
     "Services techniques de la Ville de Saint-Imier, “Provenance et traitement”: “Source de la Raissette "
     "(Cormoret)”, “Source du Torrent (Cormoret) en cas de sécheresse”, “Puit des Sauges (Sonvilier)”. "
     "Two springs and a well, no surface water.",
     "Services techniques de la Ville de Saint-Imier (STSI) — L'eau potable de Saint-Imier",
     "https://stsi.saint-imier.ch/stsi/Particuliers/Eau/L-eau-potable-de-Saint-Imier.html", "2026",
     "The operator's own page; the intake list is complete (there is no lake or river intake)."),
    ("Madiswil", "Groundwater", "high",
     "Gemeinde Madiswil, Wasserversorgung: for its three village supplies (Madiswil, Kleindietwil, "
     "Leimiswil) the page states “reines Quellwasser, unbehandelt” / “reines Quellwasser, (UV behandelt)” / "
     "“reines Quellwasser, unbehandelt”.",
     "Gemeinde Madiswil — Wasserversorgung",
     "https://www.madiswil.ch/wasserversorgung", "2026",
     "Pure spring water in all three supplies. Gutenburg, a hamlet of Madiswil, is fed by the WUL "
     "(22 % spring / 78 % groundwater), which is the same kind."),
    ("Zweisimmen", "Groundwater", "high",
     "Wasserversorgung Zweisimmen: “Folgende Quellen liefern in der Regel 100% des Trink-, Brauch- und "
     "Löschwassers”; the groundwater intake at the Gwatt school site is described as “Not- und "
     "Überbrückungsversorgung” only.",
     "Wasserversorgung Zweisimmen (WVGZ) — Technische Angaben",
     "https://wvgz.ch/unser-wasser/technische-angaben/", "2026",
     "Springs cover the demand; the groundwater well is an emergency reserve, so both kinds are underground water."),
    ("Oberburg", "Groundwater", "high",
     "Energie- und Wasserversorgung Oberburg: “Der grösste Teil (70%) des Wasserangebotes in Oberburg "
     "stammt vom Grundwasser (Tschamerie). Der restliche Bedarf wird durch die Quelle Freudigen abgedeckt.” "
     "The municipality is also a member of Emmental Trinkwasser.",
     "Energie- und Wasserversorgung Oberburg (EWO) — Wasser",
     "https://www.ew-o.ch/wasser/", "2026",
     "70 % groundwater + 30 % spring, both counted as Groundwater."),
    ("Wimmis", "Groundwater", "high",
     "Einwohnergemeinde Wimmis, Wasserversorgung: “Das Grundwasser aus dem Gebiet Oberaugand ist von "
     "derart hoher Qualität, dass keinerlei Behandlung notwendig ist. Auch das Quellwasser aus dem Gebiet "
     "Alpbach ist von sehr hoher Qualität.”",
     "Einwohnergemeinde Wimmis — Wasserversorgung",
     "https://www.wimmis.ch/einwohnergemeinde/gemeindebetriebe/wasserversorgung.html/83", "2026",
     "Groundwater and spring water only."),
    ("Rüeggisberg", "Groundwater", "high",
     "Gemeinde Rüeggisberg, Wasser: “Aus unserem weitverzweigten Wasserleitungsnetz fliesst ausschliesslich "
     "Quellwasser in einwandfreier Qualität.”",
     "Gemeinde Rüeggisberg — Wasser",
     "https://www.rueggisberg.ch/de/umwelt_sicherheit/wasser", "2026",
     "“ausschliesslich Quellwasser” — spring water only."),
    ("Guggisberg", "Groundwater", "medium",
     "Gemeinde Guggisberg, Werkhof/Brunnenmeister: “Das Quellwasser der Wasserversorgung Guggisberg wird "
     "periodisch untersucht und mittels einer Ultraviolettanlage desinfiziert.”",
     "Gemeinde Guggisberg — Werkhof, Brunnenmeister, Gemeindeliegenschaften",
     "https://www.guggisberg-be.ch/werkhof-brunnenmeister-gemeindeliegenschaften/", "2026",
     "The page describes the supply as spring water but does not say “only”; no shares."),
    ("Melchnau", "Groundwater", "high",
     "Gemeinde Melchnau, Strom/Wasserversorgung: “Das abgegebene Trinkwasser stammt aus den Gemeindequellen, "
     "welche mittels UV-Anlagen bakteriologisch geschützt wird.”",
     "Gemeinde Melchnau — Strom, Wasserversorgung, Kabelfernsehen",
     "https://melchnau.ch/verwaltung/abteilungen/strom-wasserversorgung-kabelfernsehen/", "2026",
     "Own springs only; the same page gives the 2026 laboratory results."),
    ("Trubschachen", "Groundwater", "high",
     "Gemeinde Trubschachen, “Behandlung und Herkunft des Wassers”: “Quellwasser Rothenfluh: 55 %” and "
     "“Wasserversorgung Langnau (Quell- und Grundwasser): 45 %”.",
     "Gemeinde Trubschachen — Wasserversorgung",
     "https://www.trubschachen.ch/verwaltung/ver-und-entsorgung/wasserversorgung/", "2026",
     "55 % own spring + 45 % bought from Langnau, which is spring and groundwater itself; underground water only."),
    ("Eriswil", "Groundwater", "high",
     "Gemeinde Eriswil, Wasserversorgung, “Herkunft des Wassers”: “Quellen Kühmoos, Stäffeligraben, "
     "Waldmatt, Tiefenbrunnen Tschäppel”.",
     "Gemeinde Eriswil — Wasserversorgung",
     "https://www.eriswil.ch/de/verwaltung/versorgung/wasserversorgung/", "2026",
     "Springs and one spring-fed gallery (“Tiefenbrunnen”); no surface water."),
    ("Trub", "Groundwater", "high",
     "Gemeinde Trub, Trinkwasserkontrolle: “Quellwasser Neubruch und Hüseren: Entkeimung durch UV-Anlage … "
     "Restliches Quellwasser ohne Aufbereitung. Wasserlieferungen ab WV Langnau VV-Behandlung.”",
     "Gemeinde Trub — Trinkwasserkontrolle",
     "https://www.trub.ch/verwaltung/umwelt/trinkwasserkontrolle", "2026",
     "Own springs plus deliveries from Langnau (spring/groundwater)."),
    ("Leissigen", "Groundwater", "high",
     "Wasserversorgung Leissigen: “Unser Wasser stammt ausschliesslich aus Quellen. Für die Hauptversorgung "
     "liefern acht Quellfassungsgebiete Wasser ins Reservoir Gubi. In der Zone Meielisalp sind es drei "
     "Quellen” and “Das Trinkwasser der Gemeinde Leissigen ist reines Quellwasser.”",
     "Gemeinde Leissigen — Wasserversorgung",
     "https://www.leissigen.ch/leben/wasserversorgung", "2026",
     "“ausschliesslich aus Quellen” / “reines Quellwasser”."),
    ("Burgistein", "Groundwater", "high",
     "Gemeinde Burgistein, Wasser: “Das Wasser stammt aus der Quelle Weierboden (ca. 80 %) und aus der "
     "Grundwasserfassung Elbschen (ca. 20 %) und gelangt unbehandelt ins Verteilnetz.”",
     "Gemeinde Burgistein — Wasser",
     "https://www.burgistein.ch/de/sicherheit-umwelt/wasser", "2026",
     "80 % spring + 20 % groundwater, both Groundwater."),
    ("Münchenwiler", "Groundwater", "high",
     "Gemeinde Münchenwiler, Trinkwasser: “Das Wasser stammt aus den Bouley-Quellen und wird unbehandelt ins "
     "Netz eingespiesen.”",
     "Gemeinde Münchenwiler — Trinkwasser",
     "https://www.muenchenwiler.ch/verwaltung/trinkwasser", "2026",
     "Springs only; the page carries the cantonal laboratory result of 28.08.2026."),
    # TLN Aqua AG — Twann-Tüscherz, Ligerz, La Neuveville, one statement per village.
    ("Ligerz", "Groundwater", "high",
     "TLN Aqua AG: “Twann – Ligerz: 100% des Trinkwassers von Twann und Ligerz stammt aus der Quellfassung "
     "Brunnmüli”.",
     "TLN Aqua AG — Wasser", "https://tln-aqua.ch/wasser/", "2026",
     "The operator's per-village statement; Ligerz drinks spring water from the Brunnmüli intake."),
    ("Twann-Tüscherz", "Mixed", "medium",
     "TLN Aqua AG splits the municipality: “Twann – Ligerz: 100% des Trinkwassers von Twann und Ligerz "
     "stammt aus der Quellfassung Brunnmüli”, “Tüscherz – Alfermée: 100% des Trinkwasser von Tüscherz – "
     "Alfermée stammt aus der Wasserversorgung Energie Service Biel/Bienne”. Biel's water is 100 % lake "
     "water (its trinkwasser.ch reading: Seewasser 100 %).",
     "TLN Aqua AG — Wasser", "https://tln-aqua.ch/wasser/", "2026",
     "Two zones with different origins: Twann spring water, Tüscherz lake water bought from Biel — hence "
     "Mixed, with no municipality-wide share. utility-level: TLN Aqua AG is the joint supplier of "
     "Twann-Tüscherz, Ligerz and La Neuveville."),
    ("La Neuveville", "Groundwater", "high",
     "TLN Aqua AG: “La Neuveville: 100% des Trinkwassers stammt aus dem Grundwasser „Prés de La Tour“, "
     "La Neuveville”.",
     "TLN Aqua AG — Wasser", "https://tln-aqua.ch/wasser/", "2026",
     "The operator's per-village statement."),
    ("Tramelan", "Groundwater", "medium",
     "Commune de Tramelan, Service de l'eau potable: “Origine de l'eau: Captages «Moulin brûlé» Captages "
     "«Gare» Captages «Beunez» Appoint par le SEF (Syndicat pour l'alimentation des Franches-Montagnes en "
     "eau potable)”; the council's 2026 notice adds “Tramelan se fournit à l'heure actuelle à hauteur de "
     "25 % de la totalité de l'alimentation en eau par le biais de ses propres sources. Le solde est fourni "
     "par le Syndicat pour l'alimentation des Franches-Montagnes en eau potable (SEF).” The commune's "
     "analysis table names the SEF resource as “Nappe”.",
     "Commune de Tramelan — Eau potable (SDE)", "https://www.tramelan.ch/services/energies-et-r%C3%A9seaux/eau-potable-sde.html",
     "2026",
     "Own springs/wells (25 % of the volume today) plus SEF water from the Franches-Montagnes aquifer; no "
     "surface water. The 25/75 split is a current supply situation, not a yearly average, so only the kind "
     "is recorded. Jura bernois, French source."),
    ("Lützelflüh", "Groundwater", "medium",
     "Wasserversorgung Brandis AG, the joint utility of Lützelflüh and Rüegsau: “Mit dem "
     "Grundwasserpumpwerk Schlossberg verfügt die Wasserversorgung Brandis AG … über ausreichend Reserven "
     "zur zuverlässigen Versorgung der Bevölkerung mit Trink- und Brauchwasser”, and “Wir versorgen die "
     "Gemeinden Lützelflüh und Rüegsau mit frischem Trinkwasser.” The commune adds that the former "
     "Grundwasserfassung Farbschachen is licensed “noch bis 2030”.",
     "Wasserversorgung Brandis AG — Startseite", "https://www.wvbrandisag.ch/", "2026",
     "utility-level: WV Brandis AG supplies Lützelflüh and Rüegsau from the Schlossberg groundwater pumping "
     "works; the page names the works but publishes no share. No spring, lake or river intake is mentioned."),
    ("Rüegsau", "Groundwater", "medium",
     "Wasserversorgung Brandis AG, the joint utility of Lützelflüh and Rüegsau: “Mit dem "
     "Grundwasserpumpwerk Schlossberg verfügt die Wasserversorgung Brandis AG … über ausreichend Reserven "
     "zur zuverlässigen Versorgung der Bevölkerung mit Trink- und Brauchwasser”, and “Wir versorgen die "
     "Gemeinden Lützelflüh und Rüegsau mit frischem Trinkwasser.”",
     "Wasserversorgung Brandis AG — Startseite", "https://www.wvbrandisag.ch/", "2026",
     "utility-level: WV Brandis AG supplies Lützelflüh and Rüegsau from the Schlossberg groundwater pumping "
     "works; the page names the works but publishes no share."),
    ("Thörigen", "Groundwater", "high",
     "Gemeinde Thörigen, Trinkwasserqualität 2026: “Das Trinkwasser stammt ausschliesslich aus den "
     "Quellgebieten Bützbergwald, Duppental, Mättenberg und Willershäusern. Das Trinkwasser wird im Reservoir "
     "durch eine Ultraviolettanlage (UV-Anlage) desinfiziert.”",
     "Gemeinde Thörigen — Trinkwasserqualität 2026",
     "https://www.thoerigen.ch/aktuelles-info/trinkwasserqualitaet-2026.html", "2026",
     "“ausschliesslich” from four spring areas; the page also says the supply buys from Herzogenbuchsee only "
     "in a shortage."),
    ("Heimenhausen", "Groundwater", "medium",
     "Wasserversorgung Oenz, Wasserqualität: “Das Wasser stammt aus den Quellen Schnerzenbach / Wynigshus "
     "und Grundwasser Niederönz. Das Wasser ist durch UV entkeimt.”",
     "Wasserversorgung Oenz — Wasserqualität",
     "http://www.wasserversorgung-oenz.ch/Wasser-Qualitaet.htm", "2026",
     "utility-level: the small Oenz supply is the one the canton's supply list gives for Heimenhausen "
     "(awa_supplies_ch_be.csv); springs plus one groundwater intake, no surface water."),
]

rows = []
for url, area, year, shares, einzug, munis, supplier in AREAS:
    for m in munis:
        rows.append({
            "municipality": m, "found_category": "Groundwater", "confidence": "low",
            "evidence": f"trinkwasser.ch supplier reading for the supply area “{area}”: {shares}. "
                        f"The area page names the municipalities it supplies ({einzug}).",
            "source_name": f"trinkwasser.ch (SVGW) — supply-area page “{area}” ({supplier})",
            "source_url": url, "year": str(year),
            "notes": f"utility-level: the reading is the supplier's own for the whole supply area "
                     f"“{area}”, which the page says supplies {len(munis)} municipalities; the water of "
                     f"this municipality comes from that network, but no reading is published for the "
                     f"municipality alone. Placed here from the area's catchment area (Einzugsgebiet), "
                     f"not from its network point. The page loaded on 2026-12-14; trinkwasser.ch then "
                     f"refused connections from this machine on re-check the same afternoon.",
            "scope": "utility",
        })

for muni, cat, conf, ev, sname, url, year, note in F:
    rows.append({"municipality": muni, "found_category": cat, "confidence": conf, "evidence": ev,
                 "source_name": sname, "source_url": url, "year": year, "notes": note, "scope": "municipality"})

df = pd.DataFrame(rows, columns=["municipality", "found_category", "confidence", "evidence",
                                 "source_name", "source_url", "year", "notes", "scope"])
df.to_csv(HERE / "findings2.csv", index=False)
print(len(df), "rows;", df.municipality.nunique(), "municipalities;", df.found_category.value_counts().to_dict())
