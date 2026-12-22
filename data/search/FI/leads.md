# Finland (FI, kunta without a VEETI value): leads checked

| Lead | URL | Checked | Verdict | What it gives |
|---|---|---|---|---|
| SYKE VEETI open interface: utilities, networks, intakes, 2024 abstraction and trade | https://api.ymparisto.fi/veeti/odata/Vedenotto?api-version=1.0 | 2026-12-22 | usable | The 2024 mix of every utility (intake types 1 surface, 2 groundwater, 3 artificial groundwater; 4-6 unlabelled) and the networks it runs per kunta. Used for the main utility of each open kunta. |
| HSY, Pääkaupunkiseudun Vesi ja Päijännetunneli | https://www.hsy.fi/vesi-ja-viemarit/nain-vesihuolto-toimii/paakaupunkiseudun-vesi/ | 2026-12-22 | usable | HSY is the joint utility of Helsinki, Espoo, Vantaa and Kauniainen; raw water from Lake Päijänne by tunnel. Page is JavaScript-rendered: read in a browser. |
| HSY, How the water supply works | https://www.hsy.fi/en/water-and-sewers/how-the-water-supply-works/ | 2026-12-22 | usable | Two surface-water plants (Pitkäkoski, Vanhakaupunki); a small number of Vantaa residents get Kuninkaanlähde groundwater. |
| VEETI LiittyjaMaara 2024 (connected residents per network) | https://api.ymparisto.fi/veeti/odata/LiittyjaMaara?api-version=1.0 | 2026-12-22 | partial | Zero or few residents reported for the networks of these kunta: why build_fi.py left them out. |
| VEETI Vesityyppi code list | https://api.ymparisto.fi/veeti/odata/ | 2026-12-22 | unreachable | No code-list entity or $metadata served; types 1-3 read from intake names ("Pintavedenottamo", "tekopohjavesilaitos"), 4-6 left unknown. |
