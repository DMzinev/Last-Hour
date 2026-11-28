# The Next Hour: help

This help is for a person who reads the page, not for a developer. It says what each part of the page does, how
to reach it, what the results mean and what they cannot tell you. Every name of a button, tab or number is the
one on the screen.

The Next Hour is a **proof of concept** made at CASSINI Hackathon 12. Parts of the code and the text were
produced with AI and reviewed by the team. Every number on the page says how it is known, and none is made up.

## 1. What the page does, in one paragraph

After a flood, roads are closed. People and goods then drive longer routes, or cannot travel at all. That costs
money every day, also in places that stay dry. The page shows the closed road sections on a map, what the longer
routes cost per day, how many people are cut off, which action ranks first, and which unclear crossing to check
first in the field.

**The money figure is always "detour cost, one part of the indirect loss".** It is the lost time and the extra
kilometres of the traffic on the roads that are cut. It is not "the loss". Section 9 says what is not in it.

## 2. Opening the page

1. Open the file `dimitar/web/index.html` in a web browser (double-click it, or drag it into the browser).
2. You do not need the internet. The page and its data are on your computer, and nothing is loaded from
   elsewhere. The map draws our own road lines, water and place names; it is not a street map with background
   tiles.
3. The page needs JavaScript. Without it you see one line saying so.
4. If you see "No results file is packed. Run dimitar/publish.py and open the page again.", the data file of the
   page is missing. Ask the team (section 11).
5. If you changed files and the page looks old, reload with the cache off (Ctrl+F5).

(to be completed): the team has not yet checked on a second, clean computer that the page opens from disk with
the network off. It is built to do so.

What is open on the page is read only: you cannot change a result. The main page computes nothing; it shows the
results file that the engine wrote. (The business calculator, section 8, is the one place that does arithmetic.)

## 3. Choosing a scenario

At the top, the row **Scenario** has one button per scenario. The chosen one is underlined. A new choice forgets
your date, your option and your answers.

| Button | What it is | Banner |
|---|---|---|
| Evros 2026 | A real flood in Greece. The flood input is the flood maps of the Copernicus Emergency Management Service, activation EMSR868, at four dates | "Real event" |
| Gabrovo (hypothetical) | A what-if in Bulgaria. No flood has happened here | "Hypothetical scenario: no flood has happened here; each option closes one bridge as a what-if" |
| Tsarevo 2023 | A real flood in Bulgaria, in September 2023 | "Real event" |
| Worked example | A tiny example worked out by hand, used to test the page. It is not a place | "Hypothetical scenario: worked example, all numbers are illustrative" |

The page opens on the first button of the row, Evros 2026 in the packed data.

**"Real event"** (grey banner) means the flood happened. **"Hypothetical scenario"** (yellow banner) means
nothing happened: the closures are a stated what-if, and nobody should read the numbers as the cost of a real
flood. If the file does not say which of the two it is, the banner reads "Kind of scenario: not computed" and the
page does not guess.

If a banner says "Test data", the numbers only try the page out and are not results of the calculation.

## 4. The dates

Under the map, the row **Date** has one button per date, in two lines: for example "19 Feb 2026" over
"Sentinel-1, 16:07 UTC". The chosen date is filled with yellow.

- A date switches the road states, the options, the "check first" list and the water on the map.
- Evros 2026 has four dates, one per flood map: 19, 24, 26 and 27 Feb 2026.
- Tsarevo 2023 has two: "5 Sep 2023, the day of the flood", and the period "From 7 Sep 2023 until the temporary
  crossing opened on 27 Sep 2023".
- Gabrovo and the worked example have one date each, so the row is not drawn. The Gabrovo date is "What-if: every
  bridge open; each option closes one bridge": a day that did not happen.

A new date forgets an answer you gave in "Check first".

## 5. The map

The map stays in sight on the left while you use the right side.

**Roads and their states.** Each road section is drawn by its state. The state is told by the pattern of the
line, so it can be read on paper as well:

| State | Line |
|---|---|
| Open, and Confirmed open | Solid white |
| Slow | Long yellow dashes |
| Closed, and Confirmed closed | Short yellow dashes |
| Unclear | Yellow dots |
| Road (no status yet) | Grey, thin: a road of the map that the calculation did not list |

An unclear section is **counted as closed until a report arrives.**

**The width of a line shows how much a section matters.** Three widths are drawn, and the legend names them:
"High importance", "Medium importance" and "Low importance". The engine gives the importance by what happens when
that one section alone is reopened (decision 034):

- **High**: reopening this section alone returns the most on that date: the most vehicles that get a route back
  (then the most detour cost, then the most people). One section per date at most.
- **Medium**: reopening it alone returns something, but less than the high one.
- **Low**: reopening it alone returns nothing. A section in a row of several closed pieces is low for this
  reason: if you open only that piece, the road is still cut next to it. Low does not mean the section does
  not matter; it means it matters only together with the others.

An open section has no importance. It is drawn in the middle width, as wide as "Medium importance"; its solid
white line tells it apart. Importance is a ranking of the sections of that date, not a limit measured in
the field. When a results file gives no importance (Gabrovo today), every section is drawn in the same width and
the legend says "Importance of the sections: not computed, so every section is drawn in the same width."

**Water.** Two hatches show the water of the chosen date: "Deep water: closes a road" and "Shallow water: slows
a road". For Evros the outline of the water comes from the Copernicus Emergency Management Service (EMSR868). It is the
water the satellites saw together with water added by the service's model. The split into deep and shallow is
modelled by the service. The shallow hatch also holds water with no depth value, and the calculation counts a
section with enough such water as closed, not slowed (decision 033). The page notes "Water as mapped for <date>." When the map holds no water for the date
it says so. Gabrovo has no flood water at all: it is a what-if.

**Places.** Small dots with names, the main town first. Where two names would meet, the earlier one is written.
Where the file gives no name, you see an unnamed dot, or "Main town".

**Hover.** Put the pointer on a road to read its name, its state, how the water was found, its depth class,
whether it has a bridge, and its importance ("not computed" where the file gives none). The hover text holds words only, no numbers.

**The ring of a report.** A ring marks the place of a closure record that a scenario holds before any
calculation. None of the four scenarios in the packed data is in that case today, so you will not see a ring
now. The legend would say, for example, "Ring: a record that says closed".

**Legend.** A line called **Legend** sits under the map. It opens by itself on a window at least 1,100 pixels
high. It lists only what is on the map now, except the three widths: when the file gives importance, all three are listed.

**The map button.** Where part of the area is affected, a button switches between **Affected part** and **Whole
area**. The map opens on the affected part. Your zoom is kept when you click an option or an answer.

## 6. The right side: its tabs

The row of tabs is named **Show**. One part is open at a time. A tab that the scenario does not have is not
drawn.

| Tab | What is in it |
|---|---|
| Now | The lead number, the numbers beside it, and which case is on show |
| Check first | The unclear crossings and the field reports |
| Options | The actions that are compared, ranked |
| Records | Only for a scenario that has data but no calculation yet. None in the packed data today |
| Numbers and sources | The table of all numbers, the sources, the inputs and the traffic |

### 6.1 Now

- **The lead number.** If any people are cut off, the heading is **People cut off**: the people of the places
  that have no route to the main town. If nobody is, the heading is **Detour cost per day**, with its range
  ("Low to high"). The line "detour cost, one part of the indirect loss" always stands under it.
- **The numbers beside it**, with short words:
  - "cut off from the main town": people cut off;
  - "with no route: counted, not priced": vehicles a day with no route;
  - "of output exposed (an upper bound, never added to the detour cost)";
  - "detour cost: lost time and extra kilometres";
  - "extra on the main corridor": extra minutes on the main corridor.
  Put the pointer on the words to read the full sentence.
- **The case line**, for example "On show: <name of the state>." It adds "A section that is unclear is counted as
  closed until a report arrives." when that applies.

What the numbers mean:

| Number | Meaning |
|---|---|
| Detour cost per day | The cost of longer routes on the counted roads: lost time plus extra kilometres, in EUR. A range, "Low to high": the calculation is repeated 1,000 times over the published ranges of its inputs; "low" is the result that 1 in 10 repeats falls below, "high" the one that 1 in 10 exceeds. The main figure is the one computed from the most likely inputs, which a person can recompute by hand |
| People cut off | People of places with no route to the main town |
| Vehicles a day with no route | Counted, never priced |
| Output exposed | People cut off times the output of the region per person per day. **An upper bound**: what a day of full standstill would be worth. It is never called a loss and never added to the detour cost |
| Extra minutes on the main corridor | The extra minutes of the main counted road. Where the file holds no value it reads "not computed", and the hover text says that the file leaves it empty also when the main corridor has no route |

### 6.2 Check first

This tab holds two parts.

**The list "Check first".** The sections that are unclear. Each one is shown as closed until a report arrives. A
row has the name of the section and two buttons, **Confirmed open** and **Confirmed closed**. Beside the buttons
you read "If it is closed" and "If it is open": the totals the calculation prepared for each answer.

**What an answer does.** Press one button. The whole page switches to the result that the calculation prepared
for that answer: the lead number, the case line, the options, the table and the line of that section on the map.
**This is not a field report.** It is a what-if prepared in advance, and the page says so: "This is a result
prepared by the calculation for that answer, not a field report." Press the same button again, or **Take the
answer back**, to return. One answer is kept at a time. A new date or scenario forgets it.

**Details** (a line on each row) opens the engine's sentence and "What we lose if we act on its wrong status":
"Planned for closed, found open" and "Planned for open, found closed", with the vehicle-days with no route that
a wrong plan adds and the change of the detour cost.

**The order.** The sections stand in the order the calculation gave them. The page says "the first one is the one
to check first" only where the calculation found a loss in acting on a wrong status. Where it found none (on Evros: 19, 26 and 27 Feb), the page says only that
the sections stand in the order the calculation gave them, and claims no more. On 24 Feb the first two entries
carry a real loss (acting on the wrong answer changes the best plan), so there the page says that the first
one is the one to check first. The calculation then orders the
sections that tie by how much the answer changes the day's figures. That is "what the answer changes", not "what
we lose". The first five sections are shown; the rest are behind **Further unclear sections**.

If nothing needs a check on the date, you read "No section needs a check on this date."

**The list "Field reports".** One card per report. Each card says what kind it is:
"Measured with a phone", "Replayed from a record" or "Simulated report". It gives the time, the reported
position error in metres, the satellite systems used, the number of Galileo satellites, whether the phone
reported interference, and the engine's verdict, for example "accepted".

- **Gabrovo** has one measured report, from the footbridge "Kadraviyat most" over the Yantra. It was measured
  with a phone on 28 Nov 2026, with 5 Galileo satellites and a reported position error of 3.6 m; the verdict is
  "accepted". The report says the footbridge was open that day.
- **Tsarevo** has replayed reports: written records of closures, not field reports.

**What Galileo does here, and what it does not.** Galileo is used for one thing: the position of that one
report, measured with a phone that used Galileo satellites. Galileo gives no road data and no damage data. The
page says: "Nothing here says that a satellite signal was checked as genuine." We do not check whether a signal
is genuine.

### 6.3 Options

The actions that are compared, for example "Reopen the main road", "Keep the bypass street passable" and "Wait
for the water to drain" (Evros). The heading is "Options: fewest vehicle-days with no route first, then lowest
detour cost". That order is the engine's rank; the page ranks nothing. If a file gives no rank, the heading is
only "Options" and the rows stand in the order of the file.

Each row has two bars that count different things and are never added:

1. **Vehicle-days with no route**: a count, not euros.
2. **Detour cost** in two parts, **Lost time** and **Extra kilometres**, with its range.

Click the name of an option to open it. You then read: the days counted ("Days counted"), "Steps, in order" with
"Roads in this step", "How sure the choice is" (for example "Ranks ahead of 'X' in 100 % of the repeats"),
"Avoided per day" and "Pays for itself".

**What an option avoids per day.** "Avoided per day" compares the option with **no action**: the roads staying as
they are on that date (under a "check first" answer, as that answer has them). It is the detour cost of no
action minus the detour cost of the option, spread over the option's days, with a range. The sentence under
"Pays for itself" says it in words, in one of these forms:

- "avoids" a range of euros per day. For example, on 19 Feb on Evros, "Keep the bypass street passable" avoids at
  most 1,201 to 2,055 euros per day (most likely 1,547). The sentence adds: a measure that costs less than K
  times the low end pays for itself in K days, for as long as the roads stay as on that date.
- "changes no detour cost". For example "Wait for the water to drain".
- "adds" a cost. For example "Reopen the main road" on 19 Feb adds at most 1,852 to 2,224 euros per day, because
  the cost is measured on the fastest route, and that route saves time but is longer in kilometres. A negative
  "avoided" range beside this sentence means "adds".
- **no euros at all.** If the option also changes the number of vehicles with no route, the euros are not
  comparable: those vehicles are counted, not priced. The row then reads "not computed" and the sentence says
  why and gives the change in vehicles with no route (as in the worked example).

"At most" is kept: where the euros rest on an upper limit, the sentence says "at most".

Limits:

- An option with a low detour cost may strand the most vehicles and stand last. No option is called "the least
  costly".
- In Gabrovo most options tie at rank 1 with no cost, because the closed bridge is not on the priced road. Only
  the closure of the Hemus boulevard bridge shows a cost above zero, about 266 EUR a day (about 226 to 304), and it
  ranks last. The traffic on that road, I-5, is 4,379 vehicles a day (4,379 to 4,723), a modelled count of a
  transport study. (A tie is not a mistake.)
- In Tsarevo no option has a euro cost, and the option "The temporary metal bridge that was announced" is "not
  computed". See section 9.
- "Days counted" is sometimes a real duration and sometimes a unit of comparison. The source of the number,
  under the pointer, says which.

### 6.4 Numbers and sources

- **"The numbers: now and for each option"**: a table. The first three rows (vehicles with no route, people cut
  off, output exposed) stand beside the detour cost and are never added to it. Each figure is rounded on its own,
  so two parts can differ from their total by 1.
- **"Where the numbers come from"**: "Sources of the data" (provider, address, licence, date of download),
  **"Inputs of the calculation"** (for example "Value of one hour of one person's travel", "Cost of driving one
  kilometre, per car", "People per car", "Speed on a slow section", "Water depth from which a road is closed",
  each with its range, its label and its note) and **"Traffic of each corridor"**.
- In the traffic list, a row marked "at most" is a count on a neighbouring stretch of the same road, taken as an
  upper limit. The euros that rest on it read "at most" as well.

## 7. The five labels on numbers

Every number says how it is known. **Put the pointer on a number to read its label and its source.** A number
computed from several inputs carries the label of its weakest input.

| Label | What it means | Where you meet it |
|---|---|---|
| Observed | Seen or measured | Water the satellites saw; a traffic count; the phone report in Gabrovo |
| Derived | Computed from observed data | For example the upper limit taken from a neighbouring count |
| Modelled | Produced by someone's computer model | The depth class of the water; the population grid; a transport study; the trip estimates between places. **Call it an estimate or a scenario, never a measurement** |
| Declared | Typed in by the user from their own records | Only in the business calculator (section 8) |
| Assumed | Our own assumption | The value of time, the cost per km, people per car, the 20 km/h speed on a slow section, the 0.3 m depth from which a road closes |

Two other words: **"not computed"** means the file holds no value; it is never shown as zero. **"at most"** means
the figure rests on an upper limit.

If a number has no label in the file, the hover text says "Label not given in the file". The page gives no label
of its own.

## 8. The business calculator

A page of its own: open `ivan/calc/business.html`. (The main page has no link to it yet.) It shows what a closure
costs one business, from the business's own figures. It is an estimate from your own figures, not a claim and not
a valuation.

**Nothing you type is stored, saved or sent anywhere.** The page uses no storage, no cookies and no network.
When you close it or reload it, the form is empty. It is built to work with the network off: no web font, and nothing is loaded from elsewhere. (to be completed): this has not been tried yet.

### What to do

1. **The results file of the flood.** Choose a results file from your own disk, for example
   `contracts/worked-example.results.json`. It is read on your computer only. The page then shows a plate with the
   banner of that scenario. If the file cannot be read, the plate says so.
2. **Where you are.** The place whose road to the main town decides whether you can work.
3. **The road your vehicles use.** A corridor between two named places. Only the roads that the calculation
   counts are listed.
4. **The date.** Shown when the file has dates. With several (Evros, Tsarevo) you choose one, and the actions
   below are those of that date; the action you had chosen stays if the new date has it. With one date it is
   shown so that you know which day the actions start from, and there is nothing to choose.
5. **The action to look at.** In the order the engine ranks them: fewest vehicle-days with no route first. If the
   file compares no actions (for a date), you read "This results file compares no actions yet." (or "for this
   date") and no result.
6. **Your vehicle trips a day on that road.** From your own delivery or dispatch records. One way counts as one
   trip.
7. **Your gross profit a day, in euros.** Last year's gross profit from your income statement (turnover minus the
   costs that stop when you stop), divided by the days you work. Beside it, a box asks "How far is this figure
   verified?" (see below).
8. **Days of stock.** How many days you can keep working with no road. Left empty, it counts as none.
9. **Your cost per vehicle-hour, in euros (optional)** and **Your cost per kilometre, in euros (optional)**. Left
   empty, the value of the results file is used, and the hint under the field says which.

An empty field is **"not entered"**, never zero. An entry that is a negative number, or not a number, is
left out and the field says **"not a valid figure (left out)"**. The result is then worked out without it, as if
the field were empty: it reads "not entered", the optional costs take the value of the results file, and days of
stock reads "not a valid figure (left out, so none counted)".

**How far a figure is verified.** Under each figure you typed, the calculator writes a level. For every figure
but the gross profit it is **Declared**: you typed it, and nobody checked it. For the gross profit there are
three levels, and the calculator gives the highest that your entries reach, never a higher one:

| Level | What you must fill |
|---|---|
| Declared | Only the figure. |
| Documented | The figure, plus **the name of the document**, **the page**, and **the document file**, chosen from your disk. The calculator records the first 16 characters of the file's SHA-256 checksum, so that the same document can be recognised later. |
| Confirmed | Everything for Documented, plus **Signed off by** (name and organisation) of a third party. A sign-off without the document behind it does not count: the level stays Declared. |

The calculator does not read the document's content and cannot tell whether the sign-off is true. The level says
what is recorded, not that it was checked by us. The file is read in memory on your computer for its checksum
and is not kept.

### The result

- **Extra cost of working**: the detour cost of your own trips on the days with a road.
- **Gross profit at risk**: the days with no road, less your days of stock (never below zero), times your gross
  profit a day.
- **How each figure is made**: one line for each step of the option, with its days. Each line shows your trips a
  day (Declared), the extra minutes divided by 60 times the cost per vehicle-hour, plus the extra kilometres times
  the cost per km, times the days, and then the total. You can recompute a line with a calculator. Under a line,
  each line starts with the name of the step and its days. Under the figures, "Our detour" gives the label of our detour (how we know its extra minutes and kilometres), then the state of the roads in that step.
- A line that reads "Your place has no road to the main town. Your trips do not run and are not priced; these
  days count as days with no road." is not an error: those days go to "days at risk" instead.
- A line that reads "Extra cost: not entered." means a figure it needs was left empty.
- Problems the calculator found are listed in yellow below the lines.

**Limits.** Declared figures are yours and are not checked. A level of Documented or Confirmed shows what you
recorded, not that anyone checked it. It does not save an evidence file, by decision. It was tried in Chrome
through a local server with the worked example and with Tsarevo; it was not tried opened from disk.
(to be completed): a check with the results file of Evros or Gabrovo.

## 9. What the numbers do not include

- **Detour cost is one part of the indirect loss.** Two parts are **not computed**, and the page says so:
  1. businesses that enter no figures of their own (a business can type its own figures in the calculator);
  2. supply-chain effects in other regions.
  Lost working time and stopped business are not counted in the detour cost.
- **Output exposed is an upper bound**: what a day of full standstill would be worth. It is not a loss and it is
  never added to the detour cost.
- **Vehicles with no route are counted, not priced.**
- **Modelled lines are estimates, a scenario and not a measurement.** That covers the population grid, the
  transport study of Gabrovo, the trip estimates between places and the depth class of the water.
- **Evros prices one road.** Road 51 between Soufli and Didymoteicho uses the count of the next section of the
  same road as an upper limit, so its figures read "at most". The counts are older than the flood. The flooded
  local roads have no traffic count. The results file also holds a modelled estimate of the trips between places, listed under "Traffic of each corridor", but the page puts no euros and no detour on it.
- **Tsarevo 2023** has no traffic count on its road: it shows routes and people cut off, no euros ("not
  computed").
- **Gabrovo** is a flood that has not happened. Its closures are a stated what-if of bridges. It shows no depth
  and no flood water.
- The value of time is in 2016 prices. The cost per km comes from a Bulgarian report and is used for Greece. The
  0.3 m depth limit and the 20 km/h speed on a flooded but passable section are assumptions.
- The roads are those of OpenStreetMap on the day of download. A road changed since is not in them.
- Currency is EUR.
- Not built: hospital access, damage to buildings and bridges, other hazards, a trained traffic model, planning
  for more than one repair crew. There is no "For residents" view and no export for spreadsheets yet.
- Galileo adds one thing: the position of one phone report in Gabrovo. It adds no road or damage data.

## 10. The print view

There is no print button. Use the print command of your browser (Ctrl+P). The page then becomes a white
paper view: **every part is shown at once** (the tabs, the date row and the buttons are left out), and the
colours become ink. Closed, slow and unclear roads stay different by their dash patterns.

(to be completed): the print rules were switched on in a browser and looked at; nothing has yet been printed on
paper.

## 11. For the team

Compute the results file of Evros 2026 (about a minute: decision 034 records about 70 seconds), then pack the results for the page:

```sh
python3 -m ivan.engine.run dimitar/scenarios/evros-2026 --settings ivan/settings/greece.settings.json
python3 -X utf8 dimitar/publish.py
```

The first command writes `ivan/results/evros-2026.json`; the same inputs always give the same file. The second
writes `dimitar/web/data/data.js`. Then open `dimitar/web/index.html`. More on the data work, and what to do when
a map server does not answer, is in `dimitar/data/README.md`; the screen's field list is in
`dimitar/web/SCREEN.md`.
