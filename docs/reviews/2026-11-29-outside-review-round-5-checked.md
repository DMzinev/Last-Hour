# The outside review, round 5, checked against the files (29 Nov 2026, 10:20)

- **Why:** Dimitar's word: "see what gpenchev has pushed to review-comments".
- **What was pushed:** one commit on the branch `review-comments`, `d432cab` (29 Nov, 09:22): one new file, `comments/2026-11-29-review-round-5.md` (45 lines, in Bulgarian). It reviews `build` at `ce488af`, the state of 02:05, so it has not seen the work of this morning (`build` is `9967821` since 10:14). No code and no file of the product is changed by it.
- **How:** the file was read in the scratch clone; two of its points were checked with a command. Nothing was changed.

## 1. What it says

- Mark: 8.5 of 10, the same as in its round 4.
- Checked by the reviewer: 96 of 96 page tests; 254 Python tests pass and 3 are skipped; the page drawn in a browser without a window (Evros 24 Feb, Gabrovo) with no error; `ivan/` unchanged; the four Evros figures the same.
- Not checked by the reviewer, in his own words: the page as a person sees it, layout A, the motion, the print view.
- It names as new and good: the audit of the numbers, "What this number rests on", "Check first" with the sections that change a number first, Latin letters, the road map, the motion, layout A, the fix in `people.py`.

## 2. Its six weaknesses, each against the state at 10:20

| # | The reviewer's point | State now |
|---|---|---|
| 1 | "At most 46,634" stands beside "low to high: at most 39,730 to 57,900": a figure cannot be "at most X" with a range above X. Only the engine can change it | **Still open, Ivan's.** It is point 2 of section 6 of the audit of the numbers and was told to Ivan on 28 Nov. Not repeated in point 16 of the message to him |
| 2 | On 24 Feb the first of the four rows of "Check first" that change a number is headed "Unnamed road section 1306748047-1306748830-0" | **True, and it is the data:** the piece has no name and no road number in OpenStreetMap (checked in `network.json`: name none, number none, type tertiary, a bridge, 127.2 m). The page could say what it does know ("an unnamed bridge on a tertiary road"); not done |
| 3 | The first screen has no line with "the answer" (the best option); his suggested page has one | **Left as it is, on purpose:** the audit warns against calling an option "best" (every figure is an upper case, and on 19 Feb the option that reopens the road costs more than waiting because routes are searched by time). The reviewer himself says the line needs a "worst case" wording first |
| 4 | Gabrovo and Tsarevo show no cost; a task for traffic on roads without a count is needed | **Still so.** No traffic count exists there, and decision 024 leaves an unknown value empty |
| 5 | No jury material: a deck, a two-page summary, a demo script, a video | **Done this morning, except the video:** `docs/presentation/` (the deck of five slides with its PDF, the plan with the demonstration step by step, the summary for the upload), in `build` since 10:14 |
| 6a | The Evros results file is 19.24 MB against a limit of 20 MB | True (18.9 MB by the other way of counting). A fresh run would be over 20 million bytes: finding 7 of the left-out list of the code review |
| 6b | The query servers of OpenStreetMap do not answer: no river, forest or lake | **They answered on 29 Nov at 09:50** (at the third try): rivers, lakes and woods of the Evros area are on disk, used for the slide maps only. The page still draws none of them |
| 6c | Commit `88c00c0` in the history of `build` is said to hold a path of Dimitar's computer, "but I did not find it with `git show`: to confirm with Dimitar" | **It is there:** `git show 88c00c0` has six added lines with the path, all in `docs/reviews/2026-11-29-where-the-data-come-from.md`. The file is clean at the head of `build` (0 lines). Taking it out of the history needs a forced push: Dimitar's decision, before the repository is public |
| 6d | Nobody has opened the page from disk as a person | **Still so for a person.** A tool did: on 29 Nov the page was opened from disk in Edge without a window at 1,600 by 900 and drew layout A with no error (the pictures of the deck) |

## 3. What follows

- Nothing in the review asks for a change that is not already known.
- Two things it adds to what we knew: the heading of an unnamed section in "Check first" (row 2), and a second pair of eyes that could not find the local path in `88c00c0` (row 6c: it is there).
- The reviewer's own advice: his suggested page (`web-suggested/`) is mostly overtaken; what is left to bring over is the "answer" line after a new wording, and his Latin letters where ours do not cover a name.
