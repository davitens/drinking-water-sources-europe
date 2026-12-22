# Czechia: large towns left at `needs check` (CZ_CZ04, CZ_CZ06, CZ_CZ08)

`CZ.csv` types municipalities from the regional PRVK cards (see `CZ_README.md`). Towns whose cards name both kinds of
water without shares stay `needs check` there. These three files add `found` rows for five of them, from the operators'
own statements, built by `CZ_towns/build_cz_towns.py` (every quote is asserted). Leads in `CZ/leads.md`.

| Town | Kind | Confidence | Basis |
|---|---|---|---|
| Karlovy Vary | Surface water | high | Vodakva: the Oblastní vodovod Karlovarska supplies the city; main source Březová plant on the Stanovice reservoir |
| Chodov | Surface water | medium | Same statement; the card also names the Nebanice well field |
| Pelhřimov | Surface water | medium | PVK: supplied directly from the Želivka plant; card names wells only for the part Benátky |
| Karviná | Surface water | medium | PRVK card: OOV plus a local well field planned to close after 2015; SmVaK: 95% of its water from reservoirs |
| Petrovice u Karviné | Surface water | medium | PRVK card: part of the Karviná network |

Not typed: Havlíčkův Brod, Ledeč nad Sázavou, Světlá nad Sázavou, Humpolec (Želivka plus Podmoklany or own wells, no
shares), Kladno, Ústí nad Labem, Zlín, Příbram, Bruntál, Nový Jičín, Dolní Lutyně (mixed or not stated).
