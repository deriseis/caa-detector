"""Round 2: two candidates, doubtful squares never used for teaching. Same people split, same picture changes as version 1. Teaching pictures only. usage: train2.py steps A B"""
import os, sys, copy; sys.path.insert(0, "E:/CAA Tissue Explorer/caa-detector"); os.chdir(sys.path[0]); av = sys.argv[:]; sys.argv = av[:1]
import common, zipfile, threading as th; REAL = common.T; common.T = "WORK/ssd/"  # working copy on the fast drive; pictures are read when needed, not held in memory
keep_ = zipfile.ZipFile.read; zipfile.ZipFile.read = lambda z, n: str(n)
import train as t; from train import *
zipfile.ZipFile.read = keep_; import cv2, numpy as np
T = REAL; C_ = common.T + "unpacked.npy"; N_ = len(R)  # every picture unpacked once, so later passes need almost no processor time
if not os.path.exists(C_):
    from concurrent.futures import ThreadPoolExecutor; M_ = np.lib.format.open_memmap(C_ + ".part.npy", "w+", "u1", (N_, 256, 256, 3)); s_ = time.time()
    def put(i): x = cv2.imdecode(np.frombuffer(t.Z.read(t.J[i]), "u1"), 1); assert x.shape == (256, 256, 3); M_[i] = x
    with ThreadPoolExecutor(5) as ex:
        for a_ in range(0, N_, 8000): list(ex.map(put, range(a_, min(N_, a_ + 8000)))); print("unpacked", min(N_, a_ + 8000), round(time.time() - s_), "s", flush=True)
    M_.flush(); del M_; os.rename(C_ + ".part.npy", C_)
M_ = np.load(C_, mmap_mode="r"); assert len(M_) == N_; t.dec = dec = lambda i: np.array(M_[i])
STEPS = int(av[1]); doubt = (R.CAA.values < .5) & ((R.CAA.values > 0) | (R.notsure.values > 0)); no = bg & ~doubt & (R.negative.values >= .5)
t.caa, t.plq, t.bg = caa & (R.notsure.values == 0), plq & ~doubt, no; print("teaching squares", t.caa.sum(), t.plq.sum(), t.bg.sum(), "left out", int((~(t.caa | t.plq | t.bg)).sum()), flush=True); O2 = T + "../v2/"
def make(a):
    if a == "A": m = net(); s = torch.load(os.path.expanduser("~/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth"), weights_only=True); m.load_state_dict({k: v for k, v in s.items() if not k.startswith("fc")}, strict=False); return m, 1e-3
    m = torchvision.models.convnext_tiny(weights=torchvision.models.ConvNeXt_Tiny_Weights.IMAGENET1K_V1); m.classifier[2] = torch.nn.Linear(768, 3); return m, 2e-4
for a in av[2:]:
    P = np.zeros(len(R), "f4"); torch.backends.cudnn.benchmark = True
    for k in range(5):
        torch.manual_seed(k); np.random.seed(k); m, lr = make(a); m.cuda().train(); e = copy.deepcopy(m).eval(); o = torch.optim.AdamW(m.parameters(), lr, weight_decay=.05); sc = torch.optim.lr_scheduler.OneCycleLR(o, lr, STEPS); g = torch.amp.GradScaler(); stop = threading.Event(); q = batches(F != k, 100 + k, stop); s = time.time(); L = 0
        for i in range(STEPS):
            b, y = q.get()
            X_, y, c_ = aug(b), torch.from_numpy(y).cuda(), 1 if a == "A" else 3; l = 0.
            for j in range(c_):  # version B goes through in three smaller parts so it fits on the card
                with torch.autocast("cuda"): l_ = torch.nn.functional.binary_cross_entropy_with_logits(m(X_[j::c_]), y[j::c_]) / c_
                g.scale(l_).backward(); l = l + l_.detach()
            g.unscale_(o); torch.nn.utils.clip_grad_norm_(m.parameters(), 5.); g.step(o); g.update(); sc.step(); o.zero_grad(); L += l.item(); d = min(.995, i / (i + 20))
            with torch.no_grad():
                for u, v in zip(e.state_dict().values(), m.state_dict().values()): u.lerp_(v, 1 - d) if u.dtype.is_floating_point else u.copy_(v)
        stop.set(); [q.get() for _ in range(q.qsize())]; n = f"{a}{k}" if STEPS > 100 else f"{a}{k}_trial"; torch.save(e.state_dict(), O2 + n + ".pth"); v = np.flatnonzero(F == k); v = v if STEPS > 100 else v[:512]; P[v] = predict(e, v)[:, 0]
        print(a, k, "loss", round(L / STEPS, 3), "unseen people rank", round(roc_auc_score(caa[v], P[v]), 3) if caa[v].any() else None, round(time.time() - s), "s", round(torch.cuda.max_memory_allocated() / 1e9, 1), "GB", flush=True)
        if STEPS <= 100: break
    if STEPS > 100: pd.DataFrame(dict(imagename=R.imagename, p=P)).to_csv(f"v2/heldout_{a}.csv", index=False)
print("DONE", flush=True)
