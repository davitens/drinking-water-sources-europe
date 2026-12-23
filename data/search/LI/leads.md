# Liechtenstein (LI): dataset leads

Discovery question used: "Which datasets or registers identify the drinking-water source (springs, groundwater, river)
per municipality or water supplier, covering the whole of Liechtenstein?" (English and German: "Herkunft des
Trinkwassers", "Quellwasser", "Grundwasser", "Wasserversorgung" per Gemeinde). Liechtenstein has 11 municipalities and
two supply groups: the Gruppenwasserversorgung Liechtensteiner Oberland (GWO: Balzers, Triesen, Triesenberg, Vaduz,
Schaan; each keeps its own water works) and the Wasserversorgung Liechtensteiner Unterland (WLU, cooperative of the
five Unterland municipalities). Checked 2026-12-23.

| Lead | URL | Checked | Verdict | What it gives |
|---|---|---|---|---|
| GWO consumer sheets "Information zum Trinkwasser" (Wasserqualität Infopflicht), Vaduz | https://www.vaduz.li/download_file/12858/324 | 2026-12-23 | usable | Annex 2.5d, Stand 31 March 2026: "Herkunft des Trinkwassers" 98% springs, 2% groundwater, 0% bought-in |
| GWO consumer sheet, Schaan | https://www.schaan.li/application/files/2417/7695/2636/2_5e_Wasserqualitaet_Schaan.pdf | 2026-12-23 | usable | Annex 2.5e: 8% springs, 72% groundwater (Wiesen, Unterau), 20% spring water bought from Vaduz |
| GWO consumer sheet, Triesen | https://www.triesen.li/files/attachments/2-5b-Wasserqualitaet-Triesen-2026.pdf | 2026-12-23 | usable | Annex 2.5b: 89% springs, 1% groundwater, 10% spring water bought from Triesenberg and Vaduz |
| Balzers consumer sheet | https://www.balzers.li/Portal/UserFiles/files/Service/90_Wasserqualitaet.pdf | 2026-12-23 | usable | Jahr 2025/2026: 22% springs, 28% groundwater, 50% spring water bought from Triesen |
| Gemeinde Triesenberg website | https://www.triesenberg.li/ | 2026-12-23 | unreachable | Answers with a reCAPTCHA "Bot Verification" page (curl and WebFetch); its consumer sheet (GWO annex 2.5c?) not found by web search either |
| WLU, Wasserqualität / Quellen / Grundwasserpumpwerk / Genossenschaft | https://www.wlu.li/kundenportal/wasserqualitaet | 2026-12-23 | usable | "Das Wasser der WLU wird aus Quellwasser und Grundwasser gewonnen"; springs 30-75% and groundwater 25-70% of the yearly total; members Eschen, Gamprin, Mauren, Ruggell, Schellenberg |
| Gemeinde Planken, Jahresbericht 2008 | https://www.planken.li/download_file/414/452 | 2026-12-23 | usable | Planken takes its water "ausschliesslich" from the Alpweg and Wissa Stä springs; surplus to the WLU |
| Statistik Liechtenstein, Wasser 2024 (statistikportal.li) | https://www.statistikportal.li/de/publikation/wasser-2024/2024/01/v-1/p39672/pdf | 2026-12-23 | partial | National only: 57.9% spring water, 42.1% groundwater in 2024 (CC BY 4.0). No split per municipality; page sits behind a Cloudflare check for WebFetch, a plain browser user agent loads the PDF |
| Statistik Liechtenstein eTab 532.302 "Drinking water supply by source since 1982" | https://etab.llv.li/PXWEb/pxweb/en/eTab/etab__Raum,%20Umwelt%20und%20Energie__Wasser/532.302.px | 2026-12-23 | unreachable | The PxWeb API path returned 404; from its title a national series, not per municipality |
| Amt für Umwelt, Drinking water production (llv.li) | https://www.llv.li/en/business/build-environment-real-estate/water-protection/drinking-water-production | 2026-12-23 | unreachable | 404 when fetched; search snippets say the municipalities build and run the supply and the office supervises the extraction areas (no per-municipality source) |
| trinkwasser.ch (SVGW) map | https://trinkwasser.ch/karte | 2026-12-23 | unreachable | Connection refused / timed out (curl, WebFetch); used for Switzerland, may hold Liechtenstein suppliers |
| Spring and groundwater protection ordinances (gesetze.li), e.g. Triesenberg "Bergwald" | https://www.gesetze.li/konso/pdf/2011026000?version=5 | 2026-12-23 | wrong level | Protection zones of named intakes; no shares or served population |
