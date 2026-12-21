# Portugal, Madeira (LAU_ID prefixes 31 Madeira island, 32 Porto Santo): main drinking-water source per freguesia

Search unit: the concelho (11 units). Results are in `PT_D31/units_result.csv`, written by `PT_D31/apply_sources.py`;
`python data/search/expand_units.py PT_D31` copies each concelho's row to its freguesias (`PT_D31.csv`, 54 rows).

**Result (2026-12-21): 10 of 11 concelhos found; 50 of 54 freguesias, 99% of the region's population.**

ERSAR does not cover the autonomous regions; this uses ARM's 2024 accounts and the regional water-quality report.

| Concelhos | Category | Confidence | Basis |
|---|---|---|---|
| Porto Santo | Desalinated seawater | medium | ARM R&C 2024: the island "é abastecida com água dessalinizada" |
| São Vicente | Groundwater | medium | all 15 supply zones are springs or a gallery (DRAM 2024) |
| Funchal, Câmara de Lobos, Santa Cruz, Machico, Calheta, Ribeira Brava, Santana, Ponta do Sol | Groundwater | low | ARM supplies them in bulk; "a maioria da água ... na ilha da Madeira provém de captações subterrâneas" (region-level, no split per concelho) |
| Porto Moniz | needs check | | own network; supply zones named by place only |

Some ARM water is treated at plants (e.g. ETA do Covão) that take levada water, which can include stream water; a
per-concelho split of springs, galleries, boreholes and levada water would firm up the low rows.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
