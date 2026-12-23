# Portugal, Santarém district (LAU_ID prefix 14): main drinking-water source per freguesia

Search unit: the concelho (21 units). Results are in `PT_D14/units_result.csv`, written by `PT_D14/apply_sources.py`;
`python data/search/expand_units.py PT_D14` copies each concelho's row to its freguesias (`PT_D14.csv`, 141 rows).

**Result (2026-12-21): 13 concelhos found; 84 of 141 freguesias, 67% of the district's population.**

| Concelhos | Category | Confidence | Basis |
|---|---|---|---|
| Almeirim, Alpiarça, Benavente, Chamusca, Coruche, Salvaterra de Magos | Groundwater | medium | Águas do Ribatejo: 87% own abstraction from 88 wells, no surface intakes (ERSAR 2023) |
| Torres Novas | Groundwater | low | same utility; its 13% EPAL purchases may go mostly here |
| Santarém (98% own), Cartaxo (92%), Alcanena (76%), Golegã (100%) | Groundwater | medium | own wells only |
| Ourém | Groundwater | low | Águas de Ourém 58% own wells; part of the concelho served by Tejo Ambiente |
| Constância | Surface water | low | all water from EPAL, 86.5% of whose water is from the Castelo do Bode reservoir |
| Abrantes | needs check | | own wells and 3 surface intakes, shares not given |
| Entroncamento, Rio Maior | needs check | | mostly Águas do Vale do Tejo water, source not found |
| Ferreira do Zêzere, Mação, Sardoal, Tomar, Vila Nova da Barquinha | needs check | | Tejo Ambiente buys 99.6% from AdVT and EPAL, no source per concelho |

## Method
As for Leiria (D10): ERSAR 2024 sheet per retail utility and ERSAR's 2023 base-data volumes. Groundwater when own
abstraction is more than half of the water and every own intake is a well. Every quote was checked against the
ERSAR sheet text and the EPAL presentation.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
