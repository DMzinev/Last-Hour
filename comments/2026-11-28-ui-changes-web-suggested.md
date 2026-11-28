# Промени по интерфейса — `web-suggested/`

Дата: 28 ноември 2026 · Автор: gpenchev (с асистент) · Клон: `review-comments`
Коммити: 39f7e98 (промените), 0ed3c46 и 28fa010 (връщане на английски език).

Този файл описва **какво точно е променено по страницата, защо и как се проверява**.
Анализът, от който тръгват промените, е в `2026-11-28-review-of-branches.md`
(оценка на клоновете) и в прегледа на интерфейса, дадено устно в чата (резюме – по-долу, в „Откъде идват промените“).

> **Накратко:** `web-suggested/` е копие на страницата `dimitar/web`, в което са
> приложени 6 подобрения за яснота. Оригиналът (`dimitar/web`) **не е пипан**. Интерфейсът е
> изцяло на английски, както в оригинала. Не са променяни двигателят (`ivan/`), данните
> и сценариите. Страницата продължава да **не изчислява нищо** – всяко число е
> прочетено от файла с резултати.

---

## 1. На какво е базирано и как се стартира

- **База:** `dimitar/web` от клона `build-dimitar-design` при коммит **4ef3c68**
  („The timeline shows every date…“).
- **Данните и картата не са дублирани.** `web-suggested/index.html` чете
  `../dimitar/web/vendor/leaflet.*` и `../dimitar/web/data/data.js` (17 MB, опакован от
  `dimitar/publish.py`). Затова страницата трябва да се отваря от репото, не от друго място.
- **Калкулаторът за бизнес:** връзката е `../ivan/calc/business.html`.

```bash
git fetch origin && git checkout review-comments && git pull origin review-comments
xdg-open web-suggested/index.html
# конкретен изглед:
#   web-suggested/index.html#scenario=evros-2026&date=2026-02-24&tab=now   (now|check|options|numbers|help)
node --test web-suggested/tests/        # 83 теста
```

Файлове в `web-suggested/`: `index.html`, `css/page.css`, `js/{app,model,viewstate}.js`,
`js/views/*.js`, `tests/`, `fixtures/`, `SCREEN.md`, `README.md`.

> Два остатъчни файла – `index-bg.html` (само пренасочва към `index.html`) и `js/lang-bg.js`
> (празен) – са от отпаднал български слой. Bash не позволи изтриване. Да се махнат с
> `git rm web-suggested/index-bg.html web-suggested/js/lang-bg.js`.

---

## 2. Откъде идват промените (проблемите, които са намерени)

Преглед на страницата за Евърос 24 фев. 2026 показа:

| Проблем | Как изглеждаше |
|---|---|
| Първият екран не казва какво да се направи | Голямо число „46,634 EUR на ден“, но къде е отговорът? Класирането на вариантите е в друг раздел. |
| „Check first“ е стена от текст | 74 неясни участъка, 227 записа общо; само 13 променят разхода. Заглавия като `Unnamed road (section 1306285644-1306285683-0)`, повтарящи се по 4 пъти с едно и също име. |
| Гръцките имена не се четат | `Διδυμοτείχου - Πυθίου`, `Κισσάριο` – и на картата, и в списъка. |
| Скритото в подсказките | „At most“ и „как знаем числото“ (етикет и източник) се виждат само при задържане на курсора. |
| Празно място за Габрово/Царево | Повтарящо се „not computed“, без да е ясно, че сценарият е „какво би станало, ако“. |
| Жаргон | „vehicle-days“, „output exposed“, повтарящото се „detour cost, one part of the indirect loss“. |

---

## 3. Какво е променено (по една промяна)

### 3.1 „The answer in one line“ – отговорът най-горе в раздел „Now“

- **Какво се вижда** (Евърос, 24 фев.):
  ```
  The answer in one line
  Best option by the calculation: Reopen the main road  at most 4,717 EUR over 1 day ; Vehicle-days with no route: 0 vehicle-days
  Next best: Keep the bypass street passable  at most 35,739 EUR over 1 day ; Vehicle-days with no route: 0 vehicle-days
  The order is the calculation's own: fewest vehicle-days with no route first, then the lowest detour cost. Each cost is the detour cost of the option over its own days.
  [See all options]
  ```
- **Откъде е числото:** първите два реда на `options[]` от файла (`rank` 1 и 2), със същата
  цена (`total`), дни (`period`) и превозно-дни без маршрут (`no_route`), каквито са в
  раздел „Options“. **Нищо не се събира, не се сравнява и не се смята.**
- **Кога го няма:** за сценарий без файл с резултати (папка само със сценарий), когато
  вариантите нямат ранг, или когато първият вариант няма изчислена цена. Тогава страницата
  не твърди нищо.
- **Бутонът „See all options“** отваря раздел „Options“.
- **Къде в кода:** `viewstate.js` – `buildAnswerLine()` и поле `screen.answer_line`;
  `views/headline.js` – `answerOption()`, `drawAnswer()`; `css/page.css` – `.answer-line`,
  `.answer-best`, `.answer-next`, `.answer-name`.

### 3.2 „Check first“ – резюме, по-малко шум, прости имена

- **Ред-резюме над списъка:** `74 unclear sections on this date. For 4 of them the answer
  changes the numbers on top; for the rest it changes only the details below.`
  „Променя числата най-отгоре“ значи: общата цена, откъснатите хора или превозните
  средства без маршрут са различни между „ако е отворен“ и „ако е затворен“ (сравняват се
  готовите форматирани числа от файла; нищо не се смята).
- **Белег на картите без разлика:** `Either answer leaves the numbers on top unchanged.`
- **Имена вместо номера:** еднаквите имена получават `(part 2 of 4)`. Преди беше
  `Διδυμοτείχου - Πυθίου (section 1306285644-1306285683-0)`. Номерът на участъка е
  преместен в „Details“ като `Section 1306285644-1306285683-0`. Участък без име остава
  `Unnamed road (section <id>)`, защото иначе не може да се различи.
- **Къде:** `viewstate.js` – `buildCheckFirst()`, `sameNumbers()`, нови TEXT-ключове
  `checkPart`, `checkSectionId`, `checkSame`, `checkSummary`; `views/checkfirst.js`.
  Подредбата и наборът от участъци **не са променени** (все още се показват първите 5, останалите са сгънати).
- **Пример за полезност:** при Евърос 19 фев. „For 0 of them…“ – т.е. отговорът на проверката не променя нищо на първия екран.

### 3.3 Гръцките имена и в латиница

- В „Check first“: `Διδυμοτείχου - Πυθίου (Didymoteichou - Pythiou)`.
- На картата етикетът е в латиница (`Kissario`, `Moni Dadias`, `Arzos`), а гръцкият е в
  подсказката при задържане (`title="Κισσάριο"`).
- Транслитерацията е проста и **само за показване** (`latinOf()` в `viewstate.js`: ου→ou,
  αι→ai, μπ→b, ντ→d, γγ→ng, γκ→gk, без ударения, главна буква на всяка дума). Име без
  гръцки букви не се променя. Не е официална транслитерация по ELOT 743 – при нужда трябва
  да се замени с таблица.

### 3.4 „At most“ и „How we know this number“ – на видно място

- Под водещото число, когато цената е „at most“: `"At most": the traffic behind this cost
  was counted on a neighbouring stretch of the same road, so the number is an upper limit,
  not an exact figure.`
- Под него: `How we know this number: Assumed. Source: Engine: the sum of the corridors of this
  state; …` (етикетът и източникът от файла, не само в подсказка).
- **Къде:** `buildLead()` – `at_most_note`, `how_known`; `views/headline.js`.

### 3.5 „What-if“ вместо повтарящо се „not computed“ (Габрово, Царево)

Текст за сценарий без изчислени разходи: `No cost has been calculated for this scenario
yet, so the page shows no cost. It is a what-if: the map, the records and the planned
options are shown as the team wrote them.` (TEXT `noCalculation`). Числата не се
измислят: водещото число остава „not computed“.

### 3.6 По-прости думи

- Заглавие на вариантите: `Options, best first: fewest vehicle-days with no route, then
  lowest detour cost` (беше `Options: fewest vehicle-days with no route first, then lowest
  detour cost`).
- Обяснение: `A vehicle-day is one vehicle that has no route for one day.` – в бележката
  под лентите на вариантите.
- Помощ („Now“): започва с описание на реда „The answer in one line“.
- Вмъкнатите в кода английски фрази („people cut off“, „Plan followed:“, „Low to high“ …)
  са изнесени в `TEXT`, за да се променят от едно място.

---

## 4. Какво НЕ е направено

- **Габрово и Царево нямат разходи** и тази работа не ги „довършва“. Двигателят се пуска
  (Габрово 7 състояния/7 варианта, Царево 6/6), но резултатът е празен:
  - Габрово: всички варианти струват 0 EUR; единственият коридор (`road-i-5-gabrovo-shipka`)
    няма стойност за трафик и мостовете не го засягат;
  - Царево: коридорът Царево–Ахтопол няма броене, а затворената част не лежи на най-бързия
    маршрут (това е T6b-fix в `docs/TASKS.md`: „не може да се изпълни от данните“).
  Нужна е задача **T12** (гравитационен модел за пътища без броене, източник и диапазон за
  параметъра, промяна в `docs/SPEC.md` първо). Това остава за Иван и Димитър.
- **Български интерфейс** – направен и после **премахнат по искане**; страницата е на английски.
- **Обяснение защо 24 фев. скача до 46,634 EUR** – данните не дават причина, страницата не измисля. Скокът се вижда само от новия ред (най-добрият вариант 4,717, следващият 35,739).
- **По-малко етикети на картата** (освен латиницата) – не е правено.
- **Двигателят, данните и сценариите** не са променяни.

---

## 5. Проверка

- `node --test web-suggested/tests/` – **83 теста минават**.
  - 77-те оригинални теста са пренесени; променени са само пътищата (`../dimitar/web/…`,
    `../ivan/calc/business.html`) и няколко очаквани текста, които са променени нарочно
    (`noCalculation`, заглавието на вариантите, „(part 1 of 2)“, водещите `^` в две регулярни
    проверки на `views.test.js`, защото отгоре вече стои „The answer in one line“).
  - **6 нови теста:** редът с отговора (и липсата му без файл с резултати); видимото
    „How we know this number“; имената в „Check first“, резюмето и белега за еднакви числа;
    гръцките имена в латиница; „what-if“ за сценарий без изчисление; **в интерфейса няма
    кирилица**.
- Headless Chromium (`index.html#scenario=evros-2026&date=2026-02-24&tab=now|check`):
  страницата се рисува, няма JavaScript грешки, етикетите на картата са латиница.
- Ограничения на проверката: не е гледано на мобилен екран, не е изпробвано в печат,
  не е тествано с `tab=options|numbers` визуално (само от тестовете).

### Как да се провери на ръка

1. Евърос, 24 фев., раздел „Now“: има рамка „The answer in one line“ над „Detour cost per day“.
2. „Check first“: има ред-резюме; картите с еднакво име са „(part 1 of 4)…“; „Details“ показва `Section <id>`.
3. Картата: етикетите са латиница; при задържане над точка се вижда гръцкото име.
4. Габрово: водещото число е „not computed“ и се чете „It is a what-if“.

---

## 6. Внимание: Димитър вече е променил същите места

След като `web-suggested/` беше копирано, в `build-dimitar-design` са добавени два
коммита – **f7cea88** и **d5857f2** („The Evros numbers audited; the first screen says what
its number rests on“). Те пипат същите файлове (`headline.js`, `viewstate.js`, `page.css`,
`tests`) и добавят **„What this number rests on“** под водещото число – сходно на 3.4.

- `web-suggested/` **не съдържа** тези два коммита.
- При сливане в `dimitar/web` ще има конфликти и частично дублиране: „How we know this number“
  (3.4) и „What this number rests on“ на Димитър казват свързани неща и трябва да се обединят
  в един блок.
- Препоръка: Димитър да вземе от нас 3.1, 3.2, 3.3 и 3.5 (не се застъпват), а 3.4 да се
  съгласува с неговия блок. Промените ни са малки и разделени по функции (`buildAnswerLine`,
  `buildCheckFirst`, `latinOf`), за да се пренесат ръчно.

## 7. Карта на промените (спрямо 4ef3c68)

| Файл | Добавени / премахнати редове | Същество |
|---|---|---|
| `js/viewstate.js` | +147 / −18 | `buildAnswerLine`, `buildCheckFirst`, `latinOf`, `buildLead`, нови TEXT |
| `js/views/headline.js` | +43 / −1 | рамка с отговора, бележки под водещото число |
| `js/views/checkfirst.js` | +8 / 0 | резюме, белег „same“, „Section <id>“ |
| `js/views/map.js` | +6 / −1 | латински етикет, гръцкото име в подсказка |
| `css/page.css` | +53 / 0 | `.answer-*`, `.check-summary`, `.check-same`, `.at-most-note` |
| `index.html` | пътища към `../dimitar/web/…` | |
| `tests/*.js` | +89 / −17 | пътища, текстове, 6 нови теста |
| `README.md` | нов | кратко описание в `web-suggested/` |
