# 012. We work from one specification and one task board, managed by the AI assistant

- Date and time: 28 Nov 2026, 11:20 EET
- Status: accepted (a team member's request and answers in chat on 28 Nov 2026). The teammate has not yet seen it. **Decision 017, point 6, splits the task board in three: `ivan/TASKS.md`, `dimitar/TASKS.md` and `docs/TASKS.md`.**
- Context:
  - By Saturday 11:20 the project had eleven decision records, two plan revisions, three reviews and no code.
  - The team member asked for a way of working that does not get stuck in one place and does not go round in circles, and that does not lose the idea.
  - Both developers are not specialists in space technology or in economics, so decisions and technical proposals must be put simply and without short technical names.
- Options:
  - Go on with plan revision 4 and its steps only.
    - Pro: no new file. Con: the plan mixes rules, steps and history; nothing tracks who does what, and nothing keeps new ideas out of the work in progress.
  - One specification and one task board, kept by one manager.
    - Pro: each requirement has a number and a check; each task names the requirements it serves; open questions and later ideas have a fixed place. Con: two more files, which must stay in step with the decisions.
- Decision:
  1. `docs/SPEC.md` says what the app must do: numbered requirements, each with a check, in plain words. It is the living document.
  2. `docs/TASKS.md` says who does what now: tasks with time boxes, the questions that block them, and a "Later" list for ideas.
  3. Code is written only for a task, and a task is done only when its check passes.
  4. The AI assistant of the team's working folder manages both files. It asks the team about everything that has no concrete answer and does not guess.
  5. Decisions and technical proposals are presented to the team simply, without short technical names.
  6. Who writes the code: the AI assistant writes the code of the tasks that the developer of this working folder takes; the teammate works on the other tasks with the teammate's own assistant; both developers check the results.
- Reason: a numbered requirement with a check ends a discussion when the check passes. A fixed place for questions and for later ideas stops both from interrupting the work.
- Consequences:
  - Easier: to see what is next, what is blocked and why; to give a task to a person or to an assistant.
  - Harder: the two files must be updated after every task; a change of a requirement needs a line in the change log.
  - Plan revision 4 stays as the approved baseline and keeps the timeline. Later changes go into `docs/SPEC.md`.
  - The hk commands stay in use (the team member's instruction of 28 Nov 2026).
  - To check: that the teammate agrees to work from the same two files.
- Related files:
  - `docs/SPEC.md`
  - `docs/TASKS.md`
  - `docs/plan/2026-11-28-plan-revision-4.md`
  - `docs/decisions/011-plan-revision-4-approved.md`
