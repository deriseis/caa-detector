"""Scan the rebuilt full pictures as the final test would: 256-pixel squares every 128 pixels, each person read only by the network that never saw them. Teaching pictures only. usage: scan.py V1 A [B]"""
import sys, os, glob, time; sys.path[:0] = ["E:/CAA Tissue Explorer/caa-detector", "E:/CAA Tissue Explorer/caa-detector/v2"]
from common import *; import pandas as pd; from concurrent.futures import ThreadPoolExecutor
P = "D:/Research Data/CAA Tissue Explorer/caa-detector/pictures/"; O = T + "../v2/"; H = pd.read_csv("E:/CAA Tissue Explorer/caa-detector/heldout.csv"); fold = dict(zip(H.who, H.fold)); g = range(0, 1281, 128)
def model(a, k):
    if a == "B": m = torchvision.models.convnext_tiny(); m.classifier[2] = torch.nn.Linear(768, 3)
    else: m = net()
    m.load_state_dict(torch.load(T + f"../models/m{k}.pth" if a == "V1" else O + f"{a}{k}.pth", weights_only=True)); return m.cuda().eval()
@torch.no_grad()
def windows(im):  # one picture on the graphics card -> 121 squares
    x = torch.from_numpy(im[..., ::-1].copy()).cuda().permute(2, 0, 1).float() / 255; x = x.unfold(1, 256, 128).unfold(2, 256, 128).permute(1, 2, 0, 3, 4).reshape(-1, 3, 256, 256); return (x - torch.tensor([.485, .456, .406], device="cuda")[:, None, None]) / torch.tensor([.229, .224, .225], device="cuda")[:, None, None]
if __name__ == "__main__":
    for d in sorted(glob.glob(P + "*/squares.csv")):
        p = int(os.path.basename(os.path.dirname(d))); k = fold[p]; f = sorted(glob.glob(os.path.dirname(d) + "/*.png")); todo = [a for a in sys.argv[1:] if not os.path.exists(O + f"scan_{a}_{p}.npz")]
        if not todo: continue
        M = {a: model(a, k) for a in todo}; S = {a: [] for a in todo}; t = time.time()
        with ThreadPoolExecutor(4) as ex, torch.no_grad(), torch.autocast("cuda"):
            for a0 in range(0, len(f), 16):
                for im in ex.map(cv2.imread, f[a0:a0 + 16]):
                    x = windows(im); [S[a].append(torch.sigmoid(m(x))[:, 0].float().cpu().numpy()) for a, m in M.items()]
        [np.savez(O + f"scan_{a}_{p}.npz", pic=[os.path.basename(x)[:-4] for x in f], s=np.stack(S[a])) for a in todo]; print(p, "network", k, len(f), "pictures", round(time.time() - t), "s", flush=True)
