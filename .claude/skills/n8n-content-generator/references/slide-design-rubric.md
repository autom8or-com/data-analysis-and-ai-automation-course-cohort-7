# Slide design rubric (from the instructor's Week 1 feedback)

`qa.py` catches layout defects. It cannot catch these; review every screenshot against them before
calling a deck done. Each rule records a correction the instructor actually made.

## 1. Tokens: actuarial-naija, always
Indigo `#2e3a67` anchors, emerald `#008751` signals, sky carries data, gold is rationed; Aperture for
headlines (single weight, never bold), Manrope for text, Space Mono for figures and kickers. The deck
engine (`deck.py`) and drawing kit (`draw.py`) already carry these — never hard-code another palette.
Leaf green and gold are fills only, never text or thin strokes (contrast).
*Correction: "the actuarial naija design skill was supposed to be the design token used."*

## 2. Meaningful diagrams, not boxes in a row
Every figure must show something the n8n canvas screenshot doesn't:
who talks to whom and in what order (sequence), where a secret lives (trust zones), how tables relate
(ER), how many items exist at each step (item counts), what the real data looks like (bullet / ranked
bars from `data.py`), what happens on each branch for two scenarios, what a bug does to real rows.
If a diagram only redraws the node chain, replace it.
*Correction: "You were also too lazy in your approach. Use meaningful diagrams."*

## 3. The reference-deck anatomy
One large figure per slide, a takeaway column (callout + numbered steps that match the figure's pins
or arrows), a legend strip, and a source line. No half-empty frames, no slide that is only bullets.

## 4. Numbers are sourced
Every figure is computed from the workbook at build time and the source line says where it came from.
State the number that matters in the headline ("3 of 10 products…"), then show it.

## 5. One idea per slide, sentence case, plain words
Headline ≤ 2 lines. Lede one or two sentences. Steps start with a verb. Nigerian context is natural
(₦, Lagos zones), not decoration.

## 6. Each session's deck covers, in order
cover → the business problem → key concepts → flow logic of the demo → expected results →
the exercise (with its trap) → error handling → tips/practice or homework.

## 7. Name the file to import, on the slide where students use it
Every workflow file the app offers for a session (each demo in `lecture-materials/workflows/` and each
starter in `exercises/`) is named on the slide where students first open it: the first step reads
"Import `wNN-day-….json`", or, on a full-width slide with no step list, the lede starts with it.
Solution files are never named on a slide. `qa.py` fails a deck that breaks either half of this rule.
*Correction: Week 1 Thursday named none of its files, so students wouldn't know which download to use.*

## 8. Readable on every screen, and true to the picture
Students open the decks on phones; the class sees them on a projector. `qa.py` measures most of this
(phone layout, contrast, lines through labels, legends, empty panels, button text, frame size). Look for
what it cannot judge:
- the phone screenshots read in order, and a wide diagram still makes sense when panned sideways;
- a legend's words describe its mark, not only its colour;
- the text names a column or box by its real title ("the How to kill it column"), never by position, and
  that title is really on the slide;
- tile titles, table headers and node names in one figure share one capitalisation style;
- look at the live site and the local app before changing how a page looks, not only after.
*Correction: "examine the slides in your browser and fix all possible ui and errors: mobile, pc screen etc."*
