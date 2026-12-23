# Portugal, Aveiro district (LAU_ID prefix 01): main drinking-water source per freguesia

Search unit: the concelho (19 units). Results are in `PT_D01/units_result.csv`, written by `PT_D01/apply_sources.py`;
`python data/search/expand_units.py PT_D01` copies each concelho's row to its freguesias (`PT_D01.csv`, 147 rows).

**Result (2026-12-21): 12 concelhos found, 94 of 147 freguesias, 75% of the district's population.**

| Concelhos | Category | Confidence | Basis |
|---|---|---|---|
| Santa Maria da Feira, Oliveira de Azeméis, Espinho, Castelo de Paiva | Surface water | low | buy 97-100% of their water from Águas do Douro e Paiva (Lever, river Douro) |
| Águeda, Albergaria-a-Velha, Aveiro, Estarreja, Ílhavo, Murtosa | Bank filtration | low | ADRA concelhos of the Carvoeiro regional system: wells and boreholes in the Vouga alluvium, about two thirds of ADRA's water |
| São João da Madeira | Mixed | medium | half AdDP, half own wells (2023 volumes) |
| Anadia | Groundwater | medium | own wells only |
| Ovar, Oliveira do Bairro, Vagos, Sever do Vouga, Mealhada, Vale de Cambra | needs check | | ADRA does not split its sources by concelho; Mealhada (AdCL) and Vale de Cambra (wells and surface intakes) have no shares |
| Arouca | no source found | | no ERSAR 2024 sheet found |

## Method
- ERSAR 2024 sheet per retail utility (bulk supplier, own intakes by kind), as for Braga, Faro and Évora.
- New: ERSAR's base data per utility, 2023 (`Relatorio_Indicadores_Dados_2023.xlsx` on ERSAR's "dados de base" page),
  gives volumes: water entering the system, treated water bought in, own abstraction, water exported. It has no
  volume split by source kind, but it shows how much each utility buys from its bulk supplier.
- Bulk suppliers: Águas do Douro e Paiva (AdDP R&C 2024: Lever on the Douro, about 85% of water captured); Águas do
  Vouga, the Carvoeiro regional system (APRH 1998 congress paper: "dois poços e três furos nos aluviões do rio Vouga",
  for Águeda, Albergaria-a-Velha, Aveiro, Estarreja, Ílhavo and Murtosa). Águas do Vouga exported 14.95 hm3 in 2023,
  about 83% of ADRA's 17.96 hm3 of purchases.
- Every quote was checked against the PDF text (ERSAR sheets, AdDP report, APRH paper, Estarreja water plan).

## Reuse terms
See `PT/reuse.csv`: AdDP `not allowed` (all rights reserved); the other sources `not checked`.
