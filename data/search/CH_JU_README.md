# Canton du Jura (CH-JU): drinking-water source search

The Jura is a **karst canton without a single lake or river intake in its public supplies**. Its water comes from
springs (the canton says the resources are "essentiellement d'origine karstique") and from a handful of alluvial and
deep wells: the Delémont valley wells at Rondez and La Communance, the Pont d'Able and Champs-Fallats wells in the
Ajoie, the Courtemaîche and Buix filter wells, the Rossemaison well, and the wells and springs the Franches-Montagnes
syndicate (SEF) operates across the cantonal border in the Vallon de St-Imier (Cortébert, Cormoret, Sonvilier).
Because the plateau of the Franches-Montagnes has "un sous-sol calcaire fissuré et percé de milliers de dolines" it
has no reliable springs of its own, which is why 13 of the canton's communes are fed by an intercantonal syndicate
whose intakes lie in the canton of Bern.

`data/search/CH_JU.csv` has one row per Jura LAU 2021 unit: **54 rows**. Swiss LAU ids do not encode the canton, so
the list was built with a spatial join of the GISCO LAU 2021 polygons with the swisstopo cantonal boundary
(`CH_JU/build_municipalities.py`); no unit sits near the 50 % cut. Total population 80,969 (`POP_2021`).

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 30 | 63,573 (78.5 % of 80,969) |
| `needs check` | 9 | 6,922 |
| `no source found` | 15 | 10,474 |
| **total** | **54** | **80,969** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 30 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 7 (Delémont, Moutier, Haute-Sorne, Courroux, Courtételle, Courgenay, Develier) |
| medium | 2 (Porrentruy, Val Terbi) |
| low | 21 (SEF ×13, SEHA ×7, Fontenais via SidP) |

Population is GISCO `POP_2021`, as `data/search/lau_2021_list.csv` gives it. No row is Surface water, Bank filtration
or Mixed, so the three `water_body` columns are empty throughout; no intake in the canton takes surface water.

## Datasets used

| Dataset | URL | What it gave | Rows |
|---|---|---|---|
| **SEF — Syndicat pour l'alimentation des Franches-Montagnes en eau potable** | https://eau-sef.ch/presentation/ | **The Franches-Montagnes region-wide source.** An intercantonal syndicate (23 member communes, 12 Jurassian) that "livre l'eau potable au réservoir de votre commune" from three productions: the **Cortébert spring** (SEF I), the **Cormoret spring** (SEF II) and the **Sauges well** (SEF III). The page groups the communes it feeds under each production, e.g. "Principalement depuis la source de Cormoret (SEF II): Le Bémont, Les Breuleux, Les Enfers, Montfaucon, Muriaux, Saignelégier*, Saint-Brais". Springs and a well → groundwater, applied utility-level. | 13 |
| **SEHA — Syndicat pour l'alimentation en eau des communes de la Haute-Ajoie** | https://eau-seha.ch/ | **Seven member communes** (Basse-Allaine, Bure, Courchavon-Mormont, Courtedoux, Fahy, Grandfontaine, Haute-Ajoie) fed from "les puits filtrants de Courtemaîche, Buix ainsi que la source de la « Fontaine »" and treated at the Courtemaîche ultrafiltration plant. Filter wells + spring → groundwater. | 7 |
| **Services industriels de Delémont (SID) — L'eau potable de Delémont** | https://sid.delemont.ch/sid/Particuliers/Eau/L-eau-potable-de-Delemont.html | Per-intake share table for 2024 and 2025 (Doux spring 24 %, Develier springs 46 %, Rondez water table 22 %, Communance wells 7 %, Moutier interconnection 1 %). The only full share table found for a Jura commune. | 1 |
| **Services industriels de Moutier (SIM) — L'eau potable de Moutier** | https://sim.moutier.ch/sim/Particuliers/Eau/L-eau-potable-de-Moutier.html | Provenance table with the yield of each intake: Foule spring 15,000 l/min, Tunnel spring 1,800 l/min, deep well 3,000 l/min, Graitery emergency 2,000 l/min. | 1 |
| **Commune de Haute-Sorne — Propriétés de l'eau de consommation 2026** (PDF) | https://www.haute-sorne.ch/Htdocs/Files/v/15070.pdf/Proprietes_eau_consommation_2026_HS.pdf | An "Origine de l'eau" line per village (Bassecourt, Courfaivre, Glovelier, Sceut, Soulce, Undervelier): Grands-Champs and Corbets wells, Tuilières and Metteneux springs, the SIDP network, the SEF's Cormoret water, the Basolaine spring. | 1 |
| **Commune de Courroux — Eaux** | https://courroux.ch/fr/Administration/Services-Techniques/Eaux/Eaux.html | "Zones de source : Bambois / Solvat / Dos-les-Fosses (puits de pompage)" — two spring zones and a pumping well. | 1 |
| **Commune de Courtételle — Service des eaux** | https://www.courtetelle.ch/fr/Administration/Eau/Service-des-eaux.html | "Les sources sont les suivantes : Puits des Petites Aingles. Sources de Noire Fontaines, Sous le Chenal, Bambois et Chaufour", plus water bought from Courfaivre (Haute-Sorne). | 1 |
| **Commune de Courgenay — Eaux** | https://www.courgenay.ch/eaux | "L'eau potable provient des sources du Mennelet, des nappes de Champs-Fallat livrée par le réseau A16 et des sources du Betteraz et de l'Ante livrée par la commune de Porrentruy." | 1 |
| **Commune de Develier — SED, L'eau potable de Develier** | https://sed.develier.ch/sed/Professionnels/Eau/L-eau-potable-de-Develier.html | "Provenance et traitement : Source de la Tuf / Source de la Combatte"; the same two springs feed a third of Delémont's water. | 1 |
| **Commune de Val Terbi — Val Terbi Info, juillet 2023** (PDF) | https://www.val-terbi.ch/Htdocs/Files/v/10075.pdf/Val-Terbi-info-juillet-2023.pdf?download=1 | "Notre eau provient essentiellement du captage de sources" for Vicques, Corban, Montsevelier (SEVT network) and Vermes. "Essentiellement" = mainly = a majority statement. | 1 |
| **Canton du Jura / Office de l'environnement — Zones de protection Betteraz et puits du Pont d'Able (Porrentruy)** (PDF) | https://geo.jura.ch/doc/ENV/Protection_eaux/Betteraz_et_puits_du_Pont_d_Able-Porrentruy.pdf | The town's communal intakes: the Betteraz karst spring and the Pont d'Able wells. | 1 |
| **SidP — Rapport 2024 sur la qualité de l'eau** (PDF) | https://sidp.ch/wp-content/uploads/2025/02/2024_Rapport-qualit%C3%A9-de-leau_info_consommateurs.pdf | "L'approvisionnement du réseau en eau potable se fait par le puits de Champs-Fallats situé à Saint-Ursanne"; the sampling points include the "Fontenais : chambre de livraison" (delivery chamber), which is how Fontenais was attributed to this well. | 1 |
| **Canton du Jura — Office de l'environnement, Eau potable** | https://www.jura.ch/fr/Autorites/Administration/DEC/ENV/Eaux/Eau-potable/Eau-potable.html | Canton-level frame used for the Courrendlin `needs check` row ("la commune de Courrendlin est reliée au réseau d'eau de Moutier"). | 0 found (1 needs check) |

### How a row was read

1. A source that gives a share above 50 % wins (Delémont: 99 % springs + wells; Moutier: springs + deep well).
2. Springs and wells/boreholes are both groundwater. **No Jura source mentions a lake, a river or artificial
   recharge for a public supply**, so no row needed the Surface-water or Mixed category, and none needed a water body.
3. A syndicate's statement counts for the communes it names as served (SEF's three lists, SEHA's seven members),
   with `confidence=low` and "utility-level" in `notes`.
4. A connection is not a supply: Courrendlin is only *connected* to Moutier's network and no share is published, so
   the row is `needs check` rather than Groundwater.

## What was not searched

15 municipalities are `no source found`, every one of them `not searched (time box)` after the documented attempt
recorded in its notes: six were not opened at all (Ederswiler, Mettembert, Châtillon, Movelier, Soyhières, Pleigne) and
nine were opened without result — **Alle** and **Boncourt** render their water page client-side with no origin text,
**Cornol**, **Rossemaison** and **Clos du Doubs** have no water page, **La Baroche** publishes only an analysis sheet
named after a spring ("Source des Nods", 2022, no share), **Boécourt**'s 2024 consumer sheet is an image without a text
layer, **Bourrignon** is explained in the merge warnings, and **Soubey** is not a SEF member.

9 rows are `needs check`: **Courrendlin** (connected to Moutier, share unpublished), **Coeuve, Vendlincourt,
Damphreux, Lugnez, Bonfol, Beurnevésin** (members of the Syndicat des Eaux de la Vendline, whose intakes are not
published) and **Courchapoix, Mervelier** (members of the SEVT, same problem).

What would close them: the canton's **AquaJura / SIT-Jura** water-network geodata, which is published on the
Géoportail "avec un accès sécurisé géré par chaque distributeur" (a lead for a human), and the SEV's and SEVT's own
intake lists.

## Reuse terms

`data/search/CH/reuse.csv` has a row for each of the 15 sources behind a `found` or `needs check` row.

| `reuse` | `found` rows |
|---|---|
| `not stated` | 21 (SEF's 13 and SEHA's 7 communes, and Haute-Sorne) |
| `not allowed` | 8 (Delémont, Moutier, Porrentruy, Courroux, Courtételle, Develier, Val Terbi, Fontenais) |
| `not checked` | 1 (Courgenay) |

`not allowed` sources: Services industriels de Delémont, Services industriels de Moutier, the Canton du Jura (for the
Porrentruy protection-zone regulation), and the communes of Courroux, Courtételle, Develier, Val Terbi — all "tous
droits réservés" or "reproduction subordonnée à l'autorisation écrite". The municipal sites are mostly built on the
same Artionet/IceCube2 CMS, which is why the same footer recurs. The syndicates' sites carry a copyright line but no
terms page (`not stated`). Nothing was dropped for its terms.

## Warnings for the merge

1. **Three existing `data/places_ch_communes.csv` values for Jura communes are placement errors.** The trinkwasser.ch
   supply areas that fall inside the Jura polygons belong to suppliers far away: **Haute-Sorne** is credited to
   "Zweckverband Wasserversorgung Untergäu" (SO), **Val Terbi** to "Commune de Crans-Montana" (VS) and **Bourrignon**
   to "Wasserversorgung Liesberg" (BL). The first two rows are re-researched here from the communes' own pages; the
   Bourrignon row is `no source found` and its old value should not be trusted.
2. **Moutier** (CH0700) is in this file: it left the canton of Bern for the canton of Jura on 1 January 2026, and the
   cantonal boundary used for the join already includes it. The LAU 2021 id still carries the old Bernese number.
3. **Merged communes.** The LAU 2021 list still has **Damphreux** and **Lugnez** (now Damphreux-Lugnez, 2023) and
   **Beurnevésin** and **Bonfol** (now Basse-Vendline, 2024). The rows carry a note; the canton now counts 52 communes
   (Moutier included) against the 54 LAU units.
4. **Utility-level rows**: 21 of the 30 `found` rows are `confidence=low` because a syndicate (SEF, SEHA, SidP)
   supplies the reservoir and the commune distributes it. Their `notes` say "utility-level".
5. **No populations were added by hand**; all come from `POP_2021` in the LAU list.

## Files

- `data/search/CH_JU.csv` — the 54 rows.
- `data/search/CH_JU/municipalities.csv` — the LAU 2021 list (54 units, 80,969 inhabitants).
- `data/search/CH_JU/build_municipalities.py` — the spatial join (swisstopo canton boundary × GISCO LAU 2021).
- `data/search/CH_JU/build_csv.py` — writes the CSV from the evidence recorded in it (re-run after any edit).
- `data/search/CH_JU/grep_page.py`, `ddg.py` — helpers used to read pages/PDFs and find candidate URLs (nothing
  downloaded is committed).
