# 017. Roles by name, two work folders on a new branch, two frozen contracts, and a page in three layers

- Date and time: 28 Nov 2026, 13:05 EET; points 6 and 7 added at 13:15
- Status: accepted by Ivan (instructions in chat, 28 Nov 2026, about 12:55 and 13:10). **Dimitar has not yet seen it. Dimitar's
  yes or no: yes, given by Ivan on Dimitar's behalf in chat on 28 Nov 2026 ("take my word as Dimitar's"); Dimitar has not confirmed it himself.** **The architecture choices made since, with their reasons, are collected in decision 020, part C.**
- Context:
  - Decision 014, point 1, split the work with the words "the teammate" and "the other developer". The two
    working folders use these words for different people, so the point can be read both ways. Read with the
    wording of `docs/SPEC.md` version 1 (question Q1), it gives Dimitar the calculation and Ivan the data and the
    page. Today's instruction is the other way round.
  - No code exists yet, so changing the split costs nothing today.
  - The specification froze one agreement, the results file between the calculation and the page. With the split
    below, the calculation also reads what the data work writes. That second agreement was not written down, and
    no file said where the road shapes for the map come from.
  - Ivan proposed to build in three parts (data, engine, presentation) with the pattern that software
    developers call MVVM (model, view model, view).
  - Ivan asked for parallel work on a new branch with one folder per person, and for one written way of
    working that both assistants can follow. Decision 014, point 4, had put the code on `prototype`, in `src/`
    and `web/`: folders by kind of code, which both people would write into.
- Options for the split:
  - Keep decision 014, point 1, as worded.
    - Pro: no new record. Con: two people may start the same part.
  - Name the people (chosen).
    - Pro: cannot be misread. Con: reverses the likely reading of decision 014; Dimitar must hear it before task T1.
- Options for the structure of the page:
  - One script that reads the results file and draws the screen.
    - Pro: fastest to start. Con: the choice of scenario, date, option and audience gets mixed with the drawing;
      it cannot be tested without a browser; two views of the same results ("decision" and "for residents",
      decision 015) double the mixing.
  - Three layers in plain script files, no framework and no build step (chosen).
    - Pro: the middle layer can be tested from the command line with the example file; the look and the
      behaviour are in different files, so two people do not edit the same file. Con: the screen is redrawn by
      hand after each choice; this is fine for one screen and would not be for many.
  - A framework (for example React or Vue) with a build tool.
    - Pro: redrawing is automatic. Con: setup time, one more dependency to record and license, and a build step
      between the code and a page that must open from disk with the network off (requirement S1).
- Decision:
  1. **Ivan:** the engine (the calculation) and the front-end design (the "Signpost" look: `docs/design/` and
     the stylesheet). **Dimitar:** the data and the front end (the page: its structure and behaviour). This
     replaces decision 014, point 1.
  2. **Two agreements are frozen in task T1,** not one: the scenario folder (data to engine) and the results file
     (engine to page). The shapes for the map go from the data straight to the page in a map file; the engine
     does not read them. After the freeze, fields are only added.
  3. **The page has three layers:** the data as loaded (model), what the screen shows for the current choices
     (view state; developers say "view model"), and the drawing (views). The view state holds no drawing code
     and the views hold no arithmetic. The page still computes nothing (requirement S1): the view state picks,
     formats and scales numbers that the results file already holds.
  4. **The three-layer rule covers the page only.** Data and engine are a one-way chain of steps: each reads
     files and writes files.
  5. **Every file has one owner** (the table in `docs/SPEC.md`, section 4.2). To change a file one does not own,
     ask its owner.
  6. **The code goes on a new branch, `build`, in two work folders: `ivan/` and `dimitar/`.** Each person writes
     only in their own folder and may read everything. The two examples of the agreements are in `contracts/`.
     Each person has a task board in their folder; `docs/TASKS.md` keeps only what both share. This replaces
     decision 014, point 4. Not chosen: folders by kind of code (`src/`, `web/`), because each person has two
     jobs and the split by file inside one folder is easy to break.
  7. **One way of working for both,** in `docs/SPEC.md`, section 8: the five steps of the team guide; work cut
     into slices of size S or M; a plan without code for size M; one graded review per size M slice. Ivan's
     assistant follows its written methods, Dimitar's the guide's commands; both leave the same files.
- Reason: the engine now stands between two parts built by the other person, so both of its edges must be fixed
  before anyone codes. Three plain layers give the test and the file ownership without a new dependency.
- Consequences:
  - Easier: each person can start after T1 without waiting; the engine is tested without the page and the page
    without the engine.
  - Harder: T1 must produce two examples; one small tool copies the results and the map file into the page's
    folder as script files, because a browser does not let a page opened from disk read data files (known
    behaviour of Chrome; to check in the first ten minutes of task T5a).
  - Dimitar's column of tasks is the longer one (section "Load" of `docs/TASKS.md`).
  - The page links the stylesheet in the other person's folder by a path inside the repository, so the
    repository must be copied as a whole. Folders named after people may be renamed after the weekend.
  - `prototype` keeps the documents up to this record; `build` starts from it.
  - To check: Dimitar's yes; that the page opens from disk in the browser used for the demo.
- Related files:
  - `docs/SPEC.md` (version 3, sections 4, 6 and 8), `docs/TASKS.md`, `ivan/TASKS.md`, `dimitar/TASKS.md`, `contracts/README.md`
  - `howto/kak-rabotim-na-hakatona.qmd`, `howto/commands/`
  - `docs/decisions/014-final-idea.md`, `015-three-audiences-two-ways-to-pay.md`, `010-interface-design-system.md`
  - `docs/spec/2026-11-28-final-idea.md`, `docs/spec/2026-11-28-interface-concept.md`, `docs/design/DESIGN.md`
