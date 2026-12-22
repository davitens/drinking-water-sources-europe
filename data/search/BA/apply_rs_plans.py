#!/usr/bin/env python3
"""Overlay Republika Srpska rows on data/search/BA.csv from the JU Vode Srpske river-basin management plans 2017-2021.

- Sava plan, Table 58 "Мјеста захвата подземних вода у ОРС ријеке Саве Републике Српске": groundwater abstraction
  sites per municipality, with aquifer type and minimum capacity (taken from the RS water strategy). The table lists
  groundwater sites only, so a surface intake elsewhere in the municipality would not show: these rows are `low`.
- Trebišnjica plan, section on water supply of eastern Herzegovina: the source of each municipal water supply (`medium`).

    python data/search/BA/apply_rs_plans.py [path/to/sava.pdf path/to/trebisnjica.pdf]

With the PDFs given, every quote is checked against their text before writing. Idempotent.
"""
import csv
import re
import sys
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "BA.csv"
D = "http://www.voders.org/dokumentacija/"
SAVA = ("JU Vode Srpske, План управљања обласним ријечним сливом ријеке Саве Републике Српске 2017-2021, Табела 58",
        D + "%D0%9F%D0%BB%D0%B0%D0%BD%20%D1%83%D0%BF%D1%80%D0%B0%D0%B2%D1%99%D0%B0%D1%9A%D0%B0%20%D0%B2%D0%BE%D0%B4%D0%B0%D0%BC%D0%B0%20%D0%9E%D0%A0%D0%A1%20%D0%A1%D0%B0%D0%B2%D0%B5%202017-2021.pdf")
TREB = ("JU Vode Srpske, План управљања обласним ријечним сливом ријеке Требишњице Републике Српске 2017-2021",
        D + "%D0%9F%D0%BB%D0%B0%D0%BD%20%D1%83%D0%BF%D1%80%D0%B0%D0%B2%D1%99%D0%B0%D1%9A%D0%B0%20%D0%B2%D0%BE%D0%B4%D0%B0%D0%BC%D0%B0%20%D0%9E%D0%A0%D0%A1%20%D0%A2%D1%80%D0%B5%D0%B1%D0%B8%D1%88%D1%9A%D0%B8%D1%86%D0%B5%202017-2021.pdf")
G, S = "Groundwater", "Surface water"
T58 = "Table 58 lists groundwater abstraction sites only, so a surface intake would not show; hence low."
ROWS = {  # lau_id: (source, category, confidence, quote, note)
    "BA-RS-OSTRA-LUKA": (SAVA, G, "low", "Утвинац Оштра Лука Збијени 3", "Utvinac, intergranular aquifer, 3 l/s. " + T58),
    "BA-RS-LAKTASI": (SAVA, G, "low", "Лакташи Лакташи Збијени 50", "Laktaši wells, intergranular aquifer, 50 l/s. " + T58),
    "BA-RS-MRKONJIC-GRAD": (SAVA, G, "low", "Зелениковац Мркоњић град Карстно-пукотински 80 Мрча Карстно-пукотински 15 Скела 1 и 2 Карстно-пукотински 12",
                            "Karst springs Zelenikovac, Mrča and Skela (107 l/s). " + T58),
    "BA-RS-SIPOVO": (SAVA, G, "low", "Гређански Млини Шипово Карстно-пукотински 75", "Gređanski Mlini karst spring, 75 l/s. " + T58),
    "BA-RS-KNEZEVO": (SAVA, G, "low", "Цврцка Кнежево Карстно-пукотински 45", "Cvrcka karst spring, 45 l/s. " + T58),
    "BA-RS-TRNOVO-RS": (SAVA, G, "low", "Љуштра Трново Карстно-пукотински 36", "Ljuštra karst spring, 36 l/s. " + T58),
    "BA-RS-OSMACI": (SAVA, G, "low", "Студенац Осмаци Пукотински 10 Мраморак Пукотински 12", "Studenac and Mramorak (22 l/s). " + T58),
    "BA-RS-MILICI": (SAVA, G, "low", "Николина вода Милићи Карстно -пукотински 45", "Nikolina voda karst spring, 45 l/s. " + T58),
    "BA-RS-BRATUNAC": (SAVA, G, "low", "Бјеловац Братунац Збијени 42", "Bjelovac wells, intergranular aquifer, 42 l/s. " + T58),
    "BA-RS-VLASENICA": (SAVA, G, "low", "Тишћа Власеница Карстно -пукотински 400 Видовића врело Власеница Карстно -пукотински 5",
                        "Tišća and Vidovića vrelo karst springs (405 l/s). " + T58),
    "BA-RS-HAN-PIJESAK": (SAVA, G, "low", "Крељева вода Хан Пијесак Карстно -пукотински 12", "Krejeva voda karst spring, 12 l/s. " + T58),
    "BA-RS-ROGATICA": (SAVA, G, "low", "Жиличина Рогатица Карстно -пукотински 45 Сељани Карстно -пукотински 25",
                       "Žiličina and Seljani karst springs (70 l/s). " + T58),
    "BA-RS-VISEGRAD": (SAVA, G, "low", "Добрун Вишеград Карстно -пукотински 58", "Dobrun karst spring, 58 l/s. " + T58),
    "BA-RS-CAJNICE": (SAVA, G, "low", "Цицељ Чајниче Карстно -пукотински 100 Катанска врела Карстно -пукотински 60",
                      "Cicelj and Katanska vrela karst springs (160 l/s). " + T58),
    "BA-RS-RUDO": (SAVA, G, "low", "Зова Рудо Карстно -пукотински 62", "Zova karst spring, 62 l/s. " + T58),
    "BA-RS-FOCA": (SAVA, G, "low", "Лучка врела Фоча Карстно -пукотински 120",
                   "Lučka vrela karst spring, 120 l/s; the next rows (Zelinjsko polje, Sopotnik) may belong to Foča or Zvornik, both groundwater. " + T58),
    "BA-RS-ZVORNIK": (SAVA, G, "low", "Зелињско поље Зворник Збијена 50 Сопотник Карстно -пукотински 25 Ђевање Карстно -пукотински 15 Тилића Ада Збијени 90",
                      "Đevanje karst spring and Tilića Ada wells (and possibly Zelinjsko polje and Sopotnik): the municipality label sits inside this group of rows, all of them groundwater. " + T58),
    "BA-RS-UGLJEVIK": (SAVA, G, "low", "Јањари Угљевик Збијени 40", "Janjari wells, intergranular aquifer, 40 l/s. " + T58),
    "BA-RS-DERVENTA": (SAVA, G, "low", "Лупљаница Дервента Карстно -пукотински 20 Билића врело Карстно -пукотински 35 Кораће Збијени 30",
                       "Lupljanica, Bilića vrelo and Korače (85 l/s). " + T58),
    "BA-RS-SREBRENICA": (SAVA, S, "low", "Јадар Сребреница Површинске воде 100",
                         "Table 58 gives the Jadar intake (100 l/s) with aquifer type \"surface water\"; hence low."),
    "BA-RS-LJUBINJE": (TREB, G, "medium", "Љубиње користи воду са изворишта ријеке Брегаве (До)", "Source of the Bregava river (Do), a karst spring."),
    "BA-RS-BILECA": (TREB, G, "medium", "Билећа користи воде врела Око (извориште Требишњице), које је потопљено билећком акумулацијом, али се каптажа налази у врелу",
                     "Oko spring of the Trebišnjica; the intake is in the spring although the Bileća reservoir floods it."),
    "BA-RS-KALINOVIK": (TREB, G, "medium", "Калиновик кoристи воде са врела Врховине (више врела)", "Several Vrhovine springs."),
    "BA-RS-NEVESINJE": (TREB, S, "medium", "Невесиње користи воде из акумулације „Алаговац“", "Alagovac reservoir."),
    "BA-RS-ISTOCNI-MOSTAR": (TREB, G, "low", "Источни Мостар са локалног изворишта (Зијемља)",
                             "Local source at Zijemlje; the plan says just before that all built water systems of eastern Herzegovina use captured natural springs (\"Сви изграђени водоводи у Источној Херцеговини користе воду доброг квалитета из каптираних природних врела\"), though it lists Nevesinje on a reservoir, hence low."),
}


def norm(s):
    return " ".join(s.replace("\u043e", "o").split())  # the plan mixes Cyrillic and Latin "o" in one word


def pdf_text(path):
    import pypdf
    return norm(" ".join((p.extract_text() or "") for p in pypdf.PdfReader(path).pages))


if len(sys.argv) > 2:
    texts = {SAVA: pdf_text(sys.argv[1]), TREB: pdf_text(sys.argv[2])}
    bad = [lau for lau, v in ROWS.items() if norm(v[3]) not in texts[v[0]]]
    assert not bad, f"quotes not found: {bad}"
    print("all quotes found")

with open(CSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f))
h = {c: i for i, c in enumerate(rows[0])}
seen = set()
for r in rows[1:]:
    if r[h["lau_id"]] in ROWS:
        (src, url), cat, conf, quote, note = ROWS[r[h["lau_id"]]]
        r[h["found_category"]], r[h["confidence"]] = cat, conf
        r[h["evidence"]] = f'The plan states: "{quote}"'
        r[h["source_name"]], r[h["source_url"]], r[h["year"]], r[h["status"]] = src, url, "2017", "found"
        old = re.search(r"List source:.*?\)\. Entity RS\.", r[h["notes"]])  # keep the list source, drop the earlier search note
        r[h["notes"]] = note + (" " + old.group(0) if old else "")
        seen.add(r[h["lau_id"]])
assert seen == set(ROWS), set(ROWS) - seen
with open(CSV, "w", encoding="utf-8", newline="") as f:
    csv.writer(f, lineterminator="\r\n").writerows(rows)
print(f"updated {len(seen)} rows")
