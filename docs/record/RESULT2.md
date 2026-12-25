# CAA detector, second try: MISSED, 2 of 4 marks. Beat the existing tool; tripped by one hospital

Author: Christopher DeRiseis. Drafted with AI assistance (Claude, Anthropic). 2026-12-24. Local, not published. Plan: `PLAN2.md`, locked first (`LOCK2.txt`, all files checked unchanged just before the test). Test run once. Numbers: `ready2.json`, `result.json`.

**Verdict: a miss.** The plan needed all four marks. The test set is now used up; there is no third try on it.

## Readiness (12 teaching people, unseen by the networks that read them): met
Found minus false alarms, well marked pictures, four colour styles: 0.917 to 0.934 (needed 0.80). All clean pictures: 0.860 to 0.875 (needed 0.70). The practice exam was changed after the first miss, so this was weaker evidence.

## The final test: 200 pictures, 49 people, three hospitals, four experts
| Mark | Needed | Got | |
|---|---|---|---|
| 1. Agrees with the experts like an expert (mean kappa) | 0.634 | **0.617** (95% range 0.44 to 0.82) | **missed, narrowly** |
| 2. Beats the existing tool (Wong 2023, authors' saved boxes) | low end above 0 | 0.617 v 0.458; gap 0.159, 90% range 0.08 to 0.25 | met |
| 3. Beats "amount of brown" at its best cut-off | above 0.138 | 0.617 | met |
| 4. Mark 1 on UCLA and UC Irvine only (150 pictures) | 0.585 | **0.544** | **missed** |

- Of 72 pictures that three or four experts called CAA, it found **72**. The existing tool found 60.
- Of 91 pictures no expert called CAA, it wrongly flagged **13**. The existing tool flagged 20.
- Ranking of clear yes over clear no: 0.987.

## Where it went wrong (looked at afterwards; decides nothing)
| Hospital | Pictures (people) | Experts with each other | Ours with the experts | False alarms on clear no |
|---|---|---|---|---|
| UCLA | 100 (26) | 0.70 to 0.80 | 0.83 | 0 of 47 |
| UC Davis | 50 (14) | 0.73 to 0.80 | 0.85 | 0 of 27 |
| UC Irvine | 50 (9) | 0.28 to 0.50 | 0.11 | 13 of 17 |

- **Every false alarm is from UC Irvine**, from four people, seven from one person. Most show small round brown rings, often many together near a surface or a large vessel (`after-the-test/false-alarms.png`). To me they look like round bodies with a stained rim (possibly corpora amylacea, a common harmless ageing change) and not vessels. **I am not a pathologist; that name is a guess for an expert to check.**
- The teaching pictures come from another hospital and stain, and I did not see this look-alike named or marked there.
- The experts also agree with each other much less at UC Irvine.
- The colour rehearsal did not warn of this: it copied average colours, not what a different antibody stains.
- **The two good hospitals are not a pass.** They were picked out after seeing the answers, and UC Davis may share people with the teaching set.

## What may be said
"A detector taught on one hospital's public labels agreed with four experts better than the published tool on 200 pictures, but did not reach the agreement of the lowest expert. All its false alarms came from one hospital." **Early result**: nobody with the training has checked its calls. It is not for diagnosis.

## If it goes further
It needs the ring look-alike taught as "not CAA", and a **new exam** that nobody has used, preferably from other hospitals. The 200 pictures can now be used for teaching but never again as the exam.
