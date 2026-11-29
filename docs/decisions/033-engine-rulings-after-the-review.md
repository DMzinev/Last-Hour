# 033. Four rulings in the engine after the review: unknown depth, a road found closed, unknown vehicles, the sentence

- Date and time: 28 Nov 2026, 22:50 (EET)
- Status: taken by Ivan's assistant on Ivan's instruction in chat ("finish the rest of the task ... fix issues
  as you go"), each after a review finding that a second reviewer confirmed
  (`docs/reviews/2026-11-28-ivan-side-review.md`). **Ivan has not read the wording. Dimitar has not seen it.**
  It answers his row "One sentence for rule P1, before T4" (`dimitar/TASKS.md`).
- Context and decision, one ruling at a time:
  1. **Water of unknown depth is never shallow (rule P1).** The Evros folder gives, per section and date, the
     metres under water, the metres 0.3 m deep or more (`deep_m`) and the metres whose depth is known
     (`depth_known_m`). The engine read only `deep_m`, so 34 rows with 20 m or more of water of unknown depth
     and a `deep_m` below 20 read `slow`. Options: read the unknown metres as "no depth is known" (closed),
     Dimitar's proposal; or let the data write `deep_m` empty on such rows. Taken: the engine closes a
     section when `deep_m` plus the metres of unknown depth reach 20 m. A row without `depth_known_m` is read
     as before. On Evros 12 sections change from slow to closed (3 on 24 Feb, 9 on 27 Feb).
  2. **A road found closed is not open in an option's first step ("check first").** An option step sets the
     status of the sections it names. Under the answer "confirmed open" a checked section already stayed open
     in every step. Under "confirmed closed" the step's own status won, so "Reopen road 51 if its bridge is
     found passable" reopened the bridge that had just been found closed. That, not the data, is why every
     loss on Evros was 0 (decision 031 said the data; its tie-break stands). Options: a mark in
     `options.json` on steps that open "only if passable" (a new field of agreement A, in Dimitar's tool);
     or a rule that needs no field. Taken: under "confirmed closed" the checked section keeps that status
     during the option's first step, whatever the step sets; from the second step on a step may set it,
     because the days of the earlier steps are the time for the work (the worked example's "Repair X2" opens
     X2 after its days, as before). The two answer states are made before the options of either side, so
     their ids stay where the page's tests expect them.
  3. **Vehicles with no route are unknown where no count covers the people cut off.** Tsarevo on 5 Sep showed
     "0 vehicles per day with no route" beside 480 people cut off: its one corridor with a traffic row is not
     cut and has no figure. Taken: for the counted line of a state the figure is `null` when at least one
     place has no route and no counted corridor is cut; in every other case it is as before. The gravity
     line is not touched (it gives about 299 a day there, labelled Modelled).
  4. **The sentence of a "check first" entry.** It said "changes the cost of the best plan" also when the two
     costs were equal (212 of 227 Evros entries), left out "at most", and named plans by id. Taken: options
     are named by their name; a figure of an upper-limit option says "at most"; with the same plan and the
     same cost it says "changes neither the choice nor its cost". A loss that cannot be computed (unknown
     vehicle-days) is `null` and the sentence says so; before, the run stopped with an error.
  Also: every gravity row of `traffic` names its source (the page listed 5,039 rows as "not given").
- Reason: each ruling makes a figure or a sentence say what the specification already says (P1, C2, O4, H1),
  with no new value and no new field in agreement A or B.
- Consequences: Evros, 27 Feb, "Keep the bypass street passable": at most 46,634 EUR a day (it was 32,946).
  Evros, 24 Feb: two entries now carry a loss; the first is a bridge of road 51 (planned for closed and found
  open: 31,022 EUR; the other way: 7,279 EUR). The other three dates have no entry with a loss, and decision
  031's tie-break orders them. Tsarevo, 5 Sep: "not computed" for the vehicles. The worked example keeps
  every figure; it has one state more and a new sentence. Not changed, and waiting for Ivan: on 19 Feb
  "Reopen the main road" costs more than "Wait", because the cost is measured on the fastest route
  (requirement C3) and that route is longer in kilometres; routing by total cost would end it and would
  change C3 and C8 (`docs/backlog.md`).
- Related files: `ivan/engine/status.py`, `cost.py`, `run.py`; `ivan/tests/`; the four results files;
  `docs/SPEC.md` (P1, C2, O4, section 7); decisions 023, 031, 032.
