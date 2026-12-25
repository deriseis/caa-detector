# How it was made

The scripts as they were run, for anyone who wants to check the work. They are a record and not a tidy library: folders point at the author's own computer (`E:/...`, `D:/...`), and temporary ones were replaced by `WORK`. To use the detector you only need `caa_detect.py`.

- `version-1/`, `version-2/`: the two earlier versions, both of which missed their tests.
- `version-3/`: how this release was taught, and its practice scoring. `same_answers.py`, `cpu_same.py` and `practice_tool.py` check that the packaged tool matches. Networks were taught with `train2.py 1500 A`, `train2.py 1000 B`, then `train3_final.py 300`.
- `exam/`: everything about the final exam. `predict4.py` made the answers, `score4.py` marked them, `recheck.py` repeated the sums with separate code, `result4.json` holds the numbers.

The plans, written before each test, and the results are in `../docs/record/`.
