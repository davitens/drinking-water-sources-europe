# Portugal, Coimbra district (LAU_ID prefix 06): main drinking-water source per freguesia

Search unit: the concelho (17 units). Results are in `PT_D06/units_result.csv`, written by `PT_D06/apply_sources.py`;
`python data/search/expand_units.py PT_D06` copies each concelho's row to its freguesias (`PT_D06.csv`, 155 rows).

**Result (2026-12-21): 10 concelhos found; 90 of 155 freguesias, 82% of the district's population.**

| Concelhos | Category | Confidence | Basis |
|---|---|---|---|
| Coimbra, Condeixa-a-Nova, Miranda do Corvo, Lousã, Penela | Bank filtration | low | Águas do Centro Litoral names them as fed from its Boavista plant: 3 horizontal-drain wells in the Mondego alluvium (AdCL calls them groundwater; treated as bank filtration as for Carvoeiro in Aveiro) |
| Cantanhede | Groundwater | medium | INOVA: 100% own wells |
| Mira, Montemor-o-Velho, Soure | Groundwater | medium | Águas do Baixo Mondego e Gândara: 91% own abstraction, 34 wells, no surface intakes |
| Figueira da Foz | Groundwater | low | 99.8% own abstraction; 17 wells and 1 surface intake |
| Arganil, Oliveira do Hospital, Penacova, Góis, Pampilhosa da Serra, Vila Nova de Poiares | needs check | | bought-in water of unknown source, or utility-level only |
| Tábua | no source found | | no ERSAR 2024 sheet found |

## Method
As for Leiria (D10) and Santarém (D14): ERSAR 2024 sheet per retail utility and ERSAR's 2023 base-data volumes.
Boavista: AdCL statement (RTP/Lusa, 12 Feb 2026) and AdCL's 2019 APRH presentation. Every quote was checked against
the document text.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
