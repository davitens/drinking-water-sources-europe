# Slovakia (SK): main drinking-water source per municipality

Output: `data/search/SK.csv`, 2,927 rows, one per GISCO LAU 2021 unit (2,890 obce; Bratislava and Košice split into
their city districts, which take the city's value). Build, from the git-ignored annex files:

```bash
python3 data/search/SK/read_prvv.py data/raw/sk     # data/raw/sk/prvv/ = annexes unzipped from the ZIP below
python3 data/search/SK/build_sk.py data/raw/sk
```

Leads: `SK/leads.md`. Reuse terms: `SK/reuse.csv`. Before this file Slovakia was on the national average (SHMÚ: 83%
groundwater) except 17 city statements.

## Result

| Status | Count | Population |
|---|---|---|
| found | 1,985 | 4.45 M (81%) |
| needs check | 603 | 0.68 M |
| no source found | 339 | 0.34 M |

| Category | Rows | Population |
|---|---|---|
| Groundwater | 1,922 | 3.74 M |
| Surface water | 63 | 0.70 M (13% of Slovakia) |

All rows are `low` and region-wide (notes start with `region-wide:`; the map hatches them).

## Dataset and reading rules

One dataset: MŽP SR, **Plán rozvoja verejných vodovodov pre územie SR na roky 2021-2027** (PRVV), annex tables in
https://www.minzp.sk/files/prvvavk_final_8_3_2021_1.zip (page: https://www.minzp.sk/voda/verejne-vodovody-verejne-kanalizacie/).

- **Príloha 1**: every obec with district, people living and people supplied by the public supply (2018), public supply
  yes/no, owner, operator.
- **Príloha 6**: the 1,315 sources of the 14 water companies by supply system, with kind (pr. spring, st. well, vrt
  borehole = groundwater; PO surface intake, VN reservoir = surface water) and permitted abstraction in l/s.
- **Main text**: "470 municipalities ... without a public water supply. Their inhabitants are supplied with drinking
  water from individual household wells."

The script applies, in order:

1. **No public supply** (Príloha 1 "nie"): Groundwater, household wells. 669 rows with the next rule (0.42 M people).
2. **Public supply serving under half the people**: Groundwater (most people on household wells).
3. **Operated by a water company**, its supply systems whose name names the obec ("SKV Frička, Petrová, Gaboltov",
   "Turček-Handlová-Prievidza"; adjectives such as "Košický SKV" count as their town): sources of all such systems
   pooled, kind with more than 50% of permitted abstraction. 584 rows (2.36 M people), all 63 surface rows among them.
4. **Otherwise the company's whole source list**, only when one kind has at least 75% of the company's permitted
   abstraction: 732 rows (1.66 M), all Groundwater. Ten companies are 98-100% groundwater; Podtatranská is 77%.
5. Stredoslovenská (49% surface), Severoslovenská (51%) and Východoslovenská (47%) give no company-wide kind: their obce
   without a system named after them are `needs check` (598 rows).
6. Public supply run by the obec or a small operator: Príloha 6 has no sources for it, so `no source found` (339 rows).

## Merge warnings

- **Permitted, not delivered.** Shares are of permitted abstraction (povolený odber), not of water delivered. Large
  reservoir intakes are often permitted above their use, so surface systems may be overweighted where a system has both.
- **Named systems, not service areas.** Rule 3 trusts a system's name. Big systems supply more obce than they name
  (Nová Bystrica feeds SKV Čadca, Kysucké Nové Mesto and Bytča, per Príloha 10), so some obce typed by a small
  groundwater system named after them may also receive surface water. Čadca (own groundwater system) is an example.
- **Systems listed twice.** Príloha 6 lists some systems once in a groundwater block and again in a surface block under
  a slightly different name ("SKV Bardejov" and "Bardejov"); pooling by name puts them together. Košice: "SKV Košice"
  (Starina, Bukovec, Bodva: 950 l/s) and "Košický SKV" (Drienovec, Turňa and wells: 483 l/s) give 66% surface.
- **Company-wide rows** (rule 4) are utility-level: they assume the obec gets the company's typical water.
- **Household wells** (rules 1-2) follow the plan's own statement; the 2018 supplied counts come from Príloha 1.
- Water bodies: the surface sources Príloha 6 names for the pooled systems (e.g. "VN Starina; VN Bukovec; Bodva,
  Zlatná"); no coordinates.

## Needs check and gaps

603 `needs check` (0.68 M): largest Detva, Sabinov, Revúca, Veľký Krtíš, Moldava nad Bodvou, Veľké Kapušany, Turzovka,
Hnúšťa, Kráľovský Chlmec, Krásno nad Kysucou, Veľký Šariš, Lipany, Rajec, Bojnice. Each needs the system that supplies it
(the regional plans' annexes list obce per system: see the Prešov and Žilina plans in `SK/leads.md`) or the company's
own page.

339 `no source found` (0.34 M), largest Hlohovec (Vodárenská spoločnosť Hlohovec), Hurbanovo, Nemšová, Zákamenné,
Lendak: municipal or small operators without a source list.

## Reuse terms

`SK/reuse.csv`: one source, `not stated` (footer "© MŽP SR", no licence or terms page). All 1,985 `found` rows rest on
it.

## Checks

`python data/search/validate_countries.py --require-leads SK`: ALL OK. Five random `found` rows (Choča, Machulince,
Povoda, Ďanová, Trnávka (okres Trebišov)) checked against the Príloha 1 and 6 rows themselves on 2026-12-10: operator,
supply yes/no and the system named match the evidence. Spot checks of the large towns: Bratislava (BVS, 100%
groundwater: Žitný ostrov), Košice (66% surface), Žilina (Nová Bystrica, 56% surface), Prešov (57% groundwater),
Banská Bystrica and Zvolen (Pohronský SKV, 98% groundwater).
