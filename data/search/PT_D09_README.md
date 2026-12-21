# Portugal, Guarda district (LAU_ID prefix 09): main drinking-water source per freguesia

Search unit: the concelho (14 units). Results are in `PT_D09/units_result.csv`, written by `PT_D09/apply_sources.py`;
`python data/search/expand_units.py PT_D09` copies each concelho's row to its freguesias (`PT_D09.csv`, 242 rows).

**Result (2026-12-21): 6 concelhos found, all Surface water (low); 132 of 242 freguesias, 52% of the district's population.**

| Concelhos | Basis |
|---|---|
| Guarda | the Caldeirão dam "abastece a cidade e grande parte do concelho" (Agroportal/Lusa) |
| Sabugal, Almeida, Pinhel | Cova da Beira scheme, Sabugal and Meimoa dams (APRH 2011); Almeida and Pinhel buy 97-100% from AdVT |
| Mêda, Vila Nova de Foz Côa | Ranhados dam (Mêda council 2024; Foz Côa council 2022 plan); buy 95-97% from the bulk supplier |
| Celorico da Beira, Manteigas, Trancoso, Figueira de Castelo Rodrigo, Aguiar da Beira, Fornos de Algodres, Gouveia, Seia | needs check: bulk source or shares not confirmed |

## Method
As for Leiria (D10): ERSAR 2024 sheet per retail utility and ERSAR's 2023 base-data volumes, plus documents naming the
bulk reservoirs. Every quote of every found row was checked against freshly fetched documents.

The Foz Côa plan also shows the Ranhados plant supplying São João da Pesqueira (Viseu, D18, still `needs check`).

## Reuse terms
See `PT/reuse.csv`: `not checked`.
