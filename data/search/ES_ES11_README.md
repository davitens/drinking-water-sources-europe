# Galicia (ES_ES11): drinking-water source search

## Scope

This file covers the 97 Galicia municipalities (496,917 people) that the SINAC pass left unresolved. Most of them are networks with intakes of both kinds and no shares. The other 216 keep their values. Built by `python data/search/ES_ES11/apply_sources.py` (needs `pypdf`), which downloads the two Galicia-Costa annexes at run time (about 65 MB).

## Result

| | Municipalities |
|---|---|
| `found` Surface water | 41 |
| `found` Groundwater | 9 |
| `found`, all kinds | 50 (384,322 people) |
| `needs check` | 47 (112,595 people) |

- **Confidence:** `medium`. The notes start with `region-wide:`.
- **Largest found:** Culleredo, Ribeira, A Estrada, Lalín, Sanxenxo and Poio are Surface water; Gondomar is Groundwater.
- **Water bodies:** filled with the named rivers and reservoirs where the source list gives them.

## Method

Source: Augas de Galicia, Plan Hidrolóxico de Galicia-Costa (ciclo 2021-2027).

- **Anexo 5 (Sistemas de explotación e balances):** for 40 urban demand units (UDU) it gives "Superficial x% … Subterránea y%" of the supply. A municipality takes the kind with more than 50%. Anexo 5 numbers some UDUs differently from Anexo 3, so the script matches units by name, with a fuzzy cutoff that absorbs the annex's typos ("Mazaraicos", "Vilda de Cruces").
- **Anexo 3, Apéndice 3.1 (UDU):** one row per concello with its INE code and its "Fonte de abastecemento". Where Anexo 5 gives no share and every listed source is of one kind, that kind is used:
  - Surface: río, rego, encoro, or a transfer that names a river.
  - Groundwater: the groundwater bodies ("MAS").
- **Conflicts:** the Anexo 5 share overrides the SINAC intake counts and the Anexo 3 list. For Ribeira, the list names only a groundwater body, but Anexo 5 gives 98% surface.

**Recheck (2026-12-22):** the quotes of Culleredo, Ribeira, Lalín, Gondomar, Viveiro, Betanzos and Porto do Son were found in the freshly downloaded annex text.

## Still open (47 `needs check`)

- **Miño-Sil basin (37):** mostly Ourense and inland Lugo. Their plan (CH Miño-Sil, Anejo III) gives the urban supply origin only per exploitation system.
- **Galicia-Costa municipalities with no share (10):** those whose sources are of both kinds (or none are listed) and that have no line in Anexo 5.
