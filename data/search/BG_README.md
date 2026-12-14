# Bulgaria (BG) — main drinking-water source per obshtina

Output: `data/search/BG.csv` (265 rows, one per LAU unit).
Municipality list: `data/search/BG/municipalities.csv`.
Builder: `data/search/BG/build_bg.py` (re-runnable, reads the GISCO shapefile).

## Municipality list

GISCO LAU 2021 (`LAU_RG_01M_2021_4326.shp`, `CNTR_CODE == 'BG'`) gives **265** units, which is
the full set of Bulgarian obshtini (265 since the 2015 split of Sarnitsa from Velingrad).
`lau_id` is the GISCO `LAU_ID` (e.g. `VAR01`, `SFO46`); the GISCO prefix is the old NUTS-3
oblast code, so `BG_SFO46` = Столична. `population` is the GISCO `POP_2021` field
(Eurostat); the 265 values sum to **6,916,548**, i.e. Eurostat's population at 1 January 2021
(the 2021 census itself counted 6,519,789, so this is the Eurostat estimate, not the census
count), and no municipality is missing a value.

## What was done — one national source covers 250 of 265

The dataset-first pass found a single document that resolves almost the whole country:

**„Български ВиК холдинг“ ЕАД, „Състояние на водоснабдителна инфраструктура и предложения за
приоритетни проекти“ (MRRB, 24.11.2025, 155 pp.)** —
<https://nbv.government.bg/docs/drugi/dokladBGViK/2025-11-24-MRRB-doklad-aktualiziran.pdf>

It has one chapter per water-supply operator. Each chapter (a) names the municipalities of
the operator's licensed territory and (b) has a section *„Актуално състояние на
водоизточниците – основни и резервни“* that counts and names the operator's sources
(e.g. Burgas: 257 groundwater intakes — 94 wells, 163 springs and drains — plus four
reservoirs; Dobrich: 315 groundwater sources and no surface source; Stara Zagora: 453
sources, of which 451 groundwater).

That gives an **operator → municipalities** mapping for 250 units and a source inventory per
operator. It is **utility-level evidence, not municipality-level**: rows that keep the operator
default say so in `notes` (`UTILITY-LEVEL (operator territory…)`, 183 rows).

Two further sources upgrade individual municipalities from utility level to a town-level
statement:

1. **MOEW monthly reservoir bulletin (January 2024)** —
   <https://moew.government.bg/static/media/ups/tiny/Monthly%20Bulletiin/05012024_Bulletin.pdf>
   For every drinking-water reservoir it states which towns and municipalities the water is
   released to (Iskar → Sofia; Srechensko bara → Montana, Berkovitsa, Varshets, Vratsa,
   Mezdra, Krivodol; Yovkovtsi → V. Tarnovo, Gorna Oryahovitsa, Lyaskovets, Zlataritsa,
   Elena, Strazhitsa, Polski Trambesh, Dryanovo; Ticha → Shumen, Targovishte, Veliki
   Preslav; Kamchia → Burgas and the Varna supply group; Yasna polyana → the south coast;
   Asenovets → Sliven; Borovitsa → Kardzhali, Momchilgrad; Studena → Pernik; Dyakovo →
   Dupnitsa and Bobov dol; Batak → Batak and Peshtera; Belmeken → Velingrad). This is what
   types 38 municipalities as Surface water.
2. **EWRC (KEVR) 2016 business-plan decisions, „Справка № 2“** — the only public register of
   source counts for the small municipal operators that are not in the holding:
   Petrich (85 sources, 0 surface), Kresna (6/0), Sandanski/UVEX (12, 2 surface), Panagyurishte
   (8, 4 surface), Rakitovo (8/0), Sapareva banya/Panichishte (6, 3 surface), Berkovitsa
   (11, 5 surface), Svishtov (46/0). URLs are `https://dker.bg/files/DOWNLOAD/res_bp-<n>_16.pdf`.

Sofia (Столична) is served by Софийска вода АД and is documented separately: *„Основни
водоизточници на СО са язовирите „Искър“ и „Бели Искър“, а за около 1% от водоснабдяването
се използват витошки водохващания и алтернативни водоизточници“*
(<https://sofiaplan.bg/wp-content/uploads/2021/02/I.5.1_Водоснабдяване_Резюме.pdf>).

Troyan is served by its own operator, ВиК „Стенето“: *„Черпим вода от 139 източника. Имаме
три водохващания, другите са подземни водоизточници – каптажни извори, дренажи и
кладенци“* (interview with the manager, 2025), plus the Cherni Osam group from ВиК Lovech.

## Counts

| Status | Rows |
|---|---|
| found | 215 |
| needs check | 47 |
| no source found | 3 |

| Category | Rows | Population |
|---|---|---|
| Groundwater | 158 | 2,469,475 |
| Surface water | 38 | 2,547,329 |
| Mixed | 19 | 1,151,729 |
| (blank) | 50 | 748,015 |

| Confidence | Rows |
|---|---|
| high | 95 |
| medium | 104 |
| low | 63 |
| (blank, no source) | 3 |

## The three big caveats

1. **The 47 `needs check` rows** are three operators whose register is genuinely mixed and
   whose per-municipality split is not published: **17 of the 18 Plovdiv** municipalities
   (ВиК Plovdiv: "more than 500 sources, river intakes *and* springs *and* tube/shaft wells, no
   reservoir"; the city of Plovdiv itself is typed Mixed from the РЗИ 2025 report) and the
   **22 Sofia-oblast** municipalities (ВиК Sofia: "more than 600 sources, river intakes,
   springs and wells, no reservoir"), plus **8 of the 11 Blagoevgrad** municipalities (148
   sources, four drinking-water plants, one reservoir at Yakoruda). Filling these needs the
   regional master plans (РГП) for the three oblasti; none is online as a machine-readable
   table.
2. **Groundwater wins on municipality count (158), surface water on population (37% vs 36%).**
   This does not contradict the national "71% surface water" figure in `README.md`: that
   figure is abstraction **volume**, dominated by the big reservoirs (Iskar, Kamchia). Most
   Bulgarian municipalities — including large towns such as Stara Zagora (453 sources, 451
   groundwater), Haskovo (453, all groundwater), Yambol, Dobrich and Ruse (Ranney bank
   filtration) — drink groundwater. Expect the map to look different from the old national
   average; this table is the evidence, not a re-derivation of the average.
3. **Bank filtration is recorded as Groundwater.** Ruse draws 49.7% of its water from Ranney
   wells in the Danube bank. The project's README has a separate `Bank filtration` category
   but the brief for this file allows only Groundwater / Surface water / Mixed; it is typed
   Groundwater and flagged in the row.

## Remaining municipalities

None untyped by omission — all 265 rows exist. Three have no value:

| Municipality | Why |
|---|---|
| Брацигово | municipal operator „Инфрастрой“ ЕООД; no published source inventory (its РГП is only an EIA notice at MOEW) |
| Стрелча | municipal operator „ВиК“ ЕООД – Стрелча; no published source inventory in the 2016 EWRC series |
| Сърница | created 2015; no operator chapter and no published source inventory |

Also worth a follow-up (currently typed at operator level, not town level): Пловдив (342k),
Благоевград (74k), Самоков, Карлово, Асеновград, Ботевград.

## Merge warnings

- **IDs**: `lau_id` is the GISCO `LAU_ID` without the `BG_` prefix (GISCO_ID = `BG_` + `lau_id`).
  Two municipalities are called **Бяла** (VAR05 in Varna oblast, RSE04 in Ruse oblast); both
  rows exist and were disambiguated by the LAU prefix. Join on `country + lau_id`, never on name.
- **Population**: `POP_2021` from GISCO (Eurostat), not from a Bulgarian source. Sums to
  6,916,548 = Eurostat 1 Jan 2021; the 2021 census count (6,519,789) is about 6% lower. If the
  merge uses census population, these values need rescaling.
- **183 rows are pure operator-level** (their `notes` start with `UTILITY-LEVEL`): the
  operator's source mix is applied to every municipality in its territory. They are honest for
  a "predominant source" map but must not be read as a measurement for that obshtina. The other
  82 rows (including the three `no source found`) rest on a town-, city- or group-level
  statement (MOEW reservoir release, operator
  sentence naming the town, EWRC Справка № 2, city plan) and do not carry the flag.
- **`needs check` rows have a blank `found_category`** by design (source named, type/share
  unclear). Do not let a merge step treat blank as "groundwater" by default.
- **Year**: most rows are 2025 (holding report) or 2024 (MOEW bulletin); the small-operator
  registers are 2016 and are marked as such — the counts may have changed since.
- 8 rows rest on a single newspaper interview or a planning document (Troyan, Sofia) — flagged
  in `notes`; both are supply-side statements from the operator or the city plan.

## Sources used

| Source | URL | Unit | Rows |
|---|---|---|---|
| MRRB / Bulgarian WSS Holding report, 24.11.2025 | <https://nbv.government.bg/docs/drugi/dokladBGViK/2025-11-24-MRRB_doklad_aktualiziran.pdf> | operator | 250 (as territory) |
| MOEW reservoir bulletin, Jan 2024 | <https://moew.government.bg/static/media/ups/tiny/Monthly%20Bulletiin/05012024_Bulletin.pdf> | reservoir → town | 38 overrides |
| EWRC business plans 2016 (Справка № 2) | `https://dker.bg/files/DOWNLOAD/res_bp-<n>_16.pdf` | municipal operator | 8 |
| Sofia city master plan (Софияплан) | <https://sofiaplan.bg/wp-content/uploads/2021/02/I.5.1_Водоснабдяване_Резюме.pdf> | city | 1 |
| ВиК „Стенето“ Troyan (manager interview) | <https://telegraph.bg/bulgaria/novini/stefan-rusenov-upravitel-na-vik-steneto-v-troian-upravlenieto-na-vodite-e-super-razpiliano.-pripokrivat-se-zadylzheniiata-ne-se-znae-koj-za-kakvo-otgovaria-492594> | utility | 1 |
| MRRB register of WSS operators | <https://www.mrrb.bg/bg/vik-operatori-s-obosobeni-teritorii/> | operator list | (negative rows) |

Checked and not usable as a per-municipality source: NSI water statistics (`nsi.bg`
65/247, 65/253) — abstraction by statistical region and river basin, no source type per
municipality; the NSI/EEA national drinking-water reports — national counts only (6,235
sources, ~4% surface); `data.egov.bg` — no water-source dataset; EEA WISE DWD supply zones —
no source-type field; the Pazardzhik regional master plan (2014) — covers only the Pazardzhik
operator.
