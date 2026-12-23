# Poland (PL): leads checked

The map already types almost every gmina from GUS BDL P3928 (water drawn for the public supply by intakes located in
the gmina). The gminy left without a value have no intake of their own: they buy water from a neighbour or a regional
wholesaler (GPW Katowice, Aqua Bielsko-Biała, MPWiK Kraków…). The search files `PL_<NUTS2>.csv` fill these from the
county sanitary inspectorates (PSSE), whose yearly reports and per-gmina area assessments name the supplier and the
kind of water.

| Lead | URL | Checked | Verdict | What it gives |
|---|---|---|---|---|
| GUS BDL P3928, water drawn for the public supply network by intakes in the gmina | https://bdl.stat.gov.pl/bdl/dane/podgrup/temat/9/220/3928 | 2026-12-22 | wrong level | Withdrawal by location of the intake; 0 for gminy that buy all their water, so it cannot type them |
| PSSE Tychy, county sanitary-state reports 2025 (Mikołów, Pszczyna, Bieruń-Lędziny, Tychy) | https://www.gov.pl/web/psse-tychy/ocena-za-2025-rok | 2026-12-22 | usable | Per gmina: water company and whether the water is surface or groundwater; Bieruń-Lędziny report names the companies only |
| PSSE Rybnik, sanitary state 2023 (Rybnik, powiat rybnicki, Żory) | https://www.gov.pl/web/psse-rybnik/ocena-stanu-sanitarnego-powiatu-rybnickiego2 | 2026-12-22 | usable | Share of surface vs deep intakes per gmina of powiat rybnicki |
| PSSE Żywiec, county report 2025 | https://www.gov.pl/web/psse-zywiec/ocena-stanu-sanitarnego-powiatu | 2026-12-22 | usable | Share of people on public supply per gmina; table of waterworks |
| PSSE Bielsko-Biała, per-gmina area assessments (ocena obszarowa) 2025 | https://www.gov.pl/web/psse-bielsko-biala/ocena-obszarowa-jakosci-wody-przeznaczonej-do-spozycia-za-poszczegolne-lata | 2026-12-22 | partial | Names the producer (Aqua S.A. stations) but not the kind of water |
| PSSE Gliwice, powiat gliwicki report 2024 | https://www.gov.pl/web/psse-gliwice/ocena-stanu-sanitarnego-za-2024-rok | 2026-12-22 | partial | Gierałtowice listed only as "zakup" (bought water), no kind |
| PSSE Cieszyn, county report 2024 | https://www.gov.pl/web/psse-cieszyn/ocena-stanu-sanitarnego-powiatu-cieszynskiego-2024r | 2026-12-22 | no source type | Counts of waterworks and samples only |
| GPW Katowice (regional wholesaler) | https://noweinfogzm.metropoliagzm.pl/wp-content/uploads/2022/11/raport_woda.pdf | 2026-12-22 | partial | Serves 66 Silesian and 3 Małopolska gminy; no list of which gmina gets which intake |
| PSSE Tarnów, area assessments 2025 for the gminy of powiat tarnowski | https://www.gov.pl/web/psse-tarnow/ocena-obszarowa-jakosci-wody-przeznaczonej-do-spozycia-przez-ludzi-za-2025 | 2026-12-22 | usable | Per gmina: waterworks, production and intake type (podziemne / powierzchniowe / mieszane) |
| PSSE Bochnia, county report 2024 | https://www.gov.pl/web/psse-bochnia/rok-2024 | 2026-12-22 | usable | Waterworks by kind of raw water and the zones each station supplies |
| PSSE Myślenice, county report 2025 | https://www.gov.pl/web/psse-myslenice/raport-z-dzialan-panstwowej-inspekcji-sanitarnej-w-zakresie-zdrowia-publicznego-powiatu-myslenickiego-za-rok-2025 | 2026-12-22 | partial | Share of people on supervised waterworks per gmina; no intake types |
| PSSE Dąbrowa Tarnowska, county report 2025 | https://www.gov.pl/web/psse-dabrowa-tarnowska/ocena-stanu-bezpieczenstwa-sanitarnego-powiatu-dabrowskiego-za-2025-rok | 2026-12-22 | no source type | Waterworks and people supplied; Żabno and Gorzyce intakes are in powiat tarnowski, kind not given |
| PSSE Wieliczka, county report 2025 | https://www.gov.pl/web/psse-wieliczka/ocena-stanu-sanitarnego-powiatu-wielickiego2 | 2026-12-22 | partial | Biskupice buys from three companies (ZGK Wieliczka, ZGK Gdów, Wodociągi Niepołomice); no shares |
| PSSE Krosno, county report 2025 | https://www.gov.pl/web/psse-krosno/stan-sanitarno---higieniczny-miasta-krosna-i-powiatu-krosnienskiego2 | 2026-12-22 | partial | Gminy on the Krosno network and its three treatment works; kind of water not stated (taken from the WODA 2010 paper) |
| PSSE Sanok, county report 2023 | https://www.gov.pl/web/psse-sanok/stan-sanitarno---higieniczny-powiatu-sanockiego2 | 2026-12-22 | usable | Table of waterworks: people supplied and kind of intake |
| PSSE Kolbuszowa, county report 2025 | https://www.gov.pl/web/psse-kolbuszowa/ocena-stanu-sanitarnego-powiatu-kolbuszowskiego-za-2025-r | 2026-12-22 | usable | All six waterworks of the county are on groundwater intakes |
| PSSE Łańcut, county report 2025 | https://www.gov.pl/web/psse-lancut/raport---stan-sanitarny-2025 | 2026-12-22 | unreachable | 37 MB archive that is neither PDF nor Word; not read |
| NIK Kielce, audit of PWiK Starachowice (I/24/005) | https://www.nik.gov.pl/kontrole/wyniki-kontroli-nik/pobierz,lki~i_24_005_202410040946191728027979~id1~01,typ,k.pdf | 2026-12-22 | usable | Starachowice is supplied from the Trębowiec deep-well intake in Mazowieckie |
| PSSE Staszów, county report 2025 | https://www.gov.pl/attachment/ebcca355-992f-49a5-8e06-8c74fa437d8d | 2026-12-22 | usable | All 13 intakes of the county are groundwater; Połaniec and Osiek supply zones from Wiązownica |
| PSSE Legnica, county report 2025 | https://www.gov.pl/attachment/b05b0094-3898-414b-a7b9-88331827796e | 2026-12-22 | usable | LPWiK Legnica network supplies Miłkowice, Kunice, Krotoszyce, Legnickie Pole |
| PSSE Legnica, Legnica city report 2025 | https://www.gov.pl/attachment/71117070-bb91-42a4-bb49-3f0fa1d7d745 | 2026-12-22 | usable | LPWiK uses a surface intake on the Kaczawa |
| PSSE Dzierżoniów, county report 2024 | https://www.gov.pl/attachment/ec87fd6e-8b17-4144-a456-7a20bf50ab8f | 2026-12-22 | no source type | Names waterworks, not the kind of water |
| WiK Dzierżoniów, Strategia 2017-2023 | https://wik.dzierzoniow.pl/wp-content/uploads/2024/06/Strategia_2017-2023.pdf | 2026-12-22 | partial | History: Lubachów reservoir intake (1971) plus wells; no current shares |
| PSSE Toruń, ocena obszarowa gm. Lubicz 2024 | https://www.gov.pl/attachment/fc7cc6d8-7d20-404d-aa91-2e387a0ee1f9 | 2026-12-22 | partial | Lubicz buys from the Toruń network; Toruń uses Mała Nieszawka groundwater and the Drwęca, no shares |
| Radio Kielce, Sandomierz water (Romanówka) | https://radiokielce.pl/431594/post-105970 | 2026-12-22 | partial | Obrazów partly supplied from the Romanówka groundwater intake; undated news item, share not stated |
