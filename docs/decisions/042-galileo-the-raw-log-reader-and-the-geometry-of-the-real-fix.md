# 042. Galileo: a reader for raw receiver logs, and the geometry of the real fix of 28 Nov

- Date and time: 29 Nov 2026, morning (EET); the exact time of Ivan's words is (to be completed). The reader
  was committed at 10:14 (d930930).
- Status: **in progress.** Taken by Ivan. Quoted: "Can we integrate Galileo natively?" and, when a new log
  recorded on his phone was suggested, "I don't have the luxury of doing that log." The reader is committed;
  the geometry of the real fix is not computed yet. Dimitar has not seen it.
- Context: the one measured field report (a footbridge over the Yantra in Gabrovo, 28 Nov 2026) was typed in
  from screenshots of a phone app: 5 Galileo satellites in the fix and a 3.6 m error (declared by the device;
  `ivan/results/gabrovo-hypothetical.json`, `field_reports`, requirement X7). Nothing in the repository read
  what a receiver itself writes.
- Options:
  1. Ask for a new log on the phone and read it. Against: Ivan said he cannot do that today; no log exists.
  2. Write the reader now and test it on made-up logs, and compute the geometry of the real fix from the
     azimuth and elevation of every satellite on the nine screenshots of 28 Nov. For: the real measurement is
     used; the reader is ready for any real log later. Against: the screenshots are typed in by readers, so
     they are a transcription, not a log.
  3. Leave Galileo as one typed report. Against: Ivan asked to integrate it natively.
- Decision: option 2.
  - `ivan/sources/galileo_fix.py` (commit d930930; standard library only) reads two formats: NMEA 0183 text,
    and the text log of Google's GnssLogger app (it reads the column names from the file's own header). Per
    fix it returns: position; the receiver's own error estimate; the satellites used per system; and the
    horizontal dilution of precision (HDOP) of the used satellites with and without the Galileo ones
    (`hdop_all`, `hdop_without_galileo`; single-clock form: a figure for comparing, not the receiver's HDOP and
    not a position error in metres). Anything the log does not state stays unknown (`None`): `interference` in
    both formats, and `galileo_two_frequencies` in NMEA, which does not say on which signal a satellite was
    used. A bad checksum skips the sentence and is counted.
  - Two people worked apart (the reader; format-correct made-up logs with expected values); after two reader
    bugs were fixed with tests they agree on every count, id and figure (commit d930930). The tests run on
    made-up snippets only.
  - The geometry of the real fix: the nine screenshots of the measurement of 28 Nov hold the azimuth and
    elevation of every satellite. They are being transcribed by three readers, then the HDOP with and without
    the Galileo satellites is computed for that fix. **Not finished: no figure is written here or anywhere.**
    (to be completed)
- Reason: Galileo gives the position of a field report and its quality, and nothing else. The only figure that
  only Galileo can explain is how much weaker the satellite geometry would be without it.
- Consequences (what a presenter must say out loud, and what must never be claimed, rule H3 of `docs/SPEC.md`):
  - **Never claim** that a signal was checked as genuine (no "authenticated", no OSNMA), and **never claim** the
    high-accuracy service. Galileo gives no road data and no damage data.
  - Reports replayed from records keep their Galileo fields empty (H3). Only the one measured report carries
    them. It is "Observed; self-declared by the device".
  - The reader has read no real receiver log. Real field layouts from phone chips (which talker ids, whether a
    GSA sentence carries a system id, which Galileo numbering) were not seen. A GN-talker GSA with no system id
    and Galileo numbered 1 to 36 would be counted as GPS (the reader follows the gpsd table, and says so in the
    code).
  - Most phones' NMEA output has no GST sentence, so the error estimate would be `None`; the GnssLogger app
    gives Android's own accuracy figure. The steps to record a log in GnssLogger are from the subagent's
    memory and not checked on a device.
  - The engine does not call the reader yet. Mapping its output onto a record of `records.json` belongs to a
    later step: (to be completed).
  - The geometry for the real fix will rest on a transcription of screenshots and on a simplified HDOP; it is
    Derived, not Observed.
- Related files: `ivan/sources/galileo_fix.py`, `ivan/tests/test_sources_galileo.py`,
  `dimitar/data/recipes/gabrovo-measurement.json`, `docs/SPEC.md` (X7, H3), `docs/stack.md` (Galileo rows).
  Commit d930930. Decisions 028, 041.
