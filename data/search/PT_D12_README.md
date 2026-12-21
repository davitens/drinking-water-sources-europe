# Portugal, Portalegre district (LAU_ID prefix 12): main drinking-water source per freguesia

Search unit: the concelho (15 units). Results are in `PT_D12/units_result.csv`, written by `PT_D12/apply_sources.py`;
`python data/search/expand_units.py PT_D12` copies each concelho's row to its freguesias (`PT_D12.csv`, 69 rows).

**Result (2026-12-21): 7 concelhos found, all Surface water; 32 of 69 freguesias, 59% of the district's population.**

All 15 retail utilities buy bulk water from Águas do Vale do Tejo (AdVT). Observador/Lusa (9 Feb 2024) names the
concelhos each dam supplies:

| Concelhos | Dam | Confidence |
|---|---|---|
| Elvas, Campo Maior | Caia | medium (94% and 100% bought from AdVT) |
| Arronches, Monforte | Caia | low (utility also has its own wells; volumes per concelho not given) |
| Portalegre | Apartadura | medium (100% bought) |
| Castelo de Vide, Marvão | Apartadura | low (Águas do Alto Alentejo, 91% bought overall) |
| Alter do Chão, Avis, Crato, Fronteira, Gavião, Nisa, Ponte de Sor | needs check | probably the Póvoa e Meadas plant (RR, 30 Oct 2022), but the article returned 403 |
| Sousel | needs check | |

## Method
ERSAR 2024 sheet per retail utility and ERSAR's 2023 base-data volumes, plus the news article naming each dam's
concelhos. Every quote of every found row was checked against freshly fetched documents.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
