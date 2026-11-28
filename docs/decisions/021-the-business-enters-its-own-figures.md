# 021. The final model, and a business that enters its own figures

- Date and time: 28 Nov 2026, evening
- Status: accepted. Ivan, in chat on 28 Nov 2026: "What about making it so that the business itself puts the
  necessary data, for a verifiable output of the indirect costs? Define it, add to spec, we begin
  development." The definition and the wording are the reviewer's (an AI assistant); **Ivan has not yet read
  each point and Dimitar has not seen it.** It narrows gap 4 of decision 020 and makes one exception to its
  architecture choice 18 ("the page computes nothing").
- Later the same evening: the note `docs/spec/2026-11-28-verifiable-indirect-cost-system.md` compares the original
  idea with the day's evidence and adds three requirements around the calculator: the level of verification of
  each figure (B5), an evidence file (B6) and an event ledger (B7, if time). "Its own figure per day" is now its
  gross profit per day, as in the insurers' worksheet.
- Context:
  - Decision 020 left the loss of a single business as a named gap: no open data say where companies are,
    what they produce and how long they stop. A mentor's hint pointed at financial statements.
  - Decision 015 already names companies as an audience: "what does this closure cost my routes?".
  - A business has exactly the figures we lack, in its own books.
- Options:
  - Estimate businesses from regional averages only.
    - Pro: nothing to build. Con: an average is not a business; the mentor's point stays open.
  - Train a model on company data.
    - Pro: one day, with data. Con: no such data exist openly (decision 020).
  - Let the business type in its own figures; we add only the detour and the days with no road (chosen).
    - Pro: every input can be checked against the business's own records, and every output is a product of
      two visible numbers. Con: the page must do this one piece of arithmetic; we cannot check what is typed.
- Decision:
  1. **The model is final: no machine learning and no trip estimate between places.** A cost is either counted
     traffic × our detour (the public figure, decision 019) or a business's own figures × our detour (its own
     figure, this record).
  2. **A business enters:** the place where it is; its own vehicle trips per day and the corridor they use;
     its own figure per day (revenue or value added, from its books); optionally its days of stock and its own
     cost per vehicle-hour and per km.
  3. **The app answers, for a chosen option:**
     - the **detour cost of its own trips**: for every day with a route, trips × extra hours × cost per
       vehicle-hour, plus trips × extra km × cost per km;
     - the **days its place has no road**, the **days at risk** (those days minus its days of stock, never
       below zero) and the **amount at risk** (days at risk × its own figure per day).
  4. **No double counting:** on a day with no road its trips are not priced, because they do not run.
  5. **A fifth label, Declared:** a figure typed by the user from their own records. Every result line shows
     its two factors and their labels: "your figure" and "our detour".
  6. **Nothing typed leaves the page:** no request is sent and nothing is kept after the page is closed.
  7. **One exception to "the page computes nothing":** this calculator. It is one function without side
     effects, written and tested by the owner of the engine (`ivan/calc/business.js`), so every sum still has
     one owner. The form around it belongs to the page.
  8. **Priority: Should.** It is cut after the closures export and the "For residents" view, not before.
- Reason: it turns the part we could not compute into the part that is easiest to verify, with the business's
  own numbers, and it needs no data that nobody has.
- Consequences:
  - Easier: the pitch has an answer to "what about businesses?"; a company gets a figure it can hand to its
    insurer or keep with its records.
  - Harder: one more form on the screen (task T5d must draw it); one more script the page loads.
  - The amount at risk is the business's own figure times days. It is what is at stake, not a proven loss.
  - A business that enters nothing gets no estimate. That part of the gap stays named (requirement H6).
- Related files:
  - `docs/SPEC.md` (version 7, section 3.9), `ivan/calc/business.js`, `ivan/tests/business.test.js`
  - `docs/decisions/015-three-audiences-two-ways-to-pay.md`, `019-traffic-per-road-and-five-points-of-verification.md`, `020-scope-architecture-and-what-is-new.md`
