# Andalucía (ES_ES61) — drinking-water source search

## Scope

This file covers the 144 Andalucía municipalities (816,995 people) that the SINAC pass and the operator statements left unresolved (`data/places_es_communes.csv`, no category). The other 641 keep their values. Built by `python data/search/ES_ES61/apply_sources.py` (needs `pypdf`), which downloads its sources at run time.

## Result

| | Municipalities |
|---|---|
| `found` Surface water | 24 |
| `found` Desalinated seawater | 10 |
| `found` Groundwater | 7 |
| `found`, all kinds | 41 (304,677 people) |
| `needs check` | 103 (512,318 people) |

- **Confidence:** `medium`. The notes start with `region-wide:`.
- **Largest found:** Motril (Surface), Níjar and Vícar (Desalinated seawater), Almuñécar (Surface), Barbate and Tarifa (Surface), Huércal de Almería (Groundwater).
- **Water bodies:** not filled. The balance tables give volumes by kind, not intakes.

## Method

- **Cuencas Mediterráneas Andaluzas (Málaga, Almería, the Granada coast, Campo de Gibraltar):**
  - The plan's Anejo VI has one table per subsystem, "Balance del abastecimiento en situación actual". For each urban demand unit, which is named and coded after its municipality, it gives the current supply in hm³ split into superficiales regulados, superficiales fluyentes, subterráneos, regenerados, desalados and transferencias.
  - A municipality takes the kind with more than 50% of the total. Surface counts both regulated and flowing water.
  - Desalados count as seawater: Anejo III, Tabla nº 4, lists the plants as "instalaciones de desalación de agua de mar". The one brackish plant, El Atabal, serves Málaga city, which is not in this file.
- **Guadalete y Barbate (Cádiz):** the same table, read by hand for five units named after these municipalities: Vejer-Barbate, Tarifa, Benalup, Alcalá de los Gazules and Grazalema-Prado del Rey. The script checks that each row's text is in the PDF. This is the public-consultation version of the plan (2021).

**Recheck (2026-12-22):** the script ran against freshly downloaded PDFs. The rows of Motril, Níjar, Vícar, Almuñécar, Huércal de Almería, Tarifa and Barbate were compared with the extracted text.

## Still open (103 `needs check`)

- **Mostly the Guadalquivir basin:** Jaén city (112k), inland Granada, Jaén, Córdoba and Sevilla. CH Guadalquivir has the same kind of layers on its map server (`unidad_demanda_urbana`, `nucleos_poblacion`), but GetFeature needs a login (HTTP 401). The plan annex host `sidu.chguadalquivir.es` does not resolve.
- **Other gaps:** Palos de la Frontera (the Tinto-Odiel-Piedras plan balances by treatment plant, not by municipality), some Cádiz municipalities inside multi-municipality units, and Almería municipalities in the Segura basin.
