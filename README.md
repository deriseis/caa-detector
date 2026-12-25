# CAA Detector

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25616978.svg)](https://doi.org/10.5281/zenodo.25616978)

**Is there cerebral amyloid angiopathy (CAA) in this picture?**

CAA is a build-up of amyloid protein in the walls of the brain's blood vessels. Finding it means looking through stained brain slides by eye. This free tool looks at pictures of donated brain tissue, stained for amyloid, and answers yes or no for each one.

> **Early release (0.3). Research use only, not for diagnosis.** No pathologist has reviewed its answers yet.

![What it was taught to tell apart](docs/examples.jpg)

## How good is it?

In its final exam it answered 13,870 small squares from two hospitals it had never learned from (Pittsburgh and UT Southwestern). Five trained experts had each marked every square. The rules were fixed first and the exam was run once.

| | Needed | Got |
|---|---|---|
| Agreement with the five experts (average kappa) | 0.694, the lowest expert | **0.738** |
| Clear CAA found (three or more experts said yes) | 80% | **87%** (203 of 234) |
| Flags that two or more experts agreed with | 50% | **74%** |
| Squares no expert called CAA that it flagged | not set | 56 of 13,547 |

In plain words: **it agreed with the experts about as well as the lowest of the five did, and not as well as the other four** (0.81 to 0.84). It leans the other way from that expert: they marked the least CAA, and the detector flagged slightly more than anyone. With only 18 slides the margin is uncertain: the gap over the lowest expert is 0.04, with a 95% range of -0.01 to 0.11.

Two earlier versions missed their tests. The full story, misses included, is in [docs/RESULTS.md](docs/RESULTS.md).

## Try it

You need [Python 3.10 or newer](https://www.python.org/downloads/). A graphics card is not required, but it is much faster: without one, a picture of 1536 × 1536 pixels takes about a minute. To use an NVIDIA card on Windows, install PyTorch with the command from [pytorch.org](https://pytorch.org/get-started/locally/) first. Macs use the processor.

```
git clone https://github.com/deriseis/caa-detector
cd caa-detector
pip install -r requirements.txt
python caa_detect.py examples --mpp 0.5
```

The first run downloads the model once (390 MB). If that fails, get the file from the [Releases page](https://github.com/deriseis/caa-detector/releases) and put it in `weights/`. Then try your own pictures:

```
python caa_detect.py my_pictures --mpp 0.5 --out my_results
```

You get `results.csv` with one line per picture, and a copy of each larger picture with the suspicious areas boxed in red.

### Set the zoom. It matters

`--mpp` is how many microns one pixel covers: usually **0.5 for a 20x scan and 0.25 for 40x**. Your scanner software or slide file will say. In our own tests, getting this wrong for one hospital caused about half of the false alarms, probably because harmless little rings looked as big as blood vessels. Pictures coarser than 0.6 are refused, because they were never tested.

### Which pictures work

- Brain tissue stained for **amyloid beta** with a brown or red stain. It learned from 4G8, Aβ40, Aβ42 and one hospital's own amyloid-beta stain, and its exam was on NAB228 and 6E10.
- PNG, JPG, TIF or BMP. Either one square of about 128 × 128 microns, or a larger picture up to about 0.8 × 0.8 mm, which is checked square by square.
- **Keep pictures about that size or smaller.** One flagged square makes the whole answer "CAA", so the bigger the picture, the likelier a false alarm. On bigger ones go by the marked areas and the count in `results.csv`, not the yes or no.
- Whole-slide files (.svs and similar) are not read directly. Export the areas you want first.

## What it cannot do

- It does not say how severe the CAA is, which type it is, or anything about a patient.
- It is not tested on other stains (H&E, Congo red, thioflavin), double stains, or animal tissue.
- It misses some thin or small coated vessels, and some vessels next to large plaques.
- **The exam was on single squares.** For larger pictures there is only a practice score (see the results page), so treat those answers with more care.
- The score is not a percentage or a probability. Higher means more CAA-like.

## Help wanted

The most useful thing anyone can do is try it on slides from a new hospital and say where it fails. If you are a neuropathologist, a review of its mistakes would be worth more than any amount of extra computing. Please [open an issue](https://github.com/deriseis/caa-detector/issues). This is shared as it is by one independent researcher, so replies may be slow.

## Cite it

DeRiseis, C. (2026). CAA Detector: finding cerebral amyloid angiopathy in amyloid-stained brain tissue (Version 0.3.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25616978

```bibtex
@software{deriseis2026caadetector,
  author  = {DeRiseis, Christopher},
  title   = {{CAA Detector: finding cerebral amyloid angiopathy in amyloid-stained brain tissue}},
  year    = {2026},
  version = {0.3.0},
  note    = {Version 0.3.0},
  howpublished = {\url{https://doi.org/10.5281/zenodo.25616978}},
  publisher = {Zenodo},
  doi     = {10.5281/zenodo.25616978},
  url     = {https://doi.org/10.5281/zenodo.25616978}
}
```

Please cite the three papers behind it too. [caa-detector.bib](site/caa-detector.bib) and [caa-detector.ris](site/caa-detector.ris) hold all four, ready for Zotero, EndNote or LaTeX, and GitHub's "Cite this repository" button gives the first. Say which version you used: later ones may answer differently. The DOI above is for version 0.3.0; [10.5281/zenodo.25616977](https://doi.org/10.5281/zenodo.25616977) covers every version and always opens the newest.

More research by Christopher DeRiseis: [CAA Tissue Explorer](https://deriseis.github.io/caa-tissue-explorer/), and [all projects](https://github.com/deriseis).

## Credits

Built by **Christopher DeRiseis** ([ORCID](https://orcid.org/0009-0009-2706-0082)), independent researcher, with AI assistance (Claude, Anthropic) for the code, analysis and writing.

It exists because the Keiser and Dugger labs and their colleagues shared their slides and expert marks openly. See [CREDITS.md](CREDITS.md). They had no part in this project and have not endorsed it.

Code and model: [Apache 2.0](LICENSE), Copyright 2026 Christopher DeRiseis. Example pictures keep their own licences ([CREDITS.md](CREDITS.md)). To run the self-test: `pip install pytest`, then `python -m pytest tests`.
