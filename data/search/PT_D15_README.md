# Portugal, Setúbal district (LAU_ID prefix 15): main drinking-water source per freguesia

Output: `data/search/PT_D15.csv`, 55 rows, one per GISCO LAU 2021 unit with `LAU_ID` starting `15`
(the district code is the first two digits of `LAU_ID`). The district has 13 concelhos and 55 freguesias
(population 851,258 in `lau_2021_list.csv`).

## Result

| Status | Count | Population |
|---|---|---|
| found | 38 | 790,046 (93% of the district) |
| needs check | 0 | — |
| no source found | 17 | 61,212 |

| Category | Count |
|---|---|
| Groundwater | 38 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence | Count |
|---|---|
| high | 13 |
| medium | 13 |
| low | 12 |

Every sourced freguesia is groundwater. That is plausible for this district: the Setúbal peninsula sits on the
Tejo-Sado / Margem Esquerda aquifer (Almada, Seixal, Barreiro, Moita, Montijo, Palmela, Alcochete), and the
southern concelhos on the Sado and Sines aquifers. **No freguesia in the district is recorded as surface water**,
which is worth a second look before the merge, because the national average used for Portugal is
"69.4% surface water" (see `README.md`).

## What was searched

### 1. ERSAR RASARP (dataset-first pass)

- **Volume 1 was readable this time.** The Lisboa pass (PR #10) could not open it; with `curl` + `pdftotext` the
  21 MB PDF at `https://www.cm-murca.pt/cmmurca/uploads/document/file/2463/rasarp2019_volume1.pdf` reads fine
  (31,731 lines of text). Its origin chapter (§4.6, "Origens de água e infraestruturas de captação") gives
  **national** figures only: in 2018, "68.18% of the water placed in the network for supply came from surface
  origins" ("68,18 % da água colocada na rede para abastecimento provinha de origens superficiais"), with 5,896
  groundwater and 295 surface abstractions reported by the utilities. There is **no per-municipality origin table**
  in Volume 1 — the annexes are the evaluation matrices only ("ANEXO I – MATRIZES DE AVALIAÇÃO"). Those national
  figures stay in this README and are not used in any row.
- **Volume 2** (water-quality control) was not found in a readable form: the 2019–2025 volumes are on
  `ersarwebsitedocsstorage.blob.core.windows.net`; the volume 1 files of 2024 and 2025 download (15.4 MB and
  12.4 MB) but `rasarp2024-volume2.pdf` / `rasarp2025-volume2.pdf` return 404, and the 2019/2020 volume paths are
  gone. Volume 2 reports compliance ("água segura"), not water origin, so nothing was lost for this file.
- `ersar.pt` (old and new site), `portal.ersar.pt` (403) and `qualidade-da-agua.pt` (DNS no longer resolves) gave no
  per-municipality origin table.

### 2. APA / open data

- `dados.gov.pt` was queried through its API (`/api/1/datasets/?q=…`) for `captações`, `origem da água`,
  `abastecimento de água`, `RH5`, `RH6`, `PGRH Tejo`, `Sado`. The per-municipality origin products are maps, not
  tables: e.g. *RH3 - Mapa 016. Principais origens de água dos sistemas de abastecimento público*, and
  *PGRH Alentejo - RH6 - Tomo 3B - Captações de abastecimento público de água existentes na RH6*
  (`A3_RH6_3302_CaptacoesAbastecimentoPublico.pdf`, downloaded, 976 KB) is a map sheet with no text table.
- The 2001 river-basin plan *PBH do Rio Tejo, Anexo Temático 7A – Sistemas de Abastecimento de Água*
  (`https://sniambgeoviewer.apambiente.pt/GeoDocs/geoportaldocs/ARHTejo/PBHTejo/Fase1_Analise_Diagn_Sit_Referencia/AnexTematicos/TAnexo7_A.pdf`)
  **does** contain a per-concelho table of supply volumes by origin for the Península de Setúbal, and states that
  the concelhos of the peninsula "abstract groundwater" (["captam água subterrânea"]). It was **not used**: the data
  are for 2001, before the bulk supply network was built, so they say nothing reliable about today's supply.
- `snirh.apambiente.pt` resolves but is a station/water-body system with no supply-origin table found.
- APA's *Plano Regional de Eficiência Hídrica do Alentejo* (VOL II, fichas) was checked for Grândola, Alcácer do Sal,
  Santiago do Cacém and Sines: it names the measures and the responsible utilities but gives no per-concelho origin.

### 3. Bulk and municipal utilities (gap pass, as operator statements)

The district has no single bulk supplier; each concelho runs its supply (directly or through a municipal company).

| Utility / service | Concelho | Page used |
|---|---|---|
| SMAS Almada | Almada | `https://www.smasalmada.pt/web/guest/abastecimento-de-agua` |
| Câmara Municipal do Seixal | Seixal | `https://www.cm-seixal.pt/agua/agua` |
| Águas do Sado, S.A. (concession) | Setúbal | `https://www.aguasdosado.pt/pages/5?locale=pt` |
| Câmara Municipal do Barreiro | Barreiro | `https://www.cm-barreiro.pt/viver/aguas-e-higiene-urbana/aguas-e-saneamento/controlo-de-qualidade-da-agua/` |
| Câmara Municipal da Moita | Moita | `https://www.cm-moita.pt/viver/agua-e-ambiente/agua/rede-de-abastecimento-publico-de-agua` |
| Câmara Municipal do Montijo / SMAS | Montijo | `https://www.mun-montijo.pt/municipio/smas/agua-de-consumo-humano` |
| Câmara Municipal de Palmela | Palmela | `https://www.cm-palmela.pt/viver/ambiente/agua/sistemas-de-abastecimento-de-agua` |
| Câmara Municipal de Sesimbra | Sesimbra | `https://www.sesimbra.pt/viver/agua-e-saneamento/agua/qualidade-da-agua` |
| Câmara Municipal de Alcochete | Alcochete | `https://www.cm-alcochete.pt/Detalhe/qualidade-da-agua` |
| Águas de Santo André, S.A. (AdSA) | Santo André only | `https://www.adsa.pt/atividade/agua-potavel` |

Searched but not usable: `aguaspublicasdoalentejo.pt` (does not resolve; the company is at `agda.pt`, which gives
only a system-wide count — 20 municipalities, 307 groundwater and 17 surface abstractions — not attributable to a
concelho), `ersar.pt` entity pages, `portal.ersar.pt` (403), `alcacer-aguaseresiduos.pt` (opened, no origin
statement in the HTML), `cm-alcochete.pt` home (menu is JavaScript-only, the water page was reached by title),
`cm-sines.pt` (TLS/connection failure from this machine), `cm-sesimbra.pt` (timeout; the municipal site is
`sesimbra.pt`).

## What was not searched / not found

Seventeen freguesias in four concelhos have `status = no source found`:

- **Alcácer do Sal** (4 freguesias, 13,046): municipal water company page opened, no origin statement; bulk supplier
  is Águas Públicas do Alentejo. Torrão, São Martinho, Comporta, UF Alcácer do Sal e Santa Susana.
- **Grândola** (4, 14,826): municipal pages list the supply systems but no origin; bulk supplier Águas Públicas do
  Alentejo. Azinheira dos Barros e São Mamede do Sádão, Melides, Carvalhal, UF Grândola e Santa Margarida da Serra.
- **Santiago do Cacém** (7 of 8, 19,102): only Santo André is covered (AdSA). Abela, Alvalade, Cercal, Ermidas-Sado,
  São Francisco da Serra, UF Santiago do Cacém/Santa Cruz/São Bartolomeu da Serra, UF São Domingos e Vale de Água.
- **Sines** (2, 14,238): `cm-sines.pt` unreachable; a news item says the municipality supplies the concelho from 14
  abstraction points but does not name their type.

Also not done: the per-concelho annual drinking-water notices ("editais") were not harvested one by one, and the
DRE portarias that delimit protection perimeters for groundwater abstractions in Grândola (Portaria 298/2025/1) and
Alcochete were not readable from this machine (`diariodarepublica.pt` serves a JavaScript shell).

## Notes for the merge

- **Almost every row is a concelho-level value.** Portugal runs water supply at concelho level, so a concelho
  operator statement is applied to all its freguesias; `notes` says "concelho-level value (<Concelho>, PT-15xx),
  applied to its freguesias". Twelve rows are `confidence=low` because the statement is utility-level or does not
  give a share (Setúbal, Sesimbra, Alcochete, Santo André); Barreiro is genuinely freguesia-level (its zone table
  names the freguesias each zone supplies).
- **Barreiro caveat:** the zone table lists only groundwater abstractions, but the same page also publishes
  "bulk supply" ("abastecimento em alta") quality results, so a small purchased share cannot be excluded.
- **Sesimbra and Alcochete** rest on pages that name "furos de captação" (abstraction boreholes) as the origin
  without an explicit "all groundwater" sentence; keep them `low` unless a better report turns up.
- **Santo André** (freguesia of Santiago do Cacém) is the only row sourced from AdSA; do not read it as covering the
  whole concelho.
- All 55 `lau_id` values are the six-digit GISCO IDs copied from `municipalities.csv`; `population` is `POP_2021`
  from the same file (no other population source used).
- No `average` value is used in the file; the national 68.18% surface figure stays in this README.

## Verification

`python data/search/validate_countries.py PT_D15` → "ALL OK" (55 rows, 55 unique IDs, list covered, no unknown
values). All ten distinct source URLs were re-opened after the file was written and the quoted Portuguese wording
was found verbatim on each page (Almada, Seixal, Setúbal/AdSado, Barreiro, Moita, Montijo, Palmela, Sesimbra,
Alcochete, AdSA). Five random `found` rows re-checked by hand: `150601` Alhos Vedros (Moita, high), `150411`
Palhais e Coina (Barreiro, medium), `151205` Setúbal (São Sebastião) (Setúbal, low), `151102` Sesimbra (Santiago)
(low), `150711` UF Pegões (Montijo, high).
