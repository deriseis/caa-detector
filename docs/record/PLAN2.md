# CAA detector, second try. Plan, locked before the colour rehearsal and before the final test

Author: Christopher DeRiseis. Drafted with AI assistance (Claude, Anthropic). 2026-12-24. Local, not published.

**This is the second try.** The first missed its readiness check and stopped (`RESULT.md`). The 200 test pictures have never been run through any version. Their expert marks were counted before the first try (see `PLAN.md`) and have not been opened since.

**Question and claim:** unchanged from `PLAN.md`. A yes or no for a whole picture: is there CAA in it? Nothing about where, how bad, or the disease.

## What changed, and why (all of it learned on teaching pictures)
- **Labels:** squares the expert marked "not sure", and squares holding only part of a CAA vessel, are no longer taught as "no CAA" (4,039 squares left out).
- **Two designs together:** A (ResNet-18, as before) and B (ConvNeXt-Tiny), five networks each, same split by person.
- **Practice exam:** the first try used pretend pictures made of loose squares. One doubtful square could spoil many of them. It is replaced by the authors' real 1,536-pixel pictures, rebuilt from the original slides of 12 people and scanned just as in the final test. **Changing the exam after a miss makes a pass here weaker evidence.** Only the final test counts.
- **Tried and not used:** an open tissue model (Midnight-12k), version 1 in the mix, the second highest square. Everything was compared on the same 12 people, so those numbers are a little flattering.

## The detector (`predict2.py`)
256-pixel squares every 128 pixels. For each of the five splits, the A and B scores of a square are averaged (log-odds) and the picture's score is its highest square. The final score is the **median of the five**, so "yes" means at least three of five splits say yes.

## Step 1: ready? (`ready2.py`, no expert marks of the test opened)
Real practice pictures, each person read only by networks that never saw them, in the original colours and shifted to each test hospital's average colours. People count equally; CAA and clean pictures count equally. "Well marked" = every CAA picture, and clean pictures where the expert marked at least half of the brown spots. For each person, the cut-off comes from the other 11 people.
- **Every colour style, well marked: found minus false alarms at least 0.80.**
- **Every colour style, all clean pictures: at least 0.70.** (Unmarked CAA counts against us here.)
- **The one final cut-off** is the best over all four styles and all 12 people, well marked, set here once.
**If any part misses, stop. The test set stays closed.**

## Step 2: the test, once (`predict2.py`, then `score.py calls2.csv`)
The same four marks and the same `score.py` as the first plan, unchanged. **All four are needed:** 1. agrees with the experts at least as well as the lowest expert (0.63); 2. beats the existing tool, low end of the 90% range above 0; 3. beats "amount of brown" at its best cut-off; 4. mark 1 holds on the 150 UCLA and UC Irvine pictures.
A miss on any mark is a miss. A miss on mark 2 alone means "not shown to be better". **This opens the test set. There is no third try on it.**

## Known limits
- Teaching: one expert, one stain, one hospital. Shifting average colours does not imitate a different antibody.
- About half of the teaching CAA is from one person (NA5001).
- UC Davis supplied both sets; mark 4 covers that.
- Of 220 "false alarms" by version B on practice pictures, only 27 sat on a spot the expert had labelled. In a sample of 30 others most look like coated vessels to me. I am not a pathologist.
- Until someone trained has checked its calls, any pass is an **early result**.
- `LESSONS.md` answers are those in `PLAN.md`, plus: every label column has now been read; "not sure" is handled; the share from one person is stated above.
