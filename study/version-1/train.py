"""One detector: five networks, each trained on four fifths of the people and checked on the fifth it never saw. Settings fixed in PLAN.md. usage: train.py [smoke]"""
import sys, time, json, threading, queue, collections, pandas as pd
from common import *
from sklearn.metrics import roc_auc_score
SM = "smoke" in sys.argv; STEPS, BS, LR = (12, 32, 1e-3) if SM else (1500, 96, 1e-3); C = ["CAA", "cored", "diffuse"]; OUT = T + "../models/"; os.makedirs(OUT, exist_ok=True)
Z = zipfile.ZipFile(T + "joined.zip"); nm = {"/".join(i.filename.split("/")[-2:]): i.filename for i in Z.infolist() if i.filename.lower().endswith(".jpg")}
R = pd.concat([pd.read_csv(T + f"{k}.csv") for k in ("train", "dev", "test")]).drop_duplicates("imagename"); R[C] = R[C].fillna(0).clip(0, 1); neg = {k.replace("/neg_", "/"): v for k, v in nm.items() if "/neg_" in k}  # background squares are saved as neg_..., listed without it
two = R.imagename.isin(neg) & R.imagename.isin(nm); print("left out, one name for two pictures:", int(two.sum())); R = R[~two]; nm = {**neg, **nm}; R = R[R.imagename.isin(nm)].reset_index(drop=True); R["who"] = R.imagename.map(person)
if SM: R = pd.concat([R[R.CAA >= .5].groupby("who").head(12), R[R.CAA < .5].groupby("who").head(25)]).reset_index(drop=True)
J = [Z.read(nm[n]) for n in R.imagename]; print(len(R), "pictures", R.who.nunique(), "people", int((R.CAA >= .5).sum()), "CAA", round(sum(map(len, J)) / 1e9, 2), "GB in memory", flush=True)
Y = R[C].values.astype("f4"); who = R.who.values; caa = Y[:, 0] >= .5; plq = ~caa & (Y[:, 1:].max(1) >= .5); bg = ~caa & ~plq
fold = {}; load_ = np.zeros(5)  # people with most CAA first, each to the emptiest group
for p, n in sorted(collections.Counter(who[caa]).items(), key=lambda z: (-z[1], z[0])): f = int(load_.argmin()); fold[p] = f; load_[f] += n
for i, p in enumerate(sorted(set(who) - set(fold))): fold[p] = i % 5
F = np.array([fold[p] for p in who]); dec = lambda i: cv2.imdecode(np.frombuffer(J[i], "u1"), 1)
def rgb2lab(x):  # same 0-255 scale as OpenCV
    y = torch.where(x > .04045, ((x + .055) / 1.055) ** 2.4, x / 12.92); M = torch.tensor([[.412453, .357580, .180423], [.212671, .715160, .072169], [.019334, .119193, .950227]], device=x.device); z = torch.einsum("ij,bjhw->bihw", M, y) / torch.tensor([.950456, 1, 1.088754], device=x.device)[:, None, None]
    f = torch.where(z > .008856, z.clamp(min=1e-6) ** (1 / 3), 7.787 * z + 16 / 116); return torch.stack([(116 * f[:, 1] - 16) * 2.55, 500 * (f[:, 0] - f[:, 1]) + 128, 200 * (f[:, 1] - f[:, 2]) + 128], 1)
def lab2rgb(l):
    y = (l[:, 0] / 2.55 + 16) / 116; f = torch.stack([y + (l[:, 1] - 128) / 500, y, y - (l[:, 2] - 128) / 200], 1); z = torch.where(f > .206893, f ** 3, (f - 16 / 116) / 7.787) * torch.tensor([.950456, 1, 1.088754], device=l.device)[:, None, None]
    M = torch.tensor([[3.240479, -1.537150, -.498535], [-.969256, 1.875991, .041556], [.055648, -.204043, 1.057311]], device=l.device); c = torch.einsum("ij,bjhw->bihw", M, z).clamp(0, 1); return torch.where(c > .0031308, 1.055 * c.clamp(min=1e-6) ** (1 / 2.4) - .055, 12.92 * c)
def aug(b):
    """Random turn, zoom, shift, mirror; wide generic stain and scanner changes on 85%; blur on 30%."""
    x = torch.from_numpy(np.stack(b)[..., ::-1].copy()).cuda(non_blocking=True).permute(0, 3, 1, 2).float() / 255; n = len(x); u = lambda a, c, *s: torch.rand(n, *s, device="cuda") * (c - a) + a
    t, z, fl = u(0, 2 * np.pi), 1 / u(.75, 1.35), torch.where(u(0, 1) < .5, -1., 1.); A = torch.stack([torch.stack([z * fl * t.cos(), -z * t.sin(), u(-.35, .35)], 1), torch.stack([z * fl * t.sin(), z * t.cos(), u(-.35, .35)], 1)], 1)
    x = torch.nn.functional.grid_sample(x, torch.nn.functional.affine_grid(A, x.shape, align_corners=False), padding_mode="reflection", align_corners=False); l = rgb2lab(x); m, s = l.mean((2, 3), True), l.std((2, 3), keepdim=True) + 1
    m2 = torch.cat([(m[:, :1] + u(-55, 25, 1, 1, 1)).clamp(100, 240), m[:, 1:2] + u(-8, 10, 1, 1, 1), m[:, 2:] + u(-14, 18, 1, 1, 1)], 1); y = lab2rgb(((l - m) * u(.6, 1.9, 3, 1, 1) + m2).clamp(0, 255)); x = torch.where(u(0, 1, 1, 1, 1) < .85, y, x)
    x = torch.where(u(0, 1, 1, 1, 1) < .3, torchvision.transforms.functional.gaussian_blur(x, 7, float(np.random.uniform(.4, 1.4))), x); return (x - torch.tensor([.485, .456, .406], device="cuda")[:, None, None]) / torch.tensor([.229, .224, .225], device="cuda")[:, None, None]
def batches(tr, seed, stop):
    """A third CAA, a third plaques (the look-alike), a third neither. Within each, a person's share grows with the square root of their count, so no one brain dominates."""
    q = queue.Queue(16); G = []
    for m in (caa, plq, bg): ix = np.flatnonzero(m & tr); n = collections.Counter(who[ix]); w = np.array([n[p] ** -.5 for p in who[ix]]); G.append((ix, w / w.sum()))
    def work(k):
        r = np.random.default_rng([seed, k])
        while not stop.is_set(): b = np.concatenate([r.choice(ix, BS // 3, p=w) for ix, w in G]); q.put(([dec(i) for i in b], Y[b]))
    for k in range(9): threading.Thread(target=work, args=(k,), daemon=True).start()
    return q
def predict(m, ix, f=None):
    o = []; m.eval(); from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex, torch.no_grad(), torch.autocast("cuda"):
        for s in range(0, len(ix), 256): b = list(ex.map(lambda i: cv2.resize(f(dec(i)) if f else dec(i), (256, 256)), ix[s:s + 256])); o.append(torch.sigmoid(m(to_x(b))).float().cpu().numpy())
    return np.concatenate(o)
if __name__ == "__main__":
    P = np.zeros((len(R), 3), "f4"); torch.backends.cudnn.benchmark = True
    print("held-out CAA per group", [int((caa & (F == k)).sum()) for k in range(5)], flush=True)
    for k in range(5):
        torch.manual_seed(k); np.random.seed(k); m = net(); s = torch.load(os.path.expanduser("~/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth"), weights_only=True); s = {a: b for a, b in s.items() if not a.startswith("fc")}; m.load_state_dict(s, strict=False); m.cuda().train()
        o = torch.optim.AdamW(m.parameters(), LR, weight_decay=.05); sc = torch.optim.lr_scheduler.OneCycleLR(o, LR, STEPS); g = torch.amp.GradScaler(); stop = threading.Event(); q = batches(F != k, k, stop); t = time.time(); a = 0
        for i in range(STEPS):
            b, y = q.get()
            with torch.autocast("cuda"): l = torch.nn.functional.binary_cross_entropy_with_logits(m(aug(b)), torch.from_numpy(y).cuda())
            g.scale(l).backward(); g.step(o); g.update(); sc.step(); o.zero_grad(); a += l.item()
            if (i + 1) % (STEPS // 3) == 0: print(k, i + 1, "loss", round(a / (STEPS // 3), 3), round(time.time() - t), "s", flush=True); a = 0
        stop.set(); [q.get() for _ in range(q.qsize())]
        torch.save(m.state_dict(), OUT + f"m{k}{'_smoke' if SM else ''}.pth"); v = np.flatnonzero(F == k); P[v] = predict(m, v)
    pd.DataFrame(dict(imagename=R.imagename, who=who, fold=F, kind=np.select([caa, plq], ["CAA", "plaque"], "none"), p=P[:, 0])).to_csv("heldout_smoke.csv" if SM else "heldout.csv", index=False); print("held-out ranking", round(roc_auc_score(caa, P[:, 0]), 3), "DONE", flush=True)
