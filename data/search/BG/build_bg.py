#!/usr/bin/env python3
"""Build data/search/BG.csv — main drinking-water source per Bulgarian obshtina.

Municipality list: GISCO LAU 2021 (CNTR_CODE == 'BG'), 265 units, LAU_ID + LAU_NAME + POP_2021.

Evidence tiers
--------------
1. MRRB / "Bulgarian Water and Sewerage Holding" report of 24.11.2025,
   "Състояние на водоснабдителна инфраструктура и предложения за приоритетни проекти"
   (155 pp., one chapter per WSS operator, with the operator's own list of the
   municipalities it serves and a section "Актуално състояние на водоизточниците").
2. MOEW monthly reservoir bulletin (January 2024) — which reservoir supplies which
   town/municipality.
3. EWRC (KEVR) business-plan decisions (2016) — "Справка № 2" counts of surface and
   groundwater sources per small/municipal operator.
4. Operator / municipality / ministry pages for the 15 municipalities not covered by
   the 2025 holding report (Sofia, Troyan, Berkovitsa, Petrich, Sandanski, Kresna,
   Sapareva banya and the eight Pazardzhik municipalities outside the Pazardzhik
   operator).

Every row is a supply-side statement (which water reaches the municipality) except the
EWRC source counts, which are a register of intakes (Tier B); those are marked low.
Utility-level attribution is always confidence=low and flagged in `notes`.
"""
import csv
import re
import sys

import geopandas as gpd

LAU_SHP = "data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
OUT = "data/search/BG.csv"

# ---------------------------------------------------------------- sources
HOLD = ("„Български ВиК холдинг“ ЕАД — Доклад „Състояние на водоснабдителна "
        "инфраструктура и предложения за приоритетни проекти“ (MRRB, 24.11.2025)")
HOLD_URL = ("https://nbv.government.bg/docs/drugi/dokladBGViK/"
            "2025-11-24-MRRB_doklad_aktualiziran.pdf")

MOEW = "МОСВ — Месечен бюлетин за комплексните и значими язовири, януари 2024"
MOEW_URL = ("https://moew.government.bg/static/media/ups/tiny/Monthly%20Bulletiin/"
            "05012024_Bulletin.pdf")

DKER = "КЕВР (EWRC) — решение по бизнес план, Справка № 2 (водоизточници)"


def dker(n):
    return "https://dker.bg/files/DOWNLOAD/res_bp-%s_16.pdf" % n


# ---------------------------------------------------------------- operator blocks
# key -> dict(muns=[...], cat, status, conf, ev, src, url, year, note)
OPS = {}


def op(key, muns, cat, conf, ev, note, status="found",
       src=HOLD, url=HOLD_URL, year=2025):
    OPS[key] = dict(muns=muns, cat=cat, status=status, conf=conf, ev=ev,
                    src=src, url=url, year=year, note=note)


op("blg",
   ["Благоевград", "Симитли", "Разлог", "Банско", "Белица", "Якоруда",
    "Гоце Делчев", "Хаджидимово", "Сатовча", "Гърмен", "Струмяни"],
   None, "low",
   "ВиК Благоевград обслужва 11 общини с 148 водоизточника (основни и резервни) и "
   "4 ПСПВ (Благоевград, Гоце Делчев, Сатовча, Кочан); „Почти всички водоизточници "
   "имат сезонни колебания в дебитите… Изключение прави само водоизточникът за гр. "
   "Разлог, който е подземен.“",
   "Utility-level only: the report gives the operator's totals and four drinking-water "
   "treatment plants but no per-municipality split. Surface schemes: яз. Якоруда, "
   "деривация „Доспат“ (Satovcha), водохващане „Вапата“ (Semkovo, Razlog mun.).",
   status="needs check")

op("burgas",
   ["Айтос", "Бургас", "Камено", "Карнобат", "Малко Търново", "Несебър", "Поморие",
    "Приморско", "Руен", "Созопол", "Средец", "Сунгурларе", "Царево"],
   None, "low",
   "ВиК Бургас: 257 подземни водоизточника (94 тръбни и шахтови кладенци, 163 каптажа "
   "и дренажа); „Общият брой на населените места, които се водоснабдяват от подземни "
   "(местни) водоизточници са 153… 34 населени места със смесено (от язовири и "
   "подземни водоизточници) водоснабдяване.“ Четири язовира: Камчия, Ясна поляна, "
   "Ахелой, Порой.",
   "Utility-level: 4 reservoirs vs 257 groundwater intakes, but the towns on reservoir "
   "water hold most of the population. Municipality names come from the operator's own "
   "territory statement (13 общини).")

op("varna",
   ["Варна", "Аврен", "Аксаково", "Белослав", "Бяла@VAR", "Ветрино", "Вълчи дол",
    "Девня", "Дългопол", "Долни чифлик", "Провадия", "Суворово"],
   "Groundwater", "medium",
   "„ВиК – Варна“ ООД „не стопанисва и не експлоатира повърхностни водоизточници за "
   "питейно-битово водоснабдяване“; експлоатира 321 водовземни съоръжения за подземни "
   "води (228 каптажа и дренажа, 92 сондажни/тръбни/шахтови кладенци).",
   "Utility-level. The operator holds a permit for яз. Камчия (owned by ВиК Бургас) and "
   "tops up from „Девненски извори“; that imported surface water is why Варна itself is "
   "typed Mixed.")

op("vidin",
   ["Видин", "Белоградчик", "Бойница", "Брегово", "Грамада", "Димово", "Кула",
    "Макреш", "Ново село", "Ружинци", "Чупрене"],
   "Groundwater", "medium",
   "„ВиК — Видин“ ЕООД „експлоатира общо 60 бр. водоизточници, от които 4 бр. "
   "повърхностни и 56 бр. подземни… Дружеството не експлоатира язовири за питейно-"
   "битово водоснабдяване.“",
   "Utility-level: operator serves the whole Видин oblast (11 общини). 4 of 60 sources "
   "are surface; no municipality-level split.")

op("vratsa",
   ["Борован", "Бяла Слатина", "Враца", "Козлодуй", "Криводол", "Мездра", "Мизия",
    "Оряхово", "Роман", "Хайредин"],
   "Groundwater", "medium",
   "ВиК Враца обслужва 10 общини с 206 водоизточника и не експлоатира ПСПВ; "
   "допълнително водоснабдяване за Враца и Мездра се предвижда от каптиран извор "
   "„Черна“, с. Лютаджик.",
   "Utility-level. Vratsa, Mezdra and Krivodol also receive water from яз. „Среченска "
   "бара“ (MOEW), so those three are typed Mixed below.")

op("gabrovo",
   ["Габрово", "Дряново", "Трявна", "Севлиево"],
   None, "low",
   "За община Габрово „основен водоизточник за гр. Габрово е яз. „Христо Смирненски“… "
   "Другите два водоизточника за гр. Габрово са речни водохващания“; Севлиево — „5 бр. "
   "речни водохващания“; Дряново — „водоснабдяването на гр. Дряново… се осъществява от "
   "яз. „Йовковци““.",
   "Four municipalities, each named with its own source in the operator chapter.")

op("dobrich",
   ["Добрич", "Балчик", "Генерал Тошево", "Добрич-селска", "Каварна", "Крушари",
    "Тервел", "Шабла"],
   "Groundwater", "high",
   "„ВиК – Добрич“ АД „експлоатира общо 315 бр. подземни водоизточници, от които 135 "
   "бр. основни и 180 бр. резервни“ — no surface source is listed for the whole Добрич "
   "oblast.",
   "Utility-level, but the register contains only groundwater, so the category holds for "
   "all eight municipalities.")

op("isperih",
   ["Исперих", "Самуил"],
   "Groundwater", "high",
   "„ВиК“ ООД гр. Исперих „не експлоатира повърхностни водоизточници“; подземните "
   "водоизточници са каптирани извори, тръбни и шахтови кладенци (35 бр.).",
   "Two municipalities (Исперих, Самуил), one operator, groundwater only.")

op("kardzhali",
   ["Кърджали", "Ардино", "Черноочене", "Джебел", "Кирково", "Крумовград",
    "Момчилград"],
   "Groundwater", "medium",
   "ВиК Кърджали „експлоатира 2 бр. повърхностни водоизточници – яз. „Боровица“ и "
   "речно водохващане“ срещу 195 водоизточника общо; останалите са подземни.",
   "Utility-level for the 7 municipalities. яз. Боровица supplies Кърджали and "
   "Момчилград (MOEW: „гр. Кърджали, Момчилград и 47 бр. населени места в общини "
   "Кърджали, Момчилград и Черноочене“).")

op("kyustendil",
   ["Кюстендил", "Бобов дол", "Бобошево", "Дупница", "Кочериново", "Невестино",
    "Рила", "Трекляно"],
   "Groundwater", "medium",
   "„Кюстендилска вода“ ЕООД „експлоатира 191 броя водоизточници… Повърхностни "
   "водоизточници – 13 бр.“; останалите са каптажи, дренажи и кладенци.",
   "Utility-level for 8 municipalities (Сапарева баня is a separate operator). "
   "Повърхностните са речни водохващания от алпийски тип; Кюстендил има ПСПВ Жиленци.")

op("lovech",
   ["Ловеч", "Априлци", "Летница", "Луковит", "Тетевен", "Угърчин", "Ябланица"],
   "Groundwater", "medium",
   "„ВиК“ АД Ловеч „експлоатира общо 247 бр. водоизточници… повърхностни 5 бр.: 4 бр. "
   "за питейно-битово водоснабдяване… подземни водоизточници 242 бр. – 184 бр. "
   "каптирани извори, 18 бр. дренажи, 36 бр. шахтови кладенци и 4 бр. тръбни кладенци“.",
   "Utility-level for 7 municipalities (Троян is served by ВиК „Стенето“). Sources are "
   "mostly karst springs.")

op("montana",
   ["Монтана", "Брусарци", "Лом", "Медковец", "Якимово", "Вълчедръм", "Бойчиновци",
    "Чипровци", "Георги Дамяново", "Вършец"],
   "Groundwater", "medium",
   "ВиК Монтана: 226 водоизточника, от които 1 язовир („Среченска бара“) и 155 каптажа "
   "и дренажа; „приоритетно… подмяна на двата довеждащи водопровода от хидровъзел "
   "„Среченска бара“, които са единственото водоснабдяване за Монтана и прилежащите "
   "села“.",
   "Utility-level for 10 municipalities (Берковица is a separate operator). No "
   "per-municipality split.")

op("pazardzhik",
   ["Пазарджик", "Септември", "Лесичово", "Белово"],
   "Groundwater", "high",
   "„На територията на „Водоснабдяване и Канализационни услуги“ ЕООД, гр. Пазарджик, "
   "водоизточници се експлоатират предимно подземни водоизточници, няма язовири за "
   "питейно-битово водоснабдяване“; след присъединяването на община Белово делът на "
   "помпажната вода е около 92%.",
   "4 of the 12 Пазарджик municipalities (the operator's own territory statement).")

op("pernik",
   ["Перник", "Радомир", "Брезник", "Трън", "Земен", "Ковачевци"],
   "Groundwater", "medium",
   "ВиК Перник: 145 водоизточника — извори, дренажи, каптажи и шахтови кладенци, "
   "изброени по общини; двете ПСПВ (Перник и с. Рударци) обработват водата за гр. "
   "Перник.",
   "Utility-level. The per-municipality source lists in the chapter are all springs and "
   "drains; only Перник has treatment plants, and яз. Студена supplies the town (MOEW).")

op("pleven",
   ["Плевен", "Долна Митрополия", "Долни Дъбник", "Искър", "Червен бряг", "Гулянци",
    "Никопол", "Левски", "Пордим", "Белене", "Кнежа"],
   "Groundwater", "high",
   "„Територията на ВиК ЕООД – Плевен се водоснабдява изцяло от подземни води – 460 бр. "
   "водоизточници (шахтови кладенци, тръбни кладенци, дренажи и каптирани извори) с "
   "изключение на водоснабдителна група „Плевен“… където се подават води и от група "
   "водоизточници „Черни Осъм““.",
   "11 municipalities, the operator's whole territory. Only Плевен municipality is "
   "mixed (see its own row).")

op("plovdiv",
   ["Пловдив", "Родопи", "Марица", "Карлово", "Хисаря", "Садово", "Първомай",
    "Асеновград", "Брезово", "Раковски", "Съединение", "Калояново", "Лъки", "Куклен",
    "Сопот", "Кричим", "Перущица", "Стамболийски"],
   None, "low",
   "ВиК Пловдив използва „повече от 500 (петстотин) водоизточника в т. ч. повърхностни "
   "– речни водохващания (РВ) и каптирани извори (КИ), както и подземни – тръбни "
   "кладенци (ТК) и шахтови кладенци (ШК), сондажни кладенци и хоризонтални дренажи“; "
   "„Дружеството не експлоатира язовири за питейно водоснабдяване“.",
   "The register is named but the ground/surface share per municipality is not "
   "published. 18 municipalities, 5 small ПСПВ (Храбрино, Граф Игнатиево, Буково, "
   "Лъки, Косово).", status="needs check")

op("razgrad",
   ["Разград", "Лозница", "Цар Калоян", "Кубрат", "Завет"],
   "Groundwater", "medium",
   "„Водоснабдяване – Дунав“ ЕООД: 105 водоизточника; „всички плитки водоизточници "
   "(каптирани извори, дренажи и шахтови кладенци)“; резервни са „дълбоки сондажи (ДС) "
   "и водоснабдителна система „Дунав““.",
   "Utility-level for 5 municipalities. The Danube system is a surface backup, not the "
   "main supply.")

op("silistra",
   ["Силистра", "Тутракан", "Дулово", "Главиница", "Алфатар", "Ситово", "Кайнарджа"],
   "Groundwater", "high",
   "ВиК Силистра „експлоатира относително малък брой водоизточници… Това основно се "
   "дължи на близостта с терасата на река Дунав“; 81 водоизточника — тръбни и шахтови "
   "кладенци, дренажи и каптажи.",
   "7 municipalities, the whole Силистра oblast.")

op("sliven",
   ["Сливен", "Нова Загора", "Котел", "Твърдица"],
   "Groundwater", "medium",
   "„Най-големият водоизточник… е яз. „Асеновец“. Той е един от 5-те използвани "
   "повърхностни водоизточника, които осигуряват вода за гр. Сливен. Останалите "
   "населени места в обособената територия се захранват от подземни водоизточници – "
   "кладенци, дренажи, каптажи и естествени извори.“",
   "4 municipalities; only Сливен town is on reservoir water.")

op("smolyan",
   ["Смолян", "Баните", "Борино", "Девин", "Доспат", "Златоград", "Мадан", "Неделино",
    "Рудозем", "Чепеларе"],
   "Groundwater", "high",
   "ВиК Смолян експлоатира 436 водоизточника: „405 бр. каптирани извори, 19 бр. речни "
   "водохващания, 11 бр. шахтови кладенци, 1 бр. дренаж, 1 бр. язовир… (язовир "
   "„Пловдивци“)“.",
   "10 municipalities. 93% of intakes are captured springs, so groundwater wins the "
   "majority rule.")

op("sofiaobl",
   ["Антон", "Божурище", "Ботевград", "Годеч", "Горна Малина", "Драгоман",
    "Долна баня", "Елин Пелин", "Етрополе", "Златица", "Ихтиман", "Копривщица",
    "Костенец", "Костинброд", "Мирково", "Правец", "Пирдоп", "Самоков", "Своге",
    "Сливница", "Чавдар", "Челопеч"],
   None, "low",
   "ВиК София (Софийска област) „използва повече от 600 (шестстотин) водоизточника в "
   "т. ч. повърхностни — речни водохващания (РВ) и каптирани извори (КИ), както и "
   "подземни — тръбни кладенци (ТК) и шахтови кладенци (ШК). Дружеството не "
   "експлоатира язовири за питейно водоснабдяване.“",
   "22 municipalities, mixed register, no per-municipality split. Столична община is "
   "served by Софийска вода and has its own row.", status="needs check")

op("stara",
   ["Стара Загора", "Братя Даскалови", "Гълъбово", "Гурково", "Казанлък", "Мъглиж",
    "Николаево", "Опан", "Павел баня", "Раднево", "Чирпан"],
   "Groundwater", "high",
   "„ВиК ЕООД – Стара Загора експлоатира само подземни водоизточници – 453 бр. "
   "водоизточника… Дренажи – 133 бр., Каптажи – 43 бр., Шахтови кладенци – 116 бр., "
   "Тръбни кладенци – 159 бр., Речно водохващане – 2 бр.“",
   "11 municipalities (the Стара Загора oblast). Only two river intakes in the whole "
   "register.")

op("targovishte",
   ["Търговище", "Антоново", "Омуртаг", "Опака", "Попово"],
   "Groundwater", "medium",
   "„Дружеството не стопанисва повърхностни водоизточници“; „Делът на водните "
   "количества, доставяни от двата повърхностни водоизточника: яз. „Тича“ и яз. "
   "„Ястребино“, е по-голям от този на добивана вода от подземни водоизточници“.",
   "5 municipalities. The operator buys reservoir water for the towns, so three of them "
   "are typed Surface water below.")

op("haskovo",
   ["Хасково", "Димитровград", "Харманли", "Ивайловград", "Любимец", "Маджарово",
    "Минерални бани", "Симеоновград", "Стамболово", "Свиленград", "Тополовград"],
   "Groundwater", "high",
   "„ВиК ЕООД, гр. Хасково, експлоатира само подземни водоизточници – общо 453 бр., от "
   "които 418 бр. кладенци и 35 бр. каптажи и дренажи.“",
   "11 municipalities, whole Хасково oblast.")

op("shumen",
   ["Шумен", "Велики Преслав", "Венец", "Върбица", "Хитрино", "Каолиново", "Каспичан",
    "Никола Козлево", "Нови пазар", "Смядово"],
   "Groundwater", "medium",
   "ВиК Шумен: повърхностен водоизточник е само яз. Тича („за питейно-битово "
   "водоснабдяване… на гр. Шумен, с. Дибич, с. Белокопитово и с. П. Волов общ. Шумен, "
   "гр. Велики Преслав“), а подземните са 242 бр. (38 сондажни, 46 шахтови кладенци, "
   "9 дренажа, 149 каптажа и естествени извори).",
   "10 municipalities. Only Шумен and Велики Преслав are on reservoir water.")

op("yambol",
   ["Ямбол", "Болярово", "Елхово", "Стралджа", "Тунджа"],
   "Groundwater", "high",
   "„Водоснабдяването на всички населени места, обслужвани от ВиК ЕООД, гр. Ямбол, "
   "става от подземни водоизточници“ (211 водоизточника).",
   "5 municipalities, whole Ямбол oblast.")

op("vt",
   ["Велико Търново", "Горна Оряховица", "Елена", "Златарица", "Лясковец", "Павликени",
    "Полски Тръмбеш", "Стражица", "Сухиндол", "Свищов"],
   "Groundwater", "medium",
   "„ВиК Йовковци“ ООД „експлоатира общо 392 бр. водоизточници, от които 1 повърхностен "
   "– язовир „Йовковци“ и 391 бр. подземни водоизточници“.",
   "10 municipalities (Великотърновска област). яз. Йовковци supplies eight of them "
   "(MOEW), so those rows are typed Surface water.")

op("ruse",
   ["Русе", "Борово", "Бяла@RSE", "Ветово", "Две могили", "Иваново", "Сливо поле",
    "Ценово"],
   "Groundwater", "high",
   "„ВиК ООД − гр. Русе експлоатира 220 бр. водоизточници… Най-голям дял… се формира от "
   "шахтовите кладенци: най-вече тип „Раней“… 49.7 %… тръбните кладенци… 27.7 % и на "
   "дренажите и каптажите – 22.6 %.“",
   "8 municipalities. 100% of the register is groundwater, including bank-filtration "
   "(Ranney) wells next to the Danube.")

# ---------------------------------------------------------------- municipality overrides
# (category, status, confidence, evidence, source, url, year, note)
OV = {}


def ov(name, cat, status, conf, ev, src, url, year, note):
    OV[name] = dict(cat=cat, status=status, conf=conf, ev=ev, src=src, url=url,
                    year=year, note=note)


ov("Варна", "Mixed", "found", "medium",
   "ВиК Варна „не стопанисва и не експлоатира повърхностни водоизточници“, но има "
   "разрешително за водовземане от яз. „Камчия“ (стопанисван от ВиК Бургас) и „е в "
   "състояние частично да компенсира налаганото ограничение с подаване на допълнителни "
   "количества от „Девненски извори““.",
   HOLD, HOLD_URL, 2025,
   "Town water = Kamchia reservoir (surface) + Devnya springs (groundwater) + 321 local "
   "groundwater intakes; no published split. Utility-level.")

ov("Девня", "Groundwater", "found", "low",
   "Девненските извори („водоснабдителна група „Девненски извори““) са местни извори, "
   "част от 321-те подземни водовземни съоръжения на ВиК Варна; градът е в обхвата на "
   "деривация „Китка–Варна“.",
   HOLD, HOLD_URL, 2025,
   "Utility-level: the chapter does not separate Devnya town from the group. Kamchia "
   "water also passes through the Kitka derivation.")

ov("Бургас", "Surface water", "found", "high",
   "МОСВ: яз. „Камчия“ „се използва за питейно-битово водоснабдяване на гр. Бургас и "
   "населени места от общините Сунгурларе, Карнобат, Айтос, Камено и Бургас“; "
   "разрешени 3,500 млн. м3 за гр. Бургас (януари 2024).",
   MOEW, MOEW_URL, 2024,
   "Four reservoirs serve the operator (Камчия, Ясна поляна, Ахелой, Порой); the city "
   "itself is on Камчия.")

ov("Несебър", "Surface water", "found", "medium",
   "МОСВ: яз. „Камчия“ се използва и за „група „Камчийски пясъци““ — курортната група "
   "на община Несебър.",
   MOEW, MOEW_URL, 2024,
   "Reservoir water for the coastal group; inland villages of the municipality are on "
   "local groundwater. Group-level attribution.")

for m in ["Поморие", "Созопол", "Приморско", "Царево"]:
    ov(m, "Surface water", "found", "medium",
       "МОСВ: яз. „Ясна поляна“ — „0,900 млн. м3 за питейно-битово водоснабдяване на "
       "гр. Бургас и населени места и курорти от Южното Черноморско крайбрежие и от "
       "Бургаска област“.",
       MOEW, MOEW_URL, 2024,
       "South Black Sea coast resort group served from Ясна поляна; the villages inland "
       "use local groundwater. Group-level attribution.")

for m in ["Айтос", "Камено", "Карнобат", "Сунгурларе"]:
    ov(m, "Mixed", "found", "low",
       "МОСВ: яз. „Камчия“ supplies „населени места от общините Сунгурларе, Карнобат, "
       "Айтос, Камено и Бургас“, while ВиК Бургас lists 257 groundwater intakes and 34 "
       "settlements with mixed (reservoir + groundwater) supply.",
       MOEW, MOEW_URL, 2024,
       "Municipality-level: reservoir water for part of the settlements, groundwater for "
       "the rest; no share published.")

for m in ["Средец", "Руен", "Малко Търново"]:
    ov(m, "Groundwater", "found", "medium",
       "ВиК Бургас: 257 подземни водоизточника (94 кладенци, 163 каптажа и дренажа); "
       "„Месните водоизточници водоснабдяват предимно малките населени места.“ No "
       "reservoir is listed for this municipality.",
       HOLD, HOLD_URL, 2025,
       "Utility-level inference from the operator's reservoir list, which names only "
       "Бургас, Сунгурларе, Карнобат, Айтос, Камено and the coast.")

ov("Якоруда", "Surface water", "found", "high",
   "„Дружеството оперира само 1 язовир за питейно-битово водоснабдяване на гр. "
   "Якоруда. Той представлява естествено високопланинско езеро с изградена язовирна "
   "стена. Водоизточникът е със снежно подхранване.“",
   HOLD, HOLD_URL, 2025, "Single reservoir, single town.")

ov("Сатовча", "Surface water", "found", "medium",
   "ВиК Благоевград плаща водовземане „от събирателна деривация „Доспат“ за населени "
   "места в община Сатовча“ (БД Западнобеломорски район); има ПСПВ Сатовча и ПСПВ "
   "Кочан.",
   HOLD, HOLD_URL, 2025,
   "Water is diverted from the Доспат reservoir system into the Сатовча and Кочан "
   "treatment plants.")

ov("Разлог", "Groundwater", "found", "high",
   "„Почти всички водоизточници имат сезонни колебания в дебитите… Изключение прави "
   "само водоизточникът за гр. Разлог, който е подземен.“",
   HOLD, HOLD_URL, 2025,
   "The only explicitly groundwater-fed town of the Blagoevgrad operator; Semkovo in the "
   "same municipality is fed from водохващане „Вапата“.")

for m in ["Враца", "Мездра", "Криводол"]:
    ov(m, "Mixed", "found", "low",
       "МОСВ: яз. „Среченска бара“ се използва за питейно-битово водоснабдяване на 33 "
       "населени места, „от които 5 града – Враца, Монтана, Мездра, Берковица и "
       "Вършец“; разрешени 1,200 млн. м3 „за питейно-битово водоснабдяване на общините "
       "Враца, Мездра и Криводол“.",
       MOEW, MOEW_URL, 2024,
       "Reservoir water plus the operator's 206 local springs/drains; ВиК Враца operates "
       "no treatment plant, so the reservoir share is partial. Utility-level.")

ov("Монтана", "Surface water", "found", "high",
   "МОСВ: яз. „Среченска бара“ — 0,950 млн. м3 „за питейно-битово водоснабдяване на "
   "общините Монтана, Берковица и Вършец“; ВиК Монтана: „двата довеждащи водопровода "
   "от хидровъзел „Среченска бара“… са единственото водоснабдяване за Монтана и "
   "прилежащите села“.",
   MOEW, MOEW_URL, 2024,
   "The operator also has 155 springs/drains for villages, but the town and its villages "
   "depend on the reservoir.")

ov("Вършец", "Surface water", "found", "high",
   "МОСВ: яз. „Среченска бара“ — 0,950 млн. м3 „за питейно-битово водоснабдяване на "
   "общините Монтана, Берковица и Вършец“.",
   MOEW, MOEW_URL, 2024, "Reservoir-fed municipality; local springs exist as backup.")

ov("Сливен", "Surface water", "found", "high",
   "„Най-големият водоизточник осигуряващ вода за обособената територия е яз. "
   "„Асеновец“. Той е един от 5-те използвани повърхностни водоизточника, които "
   "осигуряват вода за гр. Сливен… Общия обем на язовира е 28,2 млн. м3.“",
   HOLD, HOLD_URL, 2025,
   "MOEW confirms яз. Асеновец „за питейно-битово водоснабдяване на гр. Сливен“.")

ov("Кърджали", "Surface water", "found", "high",
   "МОСВ: яз. „Боровица“ — „питейно-битово водоснабдяване на гр. Кърджали, Момчилград "
   "и 47 бр. населени места в общини Кърджали, Момчилград и Черноочене“.",
   MOEW, MOEW_URL, 2024,
   "Кърджали has two surface intakes (яз. Боровица and a river intake) out of 195 "
   "sources; the town is on the reservoir.")

ov("Момчилград", "Surface water", "found", "high",
   "МОСВ: яз. „Боровица“ — „питейно-битово водоснабдяване на гр. Кърджали, Момчилград "
   "и 47 бр. населени места в общини Кърджали, Момчилград и Черноочене“.",
   MOEW, MOEW_URL, 2024, "Town on the reservoir; villages mostly on springs.")

ov("Черноочене", "Mixed", "found", "low",
   "МОСВ: яз. „Боровица“ supplies 47 settlements across общини Кърджали, Момчилград and "
   "Черноочене; the rest of the municipality is on local springs and drains.",
   MOEW, MOEW_URL, 2024,
   "Share of reservoir water inside the municipality not published.")

ov("Кюстендил", "Surface water", "found", "medium",
   "ВиК: „За община Кюстендил е планирано… „Реконструкция на речни водохващания и "
   "довеждащи водопроводи до ПСПВ с. Жиленци“ – 6 броя“; 13 от 191 водоизточника са "
   "повърхностни, „речни от алпийски тип“.",
   HOLD, HOLD_URL, 2025,
   "Springs and wells also feed the town; classification rests on the six river intakes "
   "and the Жиленци plant.")

ov("Дупница", "Surface water", "found", "medium",
   "МОСВ: яз. „Дяково“ — „0,415 млн. м3 за „ВиК ЕООД“, гр. Дупница за питейно-битово "
   "водоснабдяване на гр. Дупница и прилежащите селища“, plus яз. „Карагьол“/„Калин“ in "
   "summer.",
   MOEW, MOEW_URL, 2024,
   "Dupnitsa joined the Kyustendil operator on 01.08.2024 (its own 2016 register had 8 "
   "surface of 18 sources).")

ov("Бобов дол", "Surface water", "found", "medium",
   "МОСВ: яз. „Дяково“ — „0,080 млн. м3 за „Кюстендилска вода“ ЕООД за питейно-битово "
   "водоснабдяване на водоснабдителна група „Бобов дол““; „Помпажното водоподаване от "
   "яз. „Дяково“ към момента е основно за гр. Бобов дол и прилежащите му села“.",
   MOEW, MOEW_URL, 2024, "Town and its villages on the reservoir.")

for m in ["Рила", "Кочериново", "Бобошево"]:
    ov(m, "Surface water", "found", "medium",
       "ВиК: „За община Рила, Кочериново и Бобошево е предвидено изпълнението на обект "
       "„Реконструкция на довеждащи водопроводи от открити речни водохващания "
       "„Елешница“, „Джамбевска“ и изтичалото на ВЕЦ „Каменица““. The municipality's "
       "supply is open river intakes.",
       HOLD, HOLD_URL, 2025,
       "River intakes (surface) are the named sources; small springs exist as backup.")

for m in ["Невестино", "Трекляно"]:
    ov(m, "Groundwater", "found", "low",
       "ВиК: 13 of 191 sources are surface and all of them are listed for Кюстендил, "
       "Рила, Кочериново and Бобошево; the chapter names spring captures and drains for "
       "the remaining municipalities.",
       HOLD, HOLD_URL, 2025,
       "Inference from the operator's source list; no explicit statement for this "
       "municipality.")

ov("Ловеч", "Mixed", "found", "medium",
   "ВиК Ловеч: 247 водоизточника, от които 4 повърхностни за питейни нужди; "
   "водоснабдителна група „Черни Осъм“ „се добива от карстов извор „Стенето“ и две "
   "речни водохващания (на реките Краевица и Черни Осъм)“ и захранва Ловеч с 13 населени "
   "места.",
   HOLD, HOLD_URL, 2025,
   "Town water is the Cherni Osam group (one karst spring + two river intakes); "
   "villages are on local karst springs.")

for m in ["Априлци", "Летница", "Луковит", "Тетевен", "Угърчин", "Ябланица"]:
    ov(m, "Groundwater", "found", "medium",
       "ВиК Ловеч: 242 от 247 водоизточника са подземни — „184 бр. каптирани извори, 18 "
       "бр. дренажи, 36 бр. шахтови кладенци и 4 бр. тръбни кладенци“; „Голямата част "
       "от местните водоизточници са каптажи, които улавят карстови води“.",
       HOLD, HOLD_URL, 2025,
       "Utility-level; the four drinking-water surface intakes serve Ловеч/Троян.")

ov("Плевен", "Mixed", "found", "medium",
   "ВиК Плевен: територията „се водоснабдява изцяло от подземни води… с изключение на "
   "водоснабдителна група „Плевен“… в която се подават води и от група водоизточници "
   "„Черни Осъм““ — карстов извор „Стенето“ и две речни водохващания.",
   HOLD, HOLD_URL, 2025,
   "Pleven is the only municipality of the operator with a surface component; share not "
   "published.")

ov("Перник", "Surface water", "found", "high",
   "МОСВ: яз. „Студена“ — „1,700 млн. м3 за питейно-битово водоснабдяване на гр. Перник "
   "и населени места в района“; ВиК Перник operates ПСПВ-Перник and ПСПВ-Рударци.",
   MOEW, MOEW_URL, 2024,
   "Town on the reservoir; the surrounding villages of the municipality are on springs "
   "and drains.")

ov("Габрово", "Surface water", "found", "high",
   "„Основен водоизточник за гр. Габрово е яз. „Христо Смирненски“, с общ завирен обем "
   "от 27.7 млн. м3. Другите два водоизточника за гр. Габрово са речни водохващания… "
   "Голяма част от селата в Община Габрово са свързани чрез довеждащи водопроводи към "
   "вътрешната водопроводна мрежа на гр. Габрово, респективно са захранени от яз. "
   "„Христо Смирненски““.",
   HOLD, HOLD_URL, 2025, "Reservoir + river intakes.")

ov("Севлиево", "Surface water", "found", "high",
   "„Община Севлиево… основни водоизточници за водоснабдяване на гр. Севлиево и на "
   "голяма част от селата в общината са 5 бр. речни водохващания. Подаваните водни "
   "количества след ПСПВ „Стоките“…“.",
   HOLD, HOLD_URL, 2025, "Five river intakes with a treatment plant.")

ov("Дряново", "Surface water", "found", "high",
   "„Община Дряново – водоснабдяването на гр. Дряново, както и за голяма част от "
   "селата в общината се осъществява от яз. „Йовковци“.“",
   HOLD, HOLD_URL, 2025,
   "MOEW lists Дряново among the municipalities supplied from яз. Йовковци.")

ov("Трявна", "Mixed", "found", "medium",
   "„Община Трявна – основните водоизточници… са отново речни водохващания и каптирани "
   "извори на територията на община Трявна“; допълнително — ПС „Мъглижки извори“.",
   HOLD, HOLD_URL, 2025, "River intakes and springs together; no share published.")

ov("Търговище", "Surface water", "found", "medium",
   "ВиК Търговище: „Делът на водните количества, доставяни от двата повърхностни "
   "водоизточника: яз. „Тича“ и яз. „Ястребино“, е по-голям от този на добивана вода от "
   "подземни водоизточници“; МОСВ: яз. Тича — „0,700 млн. м3 за питейно-битово "
   "водоснабдяване на гр. Търговище“.",
   HOLD, HOLD_URL, 2025,
   "Surface share >50% for the operator, and the town is named as a Ticha user.")

ov("Омуртаг", "Surface water", "found", "medium",
   "ВиК: „яз. „Тича“, от който се водоснабдяват общинските центрове Търговище, Омуртаг и "
   "Антоново“.",
   HOLD, HOLD_URL, 2025,
   "Town on Ticha; the operator also reports falling yields of the local springs in the "
   "municipality.")

ov("Антоново", "Surface water", "found", "medium",
   "ВиК: яз. „Тича“ водоснабдява общинските центрове Търговище, Омуртаг и Антоново; "
   "МОСВ: яз. „Ястребино“ — „0,040–0,081 млн. м3… за питейно-битово водоснабдяване на "
   "гр. Антоново“.",
   MOEW, MOEW_URL, 2024, "Reservoir-fed town.")

ov("Попово", "Mixed", "found", "low",
   "ВиК Търговище купува „условно чиста вода от повърхности водоизточници“ за „гр. "
   "Попово, кв. Невски, с. Еленово, с. Тръстика, с. Дриново, с. Ломци“, а останалите "
   "населени места ползват подземни води.",
   HOLD, HOLD_URL, 2025,
   "Part of the town's water is bought surface water; share not published.")

ov("Опака", "Groundwater", "found", "low",
   "ВиК Търговище: the operator's own sources are all groundwater (карстов извор "
   "„Кипилово“ and local intakes); surface water is bought for Търговище, Омуртаг, "
   "Антоново and part of Попово only.",
   HOLD, HOLD_URL, 2025,
       "Inference from the named surface-water customers; no explicit statement for Опака.")

ov("Шумен", "Surface water", "found", "high",
   "ВиК Шумен: яз. Тича „за питейно-битово водоснабдяване в обл. Шумен на гр. Шумен, с. "
   "Дибич, с. Белокопитово и с. П. Волов общ. Шумен“; МОСВ: „2,400 млн. м3 за "
   "питейно-битово водоснабдяване на градовете Шумен и Велики Преслав“.",
   MOEW, MOEW_URL, 2024, "Town and its villages on the reservoir.")

ov("Велики Преслав", "Surface water", "found", "high",
   "ВиК Шумен: яз. Тича — „гр. Велики Преслав“; МОСВ: 2,400 млн. м3 „за питейно-битово "
   "водоснабдяване на градовете Шумен и Велики Преслав“.",
   MOEW, MOEW_URL, 2024, "Reservoir-fed town; the operator has ПСПВ Велики Преслав.")

# Veliko Tarnovo oblast: Yovkovtsi
for m in ["Велико Търново", "Горна Оряховица", "Лясковец"]:
    ov(m, "Surface water", "found", "high",
       "МОСВ: яз. „Йовковци“ — „питейно-битово водоснабдяване на гр. Велико Търново и "
       "населени места в общините В. Търново, Горна Оряховица, Лясковец, Златарица, "
       "Елена, Стражица, Полски Тръмбеш и Дряново – до 47,3 млн. м3/годишно“.",
       MOEW, MOEW_URL, 2024,
       "Named as a Yovkovtsi user; local groundwater exists as backup.")

for m in ["Златарица", "Елена", "Стражица", "Полски Тръмбеш"]:
    ov(m, "Surface water", "found", "medium",
       "МОСВ: яз. „Йовковци“ supplies „населени места в общините В. Търново, Горна "
       "Оряховица, Лясковец, Златарица, Елена, Стражица, Полски Тръмбеш и Дряново“; the "
       "operator's other 391 sources are groundwater for the remaining villages.",
       MOEW, MOEW_URL, 2024,
       "Municipality-level: reservoir water for part of the settlements. No share "
       "published.")

for m in ["Павликени", "Сухиндол"]:
    ov(m, "Groundwater", "found", "medium",
       "ВиК Йовковци: „Най-много водоизточници с регистрирани намаления на дебитите са "
       "на територията на Община Павликени“ — local springs and wells; the single surface "
       "source in the operator's register is яз. Йовковци, which does not supply these "
       "municipalities.",
       HOLD, HOLD_URL, 2025,
       "Utility-level: 391 of 392 sources are groundwater; villages here are on them.")

ov("Свищов", "Groundwater", "found", "medium",
   "„ВиК – Свищов“ ЕАД: 46 водоизточника, „в т.ч. повърхностни водоизточници бр. 0“, "
   "„подземни водоизточници бр. 46“ (Справка № 2).",
   DKER, dker(37), 2016,
   "Municipal operator (2016 business plan, the newest public register of its sources). "
   "ВиК Йовковци now also serves villages in the municipality.")

ov("Русе", "Groundwater", "found", "high",
   "ВиК Русе: 220 водоизточника, 49.7% шахтови кладенци тип „Раней“ (bank filtration by "
   "the Danube), 27.7% тръбни кладенци, 22.6% дренажи и каптажи — no surface intake.",
   HOLD, HOLD_URL, 2025,
   "Bank-filtration wells count as groundwater in this dataset (README: bank filtration "
   "is a separate category; here the operator reports them as shaft wells).")

ov("Пловдив", "Mixed", "found", "low",
   "ВиК Пловдив: „повече от 500 водоизточника в т.ч. повърхностни – речни водохващания (РВ) "
   "и каптирани извори (КИ), както и подземни – тръбни кладенци (ТК) и шахтови кладенци "
   "(ШК)…“; РЗИ Пловдив (2025) изброява помпените станции и пречиствателното съоръжение, "
   "които обслужват града: „ПС „Юг“, ПС „Изток 1“ и „Изток 2“ и… ПСПВ-Храбрино“.",
   "РЗИ Пловдив — Доклад за качеството на питейната вода за 2025 г.",
   "https://rzipd.com/uploads/Publikacii/2025/2025%20%D0%94%D0%BE%D0%BA%D0%BB%D0%B0%D0%B4%20%D0%B7%D0%B0%20%D0%BA%D0%B0%D1%87%D0%B5%D1%81%D1%82%D0%B2%D0%BE%20%D0%BD%D0%B0%20%D0%BF%D0%B8%D1%82%D0%B5%D0%B9%D0%BD%D0%B0%D1%82%D0%B0%20%20%D0%B2%D0%BE%D0%B4%D0%B0%20%D0%B7%D0%B0%202025%20%D0%B3%D0%BE%D0%B4%D0%B8%D0%BD%D0%B0.pdf",
   2025,
   "City served by well fields (PS Yug, Iztok 1/2) and by the Hrabrio drinking-water plant, "
   "which treats surface water; no share published. Operator-level for the rest of the "
   "municipality.")

# ---------------------------------------------------------------- the 15 gap municipalities
ov("Столична", "Surface water", "found", "high",
   "„Основни водоизточници на СО са язовирите „Искър“ и „Бели Искър“, а за около 1% от "
   "водоснабдяването се използват витошки водохващания и алтернативни водоизточници“ "
   "(Софияплан, Общ устройствен план на София).",
   "Софияплан — ОУП на София, раздел I.5.1 Водоснабдяване (резюме)",
   "https://sofiaplan.bg/wp-content/uploads/2021/02/I.5.1_%D0%92%D0%BE%D0%B4%D0%BE%D1%81%D0%BD%D0%B0%D0%B1%D0%B4%D1%8F%D0%B2%D0%B0%D0%BD%D0%B5_%D0%A0%D0%B5%D0%B7%D1%8E%D0%BC%D0%B5.pdf",
   2021,
   "Served by Софийска вода АД, not by the state operator. Iskar ≈80%, Beli Iskar ≈20% of "
   "consumption (sofiyskavoda.bg/za-nas/deynost); Vitosha intakes ≈1%.")

ov("Троян", "Mixed", "found", "medium",
   "Управителят на „ВиК – Стенето“ ЕООД: „Черпим вода от 139 източника. Имаме три "
   "водохващания, другите са подземни водоизточници – каптажни извори, дренажи и "
   "кладенци.“ Троян и 12 села получават вода и от ГВ „Черни Осъм“ (карстов извор + 2 "
   "речни водохващания).",
   "в. Телеграф — интервю с управителя на „ВиК – Стенето“ ЕООД",
   "https://telegraph.bg/bulgaria/novini/stefan-rusenov-upravitel-na-vik-steneto-v-troian-upravlenieto-na-vodite-e-super-razpiliano.-pripokrivat-se-zadylzheniiata-ne-se-znae-koj-za-kakvo-otgovaria-492594",
   2025,
   "136 of 139 local sources are groundwater; the town also takes surface water from the "
   "Cherni Osam group (MRRB 2025, ch. 15). Own operator, not in the holding report.")

ov("Берковица", "Mixed", "found", "medium",
   "МОСВ: яз. „Среченска бара“ — 0,950 млн. м3 „за питейно-битово водоснабдяване на "
   "общините Монтана, Берковица и Вършец“; „ВиК – Берковица“ ЕООД: 11 водоизточника, "
   "„в т.ч. повърхностни водоизточници бр. 5“, „подземни бр. 6“.",
   MOEW, MOEW_URL, 2024,
   "Reservoir for the town plus 6 local groundwater sources; 5 of 11 sources surface. "
   "Municipal operator, separate from ВиК Монтана. Register counts: EWRC res_bp-38_16.")

ov("Петрич", "Groundwater", "found", "medium",
   "„ВиК“ ЕООД – Петрич: „Общ брой водоизточници (основни и резервни) бр. 85… в "
   "т.ч.повърхностни водоизточници бр. 0… в т.ч.подземни водоизточници бр. 85“ "
   "(Справка № 2).",
   DKER, dker(43), 2016,
   "Municipal operator, not in the holding report. 2016 register: no surface source; the "
   "utility reports spring captures and wells.")

ov("Сандански", "Groundwater", "found", "low",
   "„УВЕКС“ ЕООД – Сандански: 12 водоизточника, „в т.ч.повърхностни водоизточници бр. "
   "2“, „подземни водоизточници бр. 10“ (Справка № 2).",
   DKER, dker(21), 2016,
   "Municipal operator. 10 of 12 sources groundwater; the two surface intakes are not "
   "identified. Old register (2016).")

ov("Кресна", "Groundwater", "found", "medium",
   "„ВиК – Кресна“ ЕООД: „Общ брой водоизточници (основни и резервни) бр. 6… в "
   "т.ч.повърхностни водоизточници бр. 0“ (Справка № 2).",
   DKER, dker(40), 2016,
   "Six groundwater sources, no surface intake. Micro operator (MRRB register).")

ov("Батак", "Surface water", "found", "high",
   "МОСВ: яз. „Батак“ — „0,025 млн. м3 за „ВиК-Батак“ ЕООД за питейно-битово "
   "водоснабдяване на гр. Батак и к.к. „Язовир Батак““ и „допълнително водоснабдяване "
   "на гр. Батак“.",
   MOEW, MOEW_URL, 2024, "Town and resort on the Batak reservoir.")

ov("Пещера", "Surface water", "found", "medium",
   "МОСВ: яз. „Батак“ — „питейно-битово водоснабдяване на населени места в община "
   "Пещера – до 5,06 млн. м3/годишно“; „ВКС“ ЕООД – Пещера also takes water for the "
   "Свети Константин resort.",
   MOEW, MOEW_URL, 2024,
   "Municipal operator „ВКС“ ЕООД – Пещера. Reservoir water is the named source; local "
   "springs exist.")

ov("Велинград", "Mixed", "found", "low",
   "МОСВ: от яз. „Белмекен“/„Голям Беглик“ — „0,170 млн. м3 от СД „Бистрица“ за ВКТВ "
   "ЕООД Велинград за питейно-битово водоснабдяване на гр. Велинград“. ВКТВ Велинград: "
   "15 водоизточника, „повърхностни бр. 3“, „подземни бр. 12“ (Справка № 2).",
   MOEW, MOEW_URL, 2024,
   "Town on a surface derivation from the Belmeken cascade; 12 of 15 sources (villages) "
   "are groundwater. Operator: „Водоснабдяване, канализация и териториален "
   "водоинженеринг“ ЕООД.")

ov("Панагюрище", "Mixed", "found", "medium",
   "„ВиК-П“ ЕООД – Панагюрище: 8 водоизточника, „в т.ч.повърхностни водоизточници бр. "
   "4“, „подземни водоизточници бр. 4“ (Справка № 2); довеждащ водопровод „от "
   "пречиствателната станция на язовир „Луда Яна““.",
   DKER, dker(24), 2016,
   "Half surface (Luda Yana reservoir + river) and half groundwater — no kind above 50%.")

ov("Ракитово", "Groundwater", "found", "medium",
   "„Водоснабдяване, канализация и термални води“ ЕООД, гр. Ракитово: 8 водоизточника, "
   "„в т.ч.повърхностни водоизточници бр. 0“, „подземни водоизточници бр. 8“ "
   "(Справка № 2).",
   DKER, dker(41), 2016, "Municipal operator, groundwater only.")

ov("Сапарева баня", "Mixed", "found", "medium",
   "„ВиК Паничище“ ЕООД – Сапарева баня: 6 водоизточника, „в т.ч.повърхностни "
   "водоизточници бр. 3“, „подземни водоизточници бр. 3“ (Справка № 2).",
   DKER, dker(36), 2016,
   "Municipal operator (not in the holding report); the company also operates the "
   "municipal supply dams.")

for m in ["Брацигово", "Стрелча", "Сърница"]:
    ov(m, None, "no source found", None,
       "Documented search: the 2025 MRRB/holding report covers only the regional "
       "operators (Брацигово: „Инфрастрой“ ЕООД; Стрелча: „ВиК“ ЕООД – Стрелча; Сърница: "
       "no operator chapter). No public statement of the municipality's water source type "
       "was found.",
       "MRRB — register of WSS operators with separate territories",
       "https://www.mrrb.bg/bg/vik-operatori-s-obosobeni-teritorii/", 2025,
       "Small municipal operator; EWRC business plans for these three were not found in "
       "the public 2016 series. Needs a request to the operator or the РЗИ annual report.")

# ---------------------------------------------------------------- build
gdf = gpd.read_file(LAU_SHP)
bg = gdf[gdf.CNTR_CODE == "BG"][["LAU_ID", "LAU_NAME", "POP_2021"]].copy()
bg["LAU_NAME"] = bg["LAU_NAME"].str.strip()
print("LAU units:", len(bg))

assigned = {}


def put(name, lau_id, d, op_key=None):
    if lau_id in assigned:
        sys.exit("duplicate assignment for %s" % lau_id)
    assigned[lau_id] = (name, d)


for key, o in OPS.items():
    for raw in o["muns"]:
        if "@" in raw:
            nm, pref = raw.split("@")
        else:
            nm, pref = raw, None
        hits = bg[bg.LAU_NAME == nm]
        if pref:
            hits = hits[hits.LAU_ID.str.startswith(pref)]
        if len(hits) != 1:
            sys.exit("cannot resolve %r (%d hits)" % (raw, len(hits)))
        lau = hits.iloc[0].LAU_ID
        if nm in OV:
            d = dict(OV[nm])
        else:
            d = dict(cat=o["cat"], status=o["status"], conf=o["conf"], ev=o["ev"],
                     src=o["src"], url=o["url"], year=o["year"],
                     note=o["note"], inherited=key)
        put(nm, lau, d)

# gap municipalities that were not in any operator list
gap = ["Столична", "Троян", "Сапарева баня", "Берковица", "Петрич", "Сандански",
       "Кресна", "Батак", "Брацигово", "Панагюрище", "Пещера", "Ракитово", "Стрелча",
       "Велинград", "Сърница"]
for nm in gap:
    hits = bg[bg.LAU_NAME == nm]
    if len(hits) != 1:
        sys.exit("gap name %r -> %d hits" % (nm, len(hits)))
    lau = hits.iloc[0].LAU_ID
    if lau in assigned:
        continue
    if nm not in OV:
        sys.exit("no override for gap %r" % nm)
    put(nm, lau, dict(OV[nm], inherited=None))

missing = set(bg.LAU_ID) - set(assigned)
if missing:
    print("UNASSIGNED:", bg[bg.LAU_ID.isin(missing)][["LAU_ID", "LAU_NAME"]].to_string())
    sys.exit(1)

rows = []
for _, r in bg.sort_values("LAU_NAME").iterrows():
    nm, d = assigned[r.LAU_ID]
    pop = "" if r.POP_2021 is None else str(int(r.POP_2021))
    note = d["note"] or ""
    if d.get("inherited"):
        note = re.sub(r"^Utility-level( only)?[:.]?\s*", "", note)
        note = ("UTILITY-LEVEL (operator territory, not municipality-specific). "
                + note[:1].upper() + note[1:])
    rows.append({
        "country": "BG",
        "lau_id": r.LAU_ID,
        "municipality": nm,
        "population": pop,
        "current_category": "",
        "current_value_type": "",
        "found_category": d["cat"] or "",
        "confidence": d["conf"] or "",
        "evidence": re.sub(r"\s+", " ", d["ev"]).strip(),
        "source_name": d["src"],
        "source_url": d["url"],
        "year": d["year"],
        "status": d["status"],
        "notes": re.sub(r"\s+", " ", note).strip(),
    })

FIELDS = ["country", "lau_id", "municipality", "population", "current_category",
          "current_value_type", "found_category", "confidence", "evidence",
          "source_name", "source_url", "year", "status", "notes"]
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(rows)

from collections import Counter
print("rows", len(rows))
print("status", Counter(r["status"] for r in rows))
print("category", Counter(r["found_category"] for r in rows))
print("confidence", Counter(r["confidence"] for r in rows))
print("pop total", sum(int(r["population"]) for r in rows if r["population"]))
