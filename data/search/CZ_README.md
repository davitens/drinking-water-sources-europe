# Czechia (CZ): main drinking-water source per municipality

Output: `data/search/CZ.csv`, 6,258 rows, one per GISCO LAU 2021 unit (obec). Build, from git-ignored files under
`data/raw/`:

```bash
python3 data/search/CZ/read_cards.py data/raw data/raw/cz_cards.csv        # regional PRVK municipality cards
python3 data/search/CZ/read_mze.py data/raw/mze data/raw/mze_members.csv   # MZe PRVK ČR kraj volumes (2007)
python3 data/search/CZ/read_jmk.py data/raw/jmk data/raw/jmk_members.csv data/raw/jmk_systems.txt   # PRVK JMK 2019, A.2
python3 data/search/CZ/build_cz.py data/raw/cz_cards.csv
```

Leads: `CZ/leads.md`. Reuse terms: `CZ/reuse.csv`. Before this file Czechia was on the kraj averages (ČSÚ ZPR11) except
a few city statements.

## Result

| Status | Count | Population |
|---|---|---|
| found | 3,581 | 7.69 M (72%) |
| needs check | 589 | 1.46 M |
| no source found | 2,088 | 1.54 M |

| Category | Rows | Population |
|---|---|---|
| Groundwater | 2,924 | 3.95 M |
| Surface water | 657 | 3.74 M |

All rows except 14 are `low` and region-wide (notes start with `region-wide:`). The 14 `medium` rows are single-town
statements from the gap pass (`CZ/gap.csv`). Water bodies are named for 244 found rows (2.54 M people).

## Datasets

There is no open national register of supply zones and their intakes. Every kraj has a statutory water-supply plan, the
Plán rozvoje vodovodů a kanalizací (PRVK). It has a card per municipality or local part describing the current supply,
and a description of each group water-supply system (skupinový vodovod). The plans come in three forms:

1. **Regional card sets, read card by card** (`read_cards.py`, `classify_cards.py`). This covers Královéhradecký,
   Moravskoslezský, Vysočina, Ústecký and Plzeňský (common web app), Karlovarský (card PDFs), Středočeský (.doc cards
   listed in an ArcGIS layer), Zlínský and Liberecký (card PDFs).
   - A card's current-state text is searched for intakes (wells, boreholes, springs: groundwater; reservoirs and river
     intakes: surface).
   - Sentences about history, plans, emergencies, industry or water quality are skipped.
   - When a card names no intake, a group system named on it takes that system's kind (`CZ/systems.csv`, one sourced
     statement per system).
   - Cards saying there is no public supply count as Groundwater (household wells).
   - Per municipality, cards are weighted by people connected (C.1/D.1). A kind needs more than 50%, counting untyped
     cards.
2. **Group-system member tables, MZe PRVK ČR kraj volumes (říjen 2007)**, used for Pardubický, Olomoucký and
   Jihočeský. Olomoucký's own PRVK site refuses scripts, and the other two have no readable card set.
   - Each volume lists the parts on each group system with people supplied (`read_mze.py`).
   - Each system is typed from its own section (`CZ/systems_mze.csv`, with the quoted sources).
   - Parts are matched to LAUs by name within the kraj ("Přerov I - město" → Přerov).
3. **Group-system member tables, PRVK JMK update 2019 (A.2 per územní celek)**, used for Jihomoravský.
   - Members carry the obec code (`read_jmk.py`), and parts are weighted by people × % connected (2017).
   - Each system is typed in `CZ/systems_jmk.csv`.
   - Systems fed from the Březová II – Vír (VOV) system are Groundwater. The plan calls Březová II the most important
     source and Vír the second.

For both member-table sources, a municipality takes a kind only when it has more than 50% of the listed people and the
listed people are at least half its 2021 population. Otherwise it is `needs check`: the rest may be on a local supply
that only the municipality cards describe.

**Gap pass** (`CZ/gap.csv`): statements about one town replace its region-wide row. These cover Praha (73% Želivka),
Brno (92% Březová), Ostrava (60% Kružberk and Šance), Přerov (Tovačov gravel-pit lakes and the Ostrava system), Plzeň, Olomouc, České Budějovice, Znojmo, Písek, Jihlava,
Mladá Boleslav, Liberec, Hlučín, Mokré Lazce and Týnec nad Sázavou.

## Merge warnings

- **Utility-level.** Rows typed by a group system assume the municipality gets that system's typical water. Mixed
  systems without shares are left untyped: Přerov (wells and the Troubky gravel-pit lakes), Kojetín, Landštejn, Drásov,
  Třebíč (JMK part), and the card systems Káraný, SV Zlín and SV Uherské Hradiště–Uherský Brod.
- **Old tables.** The MZe volumes are from 2007, with populations around 2005. Connections since then are missing, so
  some municipalities fall under the 50% coverage rule.
- **Capacity, not delivery.** A few systems are typed by source capacities. Jeseník takes 55 l/s from brooks against
  20 l/s of springs. Hranice and Černotín are fed from the Ostrava system: the plan says local sources cover 13–18% of
  demand.
- **Name matching.** MZe parts and Středočeský/Liberecký cards without a code are matched by a name unique in the kraj,
  or in Czechia for towns missing from the kraj average list. Ambiguous names stay unmatched.
- **Cards.** The classifier works on Czech text with regex rules. Errors are most likely on long cards that mention
  past or planned sources.

## Needs check and gaps

- 589 `needs check` (1.46 M). The largest are Zlín, Kladno, Karviná, Karlovy Vary, Třebíč, Příbram, Vsetín,
  Uherské Hradiště, Litvínov and Havlíčkův Brod. Each needs a utility or town statement with shares.
- 2,088 `no source found` (1.54 M):
  - small municipalities off the group systems in Pardubický, Olomoucký, Jihočeský and Jihomoravský. Their local
    supplies are in the municipality cards: JMK A3 cards on jmk.cz (reachable with a session cookie), and the other
    three kraje's card sites, which refuse scripts or have bad TLS;
  - Středočeský and Ústecký cards naming no intake;
  - Plzeňský and Ústecký cards not yet crawled, including Ústí nad Labem, Teplice and Žatec (crawls of the Plzeňský and Ústecký web apps were not finished; the readers skip fetched cards, so a rerun continues).

## Reuse terms

`CZ/reuse.csv`. The PRVK sites, MZe volumes and JMK plan files are `not stated`. Three Seznam Zprávy articles and one
TZB-info article are `not allowed` (all rights reserved). For each of those, only the fact is taken, for one row.

## Checks

`python data/search/validate_countries.py --require-leads CZ`: ALL OK.
