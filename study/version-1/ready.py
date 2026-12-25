"""Readiness check on people each network never saw, in the original colours and recoloured like each test hospital. Sets the one cut-off. Opens no expert marks."""
import json, pandas as pd; import train as t; from train import *
H = pd.read_csv("heldout_smoke.csv" if SM else "heldout.csv"); assert (H.imagename.values == R.imagename.values).all(); r = np.random.default_rng(0)
S = {}  # colours of each hospital, from the test pictures alone
for f in sorted(os.listdir(W + "prospective_validation_images")): x = cv2.cvtColor(cv2.imread(W + "prospective_validation_images/" + f)[::4, ::4], cv2.COLOR_BGR2LAB).reshape(-1, 3).astype("f4"); S.setdefault(SITES[re.search(r"(\ds)-", f).group(1)], []).append((x.mean(0), x.std(0)))
S = {k: tuple(np.mean(v, 0)) for k, v in S.items()}
big = [p for p, n in collections.Counter(who[caa]).items() if n >= (8 if SM else 20)]; ix = np.concatenate([r.permutation(np.flatnonzero(m & (who == p)))[:n] for p in big for m, n in ((caa, 120), (plq, 160), (bg, 160))])
z = np.concatenate([cv2.cvtColor(dec(i)[::8, ::8], cv2.COLOR_BGR2LAB).reshape(-1, 3) for i in r.choice(ix, 1500)]).astype("f4"); src = (z.mean(0), z.std(0)); V = {"original": H.p.values[ix]}
for s, (a, b) in S.items():
    v = np.zeros(len(ix))
    for k in range(5): m = net(); m.load_state_dict(torch.load(OUT + f"m{k}{'_smoke' if SM else ''}.pth", weights_only=True)); m.cuda(); j = np.flatnonzero(F[ix] == k); v[j] = predict(m, ix[j], lambda x: lab_shift(x, a, b, src))[:, 0]
    V["like " + s] = v
def fields(v, n=40):
    """Pretend test pictures: 60 squares from one person, half plaques and half neither, with 1 to 5 CAA squares in half of them. Score = the highest square."""
    q, y = [], []
    for p in big:
        g = {k: v[(who[ix] == p) & m[ix]] for k, m in (("c", caa), ("p", plq), ("b", bg))}
        for i in range(2 * n): o = [r.choice(g[k], 30) for k in "pb" if len(g[k])]; o += [r.choice(g["c"], r.integers(1, 6))] if i % 2 else []; q.append(np.concatenate(o).max()); y.append(i % 2)
    return np.array(q), np.array(y)
o = {"people": len(big), "squares": len(ix)}; Q = {}
for n, v in V.items():
    A = lambda m: round(float(np.mean([roc_auc_score(caa[ix][w], v[w]) for p in big if (w := (who[ix] == p) & (caa[ix] | m[ix])).any() and (~caa[ix][w]).any()])), 3); Q[n] = fields(v); o[n] = dict(CAA_v_all=A(~caa), CAA_v_plaque=A(plq))
al = np.concatenate([q for q, _ in Q.values()]); ay = np.concatenate([y for _, y in Q.values()]); T_ = np.unique(np.quantile(al, np.linspace(.02, .98, 193))); cut = float(T_[int(np.argmax([kappa(al > c, ay) for c in T_]))])
for n, (q, y) in Q.items(): o[n]["pretend_pictures_kappa"] = round(kappa(q > cut, y), 3)
o["cut"] = cut; o["READY"] = o["original"]["CAA_v_all"] >= .9 and o["original"]["CAA_v_plaque"] >= .9 and all(o[n]["CAA_v_plaque"] >= .85 and o[n]["pretend_pictures_kappa"] >= .5 for n in V); json.dump(o, open("ready_smoke.json" if SM else "ready.json", "w"), indent=1); print(json.dumps(o, indent=1))
