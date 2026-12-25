"""Shared pieces: data lists, colour changes, the network, agreement."""
import csv, io, os, re, zipfile, pickle, numpy as np, cv2, torch, torchvision
cv2.setNumThreads(1)
D = "D:/Research Data/CAA Tissue Explorer/"; T = D + "caa-detector/tang/"; W = D + "wong-2023-tool/code/amyloid-yolo-paper-1.0.0/"
SITES = {"1s": "UCLA", "2s": "UC Davis", "3s": "UC Irvine"}
def person(n): return re.search(r"(\d{4})", n).group(1)
def lab_shift(im, mean, sd, src=None):
    """Move a picture's colours to a given LAB average and spread. src = (mean, sd) to move from; default the picture's own."""
    x = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype("f4"); m, s = src if src is not None else (x.reshape(-1, 3).mean(0), x.reshape(-1, 3).std(0) + 1)
    return cv2.cvtColor(((x - m) * (np.asarray(sd) / s) + mean).clip(0, 255).astype("u1"), cv2.COLOR_LAB2BGR)
def net(): m = torchvision.models.resnet18(); m.fc = torch.nn.Linear(512, 3); return m
def to_x(b, dev="cuda"):
    x = torch.from_numpy(np.stack(b)[..., ::-1].copy()).to(dev, non_blocking=True).permute(0, 3, 1, 2).float() / 255
    return (x - torch.tensor([.485, .456, .406], device=dev)[:, None, None]) / torch.tensor([.229, .224, .225], device=dev)[:, None, None]
def kappa(a, b):
    a, b = np.asarray(a, bool), np.asarray(b, bool); p = (a == b).mean(); e = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean()); return (p - e) / (1 - e) if e < 1 else 0.
class Safe(pickle.Unpickler):
    def find_class(s, m, n): raise pickle.UnpicklingError("blocked")
def load(p): return Safe(open(p, "rb"), encoding="latin1").load()
