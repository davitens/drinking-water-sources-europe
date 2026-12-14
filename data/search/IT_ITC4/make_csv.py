#!/usr/bin/env python3
"""Build data/search/IT_ITC4.csv (Lombardia, NUTS 2 ITC4) from municipalities.csv.

One row per GISCO LAU 2021 comune. The evidence is the source statement of the
gestore unico of the ATO the comune belongs to (Lombardy ATOs coincide with the
provincial boundaries, see the Regione Lombardia SII report), or a comune-level
statement for Milano. Every row says "utility-level" in notes.

Run from the repository root:
    python data/search/IT_ITC4/make_csv.py
"""
import csv
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "IT_ITC4.csv"

HEADER = [
    "country", "lau_id", "municipality", "population", "current_category",
    "current_value_type", "found_category", "confidence", "evidence",
    "source_name", "source_url", "year", "status", "notes",
]



def row(status, category, confidence, evidence, source_name, url, year, notes):
    return dict(status=status, category=category, confidence=confidence,
                evidence=evidence, source_name=source_name, url=url, year=year,
                notes=notes)


# --- gigante statements, one per ATO (province) ---------------------------------
ATO = {}

ATO["015"] = row(
    "found", "Groundwater", "low",
    "Gruppo CAP supplies the aqueduct of the Città metropolitana di Milano (all comuni except "
    "Milano) and states that its drinking water is groundwater: \"it is groundwater, extracted "
    "from the deeper subsoil through wells and pumping systems\" [\"Si tratta di acqua di falda, "
    "che viene estratta nel sottosuolo più profondo tramite pozzi e sistemi di pompaggio\"], with "
    "722 wells and 133 comuni served.",
    "Gruppo CAP (CAP Holding / Amiacque)",
    "https://www.gruppocap.it/it/cosa-facciamo/servizio-idrico-integrato/acquedotto",
    "undated",
    "utility-level: statement about the water CAP distributes in its ATO, not a measurement for "
    "this comune. ATO Città metropolitana di Milano has no further gestioni (SIRe Acque 30/05/2022, "
    "Regione Lombardia Atto di indirizzi Tab. 6). Milano city is served by MM S.p.A., not by CAP. "
    "Groundwater = wells; CAP lists no spring or surface intake.",
)

# Milano city: city-level statement (the utility serves exactly this municipality).
MILANO = row(
    "found", "Groundwater", "high",
    "The ATO regulation for the city of Milano states that MM's drinking-water network \"draws on "
    "the groundwater aquifer through a system of more than 500 wells\" [\"attingendo alla falda "
    "sotterranea mediante un sistema di oltre 500 pozzi\"], and MM reports about 584 wells drawing "
    "from the second aquifer at 80-100 m.",
    "Ufficio d'Ambito della Città Metropolitana di Milano / MM S.p.A.",
    "https://atocittametropolitanadimilano.it/wp-content/uploads/Allegato-E-Regolamento-del-SII-MM-SpA.pdf",
    "2026",
    "city-level: MM is the operator of this one municipality and the statement covers its whole "
    "network. Groundwater = wells only; Milano has no spring or surface intake.",
)

ATO["108"] = row(
    "found", "Groundwater", "low",
    "ATS Brianza (the health agency) reports that in the province of Monza e Brianza \"the water "
    "service is managed by BrianzAcque S.r.l., which operates in the 55 comuni of the province\" and "
    "that \"the supply system is based mainly on underground resources from over 400 authorised "
    "wells\" [\"basato prevalentemente sull'utilizzo di risorse sotterranee provenienti da oltre 400 "
    "pozzi autorizzati\"]. Surface water is used \"to a more limited extent\".",
    "ATS Brianza, Relazione sui controlli delle acque potabili 2025",
    "https://www.ats-brianza.it/images/Relazione_sui_controlli_delle_acque_potabili_anno_2025_ATS_Brianza.pdf",
    "2025",
    "utility-level: province-wide statement of the health agency for the gestore unico, not a "
    "measurement for this comune. BrianzAcque serves all 55 comuni (0 further gestioni, SIRe Acque "
    "2022). The ATS names Giussano and Besana in Brianza (partly fed by the Brianteo lake aqueduct) "
    "and captures at Cornate d'Adda as the local surface-water exceptions; those three comuni are "
    "marked needs check instead of using this row.",
)

ATO["016"] = row(
    "found", "Groundwater", "low",
    "Uniacque, gestore unico of ATO Bergamo, states that \"the entire water supply we distribute "
    "comes exclusively from underground sources\" [\"L'intera fornitura d'acqua da noi distribuita "
    "proviene esclusivamente da fonti sotterranee\"]; in 2024 about 63% of the volume put into the "
    "network came from springs and 37% from wells, over 1,108 supply points and 216 comuni.",
    "Uniacque S.p.A., Report di sostenibilità 2024",
    "https://www.uniacque.bg.it/export/sites/default/.galleries/documenti/REPORT-2024_bassa.pdf",
    "2024",
    "utility-level: statement about the water Uniacque distributes in its ATO, not a measurement "
    "for this comune. Uniacque served 216 comuni; the ATO still had 18 further gestioni (società "
    "salvaguardate and comuni in economia, e.g. Cogeide in the bassa bergamasca) at 30/05/2022 "
    "(Regione Lombardia Atto di indirizzi Tab. 6) and those are not excluded here. Springs and "
    "wells are both Groundwater.",
)

ATO["017"] = row(
    "needs check", "", "",
    "Acque Bresciane, gestore unico of ATO Brescia, reports that \"springs are present in the "
    "mountain and hill zone, aquifers in the plain and lake intakes for the comuni facing Lake Garda "
    "and Lake Iseo\" [\"sono presenti sorgenti nella zona montuosa e collinare, falde nella zona di "
    "pianura e prese a lago per i comuni prospicenti i laghi di Garda e d'Iseo\"]. In 2024 it drew "
    "67.3 Mm3 from 220 wells and 23.1 Mm3 from 319 springs against 14.0 Mm3 from 29 surface intakes "
    "(about 87% groundwater), over 113 comuni.",
    "Acque Bresciane S.r.l., Relazione annuale integrata 2024 (sintesi)",
    "https://www.acquebresciane.it/sites/default/files/bilancio-sostenibilita/2025/AB_report_2025_SINTESI_WEB.pdf",
    "2024",
    "needs check: the operator's own split is ~87% groundwater but the kind differs by zone "
    "(springs in the valleys, wells in the plain, lake water in the Garda and Iseo lakeside "
    "comuni), so no single category can be given for this comune without its supply zone. Also, "
    "51 further gestioni existed in the ATO at 30/05/2022 (Regione Lombardia Atto di indirizzi "
    "Tab. 6) and Brescia city is served by A2A Ciclo Idrico, not by Acque Bresciane.",
)

ATO["013"] = row(
    "found", "Groundwater", "low",
    "Como Acqua, gestore unico of ATO Como, reports a groundwater withdrawal (wells and springs) of "
    "73,143 against 2,047 from lake intakes in 2025 [\"Prelievo totale da acque sotterranee (pozzi e "
    "sorgenti)\" / \"Prelievo totale da acque superficiali (prese lago)\"], about 97% groundwater, "
    "from 316 wells and 519 springs, serving 141 comuni by aqueduct.",
    "Como Acqua S.r.l., Bilancio di sostenibilità 2025",
    "https://comoacqua.it/wp-content/uploads/2026/04/BilancioSostenibilita2025_ComoAcqua.pdf",
    "2025",
    "utility-level: ATO-wide aggregate, not a measurement for this comune. Como Acqua serves 141 "
    "comuni by aqueduct (it counts 146 comuni in the province); the ATO had 9 further gestioni at "
    "30/05/2022. Como "
    "and Brunate are served by LeReti, not by Como Acqua, and are marked needs check.",
)

ATO["014"] = row(
    "found", "Groundwater", "low",
    "SECAM, gestore unico of ATO Sondrio, states that \"the water supply is guaranteed by a few "
    "wells in the valley floor, but above all by more than 950 springs\" [\"L'approvvigionamento "
    "idrico è garantito da alcuni pozzi sul fondovalle, ma soprattutto da oltre 950 sorgenti\"], "
    "across the whole province.",
    "SECAM S.p.A., Servizio idrico integrato",
    "https://www.secam.net/idrico",
    "undated",
    "utility-level: statement about the water SECAM distributes in its ATO, not a measurement for "
    "this comune. 0 further gestioni (SIRe Acque 2022). Springs and valley-floor wells are both "
    "Groundwater; no surface intake is reported.",
)

ATO["018"] = row(
    "found", "Groundwater", "low",
    "Pavia Acque, gestore unico of ATO Pavia, states that \"the water supply is guaranteed mainly by "
    "the groundwater aquifers, through wells 20 to 200 m deep\" and that \"in the mountainous belt "
    "of the Oltrepò the supply is also ensured by spring intakes\" [\"L'approvvigionamento idrico è "
    "garantito prevalentemente dalle falde sotterranee... la fornitura d'acqua è assicurata anche "
    "dalla captazione di sorgenti\"]. Its sources are 322 wells and 177 springs, with no surface "
    "intake, over 185 comuni.",
    "Pavia Acque S.c.a r.l., Acquedotto",
    "https://www.paviaacque.it/attivita/acquedotto",
    "undated",
    "utility-level: statement about the water Pavia Acque distributes in its ATO, not a measurement "
    "for this comune. Wells and springs are both Groundwater; the operator lists no river or lake "
    "intake. 185 comuni served of 186 in the province; 11 further gestioni existed at 30/05/2022.",
)

ATO["019"] = row(
    "found", "Groundwater", "low",
    "Padania Acque, gestore unico of ATO Cremona, states that \"the water drawn by Padania Acque "
    "comes exclusively from groundwater\" [\"L'acqua prelevata da Padania Acque proviene "
    "esclusivamente da acqua di falda (fonti sotterranee)\"], with 246 wells and 113 comuni served.",
    "Padania Acque S.p.A., Bilancio di sostenibilità 2025",
    "https://www.padania-acque.it/allegati/bilancio%20di%20sostenibilit%C3%A0%20padania%20acque%20s.p.a.%202025_260519104944.pdf",
    "2025",
    "utility-level: statement about the water Padania Acque distributes in its ATO, not a "
    "measurement for this comune. 113 comuni served, 1 further gestione at 30/05/2022. Wells only.",
)

ATO["098"] = row(
    "found", "Groundwater", "low",
    "SAL, gestore unico of ATO Lodi, reports \"100% of the water delivered in the province of Lodi "
    "coming from the groundwater aquifer\" [\"100% acqua erogata in provincia di Lodi proveniente "
    "dalla falda sotterranea\"], drawn from 180 wells up to 180 m deep, in the 60 comuni of the "
    "province.",
    "SAL - Società Acqua Lodigiana S.r.l., Report di sostenibilità 2023",
    "https://www.acqualodigiana.it/wp/wp-content/uploads/2025/01/RS2023-1.pdf",
    "2023",
    "utility-level: statement about the water SAL distributes in its ATO, not a measurement for this "
    "comune. 0 further gestioni (SIRe Acque 2022). Wells only.",
)

ATO["020"] = row(
    "needs check", "", "",
    "AqA, the gestore of ATO Mantova, lists \"69 wells and 15 potabilizzatori\" [\"Gestiamo n. 69 "
    "pozzi e n. 15 potabilizzatori\"], with no spring or surface intake, but it "
    "served 40-45 of the 64 comuni of the province (the rest was served by AIMAG until the 2026 "
    "takeover).",
    "AqA S.r.l. (Gruppo Tea), Carta dei servizi idrici",
    "https://teaspa.it/irj/go/km/docs/AQA/CLIENTI/carta-dei-servizi-idrici-aqa.pdf",
    "undated",
    "needs check: the operator's sources are wells only, but the statement covers the comuni AqA "
    "serves (40-45), and the comune-by-comune operator split inside the ATO is not documented in a "
    "source opened here. AIMAG served the remaining comuni until 1/1/2026.",
)

ATO["012"] = row(
    "needs check", "", "",
    "Alfa, gestore of ATO Varese, drew \"87% of the withdrawal from groundwater\" [\"L'87% del "
    "prelievo è avvenuto tramite acque sotterranee\"] in 2024, from 303 wells, 366 springs and 2 "
    "lake intakes (Leggiuno on Lake Maggiore, Ponte Tresa on Lake Ceresio), serving 101 comuni by "
    "aqueduct.",
    "Alfa S.r.l., Bilancio di sostenibilità 2024",
    "https://www.alfavarese.it/sites/default/files/2025-10/Bilancio-di-sostenibilita-2024-CAP3.pdf",
    "2024",
    "needs check: 87% groundwater with two active lake intakes, so the kind is not the same in every "
    "comune, and the statement covers the 101 comuni connected to Alfa's aqueduct out of 138 in the "
    "province. A per-comune split is not given.",
)

ATO["097"] = row(
    "needs check", "", "",
    "Lario Reti Holding, gestore unico of ATO Lecco, reports that \"of these 25 million m3, between "
    "12 and 13 originate from the Lake\" through the Valmadrera plant, with 83 wells and 437 springs "
    "[\"tra i 12 e i 13 hanno origine dal Lago\"], serving the 84 comuni of the province; ATS Brianza "
    "adds that the Brianteo aqueduct, fed directly from the lake, supplies 64 comuni of Lecco, Como "
    "and Monza e Brianza.",
    "Lario Reti Holding S.p.A., Acquedotto",
    "https://www.larioreti.it/servizio-idrico/ciclo-idrico-integrato/acquedotto",
    "undated",
    "needs check: about 70% of the volume is spring and well water and about 30% is lake water, but "
    "which share reaches this comune depends on whether it is on the Brianteo network, and that is "
    "not published per comune.",
)


def main():
    m = pd.read_csv(BASE / "municipalities.csv", dtype={"LAU_ID": str})
    m["POP_2021"] = pd.to_numeric(m["POP_2021"])

    # comuni whose supply is known to come from another operator than the ATO gestore
    special = {
        "015146": MILANO,
        "017029": row("found", "Groundwater", "medium",
                      "The Comune di Brescia's water observatory report states that the city aqueduct (A2A "
                      "Ciclo Idrico) \"is fed by 41 wells spread over the territory, which tap deep aquifers "
                      "(down to 200 metres)\" [\"Oggi l'acquedotto è alimentato da 41 pozzi diffusi sul "
                      "territorio, che captano acquiferi profondi\"], and that in addition to the wells the three "
                      "springs are still used: Mompiano, the most important, and the two at Cogozzo di Villa "
                      "Carcina.",
                      "Comune di Brescia, Osservatorio Acqua Bene Comune, Secondo rapporto",
                      "https://www.comune.brescia.it/s3/906/allegati/docpubbl/amb/osservatorio-acqua-bene-comune/secondo-rapporto-osservatorio-acqua-bene-comune.pdf",
                      "2019",
                      "city-level: Brescia is served by A2A Ciclo Idrico, not by Acque Bresciane; its sources are "
                      "wells and springs only, both groundwater, and no lake or river intake is named."),
        "108024": row("needs check", "", "",
                      "ATS Brianza reports that in the province of Monza e Brianza surface water is "
                      "used \"to a more limited extent\", for example in the comuni of Giussano and "
                      "Besana in Brianza, \"partly served by the Brianteo aqueduct\" [\"serviti "
                      "parzialmente dall'Acquedotto Brianteo\"], fed from Lake Como.",
                      "ATS Brianza, Relazione sui controlli delle acque potabili 2025",
                      "https://www.ats-brianza.it/images/Relazione_sui_controlli_delle_acque_potabili_anno_2025_ATS_Brianza.pdf",
                      "2025",
                      "needs check: partly lake water and partly groundwater, shares not published."),
        "108008": row("needs check", "", "",
                      "ATS Brianza reports that in the province of Monza e Brianza surface water is "
                      "used \"to a more limited extent\", for example in the comuni of Giussano and "
                      "Besana in Brianza, \"partly served by the Brianteo aqueduct\" [\"serviti "
                      "parzialmente dall'Acquedotto Brianteo\"], fed from Lake Como.",
                      "ATS Brianza, Relazione sui controlli delle acque potabili 2025",
                      "https://www.ats-brianza.it/images/Relazione_sui_controlli_delle_acque_potabili_anno_2025_ATS_Brianza.pdf",
                      "2025",
                      "needs check: partly lake water and partly groundwater, shares not published."),
        "108053": row("needs check", "", "",
                      "ATS Brianza reports that in the province of Monza e Brianza surface water is "
                      "also used through \"some intakes located in the Alzaia di Cornate d'Adda area\" "
                      "[\"alcune captazioni localizzate nell'area dell'Alzaia di Cornate d'Adda\"].",
                      "ATS Brianza, Relazione sui controlli delle acque potabili 2025",
                      "https://www.ats-brianza.it/images/Relazione_sui_controlli_delle_acque_potabili_anno_2025_ATS_Brianza.pdf",
                      "2025",
                      "needs check: the comune has surface intakes on the Adda next to its wells, "
                      "shares not published."),
        "013075": row("needs check", "", "",
                      "The comuni of Como and Brunate are served by LeReti S.p.A., not by Como Acqua "
                      "(the ATO gestore unico); LeReti's system includes 12 wells and 2 lake intakes "
                      "on Lake Como according to Como Acqua's 2026 acquisition note, but no statement "
                      "by LeReti itself was opened here.",
                      "Como Acqua S.r.l., press note on the LeReti acquisition (2026)",
                      "https://comoacqua.it/comunicati-stampa/como-acqua-lassemblea-dei-soci-approva-il-percorso-per-lacquisizione-del-ramo-idrico-di-lereti/",
                      "2026",
                      "needs check: operator is LeReti; the lake share for Como city was not verified "
                      "in a LeReti document."),
        "013032": row("needs check", "", "",
                      "The comuni of Como and Brunate are served by LeReti S.p.A., not by Como Acqua "
                      "(the ATO gestore unico); LeReti's system includes 12 wells and 2 lake intakes "
                      "on Lake Como according to Como Acqua's 2026 acquisition note, but no statement "
                      "by LeReti itself was opened here.",
                      "Como Acqua S.r.l., press note on the LeReti acquisition (2026)",
                      "https://comoacqua.it/comunicati-stampa/como-acqua-lassemblea-dei-soci-approva-il-percorso-per-lacquisizione-del-ramo-idrico-di-lereti/",
                      "2026",
                      "needs check: operator is LeReti; the lake share was not verified in a LeReti "
                      "document."),
    }

    rows = []
    for rec in m.itertuples(index=False):
        lau = rec.LAU_ID
        spec = special.get(lau) or ATO[lau[:3]]
        pop = "" if pd.isna(rec.POP_2021) else int(rec.POP_2021)
        rows.append({
            "country": "IT",
            "lau_id": lau,
            "municipality": rec.LAU_NAME,
            "population": pop,
            "current_category": "Groundwater",
            "current_value_type": "average",
            "found_category": spec["category"],
            "confidence": spec["confidence"],
            "evidence": spec["evidence"],
            "source_name": spec["source_name"],
            "source_url": spec["url"],
            "year": spec["year"],
            "status": spec["status"],
            "notes": spec["notes"],
        })

    rows.sort(key=lambda r: -int(r["population"] or 0))
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=HEADER, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
