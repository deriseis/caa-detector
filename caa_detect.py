"""CAA Detector: is there cerebral amyloid angiopathy (CAA) in this picture of amyloid-stained brain tissue?

    python caa_detect.py PICTURE_OR_FOLDER --mpp 0.5

--mpp is how many microns one pixel covers (0.5 for a usual 20x scan, 0.25 for 40x). It is required on purpose:
at the wrong zoom, harmless things look like coated vessels.

Research use only. Not for diagnosis. Early release: no pathologist has reviewed its answers yet.
"""
import argparse
import csv
import hashlib
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np
import torch
import torchvision
from safetensors.torch import load_file

VERSION = "0.3.0"
MODEL_MPP = 0.5        # the zoom the networks learned at
SIDE, STEP = 256, 128  # square size and step, in pixels at that zoom
CUT_SQUARE = 0.0       # one square on its own: the cut-off used in the final exam
CUT_PICTURE = 0.4745   # a bigger picture, highest square wins: the cut-off used in practice (docs/RESULTS.md)
TRIED = 1700           # biggest side it was tried on, in pixels at that zoom. Beyond it one false square can decide the answer
WEIGHTS = Path(__file__).resolve().parent / "weights" / "caa-detector-v0.3.safetensors"
WEIGHTS_URL = f"https://github.com/deriseis/caa-detector/releases/download/v{VERSION}/{WEIGHTS.name}"
WEIGHTS_SHA256 = "3fc5225dbd178e87ff8251e9a2b35ea3f3c82aeec334ba116256ec66416f5562"
PICTURES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}


def one_shade_of_brown(img, hue=62.0):
    """Give every warm stain (pink, red, brown) the same brown hue. Darkness and strength stay; blue cells are left alone."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype("f4")
    a, b = lab[..., 1] - 128, lab[..., 2] - 128
    strength, angle = np.hypot(a, b), np.degrees(np.arctan2(b, a))
    w = np.clip((strength - 6) / 8, 0, 1) * np.clip((angle + 50) / 15, 0, 1) * np.clip((110 - angle) / 15, 0, 1)
    lab[..., 1] = 128 + a * (1 - w) + w * strength * np.cos(np.radians(hue))
    lab[..., 2] = 128 + b * (1 - w) + w * strength * np.sin(np.radians(hue))
    return cv2.cvtColor(lab.clip(0, 255).astype("u1"), cv2.COLOR_LAB2BGR)


def build(design):
    if design == "A":
        net = torchvision.models.resnet18()
        net.fc = torch.nn.Linear(512, 3)
    else:
        net = torchvision.models.convnext_tiny()
        net.classifier[2] = torch.nn.Linear(768, 3)
    return net


class Detector:
    """Five pairs of networks. Each pair averages its two scores; the answer is the middle of the five."""

    def __init__(self, weights=WEIGHTS, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        state = load_file(str(weights))
        self.pairs = []
        for k in range(5):
            pair = []
            for design in "AB":
                start = f"{design}{k}."
                net = build(design)
                net.load_state_dict({n[len(start):]: t.float() if t.is_floating_point() else t for n, t in state.items() if n.startswith(start)})
                pair.append(net.to(self.device).eval())
            self.pairs.append(pair)
        self.mean = torch.tensor([.485, .456, .406], device=self.device).view(1, 3, 1, 1)
        self.std = torch.tensor([.229, .224, .225], device=self.device).view(1, 3, 1, 1)

    @torch.no_grad()
    def score_squares(self, squares, batch=64):
        """BGR squares of 256 x 256 pixels at 0.5 microns per pixel -> one score each. Above 0 means CAA."""
        out = []
        for i in range(0, len(squares), batch):
            x = np.stack([one_shade_of_brown(s) for s in squares[i:i + batch]])[..., ::-1].copy()
            x = (torch.from_numpy(x).to(self.device).permute(0, 3, 1, 2).float() / 255 - self.mean) / self.std
            out.append(torch.stack([(a(x)[:, 0] + b(x)[:, 0]) / 2 for a, b in self.pairs]).median(0).values.cpu().numpy())
        return np.concatenate(out)

    def picture(self, img, mpp):
        """Returns (is it CAA, picture score, cut-off used, [(left, top, side, score), ...]) with places in the picture's own pixels."""
        zoom = mpp / MODEL_MPP
        im = img if abs(zoom - 1) < .02 else cv2.resize(img, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_AREA if zoom < 1 else cv2.INTER_CUBIC)
        h, w = im.shape[:2]
        if min(h, w) < 240:
            raise ValueError(f"too small: {w} x {h} pixels at 0.5 microns per pixel, needs about {SIDE} x {SIDE}")
        if max(h, w) <= 272:  # a single square
            places, squares = [(0, 0)], [im if (h, w) == (SIDE, SIDE) else cv2.resize(im, (SIDE, SIDE))]
            cut = CUT_SQUARE
        else:
            im = cv2.copyMakeBorder(im, 0, max(0, SIDE - h), 0, max(0, SIDE - w), cv2.BORDER_REFLECT)
            h, w = im.shape[:2]
            steps = lambda n: sorted({*range(0, n - SIDE + 1, STEP), n - SIDE})
            places = [(x, y) for y in steps(h) for x in steps(w)]
            squares = [im[y:y + SIDE, x:x + SIDE] for x, y in places]
            cut = CUT_PICTURE
        scores = self.score_squares(squares)
        found = [(round(x / zoom), round(y / zoom), round(SIDE / zoom), float(s)) for (x, y), s in zip(places, scores)]
        return bool(scores.max() > cut), float(scores.max()), cut, found


def get_weights(path=WEIGHTS):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading the model once (about 390 MB) from {WEIGHTS_URL}", flush=True)
        part = path.with_suffix(".part")
        urllib.request.urlretrieve(WEIGHTS_URL, part)
        part.replace(path)
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            digest.update(block)
    if digest.hexdigest() != WEIGHTS_SHA256:
        sys.exit(f"The model file is damaged or is a different version. Delete {path} and run this again.")
    return path


def read(path):
    data = np.fromfile(str(path), "u1")  # works with any file name
    raw = cv2.imdecode(data, cv2.IMREAD_UNCHANGED) if data.size else None
    if raw is None:
        raise ValueError("could not open this file as a picture")
    if raw.ndim == 3 and raw.shape[2] == 4 and raw.dtype in (np.uint8, np.uint16):  # see-through parts become white, like empty glass
        x = raw.astype("f4") / np.iinfo(raw.dtype).max
        return ((x[..., :3] * x[..., 3:] + 1 - x[..., 3:]) * 255).round().astype("u1")
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def marked_copy(img, found, cut):
    out = img.copy()
    line = max(2, round(max(img.shape[:2]) / 400))
    for x, y, side, score in found:
        if score > cut:
            cv2.rectangle(out, (x + line, y + line), (x + side - line, y + side - line), (0, 0, 255), line)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path, help="a picture, or a folder of pictures")
    ap.add_argument("--mpp", type=float, required=True, help="microns per pixel of your pictures (20x is usually 0.5, 40x usually 0.25)")
    ap.add_argument("--out", type=Path, default=Path("caa_results"), help="where to put the results (default: caa_results)")
    ap.add_argument("--cpu", action="store_true", help="do not use the graphics card")
    ap.add_argument("--version", action="version", version=VERSION)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if not .05 <= a.mpp <= .6:
        sys.exit("--mpp is the microns covered by one pixel: about 0.5 for a 20x scan, 0.25 for 40x.\nPictures coarser than 0.6 do not hold enough detail and were never tested.")
    files = sorted(p for p in a.input.rglob("*") if p.suffix.lower() in PICTURES and not p.name.endswith(".marked.jpg")) if a.input.is_dir() else [a.input]
    if not files or not files[0].exists():
        sys.exit(f"No pictures found at {a.input}")
    det = Detector(get_weights(), "cpu" if a.cpu else None)
    a.out.mkdir(parents=True, exist_ok=True)
    print(f"{len(files)} picture(s), using the {'graphics card' if det.device == 'cuda' else 'processor (slower)'}")
    base = a.input if a.input.is_dir() else a.input.parent
    try:
        f = open(a.out / "results.csv", "w", newline="", encoding="utf-8-sig")
    except PermissionError:
        sys.exit(f"Could not write {a.out / 'results.csv'}. Is it open in another program?")
    with f:
        out = csv.writer(f)
        out.writerow(["picture", "answer", "score", "cut_off", "squares_checked", "squares_flagged", "note"])
        for p in files:
            name = p.relative_to(base).as_posix()
            try:
                img = read(p)
                yes, score, cut, found = det.picture(img, a.mpp)
            except Exception as e:  # one bad picture must not stop the rest
                why = str(e).strip().splitlines()[0] if str(e).strip() else type(e).__name__
                out.writerow([name, "not checked", "", "", "", "", why])
                f.flush()
                print(f"{name}: not checked ({why})")
                continue
            flagged = sum(q > cut for *_, q in found)
            big = max(img.shape[:2]) * a.mpp / MODEL_MPP > TRIED
            note = "bigger than it was tried on: go by the marked areas, not the yes or no" if big else ""
            out.writerow([name, "CAA" if yes else "no CAA", f"{score:.3f}", cut, len(found), flagged, note])
            f.flush()
            print(f"{name}: {'CAA' if yes else 'no CAA'} (score {score:.2f}, cut-off {cut}; {flagged} of {len(found)} squares flagged)" + (f"\n  Note: {note}" if big else ""))
            if yes and len(found) > 1:
                copy = a.out / (name + ".marked.jpg")
                copy.parent.mkdir(parents=True, exist_ok=True)
                cv2.imencode(".jpg", marked_copy(img, found, cut), [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(str(copy))
    print(f"Done. Results are in {a.out / 'results.csv'}")


if __name__ == "__main__":
    main()
