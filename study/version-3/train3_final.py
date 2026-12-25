"""Version 3, practice. Version 2's networks carry on learning from the 200 used test pictures, with some people (or a whole hospital) held back each time. See PLAN3.md. Can be stopped and started again.
usage: train3.py steps  (under 50 steps = trial, saves nothing that is used)"""
import sys, os, json, time, copy, queue, threading, collections; STEPS = int(sys.argv[1]); sys.argv = sys.argv[:1]
sys.path[:0] = ["E:/CAA Tissue Explorer/caa-detector", "E:/CAA Tissue Explorer/caa-detector/v2"]; os.chdir(sys.path[0])
from score import *; import train_parts as tp; from scan import model, windows, O as V2; OUT = V2 + "../v3/"; os.makedirs(OUT, exist_ok=True); TRIAL = STEPS < 50
Zm = json.load(open("v3/zoom.json")); I = W + "prospective_validation_images/"; K, E, _ = truth(); V = E.sum(1); site = np.array([SITES[re.search(r"(\ds)-", k).group(1)] for k in K]); who = np.array([re.search(r"\ds-(\d+)", k).group(1) for k in K])
IM = []
for k, s in zip(K, site): x = cv2.imread(I + k); assert x.shape == (1536, 1536, 3); z = Zm[s]; IM.append(x if z == 1 else cv2.resize(x, None, fx=z, fy=z, interpolation=cv2.INTER_AREA))
N = [load(W + f"prospective_annotations/NP{i}_annotations.pkl") for i in range(1, 5)]
def squares(i):
    """Every 256 square (step 64): share of experts who boxed CAA in it, and whether any CAA box touches it at all."""
    n = IM[i].shape[0]; z = Zm[site[i]]; g = np.arange(0, n - 255, 64); o = []
    B = [np.array([[b["x1"], b["y1"], b["x2"], b["y2"]] for b, c in m[K[i]] if c == "CAA"], "f4").reshape(-1, 4).clip(0, 1536) * z for m in N]
    for t in g:
        for l in g:
            sh, tch = 0, False
            for b in B:
                if not len(b): continue
                w = (np.minimum(b[:, 2], l + 256) - np.maximum(b[:, 0], l)).clip(0) * (np.minimum(b[:, 3], t + 256) - np.maximum(b[:, 1], t)).clip(0); a = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
                sh += bool(((w >= .5 * a) | (w >= .25 * 65536)).any()); tch |= bool((w > 0).any())
            o.append((i, t, l, sh / 4, tch))
    return o
S = np.array([q for i in range(len(K)) for q in squares(i)], "f4"); yes, clean = S[:, 3] >= .5, S[:, 4] == 0; pi = S[:, 0].astype(int)
def brown_share(q): i, t, l = q[:3].astype(int); x = cv2.cvtColor(IM[i][t:t + 256, l:l + 256], cv2.COLOR_BGR2HSV); return ((x[..., 0] < 25) & (x[..., 1] > 70) & (x[..., 2] < 200)).mean()
n0 = int(yes.sum()); yes[yes] = np.array([brown_share(q) for q in S[yes]]) >= .004; print('CAA squares left out because almost no brown is in them (loose boxes):', n0 - int(yes.sum()), 'of', n0, flush=True)
f = OUT + f"hard_{Zm['UC Irvine']}.npy"  # version 2's own score of each square: clean squares it finds tempting are shown more often
if not os.path.exists(f):
    M = [model(a, k) for a in "AB" for k in range(5)]; H = np.zeros(len(S), "f4")
    with torch.no_grad(), torch.autocast("cuda"):
        for s in range(0, len(S), 200): x = to_x([IM[int(i)][int(t):int(t) + 256, int(l):int(l) + 256] for i, t, l in S[s:s + 200, :3]]); H[s:s + 200] = (sum(m(x)[:, 0].float() for m in M) / 10).cpu().numpy()
    np.save(f, H); del M
H = np.load(f); print("squares", len(S), "CAA", int(yes.sum()), "clean", int(clean.sum()), "clean but tempting", int((clean & (H > 0)).sum()), {s: int((clean & (H > 0) & (site[pi] == s)).sum()) for s in SITES.values()}, flush=True)
P_ = sorted(set(zip(site, who))); rot = {p: j % 5 for s in SITES.values() for j, p in enumerate(sorted((q for q in P_ if q[0] == s), key=lambda q: (-int(V[(who == q[1]) & (site == s)].sum()), q[1])))}; PF = np.array([rot[(s, w)] for s, w in zip(site, who)])
SETS = {"final": np.zeros(len(K), bool)}  # nobody held back: the version that goes to the exam
def pool(m, hard=False):
    ix = np.flatnonzero(m); c = collections.Counter(who[pi[ix]]); w = np.array([c[p] ** -.5 for p in who[pi[ix]]]); w = w * (1 / (1 + np.exp(-H[ix])) + .002) if hard else w; return ix, w / w.sum()
def stream(tr, k, seed, stop):
    q = queue.Queue(8); G = [pool(yes & tr), pool(clean & tr, True), pool(clean & tr)]
    def work(j):
        r = np.random.default_rng([seed, j])
        while not stop.is_set():
            b, y = tp.batch(r, k, 48); c = np.concatenate([r.choice(ix, 16, p=w) for ix, w in G])
            b += [IM[int(i)][int(t):int(t) + 256, int(l):int(l) + 256] for i, t, l in S[c, :3]]; q.put((b, np.concatenate([y, np.stack([S[c, 3]] + [np.full(48, -1.)] * 2, 1)]).astype("f4")))  # -1 = no label, not counted
    for j in range(5): threading.Thread(target=work, args=(j,), daemon=True).start()
    return q
torch.backends.cudnn.benchmark = True
for k in range(5):
    for nm, held in SETS.items():
        for a in "AB":
            fn = OUT + f"{a}{k}_{nm.replace(' ', '')}.npz"
            if os.path.exists(fn) and not TRIAL: continue
            torch.manual_seed(k); np.random.seed(k); m = model(a, k).train(); e = copy.deepcopy(m).eval(); lr = 3e-4 if a == "A" else 6e-5; o = torch.optim.AdamW(m.parameters(), lr, weight_decay=.05); sc = torch.optim.lr_scheduler.OneCycleLR(o, lr, STEPS); g = torch.amp.GradScaler(); stop = threading.Event(); q = stream(~held[pi], k, 1000 + k, stop); s = time.time(); L = 0; c_ = 1 if a == "A" else 3
            for i in range(STEPS):
                b, y = q.get(); X_ = tp.aug(b); y = torch.from_numpy(y).cuda()
                for j in range(c_):
                    with torch.autocast("cuda"): l_ = torch.nn.functional.binary_cross_entropy_with_logits(m(X_[j::c_]), y[j::c_].clamp(min=0), reduction="none"); l_ = (l_ * (y[j::c_] >= 0)).sum() / (y >= 0).sum()
                    g.scale(l_).backward(); L += l_.item()
                g.unscale_(o); torch.nn.utils.clip_grad_norm_(m.parameters(), 5.); g.step(o); g.update(); sc.step(); o.zero_grad(); d = min(.99, i / (i + 20))
                with torch.no_grad():
                    for u, v in zip(e.state_dict().values(), m.state_dict().values()): u.lerp_(v, 1 - d) if u.dtype.is_floating_point else u.copy_(v)
            stop.set(); [q.get() for _ in range(q.qsize())]
            # nothing forgotten? the first hospital's people this split never saw
            v = np.array([j for j in tp.keep if tp.F[j] == k]); z = []
            with torch.no_grad(), torch.autocast("cuda"):
                for a0 in range(0, len(v), 200): z.append(e(to_x([cv2.resize(cv2.imdecode(np.frombuffer(tp.J[j], "u1"), 1), (256, 256)) for j in v[a0:a0 + 200]]))[:, 0].float().cpu().numpy())
            z = np.concatenate(z); old = model(a, k); zo = []
            with torch.no_grad(), torch.autocast("cuda"):
                for a0 in range(0, len(v), 200): zo.append(old(to_x([cv2.resize(cv2.imdecode(np.frombuffer(tp.J[j], "u1"), 1), (256, 256)) for j in v[a0:a0 + 200]]))[:, 0].float().cpu().numpy())
            zo = np.concatenate(zo); del old
            if not TRIAL: np.savez(fn, square=v, new=z, old=zo, caa=tp.caa[v], plaque=tp.plq[v]); torch.save(e.state_dict(), fn[:-4] + ".pth")
            print("final", a, k, "loss", round(L / STEPS, 3), "first hospital, unseen people: ranking new", round(roc_auc_score(tp.caa[v], z), 3), "old", round(roc_auc_score(tp.caa[v], zo), 3), round(time.time() - s), "s", flush=True)
print("DONE", flush=True)
