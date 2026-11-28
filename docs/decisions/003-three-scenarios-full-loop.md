# 003. Three scenarios, each with the full loop

- Date and time: 27 Nov 2026, evening
- Status: accepted (confirmed in chat by a team member on 27 Nov 2026). The teammate's plan review (`docs/reviews/2026-11-27-plan-review-and-model-proposal.md`, section 6) proposes "one engine, three modes" instead of the full loop everywhere; decision 009 makes that review the base plan, but the modes were not decided one by one. It replaces the "no modelled scenarios" part of `002-real-past-event-only.md`. **Decision 011 (28 Nov 2026) cancels the 2-hour Sentinel-1 time box for Tsarevo and puts one options table in all three scenarios;** the three scenarios and the cut rule stay. **Decision 014, point 7 (28 Nov 2026), takes the cut early: Tsarevo and Gabrovo are light from the start; it waits for Dimitar's yes. The light version has no hospital access (decision 009). The optional own Sentinel-1 map for Evros is not built (plan revision 4, approved by decision 011).**
- Context:
  - Decision 002 kept only one real past event (EMSR868, Evros) and dropped Tsarevo and Gabrovo.
  - The team wants three scenarios that tell one story: a past event in Bulgaria, a recent event across the border, and a "what if" for the host city.
- Options:
  - Evros only (decision 002 as it was).
    - Pro: least work.
    - Con: no Bulgarian case, no local link to the Gabrovo hub.
  - Three scenarios: Evros with the full loop, Tsarevo and Gabrovo light.
    - Pro: the story is complete for less work.
    - Con: two scenarios show only part of the method.
  - Three scenarios, each with the full loop.
    - Pro: the method is shown the same way three times.
    - Con: about 4-6 h more work (Assumed).
- Decision: three scenarios, each with the full loop (satellite or source flags → check first → field report → recompute → compare options).
  1. **E1. Evros / Maritsa, Greece, Feb 2026** (CEMS EMSR868, AOI Orestiada). Real.
     - Flood input: the CEMS delineations from 19 to 26 Feb 2026 (Observed).
     - Optional own Sentinel-1 map, pairs 7/19 Feb and 12/24 Feb 2026 (see decision 006).
  2. **T1. Tsarevo, Bulgaria, Sep 2023**. Real. The flood date, 5 Sep 2023, is to verify against official sources.
     - CEMS EMSR693 produced no flood delineation.
     - Flood input, first try: our own Sentinel-1 change-detection map.
       - "Before" scene: 28 Aug 2023, 16:08 UTC.
       - "After" scene: 9 Sep 2023, 16:08 UTC.
       - Both are Sentinel-1A, relative orbit 131, ascending, IW. Checked in the CDSE STAC catalogue on 27 Nov 2026.
       - **Time box: 2 hours.**
     - The 9 Sep scene is about 4 days after the flash flood, so the water has probably drained. If the map does not show the flood:
       - "probable cut" = river crossings in the affected area, from OSM (Derived);
       - confirmations = the real closures reported by the Road Infrastructure Agency (API), the municipality and the media (Observed, each with a source), replayed as field reports.
     - An empty satellite map is kept as a finding for the pitch: the satellite alone was not enough here.
  3. **G1. Gabrovo, hypothetical**. Modelled.
     - Flood input: the JRC European river flood hazard map, 100-year return period, downloaded again from the public source.
     - The team gave no preference, so this is the default.
     - Always labelled Modelled and shown as "hypothetical scenario".
- Cut rule: if we are behind at the Saturday 15:00 checkpoint, T1 and G1 become light: map, hospital access and one option comparison, without the field check and the Galileo report. All three scenarios stay in the demo.
- Reason: the three scenarios show why the tool is needed (Tsarevo), how it works on real satellite data (Evros), and what comes next for the host city (Gabrovo).
- Consequences:
  - The code must be scenario-agnostic from the start. A scenario is data only: network, flood input, settlements, hospitals, field reports.
  - Track A (data) grows by about 3-5 h (Assumed). The Tsarevo closure records are research work and can be done by a non-coder.
  - In T1 and G1 the field reports are a replay. In T1 they come from real sources; in G1 they are simulated. Each is labelled so.
  - To check:
    - the Tsarevo flood date and the sources of the closures;
    - the JRC map version and resolution for the narrow Yantra valley.
- Related files:
  - `docs/decisions/002-real-past-event-only.md`
  - `docs/plan/2026-11-27-approved-plan.md` (revision 3)
  - `docs/log/2026-11-27-session-log.md`
