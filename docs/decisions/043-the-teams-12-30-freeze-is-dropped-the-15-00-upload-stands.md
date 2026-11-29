# 043. The team's 12:30 code freeze is dropped; the organisers' 15:00 upload stands

- Date and time: 29 Nov 2026, morning (EET); the exact time of Ivan's words is (to be completed)
- Status: taken by Ivan. Quoted: "Forget about the 12:30". Dimitar has not seen it.
- Context: the team's own plan (the project guide, "Checkpoints") puts a freeze at Sunday 12:30: no new
  features, only fixes, docs and presentation, then rehearsal, video and upload until 15:00. The organisers'
  deadline is upload at 15:00 (the guide says 15:00 to 15:30 with a check until 16:00; the presentation
  document says submission by 15:00; the earlier is used until confirmed, `CLAUDE.md` section 1).
- Options:
  1. Keep the freeze at 12:30. For: time to rehearse and record the video. Against: Gabrovo has no water, the
     engine does not read Copernicus products natively, Galileo is one typed report.
  2. **Drop the team's freeze, keep the 15:00 upload** (Ivan's choice). For: more of today's work reaches the
     jury. Against: less time for the rehearsal, the recorded backup of the demo and the check that the upload
     opens; a late feature is a risk.
- Decision: option 2. A tag **`fallback-before-elevation`** marks the last commit tested before the elevation
  work: 5975725 ("Engine sentences in plain words; the calculator laid out anew; a mark", 08:33). Two commits
  of the page and engine lie between it and the elevation work (7c7c51c at 09:02, 725eefe at 09:12), so going
  back to the tag drops those two as well: (to be completed) whether that is wanted. Nothing is pushed to the
  remote.
- Reason: Ivan wants the water of Gabrovo and the native Copernicus and Galileo use in what is shown. The tag
  makes the drop cheap: the earlier state is one checkout away.
- Consequences:
  - Anything built after the tag is not covered by the review of the night (`docs/reviews/2026-11-29-review-of-both-sides.md`
    looked at the page before Dimitar's 21 commits). It has been checked by tests and by subagents, and not by
    a person with the page open, except where the log says Chrome.
  - What is already clear and must be said on the day: the elevation what-if is not validated (decision 040);
    GFM is not an input of any committed result (decision 041); the Galileo geometry for the real fix has no
    figure yet (decision 042); the Gabrovo folder with water is not installed (decision 039). If any of these
    is still open at the upload, the pitch says so.
  - The rehearsal with a timer, the recorded backup of the demo and a check that the uploaded files open are
    still required by the project guide (`CLAUDE.md`, sections 2 and 9); they are not dropped with the freeze.
    Who does them, and when: (to be completed).
  - The upload is at 15:00. If the organisers' time is later than the one used, the earlier stands until
    confirmed (open questions of `CLAUDE.md` section 1).
- Related files: git tag `fallback-before-elevation`; commits 5975725, 7c7c51c, 725eefe, 63759f1;
  `docs/log/2026-11-29-ivan.md`; `CLAUDE.md` (section 2, checkpoints). Decisions 039 to 042.
