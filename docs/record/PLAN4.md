# CAA detector, version 3: the final exam. Plan, locked before any exam square is scored

Author: Christopher DeRiseis. Drafted with AI assistance (Claude, Anthropic). 2026-12-24. Local, not published.

**One try. If it misses, the detector work ends. There is no version 4 (Chris, 2026-12-24).**

**Question and claim.** For one 256-pixel square centred on a stained spot: is there CAA in it? The claim is only that the detector answers this about as well as a trained expert, at two hospitals it has never learned from. Nothing about severity, the whole brain, or patients.

## The exam
20,099 squares from 29 slides (Wong 2022, phase one, osf.io/xh2jd, public). Five trained experts each marked every square on their own. Used exactly as the authors released them, colour-evened by the authors, the way the experts saw them. A square counts as CAA for an expert by the authors' own final rule (more than 0.99 of a CAA box inside it).
- **Main part: University of Pittsburgh (6,120 squares, 11 slides, NAB228 stain, red) and UT Southwestern (7,750 squares, 7 slides, 6E10 stain, red).** Neither hospital taught the detector anything.
- UC Davis (6,229 squares) is reported but decides nothing: the first teaching set came from there and people may be shared.
- Counted before locking, from the marks only: 234 squares in the main part are CAA to three or more experts, 13,547 to none. They come from 12 slides; four slides hold 181 of them. The experts agree with each other 0.694 to 0.835.
- The 659 bigger pictures saved earlier are not used: they were only partly marked, and come from the same study.

## The detector
Version 3 (`v3/PLAN3.md`): version 2's ten networks, taught further on the 200 used pictures, nobody held back. For a square: the two designs' scores averaged, then the middle of the five splits. **One cut-off, set in `exam4/cut.json` from the first hospital's people only,** each read by networks that never saw them. **It is 0.0.** With everyone in, the best was -1.3, but that was pulled down by one person (5001) who has nearly half of that hospital's CAA and is known to look different. Without them the best is 0.0 (0.865 agreement, 0.831 at -1.3). Settled before the exam was opened (`exam4/cut_people.log`).

**One shade of brown.** Texas uses a bright red stain and Pittsburgh a dark red-brown one. Before anything is scored, every picture from every hospital goes through one fixed rule (`exam4/tint.py`) that gives warm stains the same brown hue and leaves the blue cells alone. Chosen after looking at squares **nobody marked** (no marked square in the same big picture), and tested on the first hospital only (`exam4/tint_check.log`): ranking unchanged at 0.984; on squares turned red it found 86.5% instead of 84.0%. "Amount of brown" is measured after the same rule, so mark 4 is fair.

## Marks. All four are needed (`exam4/score4.py`, main part only)
1. **Agrees like an expert:** average agreement (kappa) with the five experts is at least that of the lowest expert with the other four (0.694).
2. **Holds at each new hospital:** at Pittsburgh and at UT Southwestern separately, no more than 0.10 below that hospital's lowest expert.
3. **Useful in practice:** finds at least 80% of the squares three or more experts call CAA, and at least half of the squares it flags are called CAA by two or more experts.
4. **Beats a simple measure:** more agreement than "amount of brown" at its best possible cut-off.
The published 2023 tool cannot be compared here: it was taught on these slides.

## Checked before locking
- Made-up callers (`exam4/check4.py`): the majority passes, copies of four of the five experts pass, one misses 3 because that expert marks little CAA. Guessers fail. A perfect caller with 1% extra false alarms fails.
- Zoom at each hospital, measured on squares nobody marked (`exam4/zoom4.log`).
- That nothing learned earlier was lost (`v3/train3_final.log`).

## Known limits
- 18 slides, and most CAA from a few of them. The range will be wide.
- CAA is rare here (under 2%), so a few false alarms cost a lot. That is also true in real use.
- The detector learned from brown stains; these are red. The brown rule helps with hue only, not with what a different antibody picks up.
- One of the five experts also marked the 200 teaching pictures.
- Squares are centred on stained spots found by the authors' computer. CAA it skipped is not in the exam.
- Even a pass is an **early result** until someone trained has checked its calls.

## LESSONS.md, answered
1. Taught squares were looked at; two faults found and fixed. 2. The question to the experts and to the detector is the same. 3. Plaques are marked as their own answer, so false alarms on plaques can be counted. 4. It ranks CAA well on people never seen. 5. Counted above. 6. One 22 GB file, listed first. 7. New hospitals, so this exam is the check. 8, 9. False alarms and misses will be looked at whatever the result. 10. Said above. 11. Said above. 12. Said above. Also from the last miss: zoom checked first, every storage place checked, "not sure" handled by the authors' rule.
