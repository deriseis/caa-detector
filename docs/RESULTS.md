# Results, misses included

Three versions were made. The first two missed their tests. The third passed its exam. Each plan was written and locked before its test; plans and results are in [record/](record/).

**This is an early result.** No pathologist has reviewed the detector's answers.

"Agreement" below is Cohen's kappa: 0 is no better than chance and 1 is perfect. It is worked out against each expert in turn and averaged: for the detector against all the experts, for an expert against the others. The bar is the expert who agreed least with the others.

## The final exam (version 3, this release)

Squares from Wong 2022: 13,870 from 18 slides at two hospitals the detector never learned from. Five experts marked every square on their own. It learned on brown stains; these are red. Run once.

| | Both | Pittsburgh | UT Southwestern |
|---|---|---|---|
| Squares (slides) | 13,870 (18) | 6,120 (11) | 7,750 (7) |
| Lowest expert | 0.694 | 0.680 | 0.728 |
| **Detector** | **0.738** | **0.737** | **0.733** |
| Highest expert | 0.835 | 0.831 | 0.847 |
| Clear CAA found | 203 of 234 | 156 of 174 | 47 of 60 |
| Flags that were right | 74% | 72% | 81% |
| Squares no expert called CAA that it flagged | 56 of 13,547 | 46 of 5,887 | 10 of 7,660 |

Clear CAA means three or more of the five experts said CAA. A flag counts as right when two or more did. The last row uses squares where none did.

UC Davis squares were scored too but did not count, because the detector was partly taught there: 0.696, against 0.472 to 0.728 for the experts.

The four marks, all needed: agree at least as well as the lowest expert; come no more than 0.10 below the lowest expert at each new hospital (it was above at both); find 80% of clear CAA with at least half of all flags right; beat simply measuring the amount of stain (which scored 0.123 with its best possible cut-off).

### Read this before quoting it

- It ranks **fifth of six** at both hospitals: above the lowest expert, below the other four.
- That lowest expert marked the least CAA (147 squares; the others 227 to 279). The detector flagged 288, more than any expert. So it does not see things the way that expert does; it leans the other way.
- At UT Southwestern it led the lowest expert by only 0.005, and it found 47 of 60 clear squares (78%). The 80% mark was set for both hospitals together.
- The margin is uncertain. Resampling slides, the gap over the lowest expert is 0.04, 95% range -0.01 to 0.11.
- Clear CAA is on only 12 of the 18 slides, and four of them hold 181 of the 234 squares.
- The squares were already centred on stained spots, which is easier than searching a whole slide.
- One of the five experts also marked some of the pictures it was taught on.
- In 38 of the 56 flags no expert called CAA, at least one expert had marked part of a CAA vessel in the square.
- The 31 misses are mostly thin or small vessels, or vessels beside plaques. 12 are from one slide.
- It has not been compared with the published 2023 tool on this exam, because that tool was taught on these slides.

## Larger pictures: practice only

For anything bigger than one square, the tool checks overlapping squares and goes by the highest score. This was scored on the 200 pictures of Wong 2023, using copies of the networks that had never seen the person being marked. Those pictures had been used before, so this is practice and not an exam.

| 200 pictures, 49 people, four experts (bar 0.634) | Agreement | Clear CAA found | False alarms on clear "no" |
|---|---|---|---|
| Published 2023 tool | 0.458 | 60 of 72 | 20 of 91 |
| Version 2, as tested | 0.617 | 72 of 72 | 13 of 91 |
| Version 2, zoom corrected | 0.669 | 71 of 72 | 7 of 91 |
| Version 3, person never seen | 0.726 | 71 of 72 | 2 of 91 |
| Version 3, whole hospital never seen | 0.700 | 71 of 72 | 4 of 91 |
| **The packaged tool's own method**, person never seen | **0.712** | 70 of 72 | 2 of 91 |

The version 2 and 3 rows were scored before the packaged tool existed, in a slightly different way: without the brown rule, and taking each pair of networks' highest square first and then the middle one. The last row is the tool's own method. All the held-back scores use three pairs of networks, where the release has five.

**These pictures were all 1536 pixels wide.** One flagged square makes a whole picture "CAA", so on anything bigger false alarms become more likely.

With 200 pictures these scores are uncertain. Version 2's real-test score had a 95% range of 0.44 to 0.82. Scored the same way, version 3's lead over version 2 with the zoom corrected was about 0.06, 90% range 0.01 to 0.10.

With cut-offs chosen on other people, versions 2 and 3 come out about level (0.706 and 0.705), so part of version 3's gain over version 2 is in where the cut-off sits. UC Irvine stays the hardest hospital, for the detector (0.45) and for the experts, who agreed with each other least there (0.28 to 0.50).

These scores and the exam's are **not on the same scale**. One is whole pictures and four experts, the other single squares and five.

## The two misses

- **Version 1** missed its readiness check. It ranked CAA above plaques well, but its yes or no on pretend pictures scored 0.42 to 0.47 and needed 0.50. The real test was not opened.
- **Version 2** missed 2 of 4 marks: 0.617 where 0.634 was needed, and 0.544 where 0.585 was needed on two hospitals alone. It did beat the published tool. All 13 false alarms came from UC Irvine, whose pictures are closer in (0.274 microns per pixel, not 0.5). That had been missed.

## What changed for version 3

Every hospital's pictures are matched for zoom; it was also taught on the 200 pictures from three hospitals, look-alikes included; loosely drawn labels were cleaned; and warm stains are turned one shade of brown first.

## How it works

Ten networks (five ResNet-18, five ConvNeXt-Tiny), taught on squares of 256 pixels at 0.5 microns per pixel, from 43 people (Tang 2019) and 49 people (Wong 2023). They work in five pairs; each pair averages its scores, and the middle of the five is the answer. The cut-off is 0 for a single square, fixed before the exam, and 0.4745 for larger pictures, carried over from version 2. The 0 was a judgement: on the first hospital's people the best cut-off was -1.3, but one person was pulling it down, and without them it was 0. That was written down before the exam ([PLAN4.md](record/PLAN4.md)).

### How it was trained

| | Stage 1 | Stage 2 |
|---|---|---|
| Pictures | Tang 2019: one hospital, 43 people, 4G8 stain, one expert | Half stage 1's (all its CAA and "neither" squares, and 9,000 of its plaques), half Wong 2023: 200 pictures, three hospitals, 49 people, four experts |
| Squares | 2,266 CAA, 65,469 plaque, 8,613 neither; 4,039 doubtful ones left out | From the 200: 4,545 CAA and 57,442 clean, overlapping; those with almost no brown, or in between, left out |
| Each batch | 96: a third CAA, a third plaque, a third neither | 96: 48 as in stage 1; 16 CAA, 16 clean, favouring the ones that tempted version 2, 16 any clean |
| Steps | 1,500 (ResNet-18), 1,000 (ConvNeXt-Tiny) | 300 |
| Highest learning rate | 0.001 and 0.0002 | 0.0003 and 0.00006 |

The one-shade-of-brown step is used only when the detector runs; training used the original colours. Stage 1 started from ImageNet weights, and stage 2 carried on from stage 1. Both stages: three yes-or-no outputs (CAA, cored plaque, diffuse plaque) with binary cross-entropy, of which only CAA is used; AdamW with weight decay 0.05; one-cycle schedule; mixed precision; gradient clipping at 5; a moving average of the weights is what is kept. In stage 2 the CAA target is the share of the four experts who boxed it. Random turns, mirroring, scaling, shifts, blur and wide stain colour changes. Each person counts by the square root of their squares, so no one brain dominates. The five folds are split by person; in stage 2 nobody from the 200 pictures was held back for the release. Code: [study/](../study/).

**Is the download the same detector that sat the exam?** Its answers match on all 13,870 squares that counted. Scores differ by about 0.01 at most, because the exam calculated at half precision and the tool at full precision, from a file stored at half. On the UC Davis squares, one borderline answer out of 6,229 flipped (a score of -0.0002 became 0.006). On the processor alone, 160 squares (the 40 closest to the cut-off and 120 at random) differed by 0.007 at most, and the same one flipped. The checks are in [study/version-3/](../study/version-3/).
