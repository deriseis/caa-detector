# CAA detector, first try: MISSED the readiness check. Stopped. Final test never opened

Author: Christopher DeRiseis. Drafted with AI assistance (Claude, Anthropic). 2026-12-24. Local, not published.

Trained once with the locked settings (`PLAN.md`, `LOCK.txt`; all seven files unchanged afterwards). Paused for about 3.5 hours in the middle and resumed in memory; nothing was restarted. `predict.py` was not run, so there is **no score against the four experts**.

## The readiness check (12 people, each unseen by the network that scored them)
| Check | Needed | Got | |
|---|---|---|---|
| CAA over everything else | 0.90 | 0.941 | met |
| CAA over plaques | 0.90 | 0.957 | met |
| CAA over plaques, recoloured like each hospital | 0.85 | 0.944 to 0.959 | met |
| Yes or no on pretend pictures (kappa), original / UC Irvine / UCLA / UC Davis colours | 0.50 each | 0.471 / 0.467 / 0.417 / 0.425 | **missed, all four** |

The first three are averages over people of how often a CAA square outranks another square. They are not "percent right".

## Why it missed (looked at afterwards, teaching pictures only; decides nothing)
Scripts and picture sheets: `after-the-miss/`.
1. **One brain did badly.** NA5001 holds 1,243 of the 2,542 CAA squares in these 12 people. When it was the unseen one, only 2% of its CAA passed the cut-off, against 54% for the other 11. Its stain looks different (brown haze), and its network had to learn without half of the CAA examples.
2. **One cut-off did not suit everyone.** False alarms on pretend pictures ran from 0% to 93% by person. With a cut-off picked for each person the average would be 0.59, but that uses the answers, so it is a ceiling and not a result.
3. **My setup treated doubtful squares as "no CAA".** The expert could also mark "not sure", and some squares held only part of a CAA vessel. Of 66 false alarms, 23 were "not sure", 13 held part of a CAA vessel and 30 were a plain no. None were plaques. This was not in the plan and should have been.
4. **Some of the "no" squares look coated to me** in a sample of 40 false alarms. I am not a pathologist, so this is a question about the labels, not a correction.

## What it does and does not say
- It ranks CAA above plaques well on people it had not seen, in one stain from one hospital.
- It is not shown to give a dependable yes or no for a whole picture. It is not a working tool.
- It says nothing about how it would do on the final test.

## If there is a second try
It is a new try with its own locked plan, and says it is the second. The 200 test pictures are still unopened by the detector. The readiness people have now been seen, so passing that check again is weaker evidence than before. Changes to weigh: leave out or separate the "not sure" and part-vessel squares, deal with NA5001, and get CAA examples from more brains.
