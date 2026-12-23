# Czechia, Jihočeský kraj (CZ_CZ03): municipalities from PRVK annex B.2

Output: `data/search/CZ_CZ03.csv`, 271 municipalities (about 132,000 people), all `found`, 264 `Groundwater` and
7 `Surface water`. These municipalities were `no source found` or `needs check` in `CZ.csv`. That build had only the
MZe group-system tables for Jihočeský kraj, which leave out local supplies.

Build (the PDFs are not committed):

```bash
# download https://www.kraj-jihocesky.cz/ku_file/<id>/0 for id 35157..35173 as <id>.pdf into one folder, then
python data/search/CZ/read_jck_b2.py <folder>
```

## Source

PRVK Jihočeského kraje, annex **B.2 "Popis vodovodů a kanalizací měst a obcí"**: one file per správní obvod, first
written in 2004 and last amended by Změna č.2 (05.2008). There are files for all 17 districts, 3101 Blatná to 3117 Vodňany
(ku_file 35157-35173). #105 read 8 of them; the other 9 were added later. Each local part (code `SSSS_OOO_PP`, where `_00` is
the municipality's main part) has a "Vodovod" section. The current state comes first, and the proposals follow after a
`******` mark.

## How the rows were read

- **Classifier.** Per part, the "Vodovod" text before `******` goes through `CZ/classify_cards.kinds`, the same
  classifier that `CZ.csv` uses for the PRVK cards.
- **Dropped sentences.** Sentences about farm, company or holiday supplies, about sources in the past tense ("byly",
  "již nepoužívá"), or about what comes "kromě" (besides) the public supply are removed first.
- **No public supply.** A part with no public supply ("obyvatelé jsou zásobováni pitnou vodou z domovních studní") is
  Groundwater (household wells).
- **Group systems.**
  - A part fed only by the Vodárenská soustava jižní Čechy is Surface water. The same annex describes the VSJČ as "se
    zdrojem vody nádrž Římov a úpravnou vody v Plavu".
  - A part fed by any other group system, or by another place's vodovod, is left untyped. Examples are Český Krumlov
    (VSJČ plus others), Dačice (SV Landštejn) and Dub.
- **Weighting.** Parts are weighted by people supplied ("Zásobených obyvatel …"), or else by people registered. When the
  main part gives neither, it alone decides. A kind needs more than 50% of the weight, untyped parts counted.
- **Jindřichův Hradec** has two sources with stated flows: the Bukovsko boreholes (80 l/s) and the VSJČ from Římov
  (30 l/s). It is Groundwater, medium.

## Merge warnings

- **Old base.** The descriptions date from 2004, amended in 2008. Villages connected to a group system since then may
  now get other water. All rows are `low`, except Jindřichův Hradec (`medium`).
- **Text rules.** The classifier is a set of regex rules over Czech text. In a 16-row random sample checked by hand after the final rules, every typed row rested on
  an intake or no-public-supply sentence of its own main part or of the largest part.
- **Left open.** Of the 278 municipalities described, 143 are not written. Some are already `found` elsewhere; the rest
  are untyped (group systems, both kinds, no intake named) or have names that are ambiguous within the kraj.
- **Back-up supplies.** A group system named only as a back-up or top-up ("v případě potřeby", "havarijní",
  "záložní", "doplňkový") does not decide a part's kind.

## Checks

`validate_countries.py` (ALL) and `--require-leads CZ_CZ03`: OK. Recheck: the 8 PDFs were downloaded again. The reader
was rerun on the fresh copies and gave the same CSV, and every evidence quote was found in the fresh text.
