# Portugal, Bragança district (LAU_ID prefix 04): main drinking-water source per freguesia

Search unit: the concelho (12 units). Results are in `PT_D04/units_result.csv`, written by `PT_D04/apply_sources.py`;
`python data/search/expand_units.py PT_D04` copies each concelho's row to its freguesias (`PT_D04.csv`, 226 rows).

**Result (2026-12-21): 5 concelhos found, all Surface water; 108 of 226 freguesias, 52% of the district's population.**

| Concelhos | Confidence | Basis |
|---|---|---|
| Bragança | low | the city (most of the population) is supplied by the Serra Serrada and Veiguinhas dams (EIA summary 2004, RTP/Lusa, DN/Lusa); villages use local wells and springs |
| Macedo de Cavaleiros | medium | the ETA do Azibo supplies the town and about 38 villages (council notice, 2022) |
| Carrazeda de Ansiães | low | the Fontelonga reservoir is the concelho's only reserve (DN/Lusa) |
| Mogadouro | low | the network draws on the Bastelos reservoir (Notícias ao Minuto/Lusa, 2022) |
| Freixo de Espada à Cinta | low | Águas do Interior Norte buys 90% from Águas do Norte, whose Ferradosa dam lies in the concelho (RTP/Lusa); not stated outright |
| Mirandela, Alfândega da Fé, Vila Flor, Torre de Moncorvo, Miranda do Douro, Vimioso, Vinhais | needs check | |

## Method
ERSAR 2024 sheet per retail utility and ERSAR's 2023 base-data volumes, plus news and council documents naming each
concelho's reservoir. Every quote of every found row was checked against freshly fetched documents.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
