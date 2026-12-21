# Portugal, Castelo Branco district (LAU_ID prefix 05): main drinking-water source per freguesia

Search unit: the concelho (11 units). Results are in `PT_D05/units_result.csv`, written by `PT_D05/apply_sources.py`;
`python data/search/expand_units.py PT_D05` copies each concelho's row to its freguesias (`PT_D05.csv`, 120 rows).

**Result (2026-12-21): 7 concelhos found, all Surface water; 75 of 120 freguesias, 58% of the district's population.**

| Concelhos | Category | Confidence | Basis |
|---|---|---|---|
| Castelo Branco | Surface water | medium | 99.7% bought from Águas do Vale do Tejo; the Santa Águeda reservoir supplies the city (APA 2017, Agroportal/Lusa) |
| Idanha-a-Nova, Vila Velha de Ródão, Fundão | Surface water | low | Santa Águeda supplies these four concelhos (Agroportal/Lusa); Fundão also on the Meimoa scheme |
| Penamacor, Belmonte | Surface water | low | all water from AdVT; the Cova da Beira scheme (Meimoa and Sabugal dams) supplies them (APRH 2011) |
| Vila de Rei | Surface water | medium | its only intake is surface water, no water bought |
| Covilhã, Sertã, Oleiros, Proença-a-Nova | needs check | | source or shares not confirmed |

## Method
As for Leiria (D10): ERSAR 2024 sheet per retail utility and ERSAR's 2023 base-data volumes, plus documents naming
AdVT's reservoirs. Every quote of every found row was checked against fetched document text.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
