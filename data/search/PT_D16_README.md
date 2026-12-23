# Portugal, Viana do Castelo district (LAU_ID prefix 16): main drinking-water source per freguesia

Search unit: the concelho (10 units). Results are in `PT_D16/units_result.csv`, written by `PT_D16/apply_sources.py`;
`python data/search/expand_units.py PT_D16` copies each concelho's row to its freguesias (`PT_D16.csv`, 208 rows).

**Result (2026-12-21): 6 concelhos found; 144 of 208 freguesias, 79% of the district's population.**

| Concelhos | Category | Confidence | Basis |
|---|---|---|---|
| Viana do Castelo, Ponte de Lima, Arcos de Valdevez, Caminha, Vila Nova de Cerveira, Ponte da Barca | Surface water | low | buy most of their water from Águas do Norte (93% for Águas do Alto Minho, 54% for Ponte da Barca); the S. Jorge intake and plant on the Lima (Touvedo reservoir) serve the bulk system of these six concelhos |
| Paredes de Coura, Valença | needs check | | Águas do Alto Minho concelhos not on the S. Jorge list |
| Melgaço, Monção | needs check | | half own wells (Melgaço); own wells and surface intakes (Monção) |

## Method
As for Leiria (D10): ERSAR 2024 sheet per retail utility and ERSAR's 2023 base-data volumes, plus the Arcos de
Valdevez council agreement (Ponto 10) and RTP/Lusa quoting Águas do Norte on the Touvedo/São Jorge dam. Every quote
of every found row was checked against freshly fetched documents.

The same RTP article names AdN's Vilar dam (Moimenta da Beira/Sernancelhe), a possible lead for those Viseu (D18)
concelhos, still `needs check`.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
