"""Quick self-test: pip install pytest, then python -m pytest tests   (downloads the model on the first run)"""
import csv
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import caa_detect as t

EXPECTED = {"vessel-with-CAA.jpg": True, "small-vessel-with-CAA.jpg": True, "plaque-1.jpg": False, "plaque-2.jpg": False, "clean-vessel.jpg": False, "plain-tissue.jpg": False, "bigger-picture.jpg": True}


@pytest.fixture(scope="module")
def detector():
    return t.Detector(t.get_weights())


@pytest.mark.parametrize("name", EXPECTED)
def test_examples(detector, name):
    assert detector.picture(t.read(ROOT / "examples" / name), .5)[0] is EXPECTED[name]


def test_same_answer_when_scanned_closer(detector):
    img = t.read(ROOT / "examples" / "vessel-with-CAA.jpg")
    double = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    assert abs(detector.picture(img, .5)[1] - detector.picture(double, .25)[1]) < 1


def test_every_corner_is_checked(detector):
    img = np.full((700, 900, 3), 240, "u1")
    found = detector.picture(img, .5)[3]
    assert min(x for x, *_ in found) == 0 and max(x + s for x, _, s, _ in found) == 900 and max(y + s for _, y, s, _ in found) == 700


def test_too_small_is_refused(detector):
    with pytest.raises(ValueError):
        detector.picture(np.full((100, 100, 3), 200, "u1"), .5)


def test_red_stain_becomes_brown_and_blue_stays():
    red, blue = np.full((8, 8, 3), (60, 40, 210), "u1"), np.full((8, 8, 3), (150, 90, 80), "u1")
    b, g, r = t.one_shade_of_brown(red)[0, 0].astype(int)
    assert r > g > b
    assert np.abs(t.one_shade_of_brown(blue).astype(int) - blue).max() <= 2


@pytest.mark.parametrize("kind", ["u1", "u2"])
def test_see_through_parts_become_white(tmp_path, kind):
    img = np.zeros((300, 300, 4), kind)
    cv2.imencode(".png", img)[1].tofile(str(tmp_path / "x.png"))
    assert t.read(tmp_path / "x.png").min() == 255


def test_folder_run_survives_bad_files_and_skips_its_own_copies(tmp_path, monkeypatch):
    big = t.read(ROOT / "examples" / "bigger-picture.jpg")[:600, :600]
    (tmp_path / "sub").mkdir()
    cv2.imencode(".png", big)[1].tofile(str(tmp_path / "sub" / "good.png"))
    (tmp_path / "empty.png").write_bytes(b"")
    (tmp_path / "broken.jpg").write_bytes(b"not a picture")
    monkeypatch.setattr(sys, "argv", ["caa_detect.py", str(tmp_path), "--mpp", "0.5", "--out", str(tmp_path / "out")])
    for _ in range(2):  # the second run must not read the first one's marked copies
        t.main()
        with open(tmp_path / "out" / "results.csv", encoding="utf-8-sig") as f:
            rows = {r["picture"]: r["answer"] for r in csv.DictReader(f)}
        assert set(rows) == {"sub/good.png", "empty.png", "broken.jpg"}
        assert rows["empty.png"] == rows["broken.jpg"] == "not checked"
        assert (tmp_path / "out" / "sub" / "good.png.marked.jpg").exists() == (rows["sub/good.png"] == "CAA")
