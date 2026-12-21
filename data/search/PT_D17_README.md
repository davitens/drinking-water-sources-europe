# Portugal, Vila Real district (LAU_ID prefix 17): main drinking-water source per freguesia

Search unit: the concelho (14 units). Results are in `PT_D17/units_result.csv`, written by `PT_D17/apply_sources.py`;
`python data/search/expand_units.py PT_D17` copies each concelho's row to its freguesias (`PT_D17.csv`, 197 rows).

**Result (2026-12-21): 10 concelhos found; 130 of 197 freguesias, 81% of the district's population.**

| Concelhos | Category | Confidence | Basis |
|---|---|---|---|
| Vila Real, Sabrosa, Alijó | Surface water | low | Águas do Norte's Torre de Pinhão dam (RTP/Lusa 2017; Pinhão dam EIA summary) |
| Santa Marta de Penaguião, Peso da Régua, Mesão Frio | Surface water | low | Águas do Norte's Sordo dam (RTP/Lusa 2017) |
| Chaves | Surface water | low | 83% bought from Águas do Norte, supplied from the Alto Rabagão reservoir (ECO/Lusa 2022) |
| Ribeira de Pena | Groundwater | medium | own wells and springs only, no water bought |
| Mondim de Basto, Vila Pouca de Aguiar | Groundwater | low | own wells and springs, one surface intake each, no water bought |
| Murça, Valpaços, Montalegre, Boticas | needs check | | bulk source or shares not found |

## Method
As for Leiria (D10): ERSAR 2024 sheet per retail utility and ERSAR's 2023 base-data volumes (Águas do Interior Norte
buys 90% of its water from Águas do Norte), plus news and an EIA summary naming the dams. Every quote of every found
row was checked against freshly fetched documents.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
