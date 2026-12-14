# Bosnia and Herzegovina (BA) — main drinking-water source per municipality

Country file for the Europe-wide dataset. Output: `data/search/BA.csv` (143 rows, one per
municipality / district). Helper files are in `data/search/BA/`.

## Municipality list

BA is not in the GISCO LAU 2021 file, so the list was built separately and stored in
`data/search/BA/municipalities.csv`:

- **Source:** geoBoundaries `gbOpen BIH ADM3` — <https://www.geoboundaries.org/api/current/gbOpen/BIH/ADM3/>
  (boundaryID `BIH-ADM3-40542155`, build 2026-11-02, public domain). 142 units.
- **Corrections made against the official lists** (FBiH 79 + RS 63 + Brčko District = 143 units):
  - **Stanari** (RS, created 2014) has no polygon in geoBoundaries and was added from the official RS
    municipality list; its `geo_shapeID` is blank.
  - The geoBoundaries feature named **`Republika Srpska`** is geometrically **Višegrad** (centroid
    19.29 E, 43.80 N) and was relabelled.
  - `Ustiprača` = **Novo Goražde**, `Kupra na Uni` = **Krupa na Uni**, `Kupres (BiH)` = **Kupres (FBiH)**,
    `Doboj East` = **Doboj Istok**, `Trnovo (BiH)` = **Trnovo (FBiH)**, `Brcko District` = **Brčko**.
  - Two features are both called `Novi Grad` and two `Kupres`; they were split by centroid into
    **Novi Grad (Sarajevo)** / **Novi Grad (RS)** and **Kupres (FBiH)** / **Kupres (RS)**.
- **Counting note.** The RS law counts 64 units because the city of **Istočno Sarajevo** is counted
  as one unit *in addition to* its six municipalities. At LAU level those six (Istočna Ilidža,
  Istočno Novo Sarajevo, Istočni Stari Grad, Pale, Sokolac, Trnovo (RS)) are separate municipalities,
  so the city is not duplicated here: **79 + 63 + Brčko = 143**.
- **`lau_id` scheme:** a stable slug, `BA-<entity>-<ASCII name>` (e.g. `BA-FBIH-BIHAC`,
  `BA-RS-BANJA-LUKA`, `BA-BD-BRCKO`). The geoBoundaries `shapeID` for each unit is in
  `municipalities.csv` and repeated in the `notes` column so the polygons can be joined.
- **Population:** left blank. There is no LAU population in the pipeline inputs for BA; the 2013
  census per municipality exists (FZS / RZS) but was not transcribed here. GHS-POP is used for
  weighting in the map pipeline, so this does not block the merge.

## Dataset-first pass (what exists, what does not)

Searched, in this order: entity statistical offices, entity water agencies, the state water
information system, entity water strategies, and the WATSAN FBiH project.

| Source | URL | What it gives | Used? |
|---|---|---|---|
| BHAS — Public water supply by source, 2024 (`ENV_04_2024`) | <https://bhas.gov.ba/data/Publikacije/Saopstenja/2025/ENV_04_2024_Y1_1_BS.pdf> | **National** abstraction for public supply 2024: groundwater 46.7%, springs 32%, watercourses 18.9%, reservoirs 0.9%, lakes 1.5% → 78.7% ground+spring | No per-municipality split; kept as a national average (see below) |
| FZS (FBiH statistics) | <https://fzs.ba/> | Water-supply volumes per municipality, **no source type** | No |
| RZS (RS statistics) | <https://rzs.rs.ba/> | Same limitation | No |
| JU Vode Srpske / Strategija integralnog upravljanja vodama RS 2015–2024 | <http://www.voders.org/images/Strategija%20integralnog%20upravljanja%20vodama%20RS%202015-2024.pdf> | Per-municipality volumes and population (Table 3.1.1, 2011); RS abstraction split for municipal centres: springs 31%, wells 56%, rivers/lakes/reservoirs 23%; names a few intakes (Luke/Doboj, Modriča alluvium, Mlаkve/Novi Grad, wells/Kozarska Dubica); records **"НЕМА ВС"** (no public system) for Donji Žabar and Kupres (RS) | Yes, for 5 RS rows + 2 documented negatives |
| Agencija za vodno područje rijeke Save (FBiH) | <https://www.voda.ba/> · ISV GIS <https://isvportal.voda.ba/server/rest/services/ISV_BIH_2009_javnakarta/MapServer> | Water cadastre: 648 water-supply objects (pumps, reservoirs, treatment — **no intakes**), springs and boreholes as separate catalogues, no supply/source link per municipality | No |
| WATSAN FBiH (EBRD/EIB project) | <http://watsanfbih.org/> · <https://upkp.com.ba/watsan_fbih.html> | List of participating municipalities and works (well rehabilitation, spring protection) | Only as corroboration |
| FBiH water strategy | <https://sogfbih.ba/sites/default/files/javni_dokument/2021-02/Strategija%20upravljanja%20vodama%20FBiH.pdf> | Policy text, no per-municipality source table | No |

**Conclusion:** there is **no national or entity register that types the supply of each
municipality** (nothing like SISE-Eaux, SINAC or KOSTRA). Municipalities were therefore researched
one by one: utility sites, municipal sites and their public-company pages, municipal assembly
documents, and local news that names the intake.

## Result

| Status | Rows |
|---|---|
| found | **43** |
| needs check | **10** |
| no source found | **90** |
| **total** | **143** |

| Entity | found | needs check | no source found |
|---|---|---|---|
| FBiH (79) | 37 | 7 | 35 |
| RS (63) | 5 | 3 | 55 |
| Brčko District (1) | 1 | 0 | 0 |

| Category (43 found rows) | Rows |
|---|---|
| Groundwater | 39 |
| Surface water | 2 |
| Mixed | 2 |

| Confidence (45 rows carry one: 43 found + 2 needs-check) | Rows |
|---|---|
| high | 19 |
| medium | 13 |
| low | 13 |

The two surface-water rows are **Banja Luka** (Vrbas river intake, utility statement) and
**Ilijaš** (river Misoča as the only source of the central system, municipal statement). The two
`Mixed` rows are **Tuzla** (three groundwater sources plus the Modrac reservoir, no published share)
and **Banovići** (a spring, Krabašnica, plus old intake dams on open streams, no share).

## National average available for the 90 municipalities without an original

BHAS 2024 (table 1, `000 m³`) gives the public-supply abstraction split for the whole country:
groundwater 157,775 + springs 107,953 = **78.7% groundwater/springs**, watercourses 63,965 (18.9%),
reservoirs 0.9%, lakes 1.5%. Applying the majority rule gives **Groundwater** nationally.

This is *not* written into the 90 empty rows: every row in `BA.csv` is either backed by a
municipality/utility statement or explicitly marked `no source found`. If the merge wants pale
shading instead of grey for BA, apply this figure to the empty rows as a labelled
`value_type = average` with source
<https://bhas.gov.ba/data/Publikacije/Saopstenja/2025/ENV_04_2024_Y1_1_BS.pdf> (2024).
Note that the RS strategy's 2011 figure for RS municipal centres (31% springs, 56% wells, 23%
surface) points the same way.

## Gaps and what remains

All 143 municipalities are present as rows. The 90 `no source found` rows are mostly small rural
municipalities whose utility has no website and whose assembly documents are not indexed; the 10
`needs check` rows name a source but not its type (Odžak, Gračanica, Breza, Doboj Jug, Žepče,
Konjic, Čapljina, Bijeljina, Prijedor, Trebinje).

Two structural obstacles shaped this file and are worth recording:

1. **No search engine was reliably usable during the session.** DuckDuckGo rate-limited the
   environment (HTTP 202) after roughly 20 queries per window, and Bing/Qwant/Mojeek/Brave/
   Startpage/MetaGer either blocked or returned unrelated results. Searching was therefore done in
   small paced batches, and part of the evidence comes from direct crawling of sites whose domains
   could be guessed (`vodovod-<name>.ba`, `vik-<name>.ba`, `<name>.gov.ba`, `<name>.ba`), which also
   limits what could be found.
2. **RS municipalities are the weakest part.** Their utilities rarely publish an "izvorišta" page;
   the entity water strategy is the only document that names intakes, and it does so for only a few
   municipalities.

The most promising next step for BA is the entity public-health institutes' annual drinking-water
reports (ZZJZ FBiH, Institut za javno zdravstvo RS), which list each public water supply with its
source, and the cantonal water-supply studies (Tuzla, Zenica-Doboj, Herzegovina-Neretva).

## Merge warnings

- **IDs are slugs, not LAU codes.** Join to geometry through `municipalities.csv`
  (`lau_id` → `geo_shapeID`). **Stanari has no polygon** in geoBoundaries BIH ADM3.
- **No population column.** Weight with GHS-POP as for the rest of the map.
- **Utility-level rows.** Sarajevo canton: seven rows (Centar, Stari Grad, Novo Sarajevo,
  Novi Grad, Ilidža, Vogošća, Hadžići) rest on one cantonal utility statement (KJKP ViK Sarajevo);
  the intake mix is cantonal, not municipal. Ilijaš and Trnovo (FBiH) have their own statements.
- **`needs check` rows carry no category** on purpose — do not treat them as typed.
- **Low-confidence rows** (13) are village-level or single-intake evidence — Bosanski Petrovac,
  Odžak, Banovići, Doboj Istok, Gračanica, Živinice, Kakanj, Maglaj, Olovo, Goražde,
  Kozarska Dubica, Modriča, Novi Grad (RS); see `notes` for each.
- **Do not read `no source found` as "no public supply".** Donji Žabar and Kupres (RS) are the only
  municipalities where a document says there is no municipal water system ("НЕМА ВС", RS strategy).
- The master file `data/municipality_source_search.csv`, `scripts/build_map.py` and other countries' files
  were not touched.
