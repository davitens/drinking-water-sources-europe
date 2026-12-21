# Portugal, Viseu district (LAU_ID prefix 18): main drinking-water source per freguesia

Search unit: the concelho (24 units). Results are in `PT_D18/units_result.csv`, written by `PT_D18/apply_sources.py`;
`python data/search/expand_units.py PT_D18` copies each concelho's row to its freguesias (`PT_D18.csv`, 277 rows).

**Result (2026-12-21): 13 concelhos found; 148 of 277 freguesias, 67% of the district's population.**

| Concelhos | Category | Confidence | Basis |
|---|---|---|---|
| Viseu, Mangualde, Nelas | Surface water | low | Fagilde dam on the Dão serves them (ECO, 2024); Mangualde buys 77% from Viseu, Nelas all from Mangualde |
| Lamego, Resende, Tarouca | Surface water | low | buy 52-94% from Águas do Norte, whose Balsemão subsystem (Pretarouca dam) was built for them (APA, 2015) |
| Sátão, Vouzela | Groundwater | medium | own wells only, no surface intakes |
| Oliveira de Frades, São Pedro do Sul, Castro Daire, Vila Nova de Paiva, Penedono | Groundwater | low | own intakes, nearly all wells or springs; a few surface intakes (volumes not given) |
| Carregal do Sal, Mortágua, Santa Comba Dão, Tondela | needs check | | Águas do Planalto: own wells and 6 surface intakes, shares not given |
| Armamar, Cinfães, São João da Pesqueira, Sernancelhe, Tabuaço, Moimenta da Beira | needs check | | mostly Águas do Norte water, source not confirmed |
| Penalva do Castelo | needs check | | own wells and surface intakes plus Fagilde water |

## Method
As for Leiria (D10): ERSAR 2024 sheet per retail utility and ERSAR's 2023 base-data volumes, plus ECO on Fagilde and
APA's opinion on Pretarouca. Every quote of every found row was checked against freshly fetched documents.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
