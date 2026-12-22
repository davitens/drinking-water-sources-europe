# Czechia: large towns left open (CZ_CZ02, CZ_CZ04, CZ_CZ06, CZ_CZ08)

`CZ.csv` types municipalities from the regional PRVK cards (see `CZ_README.md`). Towns whose cards name both kinds of
water without shares, or no intake at all, stay open there. These files add `found` rows for ten of them, from the operators'
own statements, built by `CZ_towns/build_cz_towns.py` (every quote is asserted). Leads in `CZ/leads.md`.

| Town | Kind | Confidence | Basis |
|---|---|---|---|
| Karlovy Vary | Surface water | high | Vodakva: the Oblastní vodovod Karlovarska supplies the city; main source Březová plant on the Stanovice reservoir |
| Chodov | Surface water | medium | Same statement; the card also names the Nebanice well field |
| Pelhřimov | Surface water | medium | PVK: supplied directly from the Želivka plant; card names wells only for the part Benátky |
| Karviná | Surface water | medium | PRVK card: OOV plus a local well field planned to close after 2015; SmVaK: 95% of its water from reservoirs |
| Petrovice u Karviné | Surface water | medium | PRVK card: part of the Karviná network |
| Jesenice (Praha-západ) | Surface water | medium | PVK: Želivka water through the Prague supply tunnel |
| Průhonice | Surface water | medium | Same PVK statement |
| Roztoky (Praha-západ) | Surface water | medium | PVK: supplied from the Prague system (Praha is Surface water in CZ.csv) |
| Kladno | Groundwater | low | Středočeské vodárny (2010): main sources Mělnická Vrutice (groundwater, 380 l/s) and Klíčava (110 l/s); VKM 2019: Vrutice still supplies the Kladno area |
| Kralupy nad Vltavou | Groundwater | low | VKM 2019: supplied from the Mělnická Vrutice main |

Not typed: Havlíčkův Brod, Ledeč nad Sázavou, Světlá nad Sázavou, Humpolec (Želivka plus Podmoklany or own wells, no
shares), Brandýs nad Labem and Čelákovice (Káraný: groundwater, bank filtration and artificial infiltration, no shares),
Neratovice (VKM, sources not named), Ústí nad Labem, Zlín, Příbram, Bruntál, Nový Jičín, Dolní Lutyně (mixed or not stated).
