# CAA detector, version 3: practice plan. Written before any version 3 training

Author: Christopher DeRiseis. Drafted with AI assistance (Claude, Anthropic). 2026-12-24. Local, not published.

**This is practice, not a study.** It uses the 200 pictures that were the final test of version 2. That test is over and its result (a miss) does not change. **Nothing here can be called a pass.** A pass needs a new exam nobody has used, with its own locked plan.

## What was found first
The paper says UC Irvine's pictures are 0.274 microns per pixel and the other two hospitals' are 0.5. Our own check agrees they are closer in: round blue cell nuclei are about 14 pixels wide there, against about 10 elsewhere. Version 2 read them all as if they were the same. This was a miss of ours: the paper was not read for scale before the test. Chosen after seeing the answers, so any gain from fixing it is flattering.

## What is taught
Version 2's networks (A and B) carry on learning. Half of each lesson is the first hospital's squares (as before), half is squares from the 200 pictures: a third with CAA, a third clean squares that tempted version 2 (the rings), a third any clean square. "CAA" is taught as the share of the four experts who boxed it. Clean means no expert's CAA box touches the square. Squares in between are left out.

## How practice is marked (each picture read only by networks that never saw that person)
1. **People held back:** five groups, balanced over the hospitals. Can it learn the ring look-alike?
2. **A whole hospital held back.** What happens at a hospital it has never seen? This is the closest thing to a new exam.
Three of the five network splits, A and B averaged, middle of three. Compared with version 2 done the same way, with and without the zoom fix. The cut-off stays at version 2's 0.4745; a cut-off chosen without the held-back people is shown too.

## Decided now
Version 3 is worth taking to a new exam only if all three hold, against version 2 **with the zoom fixed**:
- people held back: average agreement with the experts is higher, and it still finds at least 70 of the 72 clear CAA pictures;
- UC Irvine false alarms do not go up;
- a whole hospital held back: agreement does not drop by more than 0.03.
If not, version 2 with the zoom fix is the one to keep. **One training recipe. No picking the best of many.**

## Answers to LESSONS.md
1. Look first: false alarms looked at (`after-the-test/false-alarms.png`). Random taught squares of each kind to be looked at before results are used.
2. Exact question: is there CAA in this picture? The experts boxed exactly that.
3. Look-alikes: plaques, plaque beside a vessel, round brown rings, brown background. Rings are taught as "clean" only where no expert boxed CAA.
4. Prove it can see: version 2 ranks clear yes over clear no at 0.987.
5. Count: 49 people; UC Irvine only 9 people and 17 clear "no" pictures. **Too few to settle the ring problem.**
6, 7. No new download. New tissue needs a new exam.
8, 9. The false alarms get looked at again, not only counted.
10. Nobody with the training has checked any calls.
11. The published tool is the comparison on record (0.458).
12. Everything here is an **early, practice** result.

## The possible new exam (added 2026-12-24, from file names only; no picture or mark opened)
659 pictures saved sealed in `D:\Research Data\CAA Tissue Explorer\caa-detector\exam3-SEALED\` with a checksum each (`v3/fetch_exam.py`). Pittsburgh 241 pictures, 11 slides. UT Southwestern 206 pictures, 7 slides. UC Davis 212 pictures, 11 slides.
Known before: 256 CAA boxes in 135 of the pictures, counted from the public labels in an earlier session.
- UC Davis people: none of the 11 numbers is among the 43 Tang people. The 200 used pictures use other codes for UC Davis, so overlap with those cannot be ruled out. Pittsburgh and UT Southwestern (447 pictures, 18 slides) are the clean part and should carry the main mark.
- Zoom fix alone, version 2, UC Irvine, no new teaching: false alarms 13 to 7 of 17, found 11 of 11, agreement 0.11 to 0.28. Seen after the answers, so not a pass of anything.
- To settle before the exam plan is locked: the scale of each hospital's pictures (paper), and the red stains.

## Settled before the real run, from looking at `taught-squares.png` (no scores used)
- CAA squares need at least 0.4% brown (2% was tried first and threw out small coated vessels). Some experts' boxes are loose and gave nearly blank "CAA" squares.
- "Tempting" clean squares are now mostly ones version 2 leaned towards calling CAA. Before, most were plain tissue.
- Seen and left as it is: at least one "clean" square shows vessels that look coated to me but that no expert boxed.
- 300 steps per network, three splits, 8 held-back sets, 48 networks. One run.
