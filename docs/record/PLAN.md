# CAA detector: one small try. Plan, locked before training

Author: Christopher DeRiseis. Drafted with AI assistance (Claude, Anthropic). 2026-12-24. Local, not published.

**Question.** Taught only on public pictures marked by one expert (Tang 2019), can a detector say "there is CAA in this picture" on brains it never saw (Wong 2023 test set) about as well as four experts agree with each other, and better than the existing tool?

**Claim if it passes:** a yes or no for a whole picture (1536 pixels wide, about 0.77 mm at 0.5 um a pixel). **Not claimed:** where the CAA is, how bad it is, anything about the disease, or anything on the SEA-AD double stain.

## Data
- **Teaching:** every different picture in the Tang lists (about 80,400), 43 people, about 2,600 with CAA. Repeats removed. 243 names that fit two different pictures left out. One stain (4G8), one hospital.
- **Test:** 200 pictures, 56 slides, about 49 people (from slide names), three hospitals, four stains, four experts.
- **Nobody shared?** No person code appears in both sets. UC Davis supplied both and may have used other codes, so mark 4 uses only the 150 pictures from UCLA and UC Irvine.

## Method (`train.py`, fixed)
Five ResNet-18 networks started from everyday-photo weights. People split in five groups; each network learns from four and is checked on the fifth. 1,500 steps of 96. A third CAA, a third plaques, a third neither, with big contributors held down by square root. Random turns, zoom, shifts, blur and wide colour changes. No other settings will be tried. If it crashes, the same settings are run again and that is noted.

## Step 1: ready? (`ready.py`, no expert marks opened)
On people each network never saw: ranks CAA over everything else at 0.90 or more and **over plaques alone** at 0.90 or more. Recoloured like each test hospital: over plaques 0.85 or more. On pretend pictures built from 60 squares: agreement (kappa) 0.50 or more in every colour style. The cut-off is set here, once, for all hospitals. **If any part fails, stop. The test set is not touched.**

## Step 2: the test, once (`predict.py`, then `score.py`)
Agreement is Cohen's kappa on yes or no, averaged over the four experts. **All four marks are needed.**
1. **Agrees like an expert:** at least as high as the expert who agreed least with the others (0.63).
2. **Beats the existing tool** (Wong 2023, the authors' own saved final boxes; any CAA box = yes): the low end of the 90% range of the gap, resampling people, is above 0.
3. **Beats a trivial rule:** higher than "amount of brown" even when that rule gets its best possible cut-off on the answers.
4. **Holds where no person can be shared:** mark 1 again on the UCLA and UC Irvine pictures, against the experts' own lowest there.

A miss on any mark is a miss. No second training, no new cut-off, no dropping a hospital. The pictures it got wrong may be looked at afterwards, but that decides nothing.

## Known before the lock
- I had already counted the experts' marks and how well they agree (`../notes/public-caa-labels.md`). That is where 0.63 comes from. I had not worked out the existing tool's yes or no agreement.
- I had looked at a sheet of 18 test picture samples for size and colour, without answers. The readiness check uses each hospital's average colours.
- **The test favours the existing tool somewhat:** some of its pictures were picked because that tool found most CAA there (paper, Methods). CAA is also far more common in it than in ordinary tissue.
- With 200 pictures only a fairly large lead over the tool can show. A miss on mark 2 alone means "not shown to be better", not "worse".

## Seen before the lock (teaching pictures only)
- **50 CAA pictures:** most show brown in a vessel wall. About 5 look more like plaques or are unclear to me. **50 plaque pictures:** nearly all plaques; about 3 are rings that could be small coated vessels. So the one expert's labels fit what we say they are, with some noise. I am not a pathologist.
- 531 of the 2,603 CAA pictures also hold a plaque. CAA counts first.
- The picture changes used in training were looked at and stay recognisable.
- All scripts were tried on throwaway data first: 12-step networks and made-up noise pictures. The scoring was tried on made-up detectors: the experts' majority passes, a coin, "always yes" and a 20% error rate fail.

## The lessons, answered
1. *Look first:* 50 random CAA and 50 plaque pictures seen before the lock, noted below. 2. *Exact question:* experts marked CAA boxes; any box = yes, which is our claim. 3. *Look-alikes:* plaques are a third of training and have their own mark in step 1. "Plaque beside a vessel" is not marked in either set, so it is a named gap. 4. *Can it see:* step 1. 5. *Count:* 72 clear yes, 91 clear no, 37 people with a clear yes. 6. *Small sample first:* labels counted before the download. 7. *New tissue, new check:* the test is new people, hospitals and stains. 8, 9. *Comments, attack the labels:* wrong calls are looked at whatever the result. 10. *AI readers:* none used; every answer is an expert's. 11. *Existing tool first:* tried in the wall test, and it is the rival here. 12. *Early result* until someone trained has checked.
