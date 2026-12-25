# CAA detector, version 3: PASSED its final exam, all 4 marks (early result)

Author: Christopher DeRiseis. Drafted with AI assistance (Claude, Anthropic). 2026-12-24. Local, not published. Plan: `PLAN4.md`, locked first (`LOCK4.txt`, 28 files checked). Exam run once. Numbers: `exam4/result4.json`; rechecked with separate code (`exam4/after/recheck.log`).

**Early result.** No trained person has checked its calls. It is for research on donated tissue, not for diagnosis.

## The exam
13,870 small squares from 18 slides at two hospitals the detector never learned from: Pittsburgh (11 slides) and UT Southwestern, Texas (7). Five experts marked every square on their own (Wong 2022, public). The stains are red; it learned on brown.

| Mark | Needed | Got | |
|---|---|---|---|
| 1. Agrees with the experts like an expert | 0.694 | **0.738** | met |
| 2. Holds at each new hospital | Pittsburgh 0.580, Texas 0.628 | **0.737 and 0.733** | met |
| 3. Useful: finds 80% of clear CAA, half its flags right | 80%, 50% | **87% (203 of 234), 74%** | met |
| 4. Beats "amount of brown" at its best | above 0.123 | **0.738** | met |

- Ranking of clear yes over clear no: 0.998.
- Flags on squares no expert called CAA: 56 of 13,547. In 38 of the 56, at least one expert had marked part of a CAA vessel inside the square.
- UC Davis, reported only: 0.696 (experts 0.47 to 0.73), found 61 of 68.

## Say this honestly
- **It is as good as the lowest of the five experts, not the best.** The five score 0.69, 0.81, 0.83, 0.83 and 0.84. It comes fifth of six at both hospitals.
- **The margin is not certain.** By resampling slides, the gap over the lowest expert is 0.04, 95% range -0.01 to 0.11.
- Most of the CAA comes from four slides.
- It answers one question: is there CAA in this small square? Squares were already centred on stained spots.
- It missed 31 of 234 clear ones: many are thin or small coated vessels, or vessels beside big plaques. 12 of the 31 are from one Texas slide.
- It cannot be compared with the published 2023 tool here, because that tool was taught on these slides. On the earlier 200 pictures version 2 did better than it (`RESULT2.md`).
- Version 2 officially missed its own test, and version 1 its readiness check. Those results stand and belong in any write-up.

## What changed between the miss and the pass
The zoom of each hospital's pictures is now matched; it was taught on three more hospitals, look-alikes included; loose labels were cleaned; and all warm stains are turned one shade of brown first. The exam is also a different kind (single squares, not whole pictures), so 0.617 and 0.738 are **not** on the same scale.

## What may be said
"A detector taught on public labels agreed with five experts as well as the lowest-agreeing expert did, on 13,870 squares from two hospitals it had never seen."
