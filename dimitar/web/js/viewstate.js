// What it does: the VIEW STATE layer of the page. It remembers the choices
//   (scenario, date, option, the answer to "check first", which part of the
//   map to fit) and, from the model and the choices, prepares ONE plain
//   object, "the screen": every text, number, bar share, line style, label and
//   source that will be shown.
//   It holds no drawing code and never touches the page or the map tool.
//   It adds up no money and no days, and it ranks nothing: it only picks,
//   formats and scales numbers that the files hold. Every sum and every rank
//   is the engine's. A value the files do not hold becomes "not computed".
//   The results file is read in the form of the example of agreement B (the
//   results file in the folder contracts/, with its README): a state is found
//   by its id, never by its position, and a
//   number takes the label and the source of the object it sits in when it
//   has none of its own.
//   A scenario that has a scenario folder but no results file yet is shown
//   from the folder: its records, its options with their steps and days, its
//   traffic and its sources, and the line that no cost is shown.
//   The only arithmetic on positions is display work: the smallest and the
//   largest coordinate of what the map file holds, and a margin around them.
//   The only scaling of numbers is the width of a bar: a number divided by
//   the largest such number among the rows on show.
// What it reads: the model of js/model.js
//   ({ packed, order, results: {<id>: results file}, maps: {<id>: map file},
//      folders: {<id>: {scenario, records, options, counts, traffic, places}},
//      stories: {<id>: story block of the test data} }).
// What it gives: NextHour.viewstate with
//   initial(model)            -> the first choices
//   reduce(choices, action)   -> the choices after one click (a new object)
//   prepare(model, choices)   -> the screen object; its exact shape is written
//                                down in dimitar/web/SCREEN.md
//   All three are plain: the same input always gives the same output.
// Works as a classic browser script and in Node.js.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};

  // ===========================================================================
  // FIELD NAMES. This is the ONE place where the names of the results file and
  // of the map file are written. If the engine's file uses another name, change
  // it here and run the tests again. Nothing below spells a field name.
  // ===========================================================================
  var F = {
    // top of the results file (the example of agreement B in contracts/)
    fixture: "fixture",          // only a test file or a test folder carries it
    scenario: "scenario",
    inputs: "inputs",
    sources: "sources",
    traffic: "traffic",
    states: "states",
    options: "options",
    checkFirst: "check_first",
    reports: "field_reports",

    // every number: a range, or one value. The main figure of a range is
    // "likely" (computed from the most likely inputs: the one a person
    // recomputes by hand); low and high are the range of the repeats. Its
    // label and source are its own or, where it has none, those of the object
    // it sits in.
    low: "p10",
    likely: "likely",
    high: "p90",
    value: "value",
    label: "label",
    source: "source",

    // an entry that belongs to one date (used when a block is a plain list)
    entryDate: "date",

    // block "scenario"
    scenarioName: "name",
    scenarioKind: "kind",
    scenarioBanner: "banner",
    scenarioDates: "dates",
    // What a date of a results file says about its flood map.
    dateProduct: "product",
    dateSatellite: "satellite",
    dateTimeUtc: "time_utc",
    dateId: "id",
    dateLabel: "label",
    dateState: "state",          // the id of the state of the date
    dateAllUnclearOpen: "state_all_unclear_open", // the state of the date with every unclear section open: the other end of its figures
    // A what-if date (docs/SPEC.md, requirement P4): its water is computed
    // from the elevation model for a river rise that the date states, a
    // premise with its own label and source. A date without it has no block.
    dateWhatIf: "what_if",
    whatIfRise: "river_rise_m",
    // What a product showed for the date without being used as water, and
    // how much road no product could judge (decisions of 29 Nov 2026: the
    // Global Flood Monitoring is evidence only). Sentences written by the
    // engine, with one label and one source for the block; the page shows
    // them as written. A date without it has no block.
    dateWaterEvidence: "water_evidence",
    evidenceSentences: "sentences",
    // The dates in groups (design plan of 29 Nov 2026, P1): a short name for
    // the button and the id of its group; the scenario lists the groups in
    // order, each with a name and, for an illustration, a tag. A date or a
    // scenario without them is drawn as before.
    dateShort: "short",
    dateGroup: "group",
    scenarioDateGroups: "date_groups",
    groupId: "id",
    groupName: "name",
    groupTag: "tag",
    // A what-if block may say its kind ("flood-map": a return period of a
    // published flood hazard map; "river-rise": a river level the team set)
    // and carry its premise, one sentence written by the scenario folder.
    whatIfKind: "kind",
    whatIfReturnPeriod: "return_period_years",
    whatIfPremise: "premise",
    // The part of the people cut off that rests on road sections nobody has
    // checked (design plan P3), written by the engine per state.
    stateLeadInDoubt: "lead_in_doubt",
    doubtPeople: "people_in_doubt",
    doubtFirm: "people_firm",
    doubtReason: "reason",
    scenarioMainTown: "main_town",

    // block "inputs": an object by the id of the input
    inputLow: "low",
    inputLikely: "likely",
    inputHigh: "high",
    inputNote: "note",
    inputValueOfTime: "value_of_time_eur_per_person_hour",
    inputCostPerKm: "cost_per_km_eur_per_car",
    inputPeoplePerCar: "people_per_car",
    inputSlowSpeed: "slow_speed_kmh",
    inputDepthLimit: "depth_limit_m",
    inputOutputPerPerson: "output_per_person_per_day_eur",

    // block "sources": where the data come from
    sourceProvider: "provider",
    sourceAddress: "address",
    sourceCredit: "credit",
    sourceLicence: "licence",
    sourceDownloaded: "downloaded",
    sourceChecksum: "checksum",

    // block "traffic": one entry per corridor
    trafficCorridor: "corridor",
    trafficFrom: "from",
    trafficTo: "to",
    trafficVehicles: "vehicles_per_day",
    trafficValue: "value",
    trafficLow: "low",
    trafficHigh: "high",
    trafficKind: "kind",
    trafficProvider: "provider",
    trafficYear: "year",
    trafficMonth: "month",

    // block "states": one entry per state, found by its id
    stateId: "id",
    stateName: "name",
    stateTotals: "totals",
    stateSections: "sections",
    statePlaces: "places",

    // the totals of a state
    lostTime: "lost_time_eur",
    extraKm: "extra_km_eur",
    detourPerDay: "detour_cost_eur_per_day",
    noRoutePerDay: "vehicles_per_day_with_no_route",
    peopleCutOff: "people_cut_off",
    exposedPerDay: "output_exposed_eur_per_day",
    mainCorridorMinutes: "extra_minutes_main_corridor",
    // true on the totals of a state, on a corridor and on an option when a
    // corridor behind the figure is priced from an upper limit (a count on a
    // neighbouring stretch of the same road): its money reads "at most"
    atMost: "at_most",
    // The engine's modelled estimate (decision 023): a block on the totals of a
    // state ("detour_cost_eur_per_day") and on an option ("detour_cost_eur"),
    // or null. Shown as its own line; never added to a counted figure, never
    // ranked, never in the place of the lead. Its label is the label of the
    // traffic behind it ("traffic_label"), else its own.
    modelled: "modelled",
    modelledTrafficLabel: "traffic_label",

    // the sections of a state
    sectionId: "id",
    sectionName: "name",
    sectionStatus: "status",
    sectionEvidence: "evidence",
    sectionDepthClass: "depth_class",
    sectionBridge: "bridge",
    sectionImportance: "importance",
    // One sentence of the engine about what a product showed on this section
    // without changing its status; the last sentence of its map hover.
    sectionEvidenceNote: "evidence_note",

    // the places of a state
    placeId: "id",
    placeName: "name",
    placeMinutes: "extra_minutes_to_main_town",

    // the corridors of a state: one row per corridor of the traffic block
    stateCorridors: "corridors",
    corridorId: "corridor",
    corridorRoute: "route",
    corridorMinutes: "extra_minutes",
    corridorKm: "extra_km",
    corridorVehicles: "vehicles_per_day",

    // block "options": one list over all dates; a row names its date and is
    // ranked among the options of that date
    optionId: "id",
    optionName: "name",
    optionSteps: "steps",
    optionStepName: "name",
    optionStepState: "state",
    optionStepDays: "days",
    optionDays: "days",
    optionRank: "rank",
    rankedBy: "ranked_by",
    optionDetour: "detour_cost_eur",
    optionNoRoute: "vehicle_days_with_no_route",
    optionCutOff: "person_days_cut_off",
    optionExposed: "output_exposed_eur",
    ranksAhead: "ranks_ahead_of_share_pct",
    avoided: "avoided_eur_per_day",
    paysForItself: "pays_for_itself_sentence",
    // The engine's sentence on the state an option starts from (text or null).
    optionStartsFromNote: "starts_from_note",

    // block "check_first": one list, sorted by the engine (the first entry of
    // a date is the one to check first); an entry names its date and its section
    checkSection: "section",
    checkSentence: "sentence",
    checkLoss: "loss_if_wrong",
    lossClosedFoundOpen: "planned_for_closed_found_open",
    lossOpenFoundClosed: "planned_for_open_found_closed",
    lossPlan: "plan",
    lossBestPlan: "best_plan",
    lossNoRoute: "vehicle_days_with_no_route",
    lossDetour: "detour_cost_eur",
    checkIfOpen: "if_open",
    checkIfClosed: "if_closed",
    branchState: "state",        // the id of the state of that answer
    branchTotals: "totals",      // a copy of the totals of that state
    branchOptions: "options",    // the ranked option rows under that answer

    // block "field_reports": the records of records.json with the engine's verdict
    reportSection: "section",
    reportStatus: "status",
    reportKind: "kind",
    reportTime: "time",
    reportError: "position_error_m",
    reportInterference: "interference",
    reportSystems: "satellite_systems",
    reportGalileo: "galileo_satellites",
    reportVerdict: "verdict",
    reportVerdictReason: "verdict_reason",
    reportWhat: "what",
    // One sentence each, written by the engine (text or null): what the
    // Galileo satellites added to the fix, and what those figures do not show.
    reportGalileoSentence: "galileo_sentence",
    reportGalileoLimits: "galileo_limits",
    // The place a record names in words, for the heading of its card, and
    // the table of the satellites its phone saw at that minute.
    reportPlace: "place",
    // An option whose every figure equals another option's, by the engine.
    optionSameAs: "same_as",
    reportSky: "sky",
    skySatellites: "satellites",
    skySystem: "system",
    skySatId: "id",
    skyUsed: "used",
    skyElevation: "elevation_deg",
    skyAzimuth: "azimuth_deg",
    skyHdop: "receiver_hdop",
    skyHdopWithoutGalileo: "hdop_without_galileo",
    // A road section: the words that tell an unnamed road apart ("near
    // <place>, <road number>"), written by the engine or the data build.
    sectionLocator: "locator",

    // the map file
    mapSections: "sections",
    mapWater: "water",
    mapDeep: "deep",
    mapShallow: "shallow",
    // The published map's water that lies inside the river channel: drawn as
    // river, not as flood (design plan P4). A date without it has none.
    mapChannel: "channel",
    // A bridge whose only water is the river in its channel under it.
    sectionOverChannel: "over_channel",
    // How many km of road each product could judge, beside the sentences.
    evidenceRoadKm: "road_km",
    kmSeenDry: "seen_dry",
    kmSeenWet: "seen_wet",
    kmNotJudged: "not_judged",
    mapPlaces: "places",
    mapArea: "mapped_area",
    // What makes the drawing read as a road map (written by dimitar/data/map_extras.py).
    mapRoadClasses: "road_classes",
    mapPlaceInfo: "place_info",
    mapRivers: "rivers",
    mapBorder: "border",
    mapRoadLabels: "road_labels",
    mapBackdropNote: "backdrop_note",
    mapSettled: "settled",
    mapSettledNote: "settled_note",

    // the optional block "story" of the map file (the page alone reads it)
    mapStory: "story",
    storyPillar: "pillar",
    storyMoment: "moment",
    storyQuestion: "question",
    storyText: "text",
    storyFacts: "facts",
    factText: "text",

    // a scenario folder without a results file (docs/SPEC.md, section 4.3)
    folderScenario: "scenario",
    folderRecords: "records",
    folderOptions: "options",
    folderCounts: "counts",
    folderTraffic: "traffic",
    folderPlaces: "places",
    dateWhat: "what",
    // scenario.json of a folder: its source list, each row with a label
    scenarioSources: "sources",
    sourceWhat: "what",
    sourceNote: "note",
    // scenario.json of a folder: the notes that are written for the reader of
    // the screen. The list "notes" of a folder is the working notes of the data
    // build and is NOT put on the screen.
    scenarioScreenNotes: "screen_notes",
    // traffic.json of a folder: as the block "traffic" of a results file, but
    // the corridor is named by "id", and the two ends may carry their names
    trafficId: "id",
    trafficFromName: "from_name",
    trafficToName: "to_name",
    trafficUpperLimit: "upper_limit",
    // scenario.json of a folder: the records that hold on some dates only
    // (records.json then keeps the records that hold on every date), and what
    // each date says about the records.
    scenarioRecordsSomeDates: "records_on_some_dates",
    dateRecordsThatHold: "records_that_hold",
    dateClosedNotPlaced: "closed_but_not_placed",
    dateClosedNotPlacedNames: "closed_but_not_placed_names", // {id: the closure in words}, where the folder gives them
    dateStateNotStated: "state_not_stated",
    // the block "packed" of data.js: true when dimitar/publish.py was told
    // which scenario the page opens with
    packedFirstGiven: "first_given",

    // records.json
    recordId: "id",
    recordSection: "section",
    recordLat: "lat",
    recordLon: "lon",
    recordStatus: "status",
    recordKind: "kind",
    recordWhat: "what",
    recordReliability: "reliability",
    recordTime: "time",
    recordHoldsOn: "holds_on",
    recordEvents: "events",
    eventDate: "date",
    eventText: "event",
    recordDays: "days",
    recordPlanned: "planned_but_not_found_to_have_happened",
    recordError: "position_error_m",
    recordInterference: "interference",
    recordSystems: "satellite_systems",
    recordGalileo: "galileo_satellites",
    recordPlacedHow: "placed_how",
    recordPlaceLabel: "place_label",

    // options.json
    planId: "id",
    planName: "name",
    planSteps: "steps",
    stepName: "name",
    stepSet: "set",
    stepDays: "days",

    // counts.json
    folderCountWhere: "where",
    folderCountStation: "station",
    folderCountVehicles: "vehicles_per_day",
    folderCountRange: "range_vehicles_per_day",
    folderCountYear: "year",
    folderCountMonth: "month",
    folderCountUse: "use",
    folderCountUseNote: "use_note",

    // places.json (only the names and the order of the names on the map)
    folderPlaceId: "id",
    folderPlaceName: "name",
    folderPlacePeople: "people"
  };

  // The values of the results file that the view state compares with.
  var V = {
    kindReal: "real",
    kindHypothetical: "hypothetical",
    statusUnclear: "unclear",
    // The evidence of a section whose water the satellite did not see.
    evidenceModelled: "modelled",
    // The kinds of a traffic value that begin with these words rest on a
    // count: "count", "count_on_the_road"; "upper_limit", "upper_limit_from_neighbour".
    // The parts of the right side of the page, in the order of their tabs.
    // One is on show at a time; the map stays in sight beside it.
    panels: ["now", "check", "options", "records", "numbers", "help"],
    trafficKindCount: "count",
    trafficKindUpperLimit: "upper_limit",
    // The kind of a traffic value that the engine's gravity model estimated
    // (decision 023): such rows stand apart from the counted ones, folded.
    trafficKindGravity: "gravity",
    statuses: ["open", "slow", "closed", "unclear", "confirmed_open", "confirmed_closed"],
    importances: ["low", "medium", "high"],
    reportKinds: {
      measured: "Measured with a phone",
      replay_of_record: "Replayed from a record",
      simulated: "Simulated report"
    },
    // The verdict of the engine on a field report is shown as written; this
    // word only tells the view which verdict accepts the report.
    verdictAccepted: "accepted",
    // The three pillars of the demo, in the order of the scenario switch.
    pillars: ["past", "present", "future"],
    pillarText: { past: "Past", present: "Present", future: "Future" },
    // The kinds of a record of a scenario folder: what the card says, and what
    // the map says about a section that such a record names.
    recordKinds: {
      replay_of_record: "A written record, replayed",
      simulated: "A simulated what-if",
      measured: "A measured field report"
    },
    recordFrom: {
      replay_of_record: "from a written record",
      simulated: "from a simulated what-if",
      measured: "from a measured field report"
    },
    recordFromOther: "from a record",
    fitWhole: "whole",
    fitAffected: "affected"
  };

  // ===========================================================================
  // FIXED WORDS OF THE SCREEN (English, requirement S2)
  // ===========================================================================
  var TEXT = {
    title: "The Next Hour",
    notComputed: "not computed",
    scopeShort: "detour cost, one part of the indirect loss",
    scope: "The euros on this page are the detour cost, one part of the indirect loss: the lost time "
      + "and the extra kilometres of the traffic on the cut roads. Vehicles with no route are counted, "
      + "not priced. Lost working time and stopped business are not counted. Output at risk is a ceiling "
      + "(what a day of full standstill would be worth) and is never added to the detour cost.",
    hypothetical: "Hypothetical scenario",
    real: "Real event",
    kindUnknown: "Kind of scenario: not computed",
    noScenario: "No calculation is packed into this page yet. Run dimitar/publish.py and open the page again.",
    testData: "Test data",
    testDataSentence: "Test data: these numbers only try the page out. They are not results of the calculation.",
    storyTestData: "This text is test data of the page, not a finding.",
    noCalculation: "No cost is shown: this scenario has not been through the calculation yet. The map, the records and the options are shown as the scenario states them.",
    whyNoCalculation: "this scenario has not been through the calculation yet",
    optionsNotCalculated: "Each step shows the number of days it is counted for, as the scenario gives it. "
      + "That is not always how long the step lasts: point at the number to read its source. "
      + "No total is computed and nothing is added up.",
    stepNoDays: "No number of days is given for this step.",
    stepDaysUnreadable: "The number of days of this step cannot be read.",
    stepStatus: "Road status in this step: ",
    recordNoName: "Record without a name",
    recordNoLabel: "How we know it: not given",
    recordsNotPlaced: "Closed on this date, without a place on the map: ",
    recordsNotStated: "State on this date not stated in the records: ",
    daysOfRecord: "Number of days",
    daysOfRecordMore: "A further number of days",
    ringRecord: "Ring: a record that says ",
    ringRecordUnknown: "Ring: a record, status not computed",
    countsNoFile: "Traffic counts: not computed (this scenario has no traffic counts).",
    optionsNoneInFolder: "This scenario lists no options.",
    recordsHeading: "Closure records and field reports",
    recordsIntro: "What the scenario holds before any calculation. A road section that a record names is drawn on the map "
      + "with the status the record gives. A written record replayed here is not a field report.",
    recordsNone: "No record for this scenario.",
    countsHeading: "Traffic counts",
    countsNote: "Counted traffic as the scenario holds it. The calculation has not run.",
    countsNone: "No traffic count for this scenario.",
    notesHeading: "Notes of the scenario",
    fitWhole: "Whole area",
    fitAffected: "Affected part",
    fitNoteAffected: "The map opens on the affected part: the road sections that are not open, the records and the water of the date.",
    fitNoteWhole: "The map shows the whole area.",
    roadNoStatus: "Road (no status yet)",
    roadGroups: {
      major: "Main road (motorway, trunk or primary)",
      main: "Secondary road",
      local: "Local road",
      street: "Street or minor road"
    },
    riverText: "River",
    streamText: "Stream",
    borderText: "State border",
    settledText: "Built-up area (from the population grid: a model)",
    chipsName: "Roads on the map by status: press one to bring it forward",
    mapCredit: "Roads, places and rivers: \u00a9 OpenStreetMap contributors",
    recordsNotDrawn: "Some records name a road section that is not in the map data; that section is not drawn.",
    leadHeading: "Detour cost per day",
    leadHeadingPeople: "People cut off",
    leadMeaningPeople: "People in places with no route to the main town.",
    leadMeaningCost: "The lost time and the extra kilometres of the traffic on the roads that are cut.",
    unitPerDay: "EUR per day",
    unitEur: "EUR",
    unitPeople: "people",
    unitVehiclesPerDay: "vehicles per day",
    unitMinutes: "minutes",
    unitVehicleDays: "vehicle-days",
    unitPersonDays: "person-days",
    // The second numbers, beside the lead number (requirement C6).
    namePeople: "People cut off: people in places with no route to the main town",
    nameNoRoute: "Vehicles a day with no route at all: counted, not priced",
    nameExposed: "Output at risk, at most",
    beforeAnswer: "before your answer",
    nameDetour: "Detour cost per day: lost time and extra kilometres",
    nameMinutes: "Extra minutes on the busiest corridor",
    // The short words that stand beside a second number. The phrases that the
    // rules want in sight stay in them ("counted, not priced", "at most ... never added");
    // the full sentence is the hover text of the words.
    shortPeople: "cut off from the main town",
    shortNoRoute: "with no route: counted, not priced",
    shortExposed: "of output at risk, at most: a ceiling, never added to the detour cost",
    shortDetour: "detour cost: lost time and extra kilometres",
    shortMinutes: "extra on the busiest corridor",
    // What the lead number rests on, said in sight beside it (the audit of
    // 28 Nov 2026: the number is right for its inputs, and the inputs are a
    // worst case that the screen must name).
    restsHeading: "What this number rests on",
    corridorNoCount: "No traffic count exists for this road, so its detour is not priced in euros.",
    restsNotPlaced: "Closures reported for this date that could not be placed on the road network are not in these figures, so the figures are a lower bound: ",
    restsAtMost: "\"At most\": the road behind this cost has no traffic count of its own, so it is priced with the count of a neighbouring stretch of the same road. Read it as a worst case, not a proven ceiling: the range beside it follows that count's own range and can reach above it.",
    // What "check first" holds for the unclear sections, said as a count of
    // rows whose two prepared results differ. Nothing is promised beyond it.
    restsBestEndStart: "If every unclear section turned out to be open, the detour cost would be ",
    restsBestEndEnd: " EUR per day with all of them counted as closed. As far as the unclear sections go, the figure lies between the two; only reports from the ground can say where.",
    restsCheckSome: ", one answer alone changes the numbers shown for this date: see \"Check first\".",
    restsCheckEach: " An answer changes the numbers shown for this date: see \"Check first\".",
    restsCheckNone: " The calculation prepared each one both ways, open and closed; on this date no single answer changes the numbers shown.",
    restsCheckPlain: " \"Check first\" shows the result for each one, answered one at a time.",
    creditsFlood: "Flood map of this date: ",
    creditsOther: "Other data: ",
    creditsAll: "All sources",
    creditsMeasured: "Measured field report on this date: ",
    corridorsHeading: "The corridors behind this cost",
    corridorsNote: "A corridor is the trip between two places, with its traffic. Its lost time and its extra kilometres are its two parts of the detour cost.",
    corridorNoRoute: "No route on this date: its vehicles are counted, not priced.",
    unitKm: "km",
    checkDetails: "Details",
    checkUnnamed: "Unnamed road",
    planRoads: "Roads in this step",
    // Requirement H5: these words, and never another name for this number.
    exposedNote: "A ceiling: what a day of full standstill would be worth. It is never added to the detour cost.",
    whyNoMinutes: "the calculation gives no value. It leaves it empty also when the busiest corridor "
      + "has no route, and does not say which of the two it is",
    unclearCounted: " An unclear road section is counted as closed until a report arrives.",
    mainTown: "Main town",
    // Requirement O1: the order is the engine's, and the heading says its rule.
    optionsHeading: "Options, best first: fewest vehicles with no route, then lowest detour cost",
    optionsHeadingNoOrder: "Options",
    optionsNoneForAnswer: "Options for this answer: not computed.",
    optionsNone: "Options: not computed.",
    optionsNoRank: "The calculation gives these options no rank, so they stand in the order it lists them.",
    // Some options have a rank and some have none (the engine could not cost them).
    optionsSomeNoRank: "The calculation gives no rank to: ",
    optionsHeadingOneKey: "Options, best first: fewest vehicles with no route",
    avoidedPerDay: "Avoided per day",
    addedPerDay: "Added per day",
    optionsScale: "Two bars per option, never added together. The first counts vehicles with no route, in vehicle-days "
      + "(one vehicle with no route for one day). The second is the detour cost: lost time, then extra kilometres. "
      + "Each bar is drawn against the largest of its kind among the options. The calculation sends every vehicle by the "
      + "fastest route in time, so an action that reopens a road can show a higher detour cost than waiting: a slightly "
      + "quicker route that is longer in kilometres.",
    optionNoRoute: "Vehicles with no route",
    optionCutOff: "People cut off",
    optionExposed: "Output at risk, at most",
    optionDetour: "Detour cost",
    legendNoRoute: "Vehicles with no route, in vehicle-days (a count, not euros)",
    stepLasts: "Counted for",
    stepState: "Roads in this step: ",
    tableCaption: "The numbers: now and for each option",
    tableNow: "Now",
    tableFirstColumn: "What is counted",
    tablePerDay: "per day",
    tableNote: "The first three rows stand beside the detour cost and are never added to it. "
      + "Output at risk, at most, is a ceiling: what a day of full standstill would be worth.",
    // The help of the page: what each part is, how it is reached, what its
    // results mean and where its limits are. It describes only what the page
    // has; a part that is added or taken away is added or taken away here too.
    helpHeading: "Help: how to read this page",
    helpItems: [
      ["What the page shows", "A flood closes roads. This page shows what the closures cost per day as detour cost: the lost time and the extra kilometres of the traffic on the roads that are cut. Detour cost is one part of the indirect loss; lost working time and stopped business are not counted. People cut off and vehicles with no route are counted, never priced."],
      ["Scenario and date", "Choose a scenario at the top. A scenario with several dates has them under the map: the map and every number follow the chosen date. A hypothetical scenario is marked as such beside its name. The address of the page keeps the scenario, the date and the tab, so a reload or a copied address opens the same view."],
      ["The map", "A white line is an open road. A yellow line is a road that is slow, closed or unclear; the pattern of the line says which (open \"Legend\" under the map). Hatching is the water of the chosen date. On the tab \"Options\", a dashed yellow ring marks a road whose status the chosen option changes; a larger dashed ring marks the road you picked. Press a marked road to read under the map what we know about it and how we know it. The buttons + and - and the wheel zoom; with a mouse the map can be dragged. Your zoom stays when you change the tab or the date; \"Whole area\" starts it anew. The chips under the map count the roads by status; press one to bring those roads forward."],
      // The kinds of water a date can have (UI pass of 29 Nov, design plan P8e).
      ["Where the water on the map comes from", "Seen by a satellite on that day (a real event). "
        + "Or a published flood hazard map: how far a flood of a given rarity would reach (a what-if). "
        + "Or a river rise we set ourselves, drawn from a terrain model (an illustration, not validated). "
        + "Where the Global Flood Monitoring is shown, it is a second satellite reading, shown for comparison; it changes no number."],
      ["Names, roads and sources on the map", "A name that the map data give only in Greek or Cyrillic letters is also shown in Latin letters; the Latin form is our own letter-by-letter rendering for reading, not an official name. A main road is drawn wider than a street. Rivers, the state border and road numbers are drawn where the data on hand hold them; the legend says what is missing. The scale bar is the map's own. The lines under the map name whose data the picture is: the flood map of the chosen date with its provider, and the other providers; \"All sources\" opens the full list."],
      ["Playing the dates, keys and the panel", "\"Play the dates\" shows the dates one after another; the slider beside it is the same choice as the date buttons. The space bar starts and stops it, the left and right arrows go one date back or forward, and the keys 1 to 6 open the tabs. On a wide window the map fills the window and the tabs sit in a panel on the right: \"Hide the panel\" gives the map all the room. A slow pulse on the map marks an unclear road whose answer changes the numbers of the date."],
      ["Now", "The number that leads is the people cut off when there are any, otherwise the detour cost per day. \"At most\" before a number means that the traffic behind it was counted on a neighbouring stretch of the same road: read the number as a worst case, not as a proven ceiling. \"Low to high\" is a range: the calculation is run many times with different values of the uncertain inputs; 1 run in 10 falls below \"low\" and 1 in 10 above \"high\"."],
      ["What the number rests on", "Under the lead number, \"What this number rests on\" says in plain words what makes it a worst case: how many roads are unclear and counted as closed, whether the satellite saw water on them, and how many places keep a longer route. \"The corridors behind this cost\" lists each corridor with its extra minutes and kilometres. Where a scenario has several dates, a strip shows the detour cost per day of each date; press a date to choose it."],
      ["Check first", "The roads whose status is unclear. Each is counted as closed until a report arrives. \"Confirmed open\" or \"Confirmed closed\" switches the whole page to the result that the calculation prepared for that answer. The road sections whose answer changes a number shown stand first. One answer is kept at a time, and \"Take the answer back\" returns to the result of the date. \"Show on the map\" marks the road. While an answer is on show, a line under the tabs says so, and the strip of dates keeps every date as the calculation gives it. An answer on this page is not a field report."],
      ["Options", "The options stand in the order the calculation gave them, best first: fewest vehicles with no route, then lowest detour cost. Press the name of an option to see its steps. The two bars of an option count different things and are never added."],
      ["Numbers and sources", "The table holds the numbers for now and for each option. Under it stand the sources of the data, the inputs of the calculation and the traffic of each corridor. Point at any number on the page to read its label and its source."],
      ["The five labels", "Every number says how we know it. Observed: seen or measured. Derived: computed from observed data. Modelled: produced by someone's computer model. Declared: typed in by a user from their own records (the business calculator, a page of its own). Assumed: our own assumption. A number computed from several inputs carries the label of its weakest input."],
      ["What the page does not do", "It computes nothing: every number is read from the results of the calculation. \"Not computed\" means that the calculation gives no value; it never means zero. A scenario that has not been through the calculation shows its map, its records and its options, and no cost."],
      ["For a business", "The link at the top right opens the business calculator, a page of its own, where a business enters its own figures. It opens when this page is opened from the project folder."]
    ],
    // The help of a scenario that is shown from its folder (no results file):
    // the texts that differ. null: the part does not exist for such a scenario.
    helpFolder: {
      "The map": "A line is a road. A road has no status until a record gives it one; the legend under the map (open \"Legend\") names each kind of line. A ring marks the place of a record. Press a marked road, or the ring on it, to read under the map what the record says; a larger dashed ring then marks the road you picked. The buttons + and - zoom; with a mouse the map can be dragged.",
      "Now": "This scenario has no result of the calculation yet. The page shows what the scenario holds for the chosen date, and no cost.",
      "What the number rests on": null,
      "Check first": null,
      "Options": "The options of the scenario as it states them, each with its steps. No calculation has run for them, so they are not ranked and carry no cost on this page.",
      "Numbers and sources": "The sources of the data of the scenario and, where it has them, the traffic of its corridors or its traffic counts. Point at any number on the page to read its label and its source."
    },
    helpRecords: ["Records", "The closure records and the field reports of the scenario: what each says, where and when it holds, and its source. A record placed on a road gives that road its status on the map."],
    legendHeading: "Legend",
    datesName: "Date",
    stripHeading: "Detour cost per day, date by date",
    stripNote: "Each bar is the detour cost per day of its date, drawn against the largest of the dates. Press a date to choose it.",
    stripName: "Cost by date",
    // Where people are cut off on some date, the lead number is the people and the strip follows it.
    stripHeadingPeople: "People cut off, date by date",
    stripNotePeople: "Each bar is the number of people cut off on its date, drawn against the largest of the dates. Where a road counts as closed until someone checks it, the number is a worst case: the text above says how much of it depends on that. Press a date to choose it.",
    stripNamePeople: "People by date",
    stripWithoutAnswer: " The strip shows every date as the calculation gives it, without your answer to \"check first\"; your answer changes the number above.",
    optionRing: "Dashed yellow ring: a road whose status the chosen option changes",
    optionRingAnswered: "While an answer to \"check first\" is on show, the roads that the chosen option changes are not marked.",
    pickRing: "Larger dashed ring: the road you picked",
    calculatorText: "For a business: the calculator",
    calculatorHref: "../../ivan/calc/business.html",
    calculatorHint: "Opens the business calculator, a page of its own. It opens when this page is opened from the project folder.",
    pickShow: "Show on the map",
    pickHide: "Shown on the map",
    leadLabelName: "How we know it",
    modelledName: "Modelled estimate from the gravity model",
    modelledRangeName: "low to high",
    modelledNote: "An estimate from modelled traffic: never added to the counted figures and not used for the ranking.",
    modelledNone: "the calculation gives no modelled estimate here",
    // A modelled line whose main figure lies outside its own range (the
    // engine's main figure comes from the most likely inputs, the range from
    // the runs; a known limit, docs/backlog.md, line T12): the two are named
    // for what they are.
    modelledOutsideName: "Modelled estimate from the gravity model, from the most likely inputs",
    modelledOutsideRangeName: "in the runs of the calculation",
    modelledOutsideWhy: "The first number is computed once from the most likely value of each input; "
      + "the range is that of the many runs with uncertain inputs, so the first number can lie outside it.",
    // A what-if date: the mark of its button, and the premise in sight under the lead.
    whatIfMark: "What-if",
    whatIfBefore: "What-if: the river stands ",
    whatIfAfter: " above its usual level.",
    whatIfNotComputed: "What-if: the river rise of this date: not computed.",
    whatIfNotReal: " Not a forecast, and not a flood that happened.",
    whatIfFloodBefore: "What-if: the flood with a return period of ",
    whatIfFloodAfter: " years of a published flood hazard map.",
    whatIfNoPeriod: "a return period is not given in a form the page reads",
    whatIfMore: "About this what-if",
    // The tag of a river rise: the method did not pass its checks on real
    // events (docs/decisions, 29 Nov 2026), so every such date carries it.
    whatIfIllustration: "Illustration, not validated",
    doubtRest: " elsewhere",
    doubtMore: "Which roads this rests on",
    whatIfNoRise: "a river rise above 0 m is not given in a form the page reads",
    // A road section that a state name lists by its id and that has no name.
    stepUnnamed: "an unnamed road section",
    // The hover text of a line that the page wrote with names: the engine's own words.
    engineWords: "As the calculation names it: ",
    caseSection: "Road section ",
    // The line under the map while no road is picked: a short key of the map
    // (the legend is folded on a low window) and what a press does.
    mapInfoKey: "Yellow line: a road that is slow, closed or unclear. White line: open.",
    mapInfoWater: " Blue hatching: the water of this date.",
    mapInfoPress: " Press a yellow road to read what we know about it.",
    mapInfoFolder: "A line is a road. A ring marks the place of a record. Press the ring, or the road under it, to read what the record says.",
    mapInfoFolderPlain: "A line is a road. A road has no status until a record gives it one.",
    panelsName: "Show",
    panelNames: {
      now: "Now",
      check: "Check first",
      options: "Options",
      records: "Records",
      numbers: "Numbers and sources",
      help: "Help"
    },
    checkHeading: "Check first",
    checkIntro: "These road sections are unclear: each is shown as closed until a report arrives. "
      + "Answer one to see the result the calculation prepared for it.",
    // The same two sentences for test data: nothing there is a result of the calculation.
    checkIntroTestData: "These road sections are unclear: each is shown as closed until a report arrives. "
      + "Answer one to see the numbers the test data hold for it.",
    caseAnswered: " This is a result prepared by the calculation for that answer, not a field report.",
    caseAnsweredTestData: " These numbers are prepared in the test data for that answer. "
      + "They are not a field report and not a result of the calculation.",
    checkNone: "No road section needs a check on this date.",
    checkOrder: "They stand in the order the calculation gave them: check the first one first.",
    // Where the calculation found no loss in acting on the wrong status of
    // its first section, its order ranks nothing, and the page claims none.
    checkOrderPlain: "They stand in the order the calculation gave them.",
    tableRounding: " Each figure is rounded on its own, so two parts can differ from their total by 1.",
    trafficLimitKind: " (a count on a neighbouring stretch of the same road)",
    checkMore: "More unclear road sections",
    // The sections whose answer changes a number shown stand first.
    checkChangesOne: " an answer changes the numbers shown for this date. It stands first.",
    checkChangesMany: " an answer changes the numbers shown for this date. They stand first, in the order the calculation gave them.",
    checkChangesNone: "On this date no single answer changes the numbers shown.",
    checkMoreSame: "More unclear road sections: open or closed, the numbers shown stay the same",
    checkIfEither: "Open or closed",
    checkShownAs: "Shown as closed until a report arrives.",
    checkLoss: "What we lose if we act on the wrong status",
    checkLossClosedFoundOpen: "Planned for closed, found open",
    checkLossOpenFoundClosed: "Planned for open, found closed",
    checkIfClosedButOpen: "If we treat it as closed and it is open:",
    checkIfOpenButClosed: "If we treat it as open and it is closed:",
    checkNotCosted: "Cost of a wrong guess: not worked out for this date.",
    checkSummary: " sections to check. On this date none of them changes the numbers on its own.",
    checkSummaryFold: "Show them",
    waterChannel: "River in its channel (published map)",
    overChannel: "River under the bridge, not on the deck (published map). Unclear until someone looks.",
    mapNotesHeading: "About this map",
    coverageName: "Road checked from space:",
    coverageHow: "How",
    coverageDry: " km dry",
    coverageWet: " km wet",
    coverageUnjudged: " km not judged",
    optionsSame: " nothing on this date",
    optionsSure: "How sure the choice is",
    checkIfOpen: "If it is open",
    checkIfClosed: "If it is closed",
    confirmedOpen: "Confirmed open",
    confirmedClosed: "Confirmed closed",
    takeBack: "Take the answer back",
    reportsHeading: "Field reports",
    reportsNone: "No field report.",
    reportsNotComputed: "Field reports: not computed.",
    reportsOtherDates: "Field reports that hold on another date are not shown for this one.",
    reportsElsewhereOne: "1 field report",
    reportsElsewhereMany: " field reports",
    reportsElsewhereHolds: " holds on ",
    reportsElsewhereHold: " hold on ",
    reportsElsewhereGo: "Show it",
    reportsElsewhereGoMany: "Show them",
    skyKey: "◆ Galileo · ● other systems · hollow = not used",
    skyName: "Satellites the phone saw, seen from above (north at the top, the centre straight overhead)",
    hdopWith: "with Galileo",
    hdopWithout: "without Galileo",
    reportDetails: "Details",
    reportNoLabel: "How we know it: not given",
    reportsHonesty: "A report is marked as measured, replayed from a record, or simulated. "
      + "Nothing here says that a satellite signal was checked as genuine.",
    sourcesHeading: "Where the numbers come from",
    sourceRowsHeading: "Sources of the data",
    sourceRowsHeadingFolder: "Labels and sources",
    sourceNotGiven: "not given",
    inputsHeading: "Inputs of the calculation",
    trafficHeading: "Traffic of each corridor",
    trafficGravityHeading: "Roads with modelled traffic (the gravity estimate)",
    trafficNone: "No traffic in the calculation.",
    trafficNoneFolder: "No corridor in the traffic data of this scenario.",
    trafficNoValue: "no traffic value for this corridor, so it gets no euros",
    trafficAtMost: "At most (counted on a neighbouring stretch of the same road; it prices nothing)",
    atMost: "at most",
    atMostWhy: "At most: the traffic of a corridor behind this figure is a count on a neighbouring stretch of the same road (a worst case, not a proven ceiling)",
    widthsNone: "Importance of the road sections: not computed, so every road that is not open is drawn in the same width.",
    widthNotComputed: "Importance not computed",
    mapNone: "No map for this scenario.",
    mapPositionOrder: "longitude, latitude"
  };

  // The two parts of the detour cost (docs/SPEC.md, requirement C1), in the
  // order of the bar and of its legend. The same field names serve a state's
  // totals (per day) and an option (over its days).
  var PARTS = [
    { id: "time", field: F.lostTime, name: "Lost time", cssClass: "part-time", token: "c-time" },
    { id: "km", field: F.extraKm, name: "Extra kilometres", cssClass: "part-km", token: "c-km" }
  ];
  // The bar of the vehicle-days with no route: a count, drawn apart from the
  // bar of the detour cost and never added to it.
  var NO_ROUTE_BAR = { id: "no_route", cssClass: "part-noroute", token: "c-cannot" };
  // More sections to check than this are folded behind one line.
  var CHECKS_SHOWN = 5;
  // At most this many sections stand first as "an answer changes a number";
  // with more, the list keeps the order of the file.
  var CHECKS_FIRST_MOST = 12;
  // The engine names a state that it made for an answer by listing every
  // section with its status: thousands of characters for a real scenario. A
  // name longer than this is such a listing and is not written as a sentence.
  var STATE_NAME_LONGEST = 120;
  // The inputs of the calculation: the page's own words and unit for each id.
  // An id that is not listed here is shown by its id, without a unit.
  var INPUT_WORDS = {};
  INPUT_WORDS[F.inputValueOfTime] = { name: "Value of one hour of one person's travel", unit: "EUR per person-hour" };
  INPUT_WORDS[F.inputCostPerKm] = { name: "Cost of driving one kilometre, per car", unit: "EUR per km" };
  INPUT_WORDS[F.inputPeoplePerCar] = { name: "People per car", unit: "" };
  INPUT_WORDS[F.inputSlowSpeed] = { name: "Speed on a slow section", unit: "km/h" };
  INPUT_WORDS[F.inputDepthLimit] = { name: "Water depth from which a road is closed", unit: "m" };
  INPUT_WORDS[F.inputOutputPerPerson] = { name: "Output per person per day (behind the output at risk)", unit: "EUR" };

  // Line style of a section by its status, and line width by its importance
  // (docs/design/DESIGN.md, section 7). These are names and sizes for the view;
  // no drawing happens here.
  var LINE = {
    open: { text: "Open", pattern: "solid", token: "white", colour: "#FFFFFF" },
    slow: { text: "Slow", pattern: "long_dashes", token: "sign-yellow", colour: "#FFD500" },
    closed: { text: "Closed", pattern: "short_dashes", token: "sign-yellow", colour: "#FFD500" },
    unclear: { text: "Unclear", pattern: "dots", token: "sign-yellow", colour: "#FFD500" },
    confirmed_open: { text: "Confirmed open", pattern: "solid", token: "white", colour: "#FFFFFF" },
    confirmed_closed: { text: "Confirmed closed", pattern: "short_dashes", token: "sign-yellow", colour: "#FFD500" },
    // a section of the results file whose status is empty or not one of the six
    unknown: { text: "Status not computed", pattern: "solid", token: "white", colour: "#FFFFFF" }
  };
  // The width of a section that is not open (slow, closed, unclear, confirmed
  // closed, status not computed), by its importance. A cut road is what the
  // map is for, so it is the widest line on it: 5 px at low importance still
  // reads on a projector, and each step up is 2 px, a step the eye sees.
  // (Review of 29 Nov 2026: the cut roads were drawn at 2 px, under the open ones.)
  var WIDTH = { low: 5, medium: 7, high: 9 };
  // An open section of the results (open, confirmed open) in one width, below
  // every width of a cut section: an open road is context, whatever its importance.
  var WIDTH_OPEN = 3.5;
  // The casing under a yellow line: a line of the map's ground colour, this
  // much wider, so that yellow reads on the coloured road map.
  var CASING_EXTRA_STATUS = 3;
  var CASING = { token: "land", colour: "#17231E" };   // css/page.css, --land
  var WIDTH_BASE = 1.5; // a road of the map file that the results file does not mention
  // A road map tells a main road from a street by its width. The class of a
  // road is the map file's (OpenStreetMap's "highway"); the page groups the
  // classes into four and draws each group in one width. Every width stays
  // below the widths of a status, so that a status is never taken for a class.
  var ROAD_GROUP = {
    motorway: "major", motorway_link: "major", trunk: "major", trunk_link: "major",
    primary: "major", primary_link: "major",
    secondary: "main", secondary_link: "main",
    tertiary: "local", tertiary_link: "local"
  };
  var ROAD_GROUPS = ["street", "local", "main", "major"];   // drawn in this order, the main roads on top
  var WIDTH_GROUP = { major: 3, main: 2.25, local: 1.5, street: 1 };
  // The kind of a place decides the size of its name; a place of an unknown kind is drawn as a village.
  var PLACE_RANK = { city: 1, town: 2, village: 3, hamlet: 4 };
  // The width of a section that is not open and whose importance is not
  // computed: a width of its own, never the width of an importance, so that
  // it claims none. It is the thinnest of the cut widths (an unknown
  // importance is not drawn louder than a known low one) and the legend of
  // widths names it where other sections carry an importance.
  var WIDTH_NOT_COMPUTED = 4;
  // A record of a scenario folder holds no importance (that is the engine's).
  var WIDTH_OF_RECORD = null;
  // The margin around the affected part of the map, as a share of its own
  // width and height on each side. Display work: it changes no result.
  var FIT_MARGIN = 0.08;
  // More notes of a scenario than this are folded behind one line.
  var NOTES_SHOWN = 3;
  // A source text longer than this is folded behind one line on a record card.
  var SOURCE_SHOWN = 220;
  var EVIDENCE_TEXT = {
    observed: "Water the satellite saw",
    modelled: "Water only in the model",
    field: "A field report",
    record: "A closure record"
  };

  // ===========================================================================
  // SMALL HELPERS
  // ===========================================================================
  function isObject(value) {
    return value !== null && typeof value === "object" && !Array.isArray(value);
  }

  function isNumber(value) {
    return typeof value === "number" && isFinite(value);
  }

  function isText(value) {
    return typeof value === "string" && value.length > 0;
  }

  function read(holder, key) {
    return isObject(holder) && Object.prototype.hasOwnProperty.call(holder, key) ? holder[key] : undefined;
  }

  function list(value) {
    return Array.isArray(value) ? value : [];
  }

  function capital(text) {
    return isText(text) ? text.charAt(0).toUpperCase() + text.slice(1) : "";
  }

  // The entries of a block for one date. A block is either an object keyed by
  // the date id or a plain list whose entries name their date. For a list the
  // answer is a list, empty when no entry is of the date; for an object it is
  // the list under the date, or null when there is none; anything else gives
  // null.
  function perDate(block, dateId) {
    if (Array.isArray(block)) {
      return block.filter(function (entry) {
        var entryDate = read(entry, F.entryDate);
        return entryDate === undefined || entryDate === null || entryDate === dateId;
      });
    }
    if (isObject(block)) {
      var keys = Object.keys(block);
      var key = dateId !== null ? dateId : (keys.length > 0 ? keys[0] : null);
      var entries = key !== null ? read(block, key) : undefined;
      return Array.isArray(entries) ? entries : null;
    }
    return null;
  }

  // ===========================================================================
  // NUMBER FORMATS: 12,360 EUR; 100 %; ranges as "255 to 657"
  // ===========================================================================
  function formatInteger(number) {
    var rounded = Math.round(number);
    var digits = String(Math.abs(rounded)).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    return (rounded < 0 ? "-" : "") + digits;
  }

  // A number that is not money: whole numbers with thousands commas, others as held.
  // The inputs are shown with it: 0.155 EUR per km must read as the file holds it.
  function formatPlain(number) {
    if (Math.round(number) === number) {
      return formatInteger(number);
    }
    var text = String(Math.round(number * 10000) / 10000);
    var pieces = text.split(".");
    var whole = pieces[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    return pieces.length > 1 ? whole + "." + pieces[1] : whole;
  }

  // A result of the model that is not whole (minutes on a corridor, vehicles a
  // day of the gravity estimate): one decimal, "28.8 minutes" where the file
  // holds 28.7632. One decimal is a choice of the page (review of 29 Nov 2026):
  // four read as a precision that a modelled travel time does not have. A
  // number that one decimal would turn into nothing is not shown as "0": it
  // says "under 0.1". Never used for an input: an input reads as the file holds it.
  function formatOneDecimal(number) {
    if (Math.round(number) === number) {
      return formatInteger(number);
    }
    var tenths = Math.round(Math.abs(number) * 10);
    if (tenths === 0) {
      return number < 0 ? "above -0.1" : "under 0.1";
    }
    return (number < 0 ? "-" : "") + formatInteger(Math.floor(tenths / 10)) + "." + (tenths % 10);
  }

  function formatShareOfRepeats(number) {
    return formatPlain(number) + " %";
  }

  function formatCssPercent(share) {
    return (Math.round(share * 10000) / 100) + "%";
  }

  // ===========================================================================
  // FIGURES. Every number of the screen is a "figure": its text, its unit, and
  // the label and source that the results file gives it.
  // ===========================================================================
  function labelOf(holder) {
    var label = read(holder, F.label);
    return isText(label) ? label : null;
  }

  function sourceOf(holder) {
    var source = read(holder, F.source);
    return isText(source) ? source : null;
  }

  function figure(text, unit, holder, prefix) {
    var label = labelOf(holder);
    var source = sourceOf(holder);
    var full = (prefix ? prefix + " " : "") + text + (unit ? " " + unit : "");
    return {
      figure: true,
      computed: true,
      text: text,
      unit: unit || "",
      full: full,
      label: label,
      source: source,
      title: (label || "Label not given") + ". Source: "
        + (source || "not given")
    };
  }

  function hasOwn(holder, key) {
    return isObject(holder) && Object.prototype.hasOwnProperty.call(holder, key);
  }

  function textOf(value) {
    return isText(value) ? value : "";
  }

  // "12 days", "1 day": the unit follows the number, nothing else.
  function unitOfDays(number) {
    return number === 1 ? "day" : "days";
  }

  function notComputed(holder, reason) {
    var source = sourceOf(holder);
    return {
      figure: true,
      computed: false,
      text: TEXT.notComputed,
      unit: "",
      full: TEXT.notComputed,
      label: labelOf(holder),
      source: source,
      title: capital(TEXT.notComputed) + ": " + (reason || "the calculation gives no value") + "."
        + (source ? " Note: " + source : "")
    };
  }

  // The main value of a number of the files: the number itself; for a range,
  // the figure computed from the most likely inputs (F.likely); for a count of
  // traffic, its one value. Nothing stands in for a value that is not there.
  function central(holder) {
    if (isNumber(holder)) {
      return holder;
    }
    var likely = read(holder, F.likely);
    if (isNumber(likely)) {
      return likely;
    }
    var value = read(holder, F.value);
    return isNumber(value) ? value : null;
  }

  // The label and the source of a number: its own, or else those of the
  // object it sits in (contracts/README.md, "How to read a number").
  function cover(value, parent) {
    var by = {};
    by[F.label] = labelOf(value) !== null ? labelOf(value) : labelOf(parent);
    by[F.source] = sourceOf(value) !== null ? sourceOf(value) : sourceOf(parent);
    return by;
  }

  // The number that "parent" holds under "key", as a figure: its main value,
  // with the label and the source that cover it.
  function held(parent, key, unit, format, reason) {
    var value = read(parent, key);
    var by = cover(value, parent);
    var main = central(value);
    if (main === null) {
      return notComputed(by, reason);
    }
    return markedAtMost(figure(atMostWords(parent, key) + (format || formatInteger)(main), unit, by), parent, key);
  }

  // The money figures of a state's totals, of a corridor and of an option
  // that the engine marks as resting on an upper limit: the words "at most"
  // stand before the number, as the engine's mark asks. Counts of vehicles,
  // people and days are not marked: the upper limit prices, it does not count.
  function isAtMost(parent, key) {
    return read(parent, F.atMost) === true
      && [F.lostTime, F.extraKm, F.detourPerDay, F.optionDetour, F.avoided].indexOf(key) !== -1;
  }

  function atMostWords(parent, key) {
    return isAtMost(parent, key) ? TEXT.atMost + " " : "";
  }

  function markedAtMost(made, parent, key) {
    if (isAtMost(parent, key)) {
      made.at_most = true;
      made.title = TEXT.atMostWhy + ". " + made.title;
    }
    return made;
  }

  // A length or a time with one decimal: rounding for the eye, as the euros
  // are rounded to whole euros.
  function formatTenth(number) {
    return formatPlain(Math.round(number * 10) / 10);
  }

  // The same number as its range, low to high.
  function heldRange(parent, key, unit, format, reason) {
    var value = read(parent, key);
    var by = cover(value, parent);
    var low = read(value, F.low);
    var high = read(value, F.high);
    if (!isNumber(low) || !isNumber(high)) {
      return notComputed(by, reason || "the calculation gives no range for this number");
    }
    var show = format || formatInteger;
    return markedAtMost(figure(atMostWords(parent, key) + show(low) + " to " + show(high), unit, by), parent, key);
  }

  // The modelled estimate that "parent" holds in its block F.modelled, under
  // "key", as one line: the main value, its range, and a note. The block's
  // label and source cover both numbers. A null or missing block is "not
  // computed". Nothing is added to it and it replaces no other number.
  function modelledLine(parent, key, unit, reason) {
    var block = read(parent, F.modelled);
    var by = {};
    var trafficLabel = read(block, F.modelledTrafficLabel);
    by[F.label] = isText(trafficLabel) ? trafficLabel : labelOf(block);
    by[F.source] = sourceOf(block);
    var value = read(block, key);
    var main = central(value);
    var low = read(value, F.low);
    var high = read(value, F.high);
    var why = reason || TEXT.modelledNone;
    var made = {
      show: true,
      name: TEXT.modelledName,
      value: main === null ? notComputed(by, why) : figure(formatInteger(main), unit, by),
      range_name: TEXT.modelledRangeName,
      range: (isNumber(low) && isNumber(high))
        ? figure(formatInteger(low) + " to " + formatInteger(high), unit, by)
        : notComputed(by, why),
      note: TEXT.modelledNote
    };
    // The main figure outside its own range: both numbers stay as the file
    // holds them; only their names say what each is, and the hover says why
    // they can differ. Comparing two numbers of the file to choose words is
    // display work. A figure inside its range leaves the line as it was.
    if (main !== null && isNumber(low) && isNumber(high) && (main < low || main > high)) {
      made.name = TEXT.modelledOutsideName;
      made.range_name = TEXT.modelledOutsideRangeName;
      [made.value, made.range].forEach(function (one) {
        one.title += (/\.$/.test(one.title) ? " " : ". ") + TEXT.modelledOutsideWhy;
      });
    }
    return made;
  }

  function sentenceFigure(sentence, holder, reason) {
    return isText(sentence) ? figure(sentence, "", holder) : notComputed(holder, reason);
  }

  // A value of an object that may carry no label (a field report of the
  // results file does not). With a label it is a figure like every other
  // number. Without one it is plain text, drawn the same way, beside a line
  // that says the label is missing: the page gives no label of its own.
  function valueOf(text, unit, holder) {
    var made = figure(text, unit, holder);
    if (made.label === null) {
      made.figure = false;
    }
    return made;
  }

  // ===========================================================================
  // CHOICES
  // ===========================================================================
  // The scenario the page opens with. When dimitar/publish.py was told one
  // (--first <id>), it is the first id of the packed order. Otherwise it is
  // the first scenario of the switch: past before present before future, then
  // the scenarios without a story; inside a group the packed order. A pack
  // without any story therefore opens with the first id of its order.
  function firstScenario(model) {
    var order = list(read(model, "order"));
    if (order.length === 0) {
      return null;
    }
    if (read(read(model, "packed"), F.packedFirstGiven) === true) {
      return order[0];
    }
    var first = order[0];
    var firstRank = pillarRank(model, first);
    order.forEach(function (id) {
      var rank = pillarRank(model, id);
      if (rank < firstRank) {
        first = id;
        firstRank = rank;
      }
    });
    return first;
  }

  function initial(model) {
    return { scenario: firstScenario(model), date: null, option: null, check_first: null };
  }

  function copyChoices(choices) {
    var answer = read(choices, "check_first");
    var scenario = read(choices, "scenario");
    var date = read(choices, "date");
    var option = read(choices, "option");
    var fit = read(choices, "map_fit");
    var panel = read(choices, "panel");
    var picked = read(choices, "picked");
    var copy = {
      scenario: scenario === undefined ? null : scenario,
      date: date === undefined ? null : date,
      option: option === undefined ? null : option,
      check_first: isObject(answer) ? { section: answer.section, answer: answer.answer } : null
    };
    // The fit of the map is in the choices only after the user pressed its
    // button. Without it the map opens on the affected part.
    if (fit === V.fitWhole || fit === V.fitAffected) {
      copy.map_fit = fit;
    }
    // The part of the page on show is in the choices only after the user
    // pressed a tab. Without it the first part that the scenario has opens.
    if (V.panels.indexOf(panel) !== -1) {
      copy.panel = panel;
    }
    // The section that the user picked, in a list or on the map: it is marked
    // on the map and in the list, and the map says what we know about it.
    if (isText(picked)) {
      copy.picked = picked;
    }
    // The status that the user brought forward on the map (the other roads
    // are drawn fainter). Not kept over another scenario.
    var focus = read(choices, "focus");
    if (isText(focus)) {
      copy.focus = focus;
    }
    return copy;
  }

  // Actions:
  //   { type: "choose_scenario", id }
  //   { type: "choose_date", id }         (keep: true on the date that is on show)
  //   { type: "choose_option", id }
  //   { type: "answer_check_first", section, answer: "open" | "closed" }
  //   { type: "clear_check_first", section }      (section may be left out)
  //   { type: "choose_map_fit", fit: "whole" | "affected" }
  //   { type: "choose_panel", id: one of V.panels }
  //   { type: "pick_section", id }        (the same id again takes the pick back)
  //   { type: "focus_status", status }  (a status of the map brought forward; the same again takes it back)
  // One answer is kept at a time: the results file prepares one result per
  // crossing, not one per combination of crossings.
  function reduce(choices, action) {
    var next = copyChoices(choices);
    var type = read(action, "type");
    if (type === "choose_scenario") {
      if (next.scenario !== action.id) {
        next.scenario = action.id;
        next.date = null;
        next.option = null;
        next.check_first = null;
        delete next.map_fit;
        delete next.panel;
        delete next.picked;
        delete next.focus;
      }
    } else if (type === "focus_status") {
      // The same status again takes the focus back.
      if (isText(action.status) && next.focus !== action.status) {
        next.focus = action.status;
      } else {
        delete next.focus;
      }
    } else if (type === "pick_section") {
      if (isText(action.id) && next.picked !== action.id) {
        next.picked = action.id;
      } else {
        delete next.picked;
      }
    } else if (type === "choose_panel") {
      if (V.panels.indexOf(action.id) !== -1) {
        next.panel = action.id;
      }
    } else if (type === "choose_map_fit") {
      if (action.fit === V.fitWhole || action.fit === V.fitAffected) {
        next.map_fit = action.fit;
      }
    } else if (type === "choose_date") {
      if (next.date !== action.id) {
        next.date = action.id;
        // "keep" marks the button of the date that is on show already (the
        // page opens on its first date before any date is chosen): nothing
        // of that date is thrown away.
        if (action.keep !== true) {
          next.check_first = null;
          delete next.picked;
        }
      }
    } else if (type === "choose_option") {
      next.option = action.id;
    } else if (type === "answer_check_first") {
      if (action.answer === "open" || action.answer === "closed") {
        next.check_first = { section: action.section, answer: action.answer };
      }
    } else if (type === "clear_check_first") {
      if (action.section === undefined || action.section === null
          || (next.check_first !== null && next.check_first.section === action.section)) {
        next.check_first = null;
      }
    }
    return next;
  }

  // ===========================================================================
  // PICKING FROM THE RESULTS FILE
  // ===========================================================================
  function datesOf(results) {
    var dates = list(read(read(results, F.scenario), F.scenarioDates)).map(function (entry) {
      if (isObject(entry)) {
        var id = read(entry, F.dateId);
        var label = read(entry, F.dateLabel);
        var state = read(entry, F.dateState);
        return {
          id: id, label: isText(label) ? label : String(id), state: state === undefined ? null : state,
          allUnclearOpen: isText(read(entry, F.dateAllUnclearOpen)) ? read(entry, F.dateAllUnclearOpen) : null,
          // A date that holds the block is a what-if date, also when the
          // block cannot be read: its premise then reads "not computed".
          hasWhatIf: hasOwn(entry, F.dateWhatIf),
          whatIf: read(entry, F.dateWhatIf),
          short: isText(read(entry, F.dateShort)) ? read(entry, F.dateShort) : null,
          group: isText(read(entry, F.dateGroup)) ? read(entry, F.dateGroup) : null,
          what: isText(read(entry, F.dateWhat)) ? read(entry, F.dateWhat) : null
        };
      }
      return { id: entry, label: String(entry), state: null, allUnclearOpen: null, hasWhatIf: false, whatIf: undefined, short: null, group: null, what: null };
    });
    return dates;
  }

  // A state is found by its id, never by its position in the file.
  function stateById(results, id) {
    if (id === undefined || id === null) {
      return null;
    }
    var states = list(read(results, F.states));
    for (var i = 0; i < states.length; i += 1) {
      if (read(states[i], F.stateId) === id) {
        return states[i];
      }
    }
    return null;
  }

  // The option rows of a block for one date: a list with at least one row, or
  // null when the file holds none (the options are then "not computed").
  function optionsOf(block, dateId) {
    var rows = perDate(block, dateId);
    return (Array.isArray(rows) && rows.length > 0) ? rows.filter(isObject) : null;
  }

  // The entries of a list by their id.
  function byIdOf(entries, idKey) {
    var found = {};
    list(entries).forEach(function (entry) {
      var id = read(entry, idKey);
      if (id !== undefined && id !== null) {
        found[id] = entry;
      }
    });
    return found;
  }

  // What is on show: the state of the date with the options of the date, or
  // the prepared state and options of the answer to "check first".
  //   state, totals, name   the state on show, its totals and its name
  //   sections              its sections; under an answer, the sections of the
  //                         date's own state with those of the answer's state
  //                         laid over them by id
  //   baseSections          the sections of the date's own state
  //   places                the places of the date's own state (for the names)
  //   options               the option rows on show, or null ("not computed")
  //   baseOptions           the option rows of the date
  //   checks                the "check first" entries of the date, as sorted by the engine
  //   answered, answer      the entry that was answered and the answer, or null
  function shownResult(results, date, answer) {
    var dateId = date !== null ? date.id : null;
    var baseState = date !== null ? stateById(results, date.state) : null;
    var baseSections = list(read(baseState, F.stateSections)).filter(isObject);
    var baseOptions = optionsOf(read(results, F.options), dateId);
    var checks = (perDate(read(results, F.checkFirst), dateId) || []).filter(isObject);
    var answered = null;
    if (answer !== null) {
      for (var i = 0; i < checks.length; i += 1) {
        if (read(checks[i], F.checkSection) === answer.section) {
          answered = checks[i];
          break;
        }
      }
    }
    var shown = {
      state: baseState,
      totals: read(baseState, F.stateTotals),
      baseTotals: read(baseState, F.stateTotals),
      name: read(baseState, F.stateName),
      sections: baseSections,
      baseSections: baseSections,
      places: list(read(baseState, F.statePlaces)).filter(isObject),
      // The engine's result for the date with every unclear section open, or
      // null: the other end of the figures (first written by gpenchev).
      bestEnd: date !== null && date.allUnclearOpen !== null ? stateById(results, date.allUnclearOpen) : null,
      options: baseOptions,
      baseOptions: baseOptions,
      checks: checks,
      answered: null,
      answer: null
    };
    if (answered === null) {
      return shown;
    }
    var branch = read(answered, answer.answer === "open" ? F.checkIfOpen : F.checkIfClosed);
    var branchState = stateById(results, read(branch, F.branchState));
    // The totals of the answer: those of its state, found by id; where the
    // file does not hold that state, the copy that the entry itself carries.
    var totals = read(branchState, F.stateTotals);
    var over = byIdOf(read(branchState, F.stateSections), F.sectionId);
    shown.state = branchState;
    shown.totals = isObject(totals) ? totals : read(branch, F.branchTotals);
    shown.name = read(branchState, F.stateName);
    shown.sections = baseSections.map(function (entry) {
      var id = read(entry, F.sectionId);
      // The answer's entry holds only what the answer changes (id, status,
      // evidence): it is laid over the date's own entry, which keeps the
      // name, the bridge and the rest of the section's description.
      return hasOwn(over, id) ? Object.assign({}, entry, over[id]) : entry;
    });
    shown.options = optionsOf(read(branch, F.branchOptions), dateId);
    shown.answered = answered;
    shown.answer = answer.answer;
    return shown;
  }

  // The option rows in the order of the engine's rank. The page ranks
  // nothing: rows without a rank keep the order of the file, and the screen
  // then claims no order.
  // Where only some options have a rank (the engine gives none to an option
  // that it could not cost), the ranked ones stand first in the engine's
  // order and the others follow in the order of the file; "unranked" holds
  // those others, for the note that names them.
  function inOrder(options) {
    var hasRank = function (option) { return isNumber(read(option, F.optionRank)); };
    var withRank = options.filter(hasRank);
    var without = options.filter(function (option) { return !hasRank(option); });
    if (withRank.length === 0) {
      return { rows: options.slice(), ranked: false, unranked: without };
    }
    var withIndex = withRank.map(function (option, index) { return { option: option, index: index }; });
    withIndex.sort(function (a, b) {
      var first = read(a.option, F.optionRank);
      var second = read(b.option, F.optionRank);
      return first === second ? a.index - b.index : (first < second ? -1 : 1);
    });
    return {
      rows: withIndex.map(function (item) { return item.option; }).concat(without),
      ranked: true,
      unranked: without
    };
  }

  // ===========================================================================
  // THE PARTS OF THE SCREEN
  // ===========================================================================
  // The banner always says what kind of scenario this is. The kind is read
  // without regard to capitals and spaces around it. A kind that the file does
  // not give, or gives as another word, is said to be "not computed": the page
  // never guesses whether a scenario is real or hypothetical.
  function buildBanner(results) {
    var scenario = read(results, F.scenario);
    var held = read(scenario, F.scenarioKind);
    var kind = isText(held) ? held.trim().toLowerCase() : "";
    var banner = read(scenario, F.scenarioBanner);
    var hypothetical = kind === V.kindHypothetical;
    var real = kind === V.kindReal;
    var kindText = hypothetical ? TEXT.hypothetical : (real ? TEXT.real : TEXT.kindUnknown);
    var text = isText(banner) ? banner : kindText;
    if (text.toLowerCase().indexOf(kindText.toLowerCase()) === -1) {
      text = kindText + ((hypothetical || real) ? ": " : ". ") + text;
    }
    return {
      kind: hypothetical ? "hypothetical" : (real ? "real" : "unknown"),
      kind_text: kindText,
      text: text,
      hypothetical: hypothetical,
      name: isText(read(scenario, F.scenarioName)) ? read(scenario, F.scenarioName) : ""
    };
  }

  // The notice of test data: one short plain sentence. The long note that a
  // test file carries about itself is for the people who read the file; it is
  // not put on the screen.
  function buildNotice(results) {
    var on = read(results, F.fixture) === true;
    return {
      on: on,
      heading: on ? TEXT.testData : "",
      text: on ? TEXT.testDataSentence : ""
    };
  }

  // The "story" of a scenario: the block of its map file, or, where the map
  // file has none, the block that the test data add for it.
  function storyOf(model, id) {
    var own = read(read(read(model, "maps"), id), F.mapStory);
    if (isObject(own)) {
      return { story: own, testData: false };
    }
    var added = read(read(model, "stories"), id);
    if (isObject(added)) {
      return { story: added, testData: true };
    }
    return { story: null, testData: false };
  }

  function pillarOf(story) {
    var held = read(story, F.storyPillar);
    var word = isText(held) ? held.trim().toLowerCase() : "";
    return V.pillars.indexOf(word) !== -1 ? word : null;
  }

  // The place of a scenario in the order of the demo: 0 past, 1 present,
  // 2 future, 3 for a scenario without a pillar.
  function pillarRank(model, id) {
    var pillar = pillarOf(storyOf(model, id).story);
    return pillar === null ? V.pillars.length : V.pillars.indexOf(pillar);
  }

  function buildStory(found) {
    var story = found.story;
    if (!isObject(story)) {
      return {
        on: false, pillar: null, pillar_text: "", heading: "", moment: "", question: "",
        text: [], facts: [], test_data: false, test_data_text: ""
      };
    }
    var pillar = pillarOf(story);
    var pillarText = pillar !== null ? V.pillarText[pillar] : "";
    var moment = textOf(read(story, F.storyMoment));
    return {
      on: true,
      pillar: pillar,
      pillar_text: pillarText,
      heading: [pillarText, moment].filter(isText).join(". "),
      moment: moment,
      question: textOf(read(story, F.storyQuestion)),
      text: list(read(story, F.storyText)).filter(isText),
      facts: list(read(story, F.storyFacts)).filter(function (fact) {
        return isText(read(fact, F.factText));
      }).map(function (fact) {
        return figure(read(fact, F.factText), "", fact);
      }),
      test_data: found.testData,
      test_data_text: found.testData ? TEXT.storyTestData : ""
    };
  }

  // The scenario switch: past, present, future, then the scenarios without a
  // story, each group in the packed order. No scenario is named in this code:
  // the pillar is the word that the story of the scenario holds.
  function buildScenarios(model, chosenId) {
    var items = list(read(model, "order")).map(function (id, index) {
      var results = read(read(model, "results"), id);
      var calculated = isObject(results);
      var scenario = calculated ? read(results, F.scenario)
        : read(read(read(model, "folders"), id), F.folderScenario);
      var name = read(scenario, F.scenarioName);
      var pillar = pillarOf(storyOf(model, id).story);
      return {
        index: index,
        rank: pillar === null ? V.pillars.length : V.pillars.indexOf(pillar),
        item: {
          id: id,
          name: isText(name) ? name : String(id),
          pillar: pillar,
          pillar_text: pillar !== null ? V.pillarText[pillar] : "",
          test_data: read(calculated ? results : scenario, F.fixture) === true,
          calculated: calculated,
          chosen: id === chosenId,
          action: { type: "choose_scenario", id: id }
        }
      };
    });
    items.sort(function (a, b) {
      return a.rank !== b.rank ? a.rank - b.rank : a.index - b.index;
    });
    return items.map(function (entry) { return entry.item; });
  }

  // The label of a date in two lines, for the timeline under the map: the
  // words before a bracket and the words inside it ("19 Feb 2026 (Sentinel-1,
  // 16:07 UTC)"). A label without a bracket is one line. Nothing is added to
  // the label of the file and nothing of it is left out.
  function twoLines(label) {
    var text = isText(label) ? label : "";
    var open = text.indexOf(" (");
    if (open > 0 && text.charAt(text.length - 1) === ")") {
      return { main: text.slice(0, open), sub: text.slice(open + 2, -1) };
    }
    return { main: text, sub: "" };
  }

  // The action of a date button. The button of the date that is on show
  // carries "keep", so that pressing it throws nothing away.
  function dateAction(id, chosenId) {
    return id === chosenId ? { type: "choose_date", id: id, keep: true } : { type: "choose_date", id: id };
  }

  // The groups of the dates that the scenario lists, in its order, each with
  // the dates whose "group" names it. Null when the scenario lists none, when
  // a date names no group or a group that is not listed: the dates are then
  // drawn as before, one row, so that no date is lost from sight.
  function groupsOfDates(dates, groupList) {
    var groups = list(groupList).filter(function (entry) {
      return isObject(entry) && isText(read(entry, F.groupId));
    });
    if (groups.length === 0 || dates.length === 0) {
      return null;
    }
    var ids = groups.map(function (entry) { return read(entry, F.groupId); });
    var known = dates.every(function (date) { return date.group !== null && ids.indexOf(date.group) !== -1; });
    return known ? groups : null;
  }

  function buildDates(dates, chosenId, groupList) {
    var groups = groupsOfDates(dates, groupList);
    var items = dates.map(function (date, index) {
      var lines = twoLines(date.label);
      var item = {
        id: date.id,
        label: date.label,
        main: groups !== null && date.short !== null ? date.short : lines.main,
        sub: groups !== null && date.short !== null ? "" : lines.sub,
        chosen: date.id === chosenId,
        action: dateAction(date.id, chosenId)
      };
      // Only a what-if date gains these, so that every other date is as
      // before. In groups the group's name says it once, so no sub-mark.
      if (date.hasWhatIf) {
        item.what_if = true;
        if (groups === null) {
          item.mark = TEXT.whatIfMark;
        }
      }
      if (groups !== null) {
        // Where the group changes along the file's order: a gap on the slider.
        item.group_start = index > 0 && dates[index - 1].group !== date.group;
      }
      return item;
    });
    var made = { show: dates.length > 1, name: TEXT.datesName, items: items };
    if (groups !== null) {
      made.groups = groups.map(function (entry) {
        var id = read(entry, F.groupId);
        var tag = read(entry, F.groupTag);
        return {
          id: id,
          name: isText(read(entry, F.groupName)) ? read(entry, F.groupName) : "",
          tag: isText(tag) ? tag : null,
          illustration: isText(tag),
          items: items.filter(function (item, index) { return dates[index].group === id; })
        };
      }).filter(function (group) { return group.items.length > 0; });
      var chosen = dates.filter(function (date) { return date.id === chosenId; })[0];
      made.chosen_label = chosen ? chosen.label : "";
    }
    return made;
  }

  // The premise of a what-if date, in sight under the lead: one sentence
  // around the file's own river rise, and the rise as a figure with the
  // premise's label and source. A block without a rise above 0 m that the page
  // reads gives "not computed", never a default rise. Null for any other date.
  // The what-if as a stamp beside the lead number (design plan P2): the word
  // "What-if"; the tag "Illustration, not validated" for a river rise (a
  // block without a kind is a river rise: the only kind before 29 Nov); the
  // premise as the folder writes it, or else the page's sentence around the
  // file's own number; and the date's long text, for a fold.
  function buildWhatIf(date) {
    if (date === null || !date.hasWhatIf) {
      return null;
    }
    var block = isObject(date.whatIf) ? date.whatIf : null;
    var floodMap = read(block, F.whatIfKind) === "flood-map";
    var made;
    if (floodMap) {
      var period = read(block, F.whatIfReturnPeriod);
      made = isNumber(period) && period > 0
        ? { value: figure(formatPlain(period), "years", block) }
        : { value: notComputed(block, TEXT.whatIfNoPeriod) };
      made.text = made.value.computed
        ? TEXT.whatIfFloodBefore + made.value.text + TEXT.whatIfFloodAfter + TEXT.whatIfNotReal
        : TEXT.whatIfNotComputed + TEXT.whatIfNotReal;
    } else {
      var rise = read(block, F.whatIfRise);
      if (!isNumber(rise) || rise <= 0) {
        made = { text: TEXT.whatIfNotComputed + TEXT.whatIfNotReal, value: notComputed(block, TEXT.whatIfNoRise) };
      } else {
        var value = figure(formatPlain(rise), "m", block);
        made = { text: TEXT.whatIfBefore + value.full + TEXT.whatIfAfter + TEXT.whatIfNotReal, value: value };
      }
    }
    var premise = read(block, F.whatIfPremise);
    if (isText(premise) && premise.trim().length > 0) {
      made.text = premise;
    }
    made.stamp = TEXT.whatIfMark;
    made.tag = floodMap ? null : TEXT.whatIfIllustration;
    made.premise = made.text;
    made.more_heading = TEXT.whatIfMore;
    made.more_text = date.what !== null ? date.what : "";
    return made;
  }

  // The people cut off whose count rests on unchecked road sections, as two
  // parts of one bar (design plan P3): the engine's two numbers, its reason,
  // and the way to "check first". The two numbers size the parts (display
  // work); nothing is subtracted. Null where the state holds no block.
  function buildInDoubt(state) {
    // The engine writes the block into the totals of the date's own state
    // (docs/SPEC.md, section 4.4).
    var block = read(read(state, F.stateTotals), F.stateLeadInDoubt);
    if (!isObject(block)) {
      return null;
    }
    var doubt = held(block, F.doubtPeople, TEXT.unitPeople, formatPlain);
    var firm = held(block, F.doubtFirm, TEXT.unitPeople, formatPlain);
    var reason = read(block, F.doubtReason);
    return {
      doubt: doubt,
      firm: firm,
      grow_doubt: isNumber(read(block, F.doubtPeople)) ? read(block, F.doubtPeople) : null,
      grow_firm: isNumber(read(block, F.doubtFirm)) ? read(block, F.doubtFirm) : null,
      reason: isText(reason) ? reason : "",
      rest_text: firm.computed ? firm.full + TEXT.doubtRest : "",
      action: { type: "choose_panel", id: "check" },
      // The note on the unclear sections, moved here from "rests on".
      note: "",
      more_heading: TEXT.doubtMore
    };
  }

  // The detour cost per day of every date of the scenario, side by side: one
  // row per date, with a bar. Each number is read from the totals of that
  // date's own state, as the lead number of that date is; the bar is that
  // number against the largest of the dates (the same scaling as the bars of
  // the options: the one scaling of numbers on the page). A press on a row
  // chooses its date. A scenario with one date, or without a results file,
  // has no such strip. The strip counts what the lead counts: the people cut
  // off when there are any on some date of the scenario, otherwise
  // the detour cost per day. Where the lead of a date is
  // the people and the detour cost is the same for several dates, a strip of
  // cost would show nothing; the people tell the dates apart.
  function buildStrip(results, dates, chosenId, calculated, answered) {
    var numbers = [];
    var byPeople = dates.some(function (date) {
      var people = read(read(stateById(results, date.state), F.stateTotals), F.peopleCutOff);
      return isNumber(people) && people > 0;
    });
    var rows = dates.map(function (date) {
      var totals = read(stateById(results, date.state), F.stateTotals);
      numbers.push(central(read(totals, byPeople ? F.peopleCutOff : F.detourPerDay)));
      return {
        id: date.id,
        // The short name of the date where the file gives one: seven long
        // labels with one beginning cannot be told apart in a narrow column.
        main: date.short !== null ? date.short : twoLines(date.label).main,
        label: date.label,
        chosen: date.id === chosenId,
        value: byPeople
          ? held(totals, F.peopleCutOff, TEXT.unitPeople, formatPlain)
          : held(totals, F.detourPerDay, TEXT.unitPerDay, formatInteger),
        action: dateAction(date.id, chosenId)
      };
    });
    var largest = null;
    numbers.forEach(function (number) {
      if (isNumber(number) && (largest === null || number > largest)) { largest = number; }
    });
    rows.forEach(function (row, index) {
      row.share = shareOf(numbers[index], largest !== null && largest > 0 ? largest : null);
      row.width = row.share === null ? "0%" : formatCssPercent(row.share);
    });
    return {
      show: calculated && rows.length > 1 && numbers.some(isNumber),
      name: byPeople ? TEXT.stripNamePeople : TEXT.stripName,
      heading: byPeople ? TEXT.stripHeadingPeople : TEXT.stripHeading,
      by: byPeople ? "people" : "cost",
      // Under an answer the lead number is the answer's; the strip stays the
      // dates as the file gives them, and says so.
      note: (byPeople ? TEXT.stripNotePeople : TEXT.stripNote) + (answered ? TEXT.stripWithoutAnswer : ""),
      rows: rows
    };
  }

  // The statuses as the engine writes them in the name of a state
  // ("closed", "confirmed open").
  var STATUS_WORDS = V.statuses.map(function (status) { return status.replace(/_/g, " "); });

  // A state name in the words of the screen. The engine names a state that
  // has no name of its own by listing its sections by id ("X1 closed, X2
  // confirmed open"), or, for an answer to "check first" whose listing is too
  // long, "the unnamed section <id>: confirmed closed". Where EVERY piece of
  // such a name is the id of a section of the date followed by a status, the
  // id gives way to the name the page has for that section (in Latin letters,
  // as the rows of "check first" write it), or "an unnamed road section"
  // where it has none: no name is guessed. Pieces that read the same are said
  // once, with their count of sections. Any other name comes back as written.
  // Until the engine names sections by their roads (said for later), this is
  // display work on the engine's own words. "names": the names of the sections
  // of the date, by id. Gives { text, changed }.
  function namedState(name, names) {
    if (!isText(name)) {
      return { text: "", changed: false };
    }
    var single = /^the unnamed section (\S+): (.+)$/.exec(name);
    var pieces = single !== null ? [{ id: single[1], status: single[2], join: ": " }]
      : name.split(", ").map(function (piece) {
        var at = piece.indexOf(" ");
        return { id: at > 0 ? piece.slice(0, at) : piece, status: at > 0 ? piece.slice(at + 1) : "", join: " " };
      });
    // A section whose row of the date carries no name field at all is not
    // known by name: the name is then left as written. A name field that is
    // null or empty says the road has no name.
    var listing = pieces.every(function (piece) {
      return hasOwn(names, piece.id) && names[piece.id] !== undefined && STATUS_WORDS.indexOf(piece.status) !== -1;
    });
    if (!listing) {
      return { text: name, changed: false };
    }
    var said = [];
    var times = {};
    pieces.forEach(function (piece) {
      var named = names[piece.id];
      var words = (isText(named) ? latinOf(named) : TEXT.stepUnnamed) + piece.join + piece.status;
      if (!hasOwn(times, words)) {
        said.push(words);
        times[words] = 0;
      }
      times[words] += 1;
    });
    return {
      text: said.map(function (words) {
        return times[words] > 1 ? words + " (" + formatPlain(times[words]) + " sections)" : words;
      }).join(", "),
      changed: true
    };
  }

  // True when the state on show is the engine's state of the answer alone:
  // its name is "<name of the section, or 'the unnamed section <id>'>:
  // confirmed open|closed" (ivan/engine/run.py, the answer states of "check
  // first"). The line of the case says that answer, so it is not said twice.
  function isAnswerOnly(shown, names) {
    if (shown.answered === null || !isText(shown.name)) {
      return false;
    }
    var section = read(shown.answered, F.checkSection);
    var named = names[section];
    var answerWords = shown.answer === "open" ? "confirmed open" : "confirmed closed";
    return shown.name === (isText(named) ? named : "the unnamed section " + String(section)) + ": " + answerWords;
  }

  // The lead number (requirement C6): the people cut off lead when there are
  // any; otherwise the detour cost per day leads. Choosing which number
  // stands first is not arithmetic: both numbers are the engine's.
  // "why" is given only for a scenario whose calculation has not run: the
  // reason that every figure of the lead then carries. "names": the names of
  // the sections of the date, by id (for the name of the state).
  // "hideDate": true on a what-if date, whose stamp says what its label says.
  function buildLead(shown, dateLabel, why, names, hideDate) {
    var totals = shown.totals;
    var people = read(totals, F.peopleCutOff);
    var peopleLead = isNumber(people) && people > 0;
    var value = peopleLead
      ? held(totals, F.peopleCutOff, TEXT.unitPeople, formatPlain, why)
      : held(totals, F.detourPerDay, TEXT.unitPerDay, formatInteger, why);
    // A count has no range; the detour cost has one.
    var range = peopleLead ? null : heldRange(totals, F.detourPerDay, TEXT.unitPerDay, formatInteger, why);
    var stateName = shown.name;
    var pieces = [];
    if (dateLabel && !hideDate) { pieces.push(dateLabel + "."); }
    if (!isText(stateName)) {
      pieces.push(capital(TEXT.notComputed) + ".");
    } else if (stateName !== dateLabel && stateName.length <= STATE_NAME_LONGEST && !isAnswerOnly(shown, names)) {
      // Under an answer the name of a state lists its sections: with their names.
      pieces.push(capital(namedState(stateName, names).text) + ".");
    }
    var rangeText = "";
    if (range !== null) {
      rangeText = range.computed ? "Low to high: " + range.full : "Range: " + TEXT.notComputed;
    }
    return {
      kind: peopleLead ? "people" : "cost",
      heading: peopleLead ? TEXT.leadHeadingPeople : TEXT.leadHeading,
      meaning: peopleLead ? TEXT.leadMeaningPeople : TEXT.leadMeaningCost,
      scope: TEXT.scopeShort,
      // The words before the label of the lead number, where the file gives one.
      label_name: TEXT.leadLabelName,
      calculated: true,
      no_calculation_text: "",
      value: value,
      unit: peopleLead ? TEXT.unitPeople : TEXT.unitPerDay,
      sentence: pieces.join(" "),
      range: range,
      range_text: rangeText,
      // After an answer: the figure of the date before it, so the change an
      // answer makes is seen where it happens. "" without an answer.
      before_text: beforeAnswer(shown, peopleLead),
      // The modelled estimate of the state on show: its own line, under the lead.
      modelled: modelledLine(totals, F.detourPerDay, TEXT.unitPerDay, why)
    };
  }

  // The lead figure of the date without the answer, as the file holds it:
  // "26,829 people cut off before your answer". "" where there is no answer,
  // where the file holds no such figure, or where it equals the one on show.
  function beforeAnswer(shown, peopleLead) {
    if (shown.answered === null || !isObject(shown.baseTotals)) {
      return "";
    }
    var people = read(shown.baseTotals, F.peopleCutOff);
    if (isNumber(people) && people > 0) {
      if (peopleLead && people === read(shown.totals, F.peopleCutOff)) {
        return "";
      }
      return formatPlain(people) + " people cut off " + TEXT.beforeAnswer;
    }
    var detour = central(read(shown.baseTotals, F.detourPerDay));
    if (!isNumber(detour) || (!peopleLead && detour === central(read(shown.totals, F.detourPerDay)))) {
      return "";
    }
    return formatInteger(detour) + " " + TEXT.unitPerDay + " of detour cost " + TEXT.beforeAnswer;
  }

  // What the lead number rests on: short sentences that stand in sight beside
  // it. Each says something that the results file holds; nothing is computed
  // beyond counting the sections and places that the sentence names.
  //  - "at most": the mark of the engine on the totals of the state;
  //  - how many sections are unclear and so counted as closed, and on how many
  //    of them the evidence is the model, not the satellite;
  //  - how many places keep a route to the main town that is longer, and the
  //    longest of them (for the date's own state only: the places of an
  //    answer's state are not what is on show).
  // "notPlaced": the closures that the date of the file lists as reported but
  // not placed on the road network ("closed_but_not_placed"), named as the
  // file names them: the figures then leave them out and are a lower bound.
  // "date": the date on show; a what-if date puts its premise first, with the
  // premise's own label and source, as the file writes them.
  // "dateEntry": the date's own entry of the results file; its
  // "water_evidence" sentences close the block.
  // "inDoubt": the bar of the people in doubt (buildInDoubt) or null; where
  // it stands, the note on the unclear sections moves into its fold.
  // "hypothetical": the scenario is a what-if, so no satellite looked at its
  // dates and the note on unclear sections claims no satellite look.
  function buildRestsOn(shown, checks, notPlaced, date, dateEntry, inDoubt, hypothetical) {
    var notes = [];
    // A what-if date's premise stands as the stamp at the lead number, so it
    // is not said again here.
    if (read(shown.totals, F.atMost) === true) {
      notes.push(TEXT.restsAtMost);
    }
    var unclear = shown.sections.filter(function (entry) {
      return read(entry, F.sectionStatus) === V.statusUnclear;
    });
    if (unclear.length > 0) {
      var modelled = unclear.filter(function (entry) {
        return read(entry, F.sectionEvidence) === V.evidenceModelled;
      }).length;
      var text = unclear.length === 1
        ? "1 road section is unclear and is counted as closed until a report arrives."
        : formatPlain(unclear.length) + " road sections are unclear and are counted as closed until a report arrives.";
      if (hypothetical && modelled > 0 && modelled === unclear.length) {
        text = unclear.length === 1
          ? "1 road section stands in modelled water and counts as closed until someone checks it."
          : formatPlain(unclear.length) + " road sections stand in modelled water and count as closed until someone checks them.";
      } else if (hypothetical && modelled > 0) {
        text += " " + formatPlain(modelled) + " of them stand in modelled water only.";
      } else if (modelled > 0) {
        text += modelled === unclear.length
          ? " On none of them did the satellite see water: the water is in the flood model only, or the section is a bridge over water."
          : " On " + formatPlain(modelled) + " of them the satellite saw no water: the water is in the flood model only, or the section is a bridge over water.";
      }
      // "checks": how many rows of "check first" there are and for how many
      // the two prepared results differ (counted by buildCheckFirst).
      if (checks && checks.total > 0 && checks.changing === checks.total) {
        text += TEXT.restsCheckEach;
      } else if (checks && checks.total > 0 && checks.changing > 0) {
        text += " For " + formatPlain(checks.changing) + " of the " + formatPlain(checks.total) + TEXT.restsCheckSome;
      } else if (checks && checks.total > 0 && checks.all_same) {
        text += TEXT.restsCheckNone;
      } else {
        text += TEXT.restsCheckPlain;
      }
      if (inDoubt) {
        inDoubt.note = text;
      } else {
        notes.push(text);
      }
      // The other end of the detour cost: two figures of the file side by
      // side. The page reads both and computes nothing. Not said while an
      // answer is on show (the figure on show is then neither end). Said
      // only where the other end is the lower figure: where a closed road
      // leaves vehicles with no route, they are counted and not priced, so
      // opening it can raise the priced cost, and "between the two" would
      // then be false.
      var bestCost = shown.answered === null ? read(read(read(shown.bestEnd, F.stateTotals), F.detourPerDay), F.likely) : undefined;
      var worstCost = read(read(shown.totals, F.detourPerDay), F.likely);
      if (isNumber(bestCost) && isNumber(worstCost) && Math.round(bestCost) < Math.round(worstCost)) {
        notes.push(TEXT.restsBestEndStart + formatInteger(bestCost) + " EUR per day, against " + formatInteger(worstCost)
          + TEXT.restsBestEndEnd);
      }
    }
    if (shown.answered === null) {
      var longer = 0;
      var longest = null;
      var longestName = null;
      shown.places.forEach(function (place) {
        var minutes = read(place, F.placeMinutes);
        if (isNumber(minutes) && minutes > 0) {
          longer += 1;
          if (longest === null || minutes > longest) {
            longest = minutes;
            longestName = read(place, F.placeName);
          }
        }
      });
      if (longer > 0) {
        notes.push((longer === 1 ? "1 place keeps" : formatPlain(longer) + " places keep")
          + " a route to the main town that is longer than usual; the longest is +" + formatTenth(longest)
          + " minutes" + (isText(longestName) ? " (" + longestName + ")" : "") + ". Their people are not counted as cut off.");
      }
    }
    // A closure is said in the folder's own words where it gives them; its
    // id stands only where it gives none.
    var placedNames = read(dateEntry, F.dateClosedNotPlacedNames);
    var unplaced = list(notPlaced).filter(isText).map(function (id) {
      var words = read(placedNames, id);
      return isText(words) ? words : id;
    });
    if (unplaced.length > 0) {
      notes.push(TEXT.restsNotPlaced + unplaced.join("; ") + ".");
    }
    // The engine's sentences on the evidence of the date, last and as written.
    // They are about the date's products, so they stand also under an answer.
    // A sentence that is not text is left out; nothing stands in for it.
    var evidence = read(dateEntry, F.dateWaterEvidence);
    // With its road kilometres the evidence stands with the map, as a bar
    // (buildCoverage); only without them are its sentences said here.
    var sentences = isObject(read(evidence, F.evidenceRoadKm)) ? []
      : list(read(evidence, F.evidenceSentences)).filter(isText);
    if (sentences.length === 0) {
      // "hints" is absent here, so that a date without evidence keeps the
      // block exactly as it was before the evidence existed.
      return { show: notes.length > 0, heading: TEXT.restsHeading, notes: notes };
    }
    // One hover text per note: "" for the page's own notes, the block's label
    // and source for each sentence of the engine (the gap named where absent).
    var hints = notes.map(function () { return ""; });
    var hint = (labelOf(evidence) || "Label not given") + ": " + (sourceOf(evidence) || "source not given") + ".";
    sentences.forEach(function (sentence) {
      notes.push(sentence);
      hints.push(hint);
    });
    return { show: true, heading: TEXT.restsHeading, notes: notes, hints: hints };
  }

  // The corridors of the state on show, one row each: its extra minutes and
  // kilometres and its two euro parts, as the results file gives them. The
  // page adds nothing up: the two parts of a corridor stand side by side.
  // "names" are the names of the corridors by id, as the traffic block shows them.
  function buildCorridors(shown, names, why) {
    var rows = list(read(shown.state, F.stateCorridors)).filter(isObject).map(function (entry) {
      var id = read(entry, F.corridorId);
      var by = cover(null, entry);
      var minutes = read(entry, F.corridorMinutes);
      var km = read(entry, F.corridorKm);
      var vehicles = read(entry, F.corridorVehicles);
      var hasRoute = read(entry, F.corridorRoute) !== false;
      return {
        id: (isText(id) || isNumber(id)) ? String(id) : "",
        name: hasOwn(names, id) && isText(names[id]) ? names[id] : String(id),
        has_route: hasRoute,
        no_route_text: hasRoute ? "" : TEXT.corridorNoRoute,
        vehicles: isNumber(vehicles)
          ? figure((read(entry, F.atMost) === true ? TEXT.atMost + " " : "") + formatPlain(vehicles), TEXT.unitVehiclesPerDay, by)
          : notComputed(by, TEXT.trafficNoValue),
        minutes: isNumber(minutes)
          ? figure("+" + formatTenth(minutes), TEXT.unitMinutes, by)
          : notComputed(by, why || "the calculation gives no extra minutes for this corridor"),
        km: isNumber(km)
          ? figure("+" + formatTenth(km), TEXT.unitKm, by)
          : notComputed(by, why || "the calculation gives no extra kilometres for this corridor"),
        // A road with no traffic figure: one plain line in place of three
        // figures that would each read "not computed".
        no_count_text: isNumber(vehicles) ? "" : TEXT.corridorNoCount,
        lost_name: "Lost time",
        lost: held(entry, F.lostTime, TEXT.unitPerDay, formatInteger, why),
        km_cost_name: "Extra kilometres",
        km_cost: held(entry, F.extraKm, TEXT.unitPerDay, formatInteger, why)
      };
    });
    return { show: rows.length > 0, heading: TEXT.corridorsHeading, note: TEXT.corridorsNote, rows: rows };
  }
  // The second numbers, beside the lead number: the headline numbers of
  // requirement C6 that do not lead. None of them is added to another.
  function buildSecond(shown, leadKind, why) {
    var totals = shown.totals;
    var items = {
      people: {
        id: "people", name: TEXT.namePeople, note: "", label: TEXT.shortPeople, hint: TEXT.namePeople,
        value: held(totals, F.peopleCutOff, TEXT.unitPeople, formatPlain, why),
        range: null
      },
      no_route: {
        id: "no_route", name: TEXT.nameNoRoute, note: "", label: TEXT.shortNoRoute, hint: TEXT.nameNoRoute,
        value: held(totals, F.noRoutePerDay, TEXT.unitVehiclesPerDay, formatPlain, why),
        range: null
      },
      exposed: {
        id: "exposed", name: TEXT.nameExposed, note: TEXT.exposedNote, label: TEXT.shortExposed,
        hint: TEXT.nameExposed + ". " + TEXT.exposedNote,
        // A ceiling, drawn quieter than the detour cost it is never added to.
        ceiling: true,
        value: held(totals, F.exposedPerDay, TEXT.unitPerDay, formatInteger, why),
        range: null
      },
      detour: {
        id: "detour", name: TEXT.nameDetour, note: "", label: TEXT.shortDetour, hint: TEXT.nameDetour,
        value: held(totals, F.detourPerDay, TEXT.unitPerDay, formatInteger, why),
        range: heldRange(totals, F.detourPerDay, TEXT.unitPerDay, formatInteger, why)
      },
      minutes: {
        id: "minutes", name: TEXT.nameMinutes, note: "", label: TEXT.shortMinutes,
        hint: TEXT.nameMinutes + ": the one with the most traffic. Every corridor is listed under these numbers.",
        value: held(totals, F.mainCorridorMinutes, TEXT.unitMinutes, formatOneDecimal, why || TEXT.whyNoMinutes),
        range: null
      }
    };
    var order = leadKind === "people"
      ? ["no_route", "exposed", "detour", "minutes"]
      : ["people", "no_route", "exposed", "minutes"];
    // A number the file does not hold for this date leaves the list: a row
    // of "not computed" in headline type says nothing to a reader.
    return order.map(function (id) { return items[id]; }).filter(function (item) {
      return item.value.computed !== false;
    });
  }

  // "names" are the names of the sections of the date, by id, as the file
  // gives them. "testData" is true when the results file is test data: the
  // sentence then does not call its numbers a result of the calculation.
  // "title" is the hover text of the line: the id of the answered section,
  // or the engine's own name of a state that the line wrote with names.
  function buildCaseLine(shown, names, testData) {
    if (shown.answered === null) {
      // The name of the state on show; a name that is a listing of every
      // section (see STATE_NAME_LONGEST) is left out.
      var about = capital(TEXT.notComputed) + ".";
      var named = namedState(shown.name, names);
      if (isText(shown.name)) {
        about = shown.name.length <= STATE_NAME_LONGEST ? capital(named.text) + "." : "";
      }
      var unclear = shown.sections.some(function (entry) {
        return read(entry, F.sectionStatus) === V.statusUnclear;
      });
      return {
        answered: false,
        text: ("On show: " + about + (unclear ? TEXT.unclearCounted : "")).replace(/ {2,}/g, " "),
        title: named.changed ? TEXT.engineWords + shown.name : ""
      };
    }
    // Under an answer the line says the answer once, with the words of the
    // heading of its row ("Unnamed road" where the section has no name); the
    // state of the answer is named by the date sentence above it. The id of
    // the section stays in the hover text.
    var section = read(shown.answered, F.checkSection);
    var road = isText(names[section]) ? latinOf(names[section]) : TEXT.checkUnnamed;
    return {
      answered: true,
      text: "On show: your answer, '" + road + "' "
        + (shown.answer === "open" ? "confirmed open" : "confirmed closed") + "."
        + (testData ? TEXT.caseAnsweredTestData : TEXT.caseAnswered),
      title: TEXT.caseSection + String(section) + "."
    };
  }

  // The widths of the bars: the one scaling of numbers on the page. A number
  // is divided by the largest such number among the rows on show.
  function largestOf(options, pick) {
    var largest = null;
    options.forEach(function (option) {
      pick(option).forEach(function (value) {
        if (isNumber(value) && (largest === null || value > largest)) {
          largest = value;
        }
      });
    });
    return (largest !== null && largest > 0) ? largest : null;
  }

  function shareOf(value, scale) {
    return (isNumber(value) && scale !== null) ? value / scale : null;
  }

  // How many days an option lasts: the engine's own number, never a sum made here.
  function periodOfOption(option) {
    var days = read(option, F.optionDays);
    var by = cover(null, option);
    return isNumber(days)
      ? figure(formatPlain(days), unitOfDays(days), by, "over")
      : notComputed(by, "the calculation does not say how many days the option lasts");
  }

  // Requirement O3: in how many repeats this option ranks ahead of each other one.
  function buildSureness(option, names, reason) {
    var shares = read(option, F.ranksAhead);
    var by = cover(null, option);
    var why = reason || "the calculation does not say in how many of its runs this option ranks ahead of another";
    var ids = isObject(shares) ? Object.keys(shares) : [];
    if (ids.length === 0) {
      return [notComputed(by, why)];
    }
    return ids.map(function (otherId) {
      var share = shares[otherId];
      return isNumber(share)
        ? figure("Ranks ahead of '" + (isText(names[otherId]) ? names[otherId] : otherId) + "' in "
          + formatShareOfRepeats(share) + " of the runs of the calculation.", "", by)
        : notComputed(by, why);
    });
  }

  // The steps of an option of a results file: the name of the step, its days,
  // and the name of the state of that step (found by its id). A state name
  // that lists sections by id is written with the names of the sections of
  // the date ("names", by id); the engine's own words are the hover text.
  function stepsOfOption(option, results, names) {
    return list(read(option, F.optionSteps)).filter(isObject).map(function (step) {
      var days = read(step, F.optionStepDays);
      var by = cover(step, option);
      var stateName = read(stateById(results, read(step, F.optionStepState)), F.stateName);
      var named = namedState(stateName, names || {});
      return {
        name: textOf(read(step, F.optionStepName)),
        days_name: TEXT.stepLasts,
        days: isNumber(days)
          ? figure(formatPlain(days), unitOfDays(days), by)
          : notComputed(by, "the calculation gives no number of days for this step"),
        sets_text: isText(stateName) ? TEXT.stepState + named.text + "." : "",
        sets_title: named.changed ? TEXT.engineWords + stateName : "",
          // A long list of roads is folded behind this line; a short one is shown.
          sets_heading: TEXT.planRoads,
          sets_folded: isText(stateName) && stateName.length > STATE_NAME_LONGEST,
        note: ""
      };
    });
  }

  // An option whose whole "avoided" range lies below zero avoids nothing: it
  // adds cost, and the engine's sentence beside it says "adds". The row then
  // names the figure "Added per day" and shows the same two numbers of the
  // file without their minus signs, smaller first. Nothing is computed: a
  // sign is how a number is written. A range that crosses zero stays as held.
  function addsCost(avoided) {
    var low = read(avoided, F.low);
    var high = read(avoided, F.high);
    return isNumber(low) && isNumber(high) && low < 0 && high <= 0;
  }

  function addedRange(option, avoided) {
    var text = formatInteger(-read(avoided, F.high)) + " to " + formatInteger(-read(avoided, F.low));
    return markedAtMost(figure(atMostWords(option, F.avoided) + text, TEXT.unitPerDay, cover(avoided, option)),
      option, F.avoided);
  }

  // "about" holds: scale (the largest detour cost), noRouteScale (the largest
  // number of vehicle-days with no route), chosenId, names (of the options, by
  // id), computed, ranked, results.
  function buildOptionRow(option, index, about) {
    var id = read(option, F.optionId);
    var name = read(option, F.optionName);
    var computed = about.computed;
    var reason = computed ? null : "the calculation gives no options for this answer";
    var blank = computed ? option : null;
    var by = cover(null, blank);
    var detour = read(blank, F.optionDetour);
    var low = read(detour, F.low);
    var high = read(detour, F.high);
    var fromShare = shareOf(low, about.scale);
    var toShare = shareOf(high, about.scale);
    var hasLine = fromShare !== null && toShare !== null;
    var noRoute = read(blank, F.optionNoRoute);
    var noRouteShare = shareOf(central(noRoute), about.noRouteScale);
    var rank = read(blank, F.optionRank);
    var avoided = read(blank, F.avoided);
    var plan = stepsOfOption(option, about.results, about.sectionNames);
    return {
      id: id,
      name: isText(name) ? name : String(id),
      chosen: id === about.chosenId,
      // The first row of the engine's order.
      first: computed && about.ranked && index === 0,
      rank: (about.ranked && isNumber(rank)) ? figure(formatPlain(rank), "", by) : null,
      computed: computed && central(detour) !== null,
      // An option of a results file can be chosen; the chosen one is open and
      // shows the lines of its result.
      selectable: true,
      expanded: id === about.chosenId,
      result_lines: true,
      action: { type: "choose_option", id: id },
      steps: plan.map(function (step) { return step.name; }).filter(isText),
      plan: plan,
      unit: TEXT.unitEur,
      period: computed ? periodOfOption(option) : null,
      // The three numbers that stand beside the detour cost. They are counted
      // over the days of the option by the engine and are never added in.
      no_route: {
        id: NO_ROUTE_BAR.id,
        name: TEXT.optionNoRoute,
        css_class: NO_ROUTE_BAR.cssClass,
        colour_token: NO_ROUTE_BAR.token,
        value: held(blank, F.optionNoRoute, TEXT.unitVehicleDays, formatPlain, reason),
        share: noRouteShare,
        width: noRouteShare === null ? "0%" : formatCssPercent(noRouteShare)
      },
      cut_off: {
        id: "cut_off",
        name: TEXT.optionCutOff,
        value: held(blank, F.optionCutOff, TEXT.unitPersonDays, formatPlain, reason)
      },
      exposed: {
        id: "exposed",
        name: TEXT.optionExposed,
        value: held(blank, F.optionExposed, TEXT.unitEur, formatInteger, reason)
      },
      // The detour cost and its two parts.
      total_name: TEXT.optionDetour,
      total: held(blank, F.optionDetour, TEXT.unitEur, formatInteger, reason),
      range: heldRange(blank, F.optionDetour, TEXT.unitEur, formatInteger, reason),
      parts: PARTS.map(function (part) {
        var share = shareOf(central(read(blank, part.field)), about.scale);
        return {
          id: part.id,
          name: part.name,
          css_class: part.cssClass,
          colour_token: part.token,
          value: held(blank, part.field, TEXT.unitEur, formatInteger, reason),
          share: share,
          width: share === null ? "0%" : formatCssPercent(share)
        };
      }),
      range_line: {
        computed: hasLine,
        from_share: hasLine ? fromShare : null,
        to_share: hasLine ? toShare : null,
        left: hasLine ? formatCssPercent(fromShare) : "0%",
        width: hasLine ? formatCssPercent(toShare - fromShare) : "0%",
        text: hasLine ? formatInteger(low) + " to " + formatInteger(high) + " " + TEXT.unitEur : TEXT.notComputed
      },
      sureness: buildSureness(blank, about.names, reason),
      avoided_name: addsCost(avoided) ? TEXT.addedPerDay : TEXT.avoidedPerDay,
      avoided: isObject(avoided)
        ? (addsCost(avoided) ? addedRange(blank, avoided) : heldRange(blank, F.avoided, TEXT.unitPerDay, formatInteger, reason))
        : notComputed(by, reason || "the calculation does not say what this option avoids per day"),
      pays_for_itself: sentenceFigure(read(blank, F.paysForItself), by,
        reason || "the calculation gives no such sentence for this option"),
      // The modelled estimate of the option: one line of the expanded row.
      modelled: modelledLine(blank, F.optionDetour, TEXT.unitEur, reason),
      // Where the option starts from, as the engine wrote it: in sight on the row.
      starts_from_note: isText(read(option, F.optionStartsFromNote)) ? read(option, F.optionStartsFromNote) : ""
    };
  }

  function optionsLegend() {
    return [{ id: NO_ROUTE_BAR.id, name: TEXT.legendNoRoute, css_class: NO_ROUTE_BAR.cssClass, colour_token: NO_ROUTE_BAR.token }]
      .concat(PARTS.map(function (part) {
        return { id: part.id, name: part.name, css_class: part.cssClass, colour_token: part.token };
      }));
  }

  function buildOptions(shown, chosenOptionId, results) {
    var computed = Array.isArray(shown.options);
    // Without options for what is on show (an answer to "check first" whose
    // result holds none), the rows keep their names in the order they had
    // before the answer, so that nothing moves and the same option stays
    // chosen. The heading then claims no order: no number is on show.
    var ordered = inOrder(computed ? shown.options : list(shown.baseOptions));
    var source = ordered.rows;
    var names = {};
    source.forEach(function (option) {
      names[read(option, F.optionId)] = read(option, F.optionName);
    });
    var ids = source.map(function (option) { return read(option, F.optionId); });
    // The names of the sections of the date, by id: a step names its roads by them.
    var sectionNames = {};
    shown.baseSections.forEach(function (entry) {
      sectionNames[read(entry, F.sectionId)] = read(entry, F.sectionName);
    });
    var about = {
      computed: computed,
      ranked: ordered.ranked,
      results: results,
      names: names,
      sectionNames: sectionNames,
      chosenId: ids.indexOf(chosenOptionId) !== -1 ? chosenOptionId : (ids.length > 0 ? ids[0] : null),
      // The largest detour cost among the rows (its high end, where the file
      // holds one) and the largest number of vehicle-days with no route.
      scale: computed ? largestOf(source, function (option) {
        var detour = read(option, F.optionDetour);
        return [central(detour), read(detour, F.high)];
      }) : null,
      noRouteScale: computed ? largestOf(source, function (option) {
        return [central(read(option, F.optionNoRoute))];
      }) : null
    };
    var rows = source.map(function (option, index) {
      return buildOptionRow(option, index, about);
    });
    var note = "";
    if (!computed) {
      note = shown.answered !== null ? TEXT.optionsNoneForAnswer : TEXT.optionsNone;
    } else if (!ordered.ranked) {
      note = TEXT.optionsNoRank;
    } else if (ordered.unranked.length > 0) {
      note = TEXT.optionsSomeNoRank + ordered.unranked.map(function (option) {
        var name = read(option, F.optionName);
        return "'" + (isText(name) ? name : String(read(option, F.optionId))) + "'";
      }).join(", ") + ".";
    }
    // The heading names the keys the engine ranked by: where its first row
    // says one key only (no detour cost to compare), the second is not claimed.
    var keys = list(read(source[0], F.rankedBy));
    var ordering = keys.length === 1 ? TEXT.optionsHeadingOneKey : TEXT.optionsHeading;
    // The options whose every figure the engine says equals another option's
    // ("same_as", design plan P7): one fold in place of a row each. The page
    // compares no number to decide it; the chosen option keeps its row. The
    // count is the length of the list.
    var sameRows = [];
    if (computed) {
      source.forEach(function (option, index) {
        var same = read(option, F.optionSameAs);
        if (isText(same) && ids.indexOf(same) !== -1 && same !== read(option, F.optionId)) {
          rows[index].same_as = same;
          if (rows[index].id !== about.chosenId) {
            sameRows.push(rows[index]);
          }
        }
      });
    }
    var made = {
      heading: (computed && ordered.ranked) ? ordering : TEXT.optionsHeadingNoOrder,
      computed: computed,
      ranked: computed && ordered.ranked,
      calculated: true,
      note: note,
      chosen: about.chosenId,
      scale_note: (computed && rows.length > 0) ? TEXT.optionsScale : "",
      legend: (computed && rows.length > 0) ? optionsLegend() : [],
      rows: rows
    };
    if (sameRows.length > 0) {
      made.same = {
        text: (sameRows.length === 1 ? "1 option changes" : formatPlain(sameRows.length) + " options change") + TEXT.optionsSame,
        ids: sameRows.map(function (row) { return row.id; }),
        names: sameRows.map(function (row) { return row.name; })
      };
    }
    return made;
  }

  // --- a scenario folder without a results file --------------------------------
  // The files of the folder in the form that the builders of the results file
  // read: the block "scenario" (name, kind, banner, dates, sources, notes) has
  // the same field names in both. Nothing else is taken over: a folder holds
  // no state, no cost and no "check first".
  function folderAsResults(folder) {
    var scenario = read(folder, F.folderScenario);
    var stand = {};
    stand[F.scenario] = isObject(scenario) ? scenario : {};
    stand[F.fixture] = read(scenario, F.fixture);
    return stand;
  }

  // The road status of a step, in words and without a number: the statuses
  // that the step names. A step that names none gets no such line.
  function setsText(step) {
    var set = read(step, F.stepSet);
    var statuses = [];
    Object.keys(isObject(set) ? set : {}).forEach(function (id) {
      if (isText(set[id]) && statuses.indexOf(set[id]) === -1) {
        statuses.push(set[id]);
      }
    });
    return statuses.length > 0 ? TEXT.stepStatus + statuses.join(" and ") + "." : "";
  }

  // A scenario folder has no modelled estimate: the line is not drawn.
  function folderModelled(why) {
    var line = modelledLine(null, F.optionDetour, "", why);
    line.show = false;
    return line;
  }

  // The options of options.json, as the file gives them: the steps in order,
  // each with its days. The days of the steps are NOT added up, and no option
  // has a total, a bar or a rank: those are results of the calculation.
  function buildFolderOptions(options) {
    var why = TEXT.whyNoCalculation;
    var rows = list(options).filter(isObject).map(function (option) {
      var id = read(option, F.planId);
      var name = read(option, F.planName);
      var plan = list(read(option, F.planSteps)).filter(isObject).map(function (step) {
        var days = read(step, F.stepDays);
        // Days that are there but are not a plain number (a text, an object)
        // are not read, and the page says so instead of "holds no number".
        var unreadable = days !== undefined && days !== null && !isNumber(days);
        return {
          name: textOf(read(step, F.stepName)),
          days_name: TEXT.stepLasts,
          days: isNumber(days)
            ? figure(formatPlain(days), unitOfDays(days), step)
            : notComputed(step, unreadable
              ? "the number of days is not in a form the page reads"
              : "the scenario gives no number of days for this step"),
          sets_text: setsText(step),
          sets_heading: TEXT.planRoads,
          sets_folded: setsText(step).length > STATE_NAME_LONGEST,
          // A step without days gets one fixed sentence of the page. The text
          // that the file gives as its source is the working note of the data
          // build: it stays under the pointer (days.title) and is not printed.
          note: isNumber(days) ? "" : (unreadable ? TEXT.stepDaysUnreadable : TEXT.stepNoDays)
        };
      });
      return {
        id: id,
        name: isText(name) ? name : String(id),
        chosen: false,
        first: false,
        rank: null,
        computed: false,
        selectable: false,
        expanded: true,
        result_lines: false,
        action: { type: "choose_option", id: id },
        steps: plan.map(function (step) { return step.name; }).filter(isText),
        plan: plan,
        unit: "",
        period: null,
        no_route: {
          id: NO_ROUTE_BAR.id, name: TEXT.optionNoRoute, css_class: NO_ROUTE_BAR.cssClass,
          colour_token: NO_ROUTE_BAR.token, value: notComputed(null, why), share: null, width: "0%"
        },
        cut_off: { id: "cut_off", name: TEXT.optionCutOff, value: notComputed(null, why) },
        exposed: { id: "exposed", name: TEXT.optionExposed, value: notComputed(null, why) },
        total_name: TEXT.optionDetour,
        total: notComputed(null, why),
        range: notComputed(null, why),
        parts: PARTS.map(function (part) {
          return {
            id: part.id, name: part.name, css_class: part.cssClass, colour_token: part.token,
            value: notComputed(null, why), share: null, width: "0%"
          };
        }),
        range_line: { computed: false, from_share: null, to_share: null, left: "0%", width: "0%", text: TEXT.notComputed },
        sureness: [notComputed(null, why)],
        avoided_name: TEXT.avoidedPerDay,
        avoided: notComputed(null, why),
        pays_for_itself: notComputed(null, why),
        modelled: folderModelled(why),
        starts_from_note: ""
      };
    });
    return {
      heading: TEXT.optionsHeadingNoOrder,
      computed: false,
      ranked: false,
      calculated: false,
      note: rows.length > 0 ? TEXT.optionsNotCalculated : TEXT.optionsNoneInFolder,
      chosen: null,
      scale_note: "",
      legend: [],
      rows: rows
    };
  }

  // The records of a scenario folder: those of records.json (they hold on every
  // date, or name their dates themselves), then those that scenario.json keeps
  // in its list of records that hold on some dates only. A record of the
  // second list whose id is already in the first is left out.
  function recordsOfFolder(folder) {
    var found = list(read(folder, F.folderRecords)).filter(isObject);
    var ids = found.map(function (record) { return read(record, F.recordId); });
    list(read(read(folder, F.folderScenario), F.scenarioRecordsSomeDates)).filter(isObject).forEach(function (record) {
      var id = read(record, F.recordId);
      if (id === undefined || id === null || ids.indexOf(id) === -1) {
        found.push(record);
        ids.push(id);
      }
    });
    return found;
  }

  // The entries of the dates of scenario.json, by date id, as the file has them.
  function dateEntriesOf(results) {
    var entries = {};
    list(read(read(results, F.scenario), F.scenarioDates)).forEach(function (entry) {
      if (isObject(entry)) {
        entries[read(entry, F.dateId)] = entry;
      }
    });
    return entries;
  }

  // Does a record hold on a date? Where the date itself lists the records that
  // hold on it, that list decides. Otherwise the record's own list of dates
  // decides, and a record without such a list (the agreed form of
  // records.json) holds on every date.
  function holdsOn(record, dateId, dateEntries) {
    var named = read(read(dateEntries, dateId), F.dateRecordsThatHold);
    if (Array.isArray(named)) {
      return named.indexOf(read(record, F.recordId)) !== -1;
    }
    var on = read(record, F.recordHoldsOn);
    return Array.isArray(on) ? on.indexOf(dateId) !== -1 : true;
  }

  // The status of a record, read without regard to capitals and spaces around it.
  function statusOfRecord(record) {
    var held = read(record, F.recordStatus);
    return isText(held) ? held.trim().toLowerCase() : held;
  }

  function recordFromText(record) {
    return V.recordFrom[read(record, F.recordKind)] || V.recordFromOther;
  }

  // The ids that a date lists under one of its keys, as one line of text
  // without a count; "" when the date lists none.
  function idsLine(entry, key, words) {
    var ids = list(read(entry, key)).filter(isText);
    return ids.length > 0 ? words + ids.join("; ") + "." : "";
  }

  // "closed_until_temporary_crossing" -> "Closed until temporary crossing".
  function wordsOfKey(key) {
    return capital(String(key).replace(/_/g, " "));
  }

  // The records of records.json as cards: what the file says and no more.
  function buildRecords(records, dates, dateId, map, dateEntries) {
    var lines = read(map, F.mapSections);
    var cards = list(records).filter(isObject).map(function (record) {
      var id = read(record, F.recordId);
      var section = read(record, F.recordSection);
      var what = read(record, F.recordWhat);
      var kind = read(record, F.recordKind);
      var status = statusOfRecord(record);
      var time = read(record, F.recordTime);
      var reliability = read(record, F.recordReliability);
      var source = sourceOf(record);
      var measured = kind === "measured";
      // The page gives a record no label of its own: where the file gives
      // none, the card says so in a line that is always in sight.
      var labelled = labelOf(record) !== null;

      // On which dates of the scenario the record holds.
      var heldOn = dates.filter(function (date) {
        return holdsOn(record, date.id, dateEntries);
      }).map(function (date) { return date.label; });
      var holdsText;
      if (!Array.isArray(read(record, F.recordHoldsOn)) && heldOn.length === dates.length) {
        holdsText = "Holds on every date of the scenario.";
      } else if (heldOn.length === 0) {
        holdsText = "Holds on none of the dates of this scenario.";
      } else {
        holdsText = "Holds on: " + heldOn.join("; ") + ".";
      }

      // The numbers of days. A number gets the words of its key in the file.
      // The keys whose number is empty are not printed as words (a key is a
      // name for a program, not for a reader): together they give one line
      // "not computed", with the file's reason under the pointer.
      var daysHeld = read(record, F.recordDays);
      var days = [];
      if (isNumber(daysHeld)) {
        days.push({ name: "Days", value: figure(formatPlain(daysHeld), unitOfDays(daysHeld), record) });
      } else if (isObject(daysHeld)) {
        var emptyDays = false;
        Object.keys(daysHeld).forEach(function (key) {
          var number = daysHeld[key];
          if (key === F.label || key === F.source) {
            return;
          }
          if (isNumber(number)) {
            days.push({ name: wordsOfKey(key), value: figure(formatPlain(number), unitOfDays(number), daysHeld) });
          } else if (number === null) {
            emptyDays = true;
          }
        });
        if (emptyDays) {
          days.push({
            name: days.length > 0 ? TEXT.daysOfRecordMore : TEXT.daysOfRecord,
            value: notComputed(daysHeld, "the record holds no number of days here")
          });
        }
      }

      // What a phone reports: shown for a measured report always, and for
      // another kind of record only where the record holds the value.
      var error = read(record, F.recordError);
      var systems = list(read(record, F.recordSystems)).filter(isText);
      var galileo = read(record, F.recordGalileo);
      var interference = read(record, F.recordInterference);
      var phone = [];
      if (measured || isNumber(error)) {
        phone.push({
          name: "Reported position error",
          value: isNumber(error) ? figure(formatPlain(error), "m", record)
            : notComputed(record, "the record holds no position error")
        });
      }
      if (measured || systems.length > 0) {
        phone.push({
          name: "Satellite systems used",
          value: systems.length > 0 ? figure(systems.join(", "), "", record)
            : notComputed(record, "the record names no satellite system")
        });
      }
      if (measured || isNumber(galileo)) {
        phone.push({
          name: "Galileo satellites",
          value: isNumber(galileo) ? figure(formatPlain(galileo), "", record)
            : notComputed(record, "the record holds no number of Galileo satellites")
        });
      }
      var interferenceText = "";
      if (interference === true) {
        interferenceText = "The phone reported signal interference";
      } else if (interference === false) {
        interferenceText = "No signal interference reported";
      } else if (measured) {
        interferenceText = "Signal interference: " + TEXT.notComputed;
      }

      var planned = read(record, F.recordPlanned);
      var placeLabel = read(record, F.recordPlaceLabel);
      var hasLine = hasOwn(lines, section) && Array.isArray(lines[section]);
      var title = TEXT.recordNoName;
      [id, section, what].forEach(function (name) {
        if (isText(name) || isNumber(name)) {
          title = String(name);
        }
      });
      // The date or time of a record is a figure when the record has a label.
      // Without a label it is plain text, as the record writes it, next to
      // the line that says the label is missing: the page guesses no label.
      var timeFigure = null;
      if (!isText(time)) {
        timeFigure = notComputed(record, "the record states no date or time");
      } else if (labelled) {
        timeFigure = figure(time, "", record);
      }
      return {
        id: id === undefined ? null : id,
        section: section === undefined ? null : section,
        title: title,
        kind: isText(kind) ? kind : "unknown",
        kind_text: V.recordKinds[kind] || "Kind of record: " + TEXT.notComputed,
        status: isText(status) ? status : "unknown",
        status_text: isText(status) ? "Recorded as " + status : "Status: " + TEXT.notComputed,
        holds_now: holdsOn(record, dateId, dateEntries),
        holds_text: holdsText,
        on_map: hasLine,
        on_map_text: hasLine ? "" : "Its section has no line in the map file.",
        time_name: "Date or time",
        time: timeFigure,
        time_text: isText(time) ? time : "",
        label_text: labelled ? "" : TEXT.recordNoLabel,
        reliability_text: isText(reliability) ? "Who speaks: " + reliability : "",
        events: list(read(record, F.recordEvents)).filter(isObject).map(function (event) {
          var date = read(event, F.eventDate);
          return {
            date_text: isText(date) ? date : "Date not stated",
            dated: isText(date),
            text: textOf(read(event, F.eventText))
          };
        }),
        days: days,
        phone: phone,
        interference_text: interferenceText,
        notes: isText(planned) ? [{ name: "Announced, not found to have happened", text: planned }] : [],
        place_text: isText(placeLabel) ? "Place on the map: " + placeLabel : "",
        place_title: textOf(read(record, F.recordPlacedHow)),
        source_name: "Source",
        source_text: textOf(source),
        source_folded: isText(source) && source.length > SOURCE_SHOWN,
        label: labelOf(record)
      };
    });
    // What the chosen date itself says: the closures that no record could be
    // placed on the map for, and the records whose state it does not state.
    // The ids are shown as the file writes them; nothing is counted.
    var entryOfDate = read(dateEntries, dateId);
    return {
      show: true,
      heading: TEXT.recordsHeading,
      intro: cards.length > 0 ? TEXT.recordsIntro : "",
      honesty_note: TEXT.reportsHonesty,
      empty_text: cards.length > 0 ? "" : TEXT.recordsNone,
      not_placed_text: idsLine(entryOfDate, F.dateClosedNotPlaced, TEXT.recordsNotPlaced),
      not_stated_text: idsLine(entryOfDate, F.dateStateNotStated, TEXT.recordsNotStated),
      cards: cards
    };
  }

  // The traffic counts of counts.json, as the file gives them. A folder
  // without a counts file is not the same as a file with no count in it.
  function buildCounts(counts) {
    if (counts === undefined) {
      return { show: true, heading: TEXT.countsHeading, note: "", empty_text: TEXT.countsNoFile, rows: [] };
    }
    var rows = list(counts).filter(isObject).map(function (entry) {
      var where = read(entry, F.folderCountWhere);
      var station = read(entry, F.folderCountStation);
      var vehicles = read(entry, F.folderCountVehicles);
      var range = read(entry, F.folderCountRange);
      var use = read(entry, F.folderCountUse);
      var when = [read(entry, F.folderCountMonth), read(entry, F.folderCountYear)].filter(function (piece) {
        return piece !== undefined && piece !== null;
      }).join(" ");
      var hasRange = Array.isArray(range) && range.length === 2 && isNumber(range[0]) && isNumber(range[1]);
      var stationText = (isText(station) || isNumber(station)) ? "Station " + station : "";
      return {
        name: isText(where) ? where : stationText,
        station_text: isText(where) ? stationText : "",
        counted_name: "Counted",
        counted: isNumber(vehicles)
          ? figure(formatPlain(vehicles), "vehicles per day", entry)
          : notComputed(entry, "the scenario gives no number of vehicles here"),
        range_name: "Range given",
        range: hasRange
          ? figure(formatPlain(range[0]) + " to " + formatPlain(range[1]), "vehicles per day", entry)
          : null,
        when_text: when ? "Counted in " + when : "",
        use_text: isText(use) ? "Use: " + use.replace(/_/g, " ") : "",
        use_title: textOf(read(entry, F.folderCountUseNote))
      };
    });
    return {
      show: true,
      heading: TEXT.countsHeading,
      note: rows.length > 0 ? TEXT.countsNote : "",
      empty_text: rows.length > 0 ? "" : TEXT.countsNone,
      rows: rows
    };
  }

  // The table: the state on show ("Now", per day), then each option (over its
  // days). First the three numbers that stand beside the detour cost and are
  // never added to it; then the two parts of the detour cost and the detour
  // cost itself, which is the engine's own total, not a sum made here.
  function buildTable(shown, options, why) {
    var totals = shown.totals;
    var head = [
      { text: TEXT.tableFirstColumn, unit: "", period: null, option: null, chosen: false },
      { text: TEXT.tableNow, unit: TEXT.tablePerDay, period: null, option: null, chosen: false }
    ];
    options.rows.forEach(function (row) {
      head.push({ text: row.name, unit: "", period: row.period, option: row.id, chosen: row.chosen });
    });
    function cellsOf(now, pick) {
      return [now].concat(options.rows.map(pick));
    }
    var rows = [
      {
        id: "no_route", name: "Vehicles with no route",
        // Plain words for the two kinds of count (UI pass of 29 Nov).
        unit_text: "a day now · in total for an option",
        css_class: NO_ROUTE_BAR.cssClass, beside: true, is_total: false,
        cells: cellsOf(held(totals, F.noRoutePerDay, TEXT.unitVehiclesPerDay, formatPlain, why),
          function (row) { return row.no_route.value; })
      },
      {
        id: "cut_off", name: "People cut off",
        unit_text: "people now; person-days for an option",
        css_class: "", beside: true, is_total: false,
        cells: cellsOf(held(totals, F.peopleCutOff, TEXT.unitPeople, formatPlain, why),
          function (row) { return row.cut_off.value; })
      },
      {
        id: "exposed", name: "Output at risk, at most",
        unit_text: "EUR; a ceiling, never added to the detour cost",
        css_class: "", beside: true, is_total: false,
        cells: cellsOf(held(totals, F.exposedPerDay, TEXT.unitPerDay, formatInteger, why),
          function (row) { return row.exposed.value; })
      }
    ];
    PARTS.forEach(function (part) {
      rows.push({
        id: part.id, name: part.name, unit_text: "EUR",
        css_class: part.cssClass, beside: false, is_total: false,
        cells: cellsOf(held(totals, part.field, TEXT.unitPerDay, formatInteger, why), function (row) {
          var found = null;
          row.parts.forEach(function (rowPart) {
            if (rowPart.id === part.id) { found = rowPart.value; }
          });
          return found;
        })
      });
    });
    rows.push({
      id: "detour", name: "Detour cost: lost time and extra kilometres", unit_text: "EUR",
      css_class: "", beside: false, is_total: true,
      cells: cellsOf(held(totals, F.detourPerDay, TEXT.unitPerDay, formatInteger, why),
        function (row) { return row.total; })
    });
    return {
      show: true, caption: TEXT.tableCaption, scope: TEXT.scopeShort, note: TEXT.tableNote + TEXT.tableRounding,
      head: head, rows: rows
    };
  }

  // The totals of one answer to "check first": those of its state, found by
  // its id; where the file does not hold that state, the copy in the entry.
  function totalsOfBranch(results, branch) {
    var totals = read(stateById(results, read(branch, F.branchState)), F.stateTotals);
    return isObject(totals) ? totals : read(branch, F.branchTotals);
  }

  function branchOfCheck(results, entry, key, name, dateId) {
    var branch = read(entry, key);
    var totals = totalsOfBranch(results, branch);
    return {
      name: name,
      state_name: textOf(read(stateById(results, read(branch, F.branchState)), F.stateName)),
      total: held(totals, F.detourPerDay, TEXT.unitPerDay + " of detour cost", formatInteger),
      people: held(totals, F.peopleCutOff, "people cut off", formatPlain),
      no_route: held(totals, F.noRoutePerDay, "vehicles a day with no route at all", formatPlain),
      has_options: optionsOf(read(branch, F.branchOptions), dateId) !== null
    };
  }

  // What we lose if we act on the wrong status of a section: the engine gives
  // two sides, each with the plan that was followed, the plan that would have
  // been best, and what following the first one adds.
  function lossOfCheck(entry, optionNames) {
    var loss = read(entry, F.checkLoss);
    var by = cover(null, entry);
    if (!isObject(loss)) {
      return {
        name: TEXT.checkLoss, computed: false, sides: [], not_costed: true, not_costed_text: TEXT.checkNotCosted,
        missing: notComputed(by, "the calculation gives no loss for this section")
      };
    }
    function planName(id) {
      if (id === undefined || id === null) { return TEXT.notComputed; }
      return isText(optionNames[id]) ? "'" + optionNames[id] + "'" : String(id);
    }
    // Each side as a plain if-then row (design plan P8a): what we would do,
    // what it costs if the road turns out the other way. The plans the engine
    // compared are kept for the row's details.
    var sides = [
      { key: F.lossClosedFoundOpen, ifText: TEXT.checkIfClosedButOpen },
      { key: F.lossOpenFoundClosed, ifText: TEXT.checkIfOpenButClosed }
    ].map(function (side) {
      var heldSide = read(loss, side.key);
      var sideBy = cover(heldSide, entry);
      var wrap = {};
      wrap[F.label] = sideBy[F.label];
      wrap[F.source] = sideBy[F.source];
      wrap[F.lossNoRoute] = read(heldSide, F.lossNoRoute);
      wrap[F.lossDetour] = read(heldSide, F.lossDetour);
      return {
        id: side.key,
        if_text: side.ifText,
        computed: isObject(heldSide),
        plan_text: isObject(heldSide)
          ? "Plan followed: " + planName(read(heldSide, F.lossPlan)) + ". Best plan: "
            + planName(read(heldSide, F.lossBestPlan)) + "."
          : "",
        added_name: "more vehicle-days with no route",
        added: held(wrap, F.lossNoRoute, TEXT.unitVehicleDays, formatPlain),
        change_name: "more in detour cost",
        change: held(wrap, F.lossDetour, TEXT.unitEur, formatInteger)
      };
    });
    var notCosted = sides.every(function (side) { return !side.computed; });
    return {
      name: TEXT.checkLoss, computed: true, sides: sides, missing: null,
      not_costed: notCosted, not_costed_text: notCosted ? TEXT.checkNotCosted : ""
    };
  }

  // "names" are the names of the sections of the date, by id; "optionNames"
  // those of the options of the date. The entries stay in the order of the
  // file: the engine sorts them, and its first one is the one to check first.
  function buildCheckFirst(shown, answer, results, about) {
    // How many of the sections to check carry each name: two sections of one
    // road have the same name, and their cards could not be told apart.
    var timesNamed = {};
    shown.checks.forEach(function (entry) {
      var named = about.names[read(entry, F.checkSection)];
      if (isText(named)) {
        timesNamed[named] = (hasOwn(timesNamed, named) ? timesNamed[named] : 0) + 1;
      }
    });
    var all = shown.checks.map(function (entry) {
      var section = read(entry, F.checkSection);
      var sentence = read(entry, F.checkSentence);
      var by = cover(null, entry);
      var mine = answer !== null && answer.section === section ? answer.answer : null;
      var clear = { type: "clear_check_first", section: section };
      var named = about.names[section];
      // A section without a name says so; the words of its locator, where the
      // data has them, tell it apart ("Unnamed road near <place>, <road>").
      // No raw id of a section stands in any name (design plan P8b): rows
      // that share a name are told apart by "Show on map" and their place.
      var locator = isObject(about.locators) && isText(about.locators[section]) ? about.locators[section] : "";
      var title = (isText(named) ? latinOf(named) : TEXT.checkUnnamed) + (locator ? " " + locator : "");
      var heading = (isText(named) ? withLatin(named) : TEXT.checkUnnamed) + (locator ? " " + locator : "");
      return {
        section: section,
        name: heading,
        // The same in two parts, for the heading of the row: the name in
        // bold, and the id of the section (where the name alone does not tell
        // the rows apart) as a small line under it.
        // The bold name is in Latin letters; a name written in other letters
        // stands in the small line, before the id.
        title: title,
        // Only a name in other letters stands in the small line; the id of the
        // section is in the hover text of the heading (the view puts "name"
        // there), so that no raw id stands in a heading (review of 29 Nov 2026).
        id_text: hasOtherLetters(named) ? named : "",
        // The engine's own sentence, as written.
        sentence: sentenceFigure(sentence, by, "the calculation gives no sentence for this section"),
        shown_as_text: TEXT.checkShownAs,
        loss: lossOfCheck(entry, about.optionNames),
        answer: mine,
        answer_text: mine === null ? "No answer yet."
          : "Your answer: " + (mine === "open" ? TEXT.confirmedOpen : TEXT.confirmedClosed).toLowerCase() + ".",
        buttons: [
          {
            id: "open", text: TEXT.confirmedOpen, pressed: mine === "open",
            action: mine === "open" ? clear : { type: "answer_check_first", section: section, answer: "open" }
          },
          {
            id: "closed", text: TEXT.confirmedClosed, pressed: mine === "closed",
            action: mine === "closed" ? clear : { type: "answer_check_first", section: section, answer: "closed" }
          }
        ],
        undo: { show: mine !== null, text: TEXT.takeBack, action: clear },
        if_open: branchOfCheck(results, entry, F.checkIfOpen, TEXT.checkIfOpen, about.dateId),
        if_closed: branchOfCheck(results, entry, F.checkIfClosed, TEXT.checkIfClosed, about.dateId)
      };
    });
    // Whether the two prepared results of a row differ. This compares the
    // prepared texts of the three numbers that the row shows, pair by pair:
    // nothing is added up and nothing is ranked by size. A number that is
    // "not computed" on either side is neither "changes" nor "same".
    var SHOWN_IN_A_ROW = ["total", "people", "no_route"];
    all.forEach(function (item) {
      var known = SHOWN_IN_A_ROW.every(function (key) {
        return item.if_open[key].computed && item.if_closed[key].computed;
      });
      item.changes = SHOWN_IN_A_ROW.some(function (key) {
        return item.if_open[key].computed && item.if_closed[key].computed
          && item.if_open[key].full !== item.if_closed[key].full;
      });
      item.same_result = known && !item.changes;
      // One line in place of two equal ones: the numbers of the closed case
      // (equal to those of the open case), under words that name both.
      item.if_either = null;
      if (item.same_result) {
        item.if_either = {
          name: TEXT.checkIfEither,
          total: item.if_closed.total, people: item.if_closed.people, no_route: item.if_closed.no_route
        };
      }
    });
    // The sections whose answer changes a number shown stand first, the others
    // after them; inside each group the order stays the file's (the engine's).
    // Where no section changes a number, or every one does, or there are too
    // many for one list, the order of the file stays as it is.
    var changing = all.filter(function (item) { return item.changes; });
    var regrouped = changing.length > 0 && changing.length < all.length && changing.length <= CHECKS_FIRST_MOST;
    var ordered = regrouped
      ? changing.concat(all.filter(function (item) { return !item.changes; }))
      : all;
    var inSight = regrouped ? changing.length : CHECKS_SHOWN;
    // Many sections: the first ones are in sight, the rest is folded behind
    // one line. An answer to a folded section keeps the fold open.
    var more = ordered.slice(inSight);
    var intro = "";
    if (all.length > 0) {
      // "The first one is the one to check first" is said only where the file
      // holds a loss above zero for its first section. Where every side of
      // that loss is 0 or empty, the order ranks nothing that the page can show.
      var firstLoss = read(shown.checks[0], F.checkLoss);
      var ranked = [F.lossClosedFoundOpen, F.lossOpenFoundClosed].some(function (key) {
        var side = read(firstLoss, key);
        var noRoute = central(read(side, F.lossNoRoute));
        var detour = central(read(side, F.lossDetour));
        return (noRoute !== null && noRoute !== 0) || (detour !== null && detour !== 0);
      });
      intro = (about.testData ? TEXT.checkIntroTestData : TEXT.checkIntro) + " ";
      if (regrouped) {
        intro += changing.length === 1
          ? "For 1 of the " + all.length + " sections" + TEXT.checkChangesOne
          : "For " + changing.length + " of the " + all.length + " sections" + TEXT.checkChangesMany;
      } else {
        // Said only where every row holds the same numbers for both answers.
        if (all.every(function (item) { return item.same_result; })) {
          intro += TEXT.checkChangesNone + " ";
        }
        intro += ranked ? TEXT.checkOrder : TEXT.checkOrderPlain;
      }
    }
    var made = {
      show: true,
      heading: TEXT.checkHeading,
      details_heading: TEXT.checkDetails,
      intro: intro,
      empty_text: all.length > 0 ? "" : TEXT.checkNone,
      regrouped: regrouped,
      items: ordered.slice(0, inSight),
      more: more,
      more_heading: more.length === 0 ? ""
        : ((regrouped && more.every(function (item) { return item.same_result; })) ? TEXT.checkMoreSame : TEXT.checkMore),
      more_open: more.some(function (item) { return item.answer !== null; })
    };
    // Several sections and none of them changes a number shown: one summary
    // row in place of a card per section, the sections as compact rows in a
    // fold (design plan P8b). The count is the length of the list.
    if (all.length > 1 && all.every(function (item) { return item.same_result; })) {
      // The summary says what the intro's closing sentences said.
      made.intro = about.testData ? TEXT.checkIntroTestData : TEXT.checkIntro;
      made.summary = {
        text: formatPlain(all.length) + TEXT.checkSummary,
        fold: TEXT.checkSummaryFold,
        open: all.some(function (item) { return item.answer !== null; }),
        open_text: TEXT.confirmedOpen,
        closed_text: TEXT.confirmedClosed
      };
    }
    return made;
  }

  // The field reports: the records of the scenario folder with the engine's
  // verdict and its reason, both shown as written. A results file that holds
  // no list says "not computed"; an empty list says that there is no report.
  // Only the reports that hold on the date on show are cards, by the same rule
  // as the records of a folder (holdsOn: the date's "records_that_hold" where
  // it has that list, else the report's own "holds_on", else every date). Where
  // reports are left out for that reason, one sentence says so; nothing is counted.
  // How much road the products could judge on the date (design plan P6): a
  // bar of three parts sized by the file's own kilometres (display work),
  // a line of the three numbers, and the engine's sentences, as written, for
  // a fold. "show" is false where the date holds no road kilometres.
  function buildCoverage(dateEntry) {
    var evidence = read(dateEntry, F.dateWaterEvidence);
    var km = read(evidence, F.evidenceRoadKm);
    if (!isObject(km)) {
      return { show: false };
    }
    // A pass that judged no road (0 km dry and 0 km wet in the file) gets no
    // bar: an empty bar titled "checked from space" would read as a check
    // that found nothing. Its sentence stays under "What this number rests on".
    if (read(km, F.kmSeenDry) === 0 && read(km, F.kmSeenWet) === 0) {
      return { show: false };
    }
    var parts = [
      { id: "dry", key: F.kmSeenDry, words: TEXT.coverageDry },
      { id: "wet", key: F.kmSeenWet, words: TEXT.coverageWet },
      { id: "unjudged", key: F.kmNotJudged, words: TEXT.coverageUnjudged }
    ].map(function (part) {
      var number = read(km, part.key);
      return {
        id: part.id,
        grow: isNumber(number) ? number : null,
        text: isNumber(number) ? formatPlain(Math.round(number)) + part.words : TEXT.notComputed + part.words.replace(/^ km/, "")
      };
    });
    var hint = (labelOf(evidence) || "Label not given") + ". Source: " + (sourceOf(evidence) || "not given");
    return {
      show: true,
      name: TEXT.coverageName,
      parts: parts,
      text: parts.map(function (part) { return part.text; }).join(" · "),
      title: hint,
      how: TEXT.coverageHow,
      sentences: list(read(evidence, F.evidenceSentences)).filter(isText)
    };
  }

  // The sky of a field report (design plan P5): one point per satellite with
  // a numeric azimuth and elevation, placed on a plot of 100 by 100 seen
  // from above (north up, the centre overhead, the rim the horizon: radius
  // 45 x (90 - elevation) / 90). That is placement from coordinates, display
  // work. The two HDOP figures of the file size two bars against the larger
  // (the one scaling of the page). Null where the record holds no sky.
  function skyOf(sky, report) {
    if (!isObject(sky)) {
      return null;
    }
    var points = [];
    list(read(sky, F.skySatellites)).filter(isObject).forEach(function (sat) {
      var elevation = read(sat, F.skyElevation);
      var azimuth = read(sat, F.skyAzimuth);
      if (!isNumber(elevation) || !isNumber(azimuth)) {
        return;
      }
      var radius = 45 * (90 - Math.max(0, Math.min(90, elevation))) / 90;
      var angle = azimuth * Math.PI / 180;
      var system = read(sat, F.skySystem);
      points.push({
        x: Math.round((50 + radius * Math.sin(angle)) * 10) / 10,
        y: Math.round((50 - radius * Math.cos(angle)) * 10) / 10,
        galileo: system === "Galileo",
        used: read(sat, F.skyUsed) === true,
        name: [isText(system) ? system : "", String(read(sat, F.skySatId))].join(" ").trim()
      });
    });
    var by = cover(sky, report);
    var withG = read(sky, F.skyHdop);
    var withoutG = read(sky, F.skyHdopWithoutGalileo);
    var hdop = null;
    if (isNumber(withG) && isNumber(withoutG)) {
      var larger = Math.max(withG, withoutG);
      hdop = {
        name: "HDOP",
        with_name: TEXT.hdopWith,
        without_name: TEXT.hdopWithout,
        with: figure(formatTenth(withG), "", by),
        without: figure(formatTenth(withoutG), "", by),
        with_width: larger > 0 ? formatCssPercent(shareOf(withG, larger)) : "0%",
        without_width: larger > 0 ? formatCssPercent(shareOf(withoutG, larger)) : "0%"
      };
    }
    return { name: TEXT.skyName, key_text: TEXT.skyKey, points: points, hdop: hdop, details_heading: TEXT.reportDetails };
  }

  function buildReports(results, names, dateId, dateEntries) {
    var heldReports = read(results, F.reports);
    var computed = Array.isArray(heldReports);
    var allReports = list(heldReports).filter(isObject);
    var ofDate = allReports.filter(function (report) { return holdsOn(report, dateId, dateEntries); });
    var cards = ofDate.map(function (report) {
      var kind = read(report, F.reportKind);
      var status = read(report, F.reportStatus);
      var systems = list(read(report, F.reportSystems)).filter(isText);
      var galileo = read(report, F.reportGalileo);
      var error = read(report, F.reportError);
      var interference = read(report, F.reportInterference);
      var verdict = read(report, F.reportVerdict);
      var reason = read(report, F.reportVerdictReason);
      var time = read(report, F.reportTime);
      var section = read(report, F.reportSection);
      var known = section !== undefined && section !== null;
      var card = {
        section: known ? section : null,
        // A section without a name is not shown by its id: an id is for the
        // machine, and the card's "what" line says which road it is.
        section_name: known ? (isText(names[section]) ? names[section] : capital(TEXT.stepUnnamed)) : "",
        kind: isText(kind) ? kind : "unknown",
        kind_text: V.reportKinds[kind] || (isText(kind) ? capital(kind) : capital(TEXT.notComputed)),
        status_text: isText(status) ? "Reports the crossing as " + status.replace(/_/g, " ") : capital(TEXT.notComputed),
        // The results file gives a report a source and, so far, no label:
        // the card then says so in a line that is always in sight.
        label_text: labelOf(report) !== null ? "" : TEXT.reportNoLabel,
        time: isText(time) ? valueOf(time, "", report) : notComputed(report, "the report has no time"),
        error: isNumber(error)
          ? valueOf(formatPlain(error), "m", report)
          : notComputed(report, "the report has no position error"),
        error_name: "Reported position error",
        satellites: systems.length > 0
          ? valueOf(systems.join(", "), "", report)
          : notComputed(report, "the report names no satellite system"),
        satellites_name: "Satellite systems used",
        galileo: isNumber(galileo)
          ? valueOf(formatPlain(galileo), "", report)
          : notComputed(report, "the report has no number of Galileo satellites"),
        galileo_name: "Galileo satellites",
        interference_text: interference === true ? "The phone reported signal interference"
          : (interference === false ? "No signal interference reported" : "Signal interference: " + TEXT.notComputed),
        verdict: {
          kind: !isText(verdict) ? "none" : (verdict === V.verdictAccepted ? "accepted" : "second_report_needed"),
          // The verdict and its reason are shown as the engine wrote them.
          text: isText(verdict) ? verdict : TEXT.notComputed,
          reason: isText(reason) ? reason : "",
          label: labelOf(report),
          source: sourceOf(report)
        }
      };
      // A written closure record that is replayed never had a phone: its
      // phone lines are left out where the record holds no value, instead of
      // "not computed". Its kind line ("Replayed from a record") already says
      // how we know it, so the line about a missing label is left out too;
      // the hover of each value still says "Label not given" and the source.
      // A measured or simulated report keeps "not computed" for a gap.
      if (kind === "replay_of_record") {
        card.label_text = "";
        if (!isNumber(error)) { card.error = null; }
        if (systems.length === 0) { card.satellites = null; }
        if (!isNumber(galileo)) { card.galileo = null; }
        if (interference !== true && interference !== false) { card.interference_text = ""; }
      }
      // The keys below are added only where the report holds the text, so a
      // card without them is exactly as before. The engine's sentences are
      // shown as written; a value that is not text is not shown, and nothing
      // stands in for it.
      var what = read(report, F.reportWhat);
      var sentence = read(report, F.reportGalileoSentence);
      var limits = read(report, F.reportGalileoLimits);
      if (isText(what) && what.trim().length > 0) { card.what_text = what; }
      if (isText(sentence) && sentence.trim().length > 0) { card.galileo_sentence = sentence; }
      if (isText(limits) && limits.trim().length > 0) { card.galileo_limits = limits; }
      // A record that names its place in words is headed by it, never by
      // "An unnamed road section" (design plan P5).
      var place = read(report, F.reportPlace);
      if (isText(place) && place.trim().length > 0) { card.section_name = withLatin(place); }
      var sky = skyOf(read(report, F.reportSky), report);
      if (sky !== null) { card.sky = sky; }
      return card;
    });
    var leftOut = ofDate.length < allReports.length;
    // The reports of other dates: one line that names the first date they
    // hold on and a button that chooses it, so that a report is never out of
    // reach from a date it does not hold on. The count is of a list.
    var elsewhere = null;
    if (computed && cards.length === 0 && leftOut) {
      var away = allReports.filter(function (report) { return !holdsOn(report, dateId, dateEntries); });
      var target = null;
      Object.keys(dateEntries || {}).forEach(function (id) {
        if (target === null && id !== String(dateId) && away.some(function (report) { return holdsOn(report, id, dateEntries); })) {
          target = dateEntries[id];
        }
      });
      if (target !== null) {
        var short = read(target, F.dateShort);
        var label = read(target, F.dateLabel);
        elsewhere = {
          text: (away.length === 1 ? TEXT.reportsElsewhereOne + TEXT.reportsElsewhereHolds
            : formatPlain(away.length) + TEXT.reportsElsewhereMany + TEXT.reportsElsewhereHold)
            + (isText(short) ? short : (isText(label) ? label : String(read(target, F.dateId)))),
          button: away.length === 1 ? TEXT.reportsElsewhereGo : TEXT.reportsElsewhereGoMany,
          action: { type: "choose_date", id: read(target, F.dateId) }
        };
      }
    }
    var emptyText = "";
    if (!computed) {
      emptyText = TEXT.reportsNotComputed;
    } else if (cards.length === 0 && !leftOut) {
      emptyText = TEXT.reportsNone;
    }
    var made = {
      show: true,
      computed: computed,
      heading: TEXT.reportsHeading,
      honesty_note: TEXT.reportsHonesty,
      empty_text: emptyText,
      other_dates_text: leftOut && elsewhere === null ? TEXT.reportsOtherDates : "",
      cards: cards
    };
    // Only where a report holds elsewhere, so that every other screen is as before.
    if (elsewhere !== null) {
      made.elsewhere = elsewhere;
    }
    return made;
  }

  // --- the map ---------------------------------------------------------------
  function dashOf(pattern, weight) {
    if (pattern === "long_dashes") {
      return Math.max(12, weight * 4) + " " + Math.max(6, weight * 2);
    }
    if (pattern === "short_dashes") {
      return Math.max(4, weight * 1.5) + " " + Math.max(4, weight * 1.5);
    }
    if (pattern === "dots") {
      // Round dots so close that the gap between two (0.6 of the width plus
      // 1 px) is smaller than a dot: "unclear" reads as a beaded line, not as
      // a row of specks, and its round ends keep it apart from "closed".
      return "1 " + Math.round((weight * 1.6 + 1) * 10) / 10;
    }
    return null;
  }

  // The width of a line: a plain road of the map file is thin; an open
  // section of the results is drawn in one width below every cut one; a cut
  // section by its importance, or in the width of its own where none is given.
  function widthOf(status, importance, inResults) {
    if (!inResults) {
      return WIDTH_BASE;
    }
    if (status === "open" || status === "confirmed_open") {
      return WIDTH_OPEN;
    }
    return hasOwn(WIDTH, importance) ? WIDTH[importance] : WIDTH_NOT_COMPUTED;
  }

  function widthClass(status, importance) {
    if (status === "open" || status === "confirmed_open") {
      return "open";
    }
    return hasOwn(WIDTH, importance) ? importance : "not-computed";
  }

  function styleOf(status, importance, inResults) {
    var known = Object.prototype.hasOwnProperty.call(LINE, status) ? status : "unknown";
    var look = LINE[known];
    var weight = widthOf(known, importance, inResults);
    // A yellow line gets a casing of the ground colour; a white line and a
    // plain road need none (a plain road's casing is the view's, by its group).
    var casing = inResults && look.token === "sign-yellow" ? {
      weight: weight + CASING_EXTRA_STATUS,
      colour_token: CASING.token,
      colour: CASING.colour,
      css_class: "road road-casing-status"
    } : null;
    return {
      status: known,
      pattern: look.pattern,
      dash: dashOf(look.pattern, weight),
      line_cap: look.pattern === "dots" || look.pattern === "solid" ? "round" : "butt",
      colour_token: look.token,
      colour: look.colour,
      weight: weight,
      casing: casing,
      css_class: "road road-" + known.replace(/_/g, "-")
        + (inResults ? " road-w-" + widthClass(known, importance) : " road-base")
    };
  }

  // Names in Latin letters, for display only. The page is in English and is
  // read by people who do not read Greek or Cyrillic letters: a name they
  // cannot read is a name they cannot say or find. The name of the file is
  // never changed; the page writes the Latin form beside it or in its place
  // and keeps the original where it can be seen. (The idea and the Greek
  // table come from the outside review on branch "review-comments".)
  // Greek: a simple letter table, not the official standard ELOT 743.
  // Bulgarian: the official streamlined system of 2009.
  // "αυ" and "ευ" are read "av" and "ev" (as in "Paraskevis"); the engine's own
  // option text spells the street that way.
  var GREEK_PAIRS = { "ου": "ou", "αι": "ai", "ει": "ei", "οι": "oi", "αυ": "av", "ευ": "ev", "μπ": "b", "ντ": "d", "γγ": "ng", "γκ": "gk" };
  var GREEK_LETTERS = {
    "α": "a", "β": "v", "γ": "g", "δ": "d", "ε": "e", "ζ": "z", "η": "i", "θ": "th",
    "ι": "i", "κ": "k", "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o", "π": "p",
    "ρ": "r", "σ": "s", "ς": "s", "τ": "t", "υ": "y", "φ": "f", "χ": "ch", "ψ": "ps", "ω": "o"
  };
  var CYRILLIC_LETTERS = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ж": "zh", "з": "z",
    "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p",
    "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "sht", "ъ": "a", "ь": "y", "ю": "yu", "я": "ya"
  };

  function hasOtherLetters(text) {
    return isText(text) && /[\u0370-\u03FF\u1F00-\u1FFF\u0400-\u04FF]/.test(text);
  }

  // The name in Latin letters; a name that is already in Latin letters comes
  // back as it is.
  function latinOf(text) {
    if (!hasOtherLetters(text)) {
      return text;
    }
    // Greek accents are dropped; "й" keeps its mark (it is a letter of its own).
    var plain = text.replace(/й/g, "\u0001").replace(/Й/g, "\u0002")
      .normalize("NFD").replace(/[\u0300-\u036F]/g, "")
      .replace(/\u0001/g, "й").replace(/\u0002/g, "Й");
    var out = "";
    var at = 0;
    while (at < plain.length) {
      var pair = plain.slice(at, at + 2);
      var letter = plain.charAt(at);
      var lower = letter.toLowerCase();
      var isUpper = letter !== lower;
      var latin = null;
      var step = 1;
      if (hasOwn(GREEK_PAIRS, pair.toLowerCase())) {
        latin = GREEK_PAIRS[pair.toLowerCase()];
        step = 2;
      } else if (pair.toLowerCase() === "ия" && !/[\u0400-\u04FF]/.test(plain.charAt(at + 2))) {
        // Bulgarian: "ия" at the end of a word is written "ia".
        latin = "ia";
        step = 2;
      } else if (hasOwn(GREEK_LETTERS, lower)) {
        latin = GREEK_LETTERS[lower];
      } else if (hasOwn(CYRILLIC_LETTERS, lower)) {
        latin = CYRILLIC_LETTERS[lower];
      }
      if (latin === null) {
        out += letter;
      } else {
        out += isUpper ? latin.charAt(0).toUpperCase() + latin.slice(1) : latin;
      }
      at += step;
    }
    return out;
  }

  // The name as the file gives it and, after it, the same name in Latin letters.
  function withLatin(text) {
    return hasOtherLetters(text) ? text + " (" + latinOf(text) + ")" : text;
  }

  function hoverOfSection(entry, status, answered) {
    var pieces = [];
    var name = withLatin(read(entry, F.sectionName));
    var evidence = read(entry, F.sectionEvidence);
    var depth = read(entry, F.sectionDepthClass);
    var importance = read(entry, F.sectionImportance);
    if (isText(name)) { pieces.push(name); }
    var statusText = LINE[status] ? LINE[status].text : "Status " + TEXT.notComputed;
    if (answered) {
      statusText += " (your answer on this page, not a field report)";
    } else if (status === V.statusUnclear) {
      // Requirement P2: an unclear section is shown as closed, and the page says so.
      statusText += ", shown as closed";
    }
    pieces.push(statusText);
    if (EVIDENCE_TEXT[evidence]) {
      pieces.push(EVIDENCE_TEXT[evidence]);
    }
    // The depth class and the importance are said also when the file leaves
    // them empty: the gap is named, not hidden.
    pieces.push("Depth class: " + (isText(depth) ? depth : TEXT.notComputed));
    if (read(entry, F.sectionBridge) === true) { pieces.push("Has a bridge"); }
    pieces.push("Importance: " + (isText(importance) ? importance : TEXT.notComputed));
    // The engine's sentence on the evidence of this section comes last, as
    // written (it ends with its own full stop, so it is not joined with ". ").
    var note = read(entry, F.sectionEvidenceNote);
    // A bridge over the river's channel says so first: the published map's
    // water there is the river under it, not water on the deck. The engine's
    // note then follows on a line of its own.
    if (read(entry, F.sectionOverChannel) === true) {
      return TEXT.overChannel + "\n" + pieces.join(". ") + "." + (isText(note) ? "\n" + note : "");
    }
    return pieces.join(". ") + "." + (isText(note) ? " " + note : "");
  }

  // Widens the box [[minLon, minLat], [maxLon, maxLat]] by every position
  // found in a nest of lists. Positions stay [longitude, latitude].
  function widen(box, nest) {
    if (!Array.isArray(nest)) {
      return;
    }
    if (nest.length >= 2 && isNumber(nest[0]) && isNumber(nest[1])) {
      if (box.empty) {
        box.min = [nest[0], nest[1]];
        box.max = [nest[0], nest[1]];
        box.empty = false;
      } else {
        if (nest[0] < box.min[0]) { box.min[0] = nest[0]; }
        if (nest[1] < box.min[1]) { box.min[1] = nest[1]; }
        if (nest[0] > box.max[0]) { box.max[0] = nest[0]; }
        if (nest[1] > box.max[1]) { box.max[1] = nest[1]; }
      }
      return;
    }
    for (var i = 0; i < nest.length; i += 1) {
      widen(box, nest[i]);
    }
  }

  function newBox() {
    return { empty: true, min: null, max: null };
  }

  // The affected part with a margin of its own width and height around it,
  // never reaching beyond the whole area. Display work only.
  function withMargin(part, whole) {
    var marginLon = (part.max[0] - part.min[0]) * FIT_MARGIN;
    var marginLat = (part.max[1] - part.min[1]) * FIT_MARGIN;
    return [
      [Math.max(part.min[0] - marginLon, whole.min[0]), Math.max(part.min[1] - marginLat, whole.min[1])],
      [Math.min(part.max[0] + marginLon, whole.max[0]), Math.min(part.max[1] + marginLat, whole.max[1])]
    ];
  }

  function sameBounds(a, b) {
    return a[0][0] === b[0][0] && a[0][1] === b[0][1] && a[1][0] === b[1][0] && a[1][1] === b[1][1];
  }

  function hoverOfRecord(record, status) {
    var pieces = [];
    var what = read(record, F.recordWhat);
    var placeLabel = read(record, F.recordPlaceLabel);
    if (isText(what)) { pieces.push(what); }
    pieces.push((LINE[status] ? LINE[status].text : "Status " + TEXT.notComputed) + ", " + recordFromText(record));
    if (isText(placeLabel)) { pieces.push("Place on the map: " + placeLabel); }
    return pieces.join(". ") + ".";
  }

  // "about" holds what the map file is joined with:
  //   entries      the sections of the state on show (a list)
  //   heldStatus   the status that the date's own state gives each section,
  //                by id: it decides the affected part, so that an answer on
  //                this page does not move the map
  //   records      the records of a scenario folder that hold on the date
  //   names        the names of the places, by id
  //   placeOrder   the ids of the places whose names are written first
  //   calculated   true when a results file stands behind the map
  //   fitChoice    "whole", "affected" or undefined (the user's choice)
  //   shown        what is on show (for an answer to "check first")
  // The sections whose status the chosen option changes (requirement S14):
  // those that a state of one of its steps lists with another status than the
  // date's own state has. Statuses are compared, nothing is computed.
  // "heldStatus" are the statuses of the date's own state, by id.
  function changedByOption(results, optionRows, optionId, heldStatus) {
    var ids = [];
    list(optionRows).filter(isObject).forEach(function (option) {
      if (read(option, F.optionId) !== optionId) {
        return;
      }
      list(read(option, F.optionSteps)).filter(isObject).forEach(function (step) {
        var state = stateById(results, read(step, F.optionStepState));
        list(read(state, F.stateSections)).filter(isObject).forEach(function (entry) {
          var id = read(entry, F.sectionId);
          if (hasOwn(heldStatus, id) && read(entry, F.sectionStatus) !== heldStatus[id] && ids.indexOf(id) === -1) {
            ids.push(id);
          }
        });
      });
    });
    return ids;
  }

  // Where the ring of a section is drawn: the middle point of its line as the
  // map file gives it. A line of two points has no middle point, so the ring
  // stands half-way between its two ends. Placing a mark is display work.
  function middleOf(line) {
    if (line.length === 2 && Array.isArray(line[0]) && Array.isArray(line[1])) {
      return [(line[0][0] + line[1][0]) / 2, (line[0][1] + line[1][1]) / 2];
    }
    return line[Math.floor(line.length / 2)];
  }

  // The picked section of the map, for its mark and for the line under the
  // map: its id, what we know about it (the words of its hover text) and the
  // place of the mark (the middle point of its line as the map file gives it).
  function pickedOf(sections) {
    var found = null;
    sections.forEach(function (section) {
      if (section.picked && found === null) {
        found = {
          id: section.id,
          text: section.hover,
          position: middleOf(section.line)
        };
      }
    });
    return found;
  }

  function buildMap(map, dateId, dateLabel, about) {
    var empty = {
      available: false,
      empty_text: TEXT.mapNone,
      position_order: TEXT.mapPositionOrder,
      bounds: null,
      fit: {
        choice: V.fitWhole,
        bounds: null,
        note: "",
        button: { show: false, key: "map:fit", text: "", action: null }
      },
      affected: { available: false, bounds: null },
      area_outline: null,
      sections: [],
      rivers: [],
      border: [],
      settled: [],
      settled_note: "",
      road_labels: [],
      roads_legend: [],
      backdrop_legend: [],
      backdrop_note: "",
      credit: "",
      chips: [],
      chips_name: "",
      focus: null,
      picked: null,
      info_empty_text: "",
      option_marks: [],
      option_marks_text: "",
      option_marks_note: "",
      picked_text: "",
      markers: [],
      markers_legend: { show: false, text: "", css_class: "record-mark record-mark-sample" },
      legend_heading: TEXT.legendHeading,
      water: { date: dateId, note: "", deep: [], shallow: [], has_water: false, classes: [] },
      places: [],
      legend: [],
      widths: [],
      widths_text: "",
      not_drawn_text: ""
    };
    if (!isObject(map)) {
      return empty;
    }

    var shown = about.shown;
    var entries = about.entries;
    var byId = {};
    entries.forEach(function (entry) {
      byId[read(entry, F.sectionId)] = entry;
    });
    // The first record that names a section speaks for it on the map.
    var recordOf = {};
    about.records.forEach(function (record) {
      var named = read(record, F.recordSection);
      if (named !== undefined && named !== null && !hasOwn(recordOf, named)) {
        recordOf[named] = record;
      }
    });
    var answeredIds = shown.answered !== null ? [read(shown.answered, F.checkSection)] : [];
    var importanceGiven = false;
    // The widths drawn on the cut sections (by "road-w-" class), and per
    // status the importance of its thinnest drawn line: the legend shows
    // exactly these, so that it claims no width the map does not draw.
    var widthsUsed = {};
    var sampleOf = {};
    var lines = read(map, F.mapSections);
    lines = isObject(lines) ? lines : {};
    // The group of each road, by id, where the map file gives the classes.
    var groupOf = {};
    var groupsDrawn = {};
    var classes = read(map, F.mapRoadClasses);
    if (isObject(classes)) {
      Object.keys(classes).forEach(function (roadClass) {
        list(classes[roadClass]).forEach(function (id) {
          groupOf[id] = hasOwn(ROAD_GROUP, roadClass) ? ROAD_GROUP[roadClass] : "street";
        });
      });
    }
    var box = newBox();    // the whole area
    var part = newBox();   // the affected part
    var present = {};
    var plainRoads = false;
    var sections = [];
    var drawn = {};
    Object.keys(lines).forEach(function (id) {
      var line = lines[id];
      if (!Array.isArray(line)) {
        return;
      }
      var entry = hasOwn(byId, id) ? byId[id] : null;
      var record = entry === null && hasOwn(recordOf, id) ? recordOf[id] : null;
      var answered = answeredIds.indexOf(id) !== -1;
      // A road of the map file that the state does not list is not flooded:
      // it is drawn as an open road.
      var status = "open";
      if (entry !== null) {
        status = read(entry, F.sectionStatus);
      } else if (record !== null) {
        status = statusOfRecord(record);
      }
      // The status in the date's own state, before any answer on this page.
      var heldBefore = (entry !== null && hasOwn(about.heldStatus, id)) ? about.heldStatus[id] : status;
      if (answered) {
        status = shown.answer === "open" ? "confirmed_open" : "confirmed_closed";
      }
      var importance = read(entry, F.sectionImportance);
      if (V.importances.indexOf(importance) !== -1) {
        importanceGiven = true;
      }
      var marked = entry !== null || record !== null;
      var widthImportance = record !== null ? WIDTH_OF_RECORD : importance;
      var style = styleOf(status, widthImportance, marked);
      if (marked) {
        if (style.status !== "open" && style.status !== "confirmed_open") {
          widthsUsed[widthClass(style.status, widthImportance)] = true;
        }
        if (!hasOwn(sampleOf, style.status) || style.weight < sampleOf[style.status].weight) {
          sampleOf[style.status] = { importance: widthImportance, weight: style.weight };
        }
      }
      // The group of the road, where the map file gives its class. A plain
      // road is drawn in the width of its group; a road with a status keeps
      // the width of its status.
      var group = hasOwn(groupOf, id) ? groupOf[id] : null;
      if (!marked && group !== null) {
        style.weight = WIDTH_GROUP[group];
        style.dash = null;
        style.css_class += " road-g-" + group;
        groupsDrawn[group] = true;
      }
      style.group = marked ? null : group;
      style.rank = marked || group === null ? 0 : ROAD_GROUPS.indexOf(group);
      if (marked || about.calculated) {
        present[style.status] = true;
      } else {
        plainRoads = true;
      }
      drawn[id] = true;
      widen(box, line);
      // The affected part: what a record names, and what the file gives as not
      // open. The status of the file counts, not an answer on this page, so
      // that an answer does not move the map.
      var heldStatus = styleOf(heldBefore, null, true).status;
      if (record !== null || (entry !== null && heldStatus !== "open" && heldStatus !== "confirmed_open")) {
        widen(part, line);
      }
      var hover = "";
      if (entry !== null) {
        hover = hoverOfSection(entry, style.status, answered);
      } else if (record !== null) {
        hover = hoverOfRecord(record, style.status);
      }
      var made = {
        id: id,
        name: isText(read(entry, F.sectionName)) ? read(entry, F.sectionName) : "",
        in_results: entry !== null,
        from_record: record !== null,
        status: style.status,
        status_text: record !== null
          ? LINE[style.status].text + ", " + recordFromText(record)
          : LINE[style.status].text,
        importance: V.importances.indexOf(importance) !== -1 ? importance : null,
        answered: answered,
        line: line,
        style: style,
        hover: hover,
        // A section that the results or a record name can be picked: a press
        // on it marks it and writes what we know about it under the map.
        picked: marked && about.picked === id,
        pick_action: marked ? { type: "pick_section", id: id } : null
      };
      // A bridge over the river's channel: a small arch at the middle of its
      // line (only such a section gains the fields).
      if (read(entry, F.sectionOverChannel) === true) {
        made.over_channel = true;
        made.arch_at = middleOf(line);
      }
      sections.push(made);
    });
    var missing = entries.filter(function (entry) {
      return !hasOwn(drawn, read(entry, F.sectionId));
    }).length;

    // The chips over the map: how many drawn roads carry each status that is
    // not "open", counted by the page from the sections on show (it counts
    // rows; it adds no amounts). A press on a chip brings the roads of that
    // status forward: the others are drawn fainter until the same chip is
    // pressed again.
    var countOf = {};
    sections.forEach(function (section) {
      if ((section.in_results || section.from_record) && section.status !== "open") {
        countOf[section.status] = (hasOwn(countOf, section.status) ? countOf[section.status] : 0) + 1;
      }
    });
    var focus = hasOwn(countOf, about.focus) ? about.focus : null;
    var chips = V.statuses.concat(["unknown"]).filter(function (status) { return hasOwn(countOf, status); }).map(function (status) {
      return {
        status: status,
        text: LINE[status].text,
        count_text: formatPlain(countOf[status]),
        css_class: "road road-" + status.replace(/_/g, "-"),
        chosen: status === focus,
        key: "map:focus:" + status,
        action: { type: "focus_status", status: status }
      };
    });
    sections.forEach(function (section) {
      section.dimmed = focus !== null && !((section.in_results || section.from_record) && section.status === focus);
    });

    // A ring at the place of each record that holds on the date: a bridge is a
    // short piece and would be lost on the map without it. The place is the
    // position the record states, or else the start of its section's line.
    var markers = [];
    var recordsNotDrawn = false;
    about.records.forEach(function (record) {
      var named = read(record, F.recordSection);
      var lon = read(record, F.recordLon);
      var lat = read(record, F.recordLat);
      var hasLine = hasOwn(drawn, named);
      var position = null;
      if (isNumber(lon) && isNumber(lat)) {
        position = [lon, lat];
      } else if (hasLine && Array.isArray(lines[named][0])) {
        position = lines[named][0];
      }
      if (!hasLine) {
        recordsNotDrawn = true;
      }
      if (position === null) {
        return;
      }
      var look = styleOf(statusOfRecord(record), WIDTH_OF_RECORD, true);
      var recordId = read(record, F.recordId);
      widen(box, position);
      widen(part, position);
      markers.push({
        id: recordId === undefined ? null : recordId,
        section: named === undefined ? null : named,
        position: position,
        status: look.status,
        colour_token: look.colour_token,
        colour: look.colour,
        css_class: "record-mark record-mark-" + look.status.replace(/_/g, "-"),
        hover: hoverOfRecord(record, look.status)
      });
    });

    // The ring of a record lies over its road and takes the press meant for
    // it: a press on the ring picks that road, where the road can be picked.
    markers.forEach(function (marker) {
      var road = sections.filter(function (section) {
        return section.id === marker.section && section.pick_action !== null;
      })[0];
      marker.pick_action = road ? road.pick_action : null;
    });

    // The legend of the rings: what the records behind them say.
    var ringWords = [];
    markers.forEach(function (marker) {
      var words = marker.status === "unknown"
        ? TEXT.ringRecordUnknown
        : TEXT.ringRecord + LINE[marker.status].text.toLowerCase();
      if (ringWords.indexOf(words) === -1) {
        ringWords.push(words);
      }
    });

    var waterOfDate = read(read(map, F.mapWater), dateId === null ? "" : dateId);
    var deep = list(read(waterOfDate, F.mapDeep));
    var shallow = list(read(waterOfDate, F.mapShallow));
    var channelHeld = hasOwn(waterOfDate, F.mapChannel);
    var channel = list(read(waterOfDate, F.mapChannel));
    widen(part, deep);
    widen(part, shallow);

    // The places. Their order decides whose name is written where two names
    // would meet: first the ids of "placeOrder", then the rest as the map file
    // has them.
    var names = about.names;
    var positions = read(map, F.mapPlaces);
    positions = isObject(positions) ? positions : {};
    var placeIds = about.placeOrder.filter(function (id, index, all) {
      return hasOwn(positions, id) && all.indexOf(id) === index;
    });
    Object.keys(positions).forEach(function (id) {
      if (placeIds.indexOf(id) === -1) {
        placeIds.push(id);
      }
    });
    // What the map file says about a place: its name and its kind (from the
    // places file of the scenario folder). A results file lists the places of
    // a state without the main town; its name is then taken from here.
    var placeInfo = read(map, F.mapPlaceInfo);
    placeInfo = isObject(placeInfo) ? placeInfo : {};
    function placeName(id) {
      var fromFile = read(placeInfo[id], "name");
      if (isText(names[id]) && !(names[id] === TEXT.mainTown && isText(fromFile))) {
        return names[id];
      }
      return isText(fromFile) ? fromFile : (isText(names[id]) ? names[id] : "");
    }
    function placeRank(id) {
      var kind = read(placeInfo[id], "kind");
      return hasOwn(PLACE_RANK, kind) ? PLACE_RANK[kind] : PLACE_RANK.village;
    }
    // The order in which names are written where two would meet: the main
    // town first, then the larger kinds of place before the smaller ones;
    // inside a kind the order stays as it was. Display work.
    var firstId = placeIds.length > 0 && about.placeOrder.indexOf(placeIds[0]) === 0 ? placeIds[0] : null;
    placeIds = placeIds.map(function (id, index) { return { id: id, index: index }; }).sort(function (a, b) {
      if (a.id === firstId) { return -1; }
      if (b.id === firstId) { return 1; }
      var byRank = placeRank(a.id) - placeRank(b.id);
      return byRank !== 0 ? byRank : a.index - b.index;
    }).map(function (item) { return item.id; });
    var places = placeIds.map(function (id) {
      widen(box, positions[id]);
      var name = placeName(id);
      return {
        id: id,
        name: isText(name) ? latinOf(name) : "",
        // The name as the file writes it, where the label is its Latin form.
        name_original: hasOtherLetters(name) ? name : "",
        named: isText(name),
        kind: isText(read(placeInfo[id], "kind")) ? read(placeInfo[id], "kind") : null,
        rank: placeRank(id),
        position: positions[id]
      };
    });

    // The backdrop of the map: rivers, the state border and the numbers of
    // the roads, as the map file gives them. They are drawn under the roads
    // and carry no result.
    var rivers = list(read(map, F.mapRivers)).filter(isObject).map(function (river) {
      var name = read(river, "name");
      var latin = read(river, "name_latin");
      return {
        kind: read(river, "kind") === "stream" ? "stream" : "river",
        label: isText(latin) ? latin : (isText(name) ? latinOf(name) : ""),
        name_original: hasOtherLetters(name) ? name : "",
        lines: list(read(river, "lines"))
      };
    });
    var border = list(read(map, F.mapBorder));
    var roadLabels = list(read(map, F.mapRoadLabels)).filter(isObject).map(function (label) {
      var roadClass = read(label, "road_class");
      return {
        text: String(read(label, "text")),
        position: read(label, "position"),
        group: hasOwn(ROAD_GROUP, roadClass) ? ROAD_GROUP[roadClass] : "street"
      };
    }).filter(function (label) { return Array.isArray(label.position); });
    var backdropLegend = [];
    if (rivers.some(function (river) { return river.kind === "river"; })) { backdropLegend.push({ id: "river", text: TEXT.riverText, css_class: "river river-river" }); }
    if (rivers.some(function (river) { return river.kind === "stream"; })) { backdropLegend.push({ id: "stream", text: TEXT.streamText, css_class: "river river-stream" }); }
    if (border.length > 0) { backdropLegend.push({ id: "border", text: TEXT.borderText, css_class: "border-line" }); }
    // The built-up areas, as the map file gives them (outlines made from the
    // population grid: a model, and the legend says so).
    var settled = list(read(map, F.mapSettled)).filter(Array.isArray);
    if (settled.length > 0) { backdropLegend.push({ id: "settled", text: TEXT.settledText, css_class: "swatch swatch-settled" }); }
    var roadsLegend = ROAD_GROUPS.slice().reverse().filter(function (group) { return groupsDrawn[group] === true; }).map(function (group) {
      return { group: group, text: TEXT.roadGroups[group], weight: WIDTH_GROUP[group], css_class: "road road-open road-base road-g-" + group };
    });

    var outline = read(map, F.mapArea);
    widen(box, outline);

    // The two fits of the map. Finding the smallest and the largest coordinate
    // of what the map file holds is display work, not a result.
    var whole = box.empty ? null : [box.min, box.max];
    var affected = (part.empty || box.empty) ? null : withMargin(part, box);
    var canChoose = whole !== null && affected !== null && !sameBounds(whole, affected);
    var choice = (canChoose && about.fitChoice !== V.fitWhole) ? V.fitAffected : V.fitWhole;
    var fitNote = "";
    if (canChoose) {
      fitNote = choice === V.fitAffected ? TEXT.fitNoteAffected : TEXT.fitNoteWhole;
    }

    var legend;
    if (about.calculated) {
      legend = V.statuses.concat(["unknown"]).filter(function (status) { return present[status] === true; }).map(function (status) {
        // The sample in the width of the thinnest line of that status on the map.
        var sample = hasOwn(sampleOf, status) ? sampleOf[status].importance : null;
        return { status: status, text: LINE[status].text, style: styleOf(status, sample, true) };
      });
    } else {
      // No results file: a plain road has no status, and a status on the map
      // comes from a record.
      legend = plainRoads ? [{ status: "none", text: TEXT.roadNoStatus, style: styleOf("open", null, false) }] : [];
      V.statuses.concat(["unknown"]).forEach(function (status) {
        if (present[status] === true) {
          legend.push({
            status: status,
            text: LINE[status].text + ", " + V.recordFromOther,
            style: styleOf(status, WIDTH_OF_RECORD, true)
          });
        }
      });
    }
    var notDrawn = "";
    if (missing > 0) {
      notDrawn = "Some road sections of the calculation are not in the map data and are not drawn.";
    } else if (recordsNotDrawn) {
      notDrawn = TEXT.recordsNotDrawn;
    }

    return {
      available: true,
      empty_text: "",
      position_order: TEXT.mapPositionOrder,
      bounds: whole,
      fit: {
        choice: choice,
        bounds: choice === V.fitAffected ? affected : whole,
        note: fitNote,
        button: {
          show: canChoose,
          key: "map:fit",
          // The button names the fit it switches to.
          text: choice === V.fitAffected ? TEXT.fitWhole : TEXT.fitAffected,
          action: { type: "choose_map_fit", fit: choice === V.fitAffected ? V.fitWhole : V.fitAffected }
        }
      },
      affected: { available: affected !== null, bounds: affected },
      area_outline: Array.isArray(outline) && outline.length > 0 ? outline : null,
      sections: sections,
      rivers: rivers,
      border: border,
      settled: settled,
      settled_note: isText(read(map, F.mapSettledNote)) ? read(map, F.mapSettledNote) : "",
      road_labels: roadLabels,
      roads_legend: roadsLegend,
      backdrop_legend: backdropLegend,
      backdrop_note: isText(read(map, F.mapBackdropNote)) ? read(map, F.mapBackdropNote) : "",
      credit: TEXT.mapCredit,
      chips: chips,
      chips_name: TEXT.chipsName,
      focus: focus,
      picked: pickedOf(sections),
      info_empty_text: about.calculated
        ? TEXT.mapInfoKey + ((deep.length > 0 || shallow.length > 0) ? TEXT.mapInfoWater : "") + TEXT.mapInfoPress
        : (markers.length > 0 ? TEXT.mapInfoFolder : TEXT.mapInfoFolderPlain),
      // A dashed ring on every drawn section that the chosen option changes.
      option_marks: sections.filter(function (section) {
        return list(about.optionSections).indexOf(section.id) !== -1;
      }).map(function (section) {
        return { id: section.id, position: middleOf(section.line) };
      }),
      option_marks_text: TEXT.optionRing,
      // Said in the legend while an answer is on show and no ring is drawn.
      option_marks_note: isText(about.optionNote) ? about.optionNote : "",
      // The words of the legend for the ring of the picked road.
      picked_text: TEXT.pickRing,
      markers: markers,
      // The ring of the legend is drawn as the rings on the map are: where
      // all records say the same, in the class of that status; where they
      // differ, in the plain sample class.
      markers_legend: {
        show: markers.length > 0,
        text: ringWords.join("; "),
        css_class: ringWords.length === 1 ? markers[0].css_class + " record-mark-in-legend" : "record-mark record-mark-sample"
      },
      water: {
        date: dateId,
        note: (deep.length > 0 || shallow.length > 0)
          ? "Water as mapped" + (dateLabel ? " for " + dateLabel : "") + "."
          : "The map file holds no water" + (dateLabel ? ": " + dateLabel : "") + ".",
        deep: deep,
        shallow: shallow,
        // Undefined (left out of the object) where the map holds no channel.
        channel: channelHeld ? channel : undefined,
        has_water: deep.length > 0 || shallow.length > 0 || channel.length > 0,
        classes: [
          { id: "deep", text: "Deep water: closes a road", css_class: "water water-deep", pattern: "dense_hatch", colour_token: "water" },
          { id: "shallow", text: "Shallow water: slows a road", css_class: "water water-shallow", pattern: "light_hatch", colour_token: "water" }
        ].concat(channelHeld ? [
          // The river in its channel: a solid fill and no hatch, as a river.
          { id: "channel", text: TEXT.waterChannel, css_class: "water water-channel", key_class: "key-water-channel", pattern: null, colour_token: "water" }
        ] : [])
      },
      places: places,
      legend: legend,
      legend_heading: TEXT.legendHeading,
      // The notes of the map, in one fold of the legend (design plan P8d).
      notes_heading: TEXT.mapNotesHeading,
      // The width of a cut line shows the importance of its section. Only a
      // results file can hold it; where it holds none, there is no legend of
      // widths and one sentence says why. The legend lists the widths drawn
      // on the cut sections, and the width of "not computed" by name.
      widths: importanceGiven ? V.importances.filter(function (importance) {
        return widthsUsed[importance] === true;
      }).map(function (importance) {
        return { importance: importance, text: capital(importance) + " importance", weight: WIDTH[importance] };
      }).concat(widthsUsed["not-computed"] === true
        ? [{ importance: null, text: TEXT.widthNotComputed, weight: WIDTH_NOT_COMPUTED }]
        : []) : [],
      widths_text: (about.calculated && entries.length > 0 && !importanceGiven) ? TEXT.widthsNone : "",
      not_drawn_text: notDrawn
    };
  }

  // The names of the places and the order in which they are written on the
  // map: the main town of the scenario first, then, where the scenario folder
  // gives the number of people, the larger places before the smaller ones.
  // Putting names in an order is display work; no number of it is shown.
  // "statePlaces" are the places of the state of the date (a results file).
  function placesOf(results, folder, statePlaces) {
    var names = {};
    var order = [];
    var scenario = read(results, F.scenario);
    if (isObject(folder)) {
      var heldPlaces = list(read(folder, F.folderPlaces)).filter(isObject);
      heldPlaces.forEach(function (place) {
        names[read(place, F.folderPlaceId)] = read(place, F.folderPlaceName);
      });
      order = heldPlaces.map(function (place, index) {
        return { id: read(place, F.folderPlaceId), people: read(place, F.folderPlacePeople), index: index };
      }).sort(function (a, b) {
        var first = isNumber(a.people) ? a.people : null;
        var second = isNumber(b.people) ? b.people : null;
        if (first === second) { return a.index - b.index; }
        if (first === null) { return 1; }
        if (second === null) { return -1; }
        return first > second ? -1 : 1;
      }).map(function (item) { return item.id; });
    } else {
      statePlaces.forEach(function (place) {
        names[read(place, F.placeId)] = read(place, F.placeName);
      });
    }
    // The main town is given by its id or, in an older file, by its name.
    var mainTown = read(scenario, F.scenarioMainTown);
    if (isText(mainTown)) {
      var mainId = hasOwn(names, mainTown) ? mainTown : null;
      if (mainId === null) {
        Object.keys(names).forEach(function (id) {
          if (mainId === null && names[id] === mainTown) {
            mainId = id;
          }
        });
      }
      // A results file lists the places of a state without the main town, so
      // it holds no name for it. The page then writes what the file does say
      // about that place: that it is the main town. It makes up no name.
      if (mainId === null && !isObject(folder)) {
        names[mainTown] = TEXT.mainTown;
      }
      order.unshift(mainId !== null ? mainId : mainTown);
    }
    return { names: names, order: order };
  }

  // --- the sources -------------------------------------------------------------
  // The source list of a results file (and of sources.json): who provides the
  // data, where, under which licence, and when it was downloaded. A row has
  // no label of the five: the labels sit on the numbers.
  function sourceRowsOfResults(results) {
    return list(read(results, F.sources)).filter(isObject).map(function (entry) {
      var provider = read(entry, F.sourceProvider);
      var address = read(entry, F.sourceAddress);
      var licence = read(entry, F.sourceLicence);
      var downloaded = read(entry, F.sourceDownloaded);
      var checksum = read(entry, F.sourceChecksum);
      // What the source is and the file's own note on it, where the file
      // gives them: the first line then says what it is, and the address
      // follows. Without them the address is the first line, as before.
      var what = read(entry, F.sourceWhat);
      var note = read(entry, F.sourceNote);
      var addressText = isText(address) ? address : "Address " + TEXT.sourceNotGiven;
      var details = ["Downloaded: " + (isText(downloaded) ? downloaded : TEXT.sourceNotGiven)];
      if (isText(what)) {
        details.unshift("Address: " + addressText);
      }
      if (isText(note)) {
        details.push("Note: " + note);
      }
      return {
        label: isText(provider) ? provider : "Provider " + TEXT.sourceNotGiven,
        what: isText(what) ? what : addressText,
        source: "Licence: " + (isText(licence) ? licence : TEXT.sourceNotGiven),
        details: details,
        title: isText(checksum) ? "Checksum of the download: " + checksum : "",
        provider: isText(provider) ? provider : "",
        address: isText(address) ? address : ""
      };
    });
  }

  // The source list of scenario.json of a scenario folder: each row with one
  // of the labels, what it covers and the source.
  function sourceRowsOfFolder(scenario) {
    return list(read(scenario, F.scenarioSources)).filter(isObject).map(function (entry) {
      var label = labelOf(entry);
      var source = sourceOf(entry);
      var what = read(entry, F.sourceWhat);
      return {
        label: label || capital(TEXT.notComputed),
        what: isText(what) ? what : "",
        source: source || "",
        details: [],
        title: (label || "Label not given") + ". Source: " + (source || "not given"),
        provider: "",
        address: ""
      };
    });
  }

  // The inputs of the calculation: an object by the id of the input. The name
  // and the unit are the page's own words for the id; the three values, the
  // label, the source and the note are the file's.
  function buildInputs(results) {
    var heldInputs = read(results, F.inputs);
    return Object.keys(isObject(heldInputs) ? heldInputs : {}).map(function (id) {
      var entry = heldInputs[id];
      var words = hasOwn(INPUT_WORDS, id) ? INPUT_WORDS[id] : { name: capital(id.replace(/_/g, " ")), unit: "" };
      var likely = read(entry, F.inputLikely);
      var low = read(entry, F.inputLow);
      var high = read(entry, F.inputHigh);
      return {
        id: id,
        name: words.name,
        note: textOf(read(entry, F.inputNote)),
        value: isNumber(likely)
          ? figure(formatPlain(likely), words.unit, entry)
          : notComputed(entry, "the calculation gives no most likely value for this input"),
        range: (isNumber(low) && isNumber(high))
          ? figure(formatPlain(low) + " to " + formatPlain(high), words.unit, entry)
          : notComputed(entry, "the calculation gives no low and high value for this input")
      };
    });
  }

  // "road-i-5-north-south" -> "Road I-5, North to South": the words
  // the id itself holds, nothing added. An id of another shape stays as it is.
  function corridorWords(id) {
    if (!isText(id)) {
      return isNumber(id) ? String(id) : "";
    }
    var parts = /^road-((?:[ivx]+-)?\d+)-([a-z]+)-([a-z]+)$/.exec(id);
    if (parts === null) {
      return id;
    }
    return "Road " + parts[1].toUpperCase() + ", " + capital(parts[2]) + " to " + capital(parts[3]);
  }

  // The traffic of each corridor: the block "traffic" of a results file, or
  // traffic.json of a scenario folder. A corridor without a value says "not
  // computed" and gets no euros; a count on a neighbouring stretch is only an
  // upper limit and is shown as "at most".
  // "placeNames" are the names of the places of the file, by id: a results
  // file gives the two ends of a corridor as ids of places.
  // The rows of kind "gravity" (the engine's modelled estimate; thousands on a
  // big network) go to "more_rows", drawn folded; every other row stays in "rows".
  function buildTraffic(entries, emptyText, placeNames) {
    var known = isObject(placeNames) ? placeNames : {};
    var held = list(entries).filter(isObject);
    var isGravity = function (entry) { return read(entry, F.trafficKind) === V.trafficKindGravity; };
    var makeRow = function (entry) {
      var corridor = read(entry, F.trafficCorridor);
      if (corridor === undefined || corridor === null) {
        corridor = read(entry, F.trafficId);
      }
      var from = read(entry, F.trafficFromName);
      var to = read(entry, F.trafficToName);
      var name;
      var nameTitle = "";
      if (isText(from) && isText(to)) {
        name = from + " to " + to;
      } else {
        from = read(entry, F.trafficFrom);
        to = read(entry, F.trafficTo);
        if (isText(from) && isText(to) && hasOwn(known, from) && hasOwn(known, to)
            && isText(known[from]) && isText(known[to])) {
          // Both ends are places of the file: their names, not their ids.
          name = known[from] + " to " + known[to];
        } else {
          // Ends that are not places of the file are node ids: never a name.
          // The corridor's own id is shown, in words where it has the shape
          // "road-<class>-<number>-<from>-<to>"; the ids are its hover text.
          name = corridorWords(corridor);
          nameTitle = [corridor, [from, to].filter(isText).join(" to ")].filter(isText).join(": ");
        }
      }
      var vehicles = read(entry, F.trafficVehicles);
      var by = cover(vehicles, entry);
      var value = read(vehicles, F.trafficValue);
      var low = read(vehicles, F.trafficLow);
      var high = read(vehicles, F.trafficHigh);
      var limit = read(entry, F.trafficUpperLimit);
      var limitLow = read(limit, F.trafficLow);
      var limitHigh = read(limit, F.trafficHigh);
      var kind = read(entry, F.trafficKind);
      var provider = read(entry, F.trafficProvider);
      var when = [read(entry, F.trafficMonth), read(entry, F.trafficYear)].filter(function (piece) {
        return isText(piece) || isNumber(piece);
      }).join(" ");
      // A results file marks a corridor priced from the count of a
      // neighbouring stretch with the kind "upper_limit" and gives that count
      // as its value: the value is then written with "at most", as the euros
      // that rest on it are. (A scenario folder leaves the value empty and
      // gives the limit in its own block, shown in the "At most" line below.)
      var isLimit = kind === V.trafficKindUpperLimit && isNumber(value);
      var atMost = isLimit ? TEXT.atMost + " " : "";
      // "Counted in" is said of a count only. A value from a study, a model
      // or the team's own example is not a count: it gets "Year of the value".
      var counted = !isText(kind) || kind.indexOf(V.trafficKindCount) === 0
        || kind.indexOf(V.trafficKindUpperLimit) === 0;
      var kindText = "";
      if (isText(kind)) {
        kindText = "Kind of value: " + kind.replace(/_/g, " ") + (isLimit ? TEXT.trafficLimitKind : "");
      }
      return {
        corridor: (isText(corridor) || isNumber(corridor)) ? String(corridor) : "",
        name: name,
        name_title: nameTitle,
        vehicles_name: "Vehicles per day",
        vehicles: isNumber(value)
          ? figure(atMost + formatOneDecimal(value), TEXT.unitVehiclesPerDay, by)
          : notComputed(by, TEXT.trafficNoValue),
        range_name: "Low to high",
        range: (isNumber(low) && isNumber(high))
          ? figure(atMost + formatOneDecimal(low) + " to " + formatOneDecimal(high), TEXT.unitVehiclesPerDay, by)
          : null,
        at_most_name: TEXT.trafficAtMost,
        at_most: (isNumber(limitLow) && isNumber(limitHigh))
          ? figure(formatOneDecimal(limitLow) + " to " + formatOneDecimal(limitHigh), TEXT.unitVehiclesPerDay, cover(limit, entry))
          : null,
        kind_text: kindText,
        provider_text: isText(provider) ? "Provider: " + provider : "",
        when_text: when ? (counted ? "Counted in " : "Year of the value: ") + when : ""
      };
    };
    var rows = held.filter(function (entry) { return !isGravity(entry); }).map(makeRow);
    var moreRows = held.filter(isGravity).map(makeRow);
    var any = rows.length + moreRows.length > 0;
    return {
      show: true,
      heading: TEXT.trafficHeading,
      available: any,
      empty_text: any ? "" : emptyText,
      rows: rows,
      more_heading: moreRows.length > 0 ? TEXT.trafficGravityHeading : "",
      more_rows: moreRows
    };
  }

  // The help. A scenario with a result gets the texts as written; a scenario
  // shown from its folder gets its own text for the parts that differ, none
  // for the parts it does not have, and one for its tab "Records".
  function buildHelp(folderOnly, tabIds) {
    var items = [];
    TEXT.helpItems.forEach(function (pair) {
      var text = pair[1];
      if (folderOnly === true && hasOwn(TEXT.helpFolder, pair[0])) {
        text = TEXT.helpFolder[pair[0]];
      }
      if (text === null) {
        return;
      }
      items.push({ title: pair[0], text: text });
      if (pair[0] === TEXT.panelNames.options && list(tabIds).indexOf("records") !== -1) {
        items.push({ title: TEXT.helpRecords[0], text: TEXT.helpRecords[1] });
      }
    });
    return { heading: TEXT.helpHeading, items: items };
  }

  function buildSources(results, placeNames) {
    return {
      heading: TEXT.sourcesHeading,
      rows_heading: TEXT.sourceRowsHeading,
      rows: sourceRowsOfResults(results),
      // A results file has no notes of the scenario: the note of each input
      // stands with that input. A scenario folder may hold notes for the
      // screen (see prepare()).
      notes: [],
      notes_heading: TEXT.notesHeading,
      notes_folded: false,
      inputs: { show: true, heading: TEXT.inputsHeading, rows: buildInputs(results) },
      traffic: buildTraffic(read(results, F.traffic), TEXT.trafficNone, placeNames),
      // The traffic counts of counts.json: filled only for a scenario folder
      // without a results file that has no traffic file.
      counts: { show: false, heading: TEXT.countsHeading, note: "", empty_text: "", rows: [] }
    };
  }

  // ===========================================================================
  // PREPARE: the model and the choices in, the whole screen out
  // ===========================================================================
  function prepare(model, choices) {
    var asked = copyChoices(choices);
    var order = list(read(model, "order"));
    var scenarioId = order.indexOf(asked.scenario) !== -1 ? asked.scenario : (order.length > 0 ? order[0] : null);
    var results = scenarioId !== null ? read(read(model, "results"), scenarioId) : undefined;
    var map = scenarioId !== null ? read(read(model, "maps"), scenarioId) : undefined;
    var folder = scenarioId !== null ? read(read(model, "folders"), scenarioId) : undefined;
    var has = isObject(results);
    // A scenario with a results file is shown from it, as always. A scenario
    // that has only its folder is shown from the folder, without any cost.
    var folderOnly = !has && isObject(folder);
    if (!has) {
      results = folderOnly ? folderAsResults(folder) : {};
    }
    var why = folderOnly ? TEXT.whyNoCalculation : undefined;
    var testData = read(results, F.fixture) === true;

    var dates = datesOf(results);
    var date = null;
    dates.forEach(function (entry) {
      if (date === null && entry.id === asked.date) { date = entry; }
    });
    // With no date asked for, a scenario that has what-if dates opens on the
    // first of them: its baseline shows 0 everywhere, and a reader who sees
    // only that takes the whole scenario for empty (seen on 29 Nov 2026). The
    // business calculator opens the same way. Any other scenario opens on its
    // first date.
    if (date === null) {
      dates.forEach(function (entry) {
        if (date === null && entry.hasWhatIf) { date = entry; }
      });
    }
    if (date === null && dates.length > 0) {
      date = dates[0];
    }
    var dateId = date !== null ? date.id : null;
    var dateLabel = date !== null ? date.label : "";

    var shown = shownResult(results, date, asked.check_first);
    var answer = shown.answered !== null ? { section: asked.check_first.section, answer: shown.answer } : null;
    // The names of the sections of the date and of its options, by id.
    var sectionNames = {};
    shown.baseSections.forEach(function (entry) {
      sectionNames[read(entry, F.sectionId)] = read(entry, F.sectionName);
    });
    var sectionLocators = {};
    shown.baseSections.forEach(function (entry) {
      sectionLocators[read(entry, F.sectionId)] = read(entry, F.sectionLocator);
    });
    var optionNames = {};
    list(shown.baseOptions).forEach(function (option) {
      optionNames[read(option, F.optionId)] = read(option, F.optionName);
    });
    var heldStatus = {};
    shown.baseSections.forEach(function (entry) {
      heldStatus[read(entry, F.sectionId)] = read(entry, F.sectionStatus);
    });

    var options = folderOnly
      ? buildFolderOptions(read(folder, F.folderOptions))
      : buildOptions(shown, asked.option, results);
    var banner = buildBanner(results);
    if (!has && !folderOnly) {
      banner.text = TEXT.noScenario;
    }

    // The same names for a sentence: the name of the file with its Latin form.
    var spokenNames = {};
    Object.keys(sectionNames).forEach(function (id) { spokenNames[id] = withLatin(sectionNames[id]); });

    // A what-if date: its stamp and premise in sight at the lead (only such
    // a date gains the field, so that every other date is as before). The
    // stamp says what the date's label said, so the lead's grey line leaves
    // the label out.
    var whatIf = buildWhatIf(date);
    var lead = buildLead(shown, dateLabel, why, sectionNames, whatIf !== null);
    if (whatIf !== null) {
      lead.what_if = whatIf;
    }
    var inDoubt = folderOnly ? null : buildInDoubt(shown.state);
    if (inDoubt !== null) {
      lead.in_doubt = inDoubt;
    }
    var caseLine = buildCaseLine(shown, sectionNames, testData);
    caseLine.before_text = lead.before_text;
    var table = buildTable(shown, options, why);
    var checkFirst = buildCheckFirst(shown, answer, results, {
      names: sectionNames, locators: sectionLocators, optionNames: optionNames, dateId: dateId, testData: testData
    });
    var reports = buildReports(results, spokenNames, dateId, dateEntriesOf(results));
    // The names of the places of the date's state, by id: the two ends of a
    // corridor of a results file are ids of places.
    var placeNames = {};
    list(shown.places).filter(isObject).forEach(function (place) {
      placeNames[read(place, F.placeId)] = latinOf(read(place, F.placeName));
    });
    var sources = buildSources(results, placeNames);
    // The names of the corridors, as the traffic block writes them.
    var corridorNames = {};
    sources.traffic.rows.concat(sources.traffic.more_rows).forEach(function (row) { corridorNames[row.corridor] = row.name; });
    var checkRows = checkFirst.items.concat(checkFirst.more);
    var restsOn = folderOnly ? { show: false, heading: TEXT.restsHeading, notes: [] } : buildRestsOn(shown, {
      total: checkRows.length,
      changing: checkRows.filter(function (item) { return item.changes; }).length,
      all_same: checkRows.every(function (item) { return item.same_result; })
    }, read(read(dateEntriesOf(results), dateId), F.dateClosedNotPlaced), date, read(dateEntriesOf(results), dateId), inDoubt,
      // The banner's reading of the kind, so the note and the banner never disagree.
      banner.hypothetical);
    var corridors = folderOnly
      ? { show: false, heading: TEXT.corridorsHeading, note: "", rows: [] }
      : buildCorridors(shown, corridorNames, why);
    var records = {
      show: false, heading: TEXT.recordsHeading, intro: "", honesty_note: "", empty_text: "",
      not_placed_text: "", not_stated_text: "", cards: []
    };
    var recordsOfDate = [];
    if (folderOnly) {
      var folderScenario = read(results, F.scenario);
      var dateEntries = dateEntriesOf(results);
      // What the scenario folder says about the chosen date, in its own words.
      var whatOfDate = read(read(dateEntries, dateId), F.dateWhat);
      lead.calculated = false;
      lead.modelled.show = false;
      lead.no_calculation_text = TEXT.noCalculation;
      lead.sentence = [dateLabel ? dateLabel + "." : "", whatOfDate].filter(isText).join(" ");
      caseLine = { answered: false, text: "" };
      table.show = false;
      checkFirst.show = false;
      checkFirst.empty_text = "";
      reports.show = false;
      reports.empty_text = "";
      reports.other_dates_text = "";
      // The sources of a folder are the labelled rows of its scenario.json.
      sources.rows_heading = TEXT.sourceRowsHeadingFolder;
      sources.rows = sourceRowsOfFolder(folderScenario);
      // Only the notes that were written for the screen are shown. The list
      // "notes" of a folder is the working notes of the data build.
      sources.notes = list(read(folderScenario, F.scenarioScreenNotes)).filter(isText);
      sources.notes_folded = sources.notes.length > NOTES_SHOWN;
      sources.inputs.show = false;
      // The traffic file of the folder where it has one; otherwise its counts file.
      var folderTraffic = read(folder, F.folderTraffic);
      if (Array.isArray(folderTraffic)) {
        sources.traffic = buildTraffic(folderTraffic, TEXT.trafficNoneFolder);
      } else {
        sources.traffic.show = false;
        sources.traffic.empty_text = "";
        sources.counts = buildCounts(read(folder, F.folderCounts));
      }
      var allRecords = recordsOfFolder(folder);
      records = buildRecords(allRecords, dates, dateId, map, dateEntries);
      recordsOfDate = allRecords.filter(function (record) { return holdsOn(record, dateId, dateEntries); });
    }

    // Whose data this is, said in sight under the map: the flood map of the
    // chosen date with its provider, the other providers, and a measured field
    // report with the satellite systems its position came from. Every word
    // is read from the files; the tab "Numbers and sources" has the rest.
    var creditLines = [];
    if (has && !folderOnly) {
      var rawDate = list(read(read(results, F.scenario), F.scenarioDates)).filter(isObject).filter(function (one) {
        return read(one, F.dateId) === dateId;
      })[0];
      var product = read(rawDate, F.dateProduct);
      var sourceList = list(read(results, F.sources)).filter(isObject);
      var floodSource = isText(product) ? sourceList.filter(function (row) {
        return isText(read(row, F.sourceAddress)) && read(row, F.sourceAddress).indexOf(product) !== -1;
      })[0] : undefined;
      if (floodSource !== undefined && isText(read(floodSource, F.sourceProvider))) {
        var image = [read(rawDate, F.dateSatellite), isText(read(rawDate, F.dateTimeUtc)) ? read(rawDate, F.dateTimeUtc) + " UTC" : ""].filter(isText).join(", ");
        // The product id is for the machine: it is the hover text, not the line.
        creditLines.push({
          kind: "flood",
          text: TEXT.creditsFlood + read(floodSource, F.sourceProvider)
            + (image ? " (satellite image: " + image + ")." : "."),
          title: "Product " + product
        });
      }
      var others = [];
      sourceList.forEach(function (row) {
        // A source row may carry a short credit text of its own (sources.json,
        // "credit"); it then stands for the row in place of its provider.
        var credit = read(row, F.sourceCredit);
        var provider = isText(credit) && credit.trim().length > 0 ? credit : read(row, F.sourceProvider);
        if (isText(provider) && others.indexOf(provider) === -1
            && !(floodSource !== undefined && provider === read(floodSource, F.sourceProvider))) {
          others.push(provider);
        }
      });
      if (others.length > 0) {
        creditLines.push({ kind: "other", text: TEXT.creditsOther + others.join("; ") + "." });
      }
    } else if (folderOnly) {
      recordsOfDate.forEach(function (record) {
        var systems = list(read(record, F.recordSystems)).filter(isText);
        if (read(record, F.recordKind) !== "measured" || systems.length === 0) {
          return;
        }
        var galileo = read(record, F.recordGalileo);
        var error = read(record, F.recordError);
        var facts = [
          isNumber(galileo) ? formatPlain(galileo) + " Galileo satellites" : "",
          isNumber(error) ? "reported position error " + formatTenth(error) + " m" : ""
        ].filter(isText).join("; ");
        creditLines.push({
          kind: "measured",
          text: TEXT.creditsMeasured + String(read(record, F.recordStatus)) + ", position from a phone that used "
            + systems.join(", ") + (facts ? " (" + facts + ")." : ".") + " " + TEXT.reportsHonesty.split(". ").slice(1).join(". ")
        });
      });
    }
    var credits = {
      show: creditLines.length > 0,
      lines: creditLines,
      button: { text: TEXT.creditsAll, key: "credits:all", action: { type: "choose_panel", id: "numbers" } }
    };

    var placed = placesOf(results, folderOnly ? folder : null, shown.places);
    var coverage = folderOnly ? { show: false } : buildCoverage(read(dateEntriesOf(results), dateId));
    var mapScreen = buildMap(map, dateId, dateLabel, {
      entries: shown.sections,
      heldStatus: heldStatus,
      records: recordsOfDate,
      names: placed.names,
      placeOrder: placed.order,
      calculated: !folderOnly,
      fitChoice: asked.map_fit,
      picked: asked.picked,
      focus: asked.focus,
      // Under an answer to "check first" the options on show are the answer's
      // and are compared with another state than the date's own: no ring then.
      optionSections: (folderOnly || shown.answered !== null)
        ? [] : changedByOption(results, shown.options, options.chosen, heldStatus),
      optionNote: (!folderOnly && shown.answered !== null) ? TEXT.optionRingAnswered : "",
      shown: shown
    });

    mapScreen.coverage = coverage;

    // A row of "check first" can show its section on the map where the map
    // file draws that section; the row of the picked section is marked, and a
    // picked row of the folded part keeps the fold open.
    var canPick = {};
    mapScreen.sections.forEach(function (section) {
      if (section.pick_action !== null) { canPick[section.id] = true; }
    });
    var pickedId = mapScreen.picked !== null ? mapScreen.picked.id : null;
    checkFirst.items.concat(checkFirst.more).forEach(function (item) {
      item.picked = item.section === pickedId;
      item.pick = {
        show: hasOwn(canPick, item.section),
        text: item.picked ? TEXT.pickHide : TEXT.pickShow,
        action: { type: "pick_section", id: item.section }
      };
    });
    if (checkFirst.more.some(function (item) { return item.picked; })) {
      checkFirst.more_open = true;
    }
    if (checkFirst.summary && checkFirst.items.concat(checkFirst.more).some(function (item) { return item.picked; })) {
      checkFirst.summary.open = true;
    }

    // The tabs: the parts that this scenario has, and the one on show. A part
    // with nothing in it gets no tab; a choice of a part that the scenario
    // does not have falls back to the first tab.
    var hasPart = {
      now: true,
      check: checkFirst.show || reports.show,
      options: true,
      records: records.show,
      numbers: true,
      help: true
    };
    var tabIds = V.panels.filter(function (id) { return hasPart[id]; });
    var panelId = tabIds.indexOf(asked.panel) !== -1 ? asked.panel : tabIds[0];
    // The lines under the tabs. The sentence on what the euros are, and the
    // line that says an answer is on show, are drawn in the tab "Now"; on the
    // other tabs that show numbers they are said here, so that no tab shows
    // euros without them.
    var tabNotes = [];
    if (has && !folderOnly) {
      if (panelId === "check" || panelId === "options") {
        tabNotes.push({ kind: "scope", text: lead.scope });
      }
      if (caseLine.answered && (panelId === "check" || panelId === "options" || panelId === "numbers")) {
        tabNotes.push({ kind: "answer", text: caseLine.text, before_text: caseLine.before_text || "" });
      }
    }
    var panels = {
      name: TEXT.panelsName,
      chosen: panelId,
      notes: tabNotes,
      items: tabIds.map(function (id) {
        return { id: id, text: TEXT.panelNames[id], chosen: id === panelId, action: { type: "choose_panel", id: id } };
      })
    };

    return {
      page: {
        title: TEXT.title,
        scope_short: TEXT.scopeShort,
        scope_sentence: TEXT.scope,
        has_scenario: has || folderOnly,
        calculated: has,
        no_calculation_text: folderOnly ? TEXT.noCalculation : "",
        calculator: { text: TEXT.calculatorText, href: TEXT.calculatorHref, hint: TEXT.calculatorHint }
      },
      chosen: {
        scenario: scenarioId, date: dateId, option: options.chosen, check_first: answer,
        map_fit: mapScreen.fit.choice, panel: panelId, picked: pickedId
      },
      panels: panels,
      help: buildHelp(folderOnly, tabIds),
      banner: banner,
      notice: buildNotice(results),
      scenarios: buildScenarios(model, scenarioId),
      dates: buildDates(dates, dateId, read(read(results, F.scenario), F.scenarioDateGroups)),
      strip: buildStrip(results, dates, dateId, has, shown.answered !== null),
      rests_on: restsOn,
      credits: credits,
      corridors: corridors,
      story: buildStory(scenarioId !== null ? storyOf(model, scenarioId) : { story: null, testData: false }),
      lead: lead,
      second: buildSecond(shown, lead.kind, why),
      case_line: caseLine,
      options: options,
      table: table,
      check_first: checkFirst,
      reports: reports,
      records: records,
      map: mapScreen,
      sources: sources
    };
  }

  // The view as a piece of the address of the page (after "#"), so that a
  // reload or a link opens the same scenario, date and tab. Only these three
  // choices are written: ids of the data and a word of the page.
  function toAddress(choices) {
    var copy = copyChoices(choices);
    var pieces = [];
    [["scenario", copy.scenario], ["date", copy.date], ["tab", copy.panel]].forEach(function (pair) {
      if (isText(pair[1])) {
        pieces.push(pair[0] + "=" + encodeURIComponent(pair[1]));
      }
    });
    return pieces.join("&");
  }

  // The choices that a piece of an address names, laid over the opening
  // choices. A scenario that the data do not hold is ignored, and with it the
  // date; an unknown date or tab falls back when the screen is prepared.
  function fromAddress(text, model) {
    var choices = initial(model);
    var held = {};
    String(text || "").replace(/^#/, "").split("&").forEach(function (piece) {
      var at = piece.indexOf("=");
      if (at > 0) {
        try {
          held[piece.slice(0, at)] = decodeURIComponent(piece.slice(at + 1));
        } catch (error) {
          // A broken piece of the address is left out.
        }
      }
    });
    if (isText(held.scenario) && list(read(model, "order")).indexOf(held.scenario) !== -1) {
      choices = reduce(choices, { type: "choose_scenario", id: held.scenario });
      if (isText(held.date)) {
        choices = reduce(choices, { type: "choose_date", id: held.date });
      }
    }
    if (isText(held.tab)) {
      choices = reduce(choices, { type: "choose_panel", id: held.tab });
    }
    return choices;
  }

  var api = {
    initial: initial,
    reduce: reduce,
    prepare: prepare,
    toAddress: toAddress,
    fromAddress: fromAddress,
    FIELDS: F,
    TEXT: TEXT,
    format: {
      // Names in Latin letters, for display (tested on its own).
      latin: latinOf,
      integer: formatInteger,
      plain: formatPlain,
      oneDecimal: formatOneDecimal
    }
  };

  NextHour.viewstate = api;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
