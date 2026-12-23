# Czechia, Jihomoravský kraj (CZ_JMK): municipalities from the PRVK JMK A.3 cards

Output: `data/search/CZ_JMK.csv`, 148 municipalities (about 87,000 people), all `found` and `low`: 141 `Groundwater`
and 7 `Surface water`. These municipalities were `no source found` or `needs check` in `CZ.csv`, which for this kraj
had only the MZe group-system tables.

Build (the cards are not committed):

```bash
# 1. open https://jmk.cz/ once (session cookie), then save
#    https://www.jmk.cz/archiv/ozp/PRVK_JMK/Rozcestnik_KartyObciTabulky.htm as index.htm
# 2. save the A3_karty_obci/*_VK.pdf cards it links as <okres>_<obec>_<part>.pdf in one folder
python data/search/CZ/read_jmk_a3.py index.htm <folder>
```

## Source

The source is the PRVK Jihomoravského kraje, annex **A.3 "Popis vodovodů a kanalizací v obcích a jejich
administrativních částech"**, written by AQUATIS a.s. It was updated in 2016, with population figures for 2017. There is
one card per local part. Section D.2 "Popis současného zásobování pitnou vodou" describes the current supply, including
the sources of the group system when the part is on one.

## How the rows were read

- **Typing.** The D.2 text of each card is typed with `CZ/classify_cards.kinds` and with the cards' own wording:
  - Groundwater: "JÚ", "jímací území", "jímací zářez", "prameniště", "vrt", "studna".
  - Surface water: "povrchová voda", "odběr z … potoka" and reservoirs (Vranov, Vír, Opatovice, …).
- **Dropped sentences.** Sentences about farm or company supplies, holiday homes, and wells that are out of service or
  in the past tense are removed first.
- **Untyped cards.** A card that names both kinds is left untyped. Examples: Adamov (springs plus the Křtinský potok),
  Moravský Krumlov (Slatiny boreholes plus Vranov via Štítary), and the Vyškov system.
- **No public supply.** A card with no public supply and the residents on their own wells is Groundwater.
- **Weighting.** Parts are weighted by residents (B.1, 2017). A kind needs more than 50% of the municipality, untyped
  parts counted.

## Merge warnings

- **Group-system sources.** Group systems are typed only by the sources each card itself describes. For example, SV
  Podluží and SV Horňácko are described as fed from the Podluží and Bzenec well fields, and the Štítary/Dyje cards
  name Vranov. A system with a minor source that the card does not name would be typed by its named source.
- **Matching.** Municipalities are matched by unique name within the kraj, so ambiguous names stay open.
- **Not written.** 41 of the 189 open, matched municipalities got no row (both kinds, or no source named).

## Checks

- `validate_countries.py` (ALL) and `--require-leads CZ_JMK`: OK.
- Recheck: the index and all cards were downloaded again into a new folder. The reader was rerun on the fresh copies
  and gave the same CSV. Every evidence quote was found in the fresh card text.
