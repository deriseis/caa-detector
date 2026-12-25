"""Readiness of the second try. See PLAN2.md. usage: ready2.py [smoke]"""
import sys, json; SM = "smoke" in sys.argv; sys.argv = sys.argv[:1]; sys.path[:0] = ["E:/CAA Tissue Explorer/caa-detector", "E:/CAA Tissue Explorer/caa-detector/v2"]
from scan import *; import real
Q = real.pictures(); Q = Q[Q.state != "doubt"]; Q["short"] = [k.split("/")[-1] for k in Q.index]; big = sorted(int(os.path.basename(d)) for d in glob.glob(P + "*")); Q = Q[Q.who.isin(big)]
sp = pd.concat([pd.read_csv(f) for f in glob.glob(P + "*/spots.csv")]); Q["spots"] = sp.groupby("pic").size().reindex(Q.index).fillna(0); Q["well"] = Q.yes | (Q.n >= .5 * Q.spots)
r_ = np.random.default_rng(0); Q = pd.concat([Q[Q.yes]] + [g.iloc[r_.permutation(len(g))[:40]] for w in (True, False) for _, g in Q[~Q.yes & (Q.well == w)].groupby("who")])  # up to 40 well marked and 40 other clean pictures a person
st = lambda x: (lambda z: (z.mean(0), z.std(0)))(cv2.cvtColor(x[::4, ::4], cv2.COLOR_BGR2LAB).reshape(-1, 3).astype("f4"))
S = {}
for f in sorted(os.listdir(W + "prospective_validation_images")): S.setdefault(SITES[re.search(r"(\ds)-", f).group(1)], []).append(st(cv2.imread(W + "prospective_validation_images/" + f)))
S = {k: tuple(np.mean(v, 0)) for k, v in S.items()}; z = [st(cv2.imread(P + f"{r.who}/{r.short}.png")) for r in Q.sample(200, random_state=0).itertuples()]; src = tuple(np.mean(z, 0)); Q = Q.groupby(["who", "yes"]).head(4) if SM else Q
print("teaching colours", [np.round(x, 1).tolist() for x in src], {k: [np.round(x, 1).tolist() for x in v] for k, v in S.items()}, len(Q), "pictures", flush=True); R = []
for p in big:
    M = [model(a, fold[p]) for a in "AB"]; q = Q[Q.who == p]; t = time.time()
    with ThreadPoolExecutor(4) as ex, torch.no_grad(), torch.autocast("cuda"):
        for r, im in zip(q.itertuples(), ex.map(lambda n: cv2.imread(P + f"{p}/{n}.png"), q.short)):
            for k, v in {"original": None, **S}.items(): x = windows(im if v is None else lab_shift(im, *v, src)); R.append((p, r.yes, r.well, k, float(sum(m(x)[:, 0].float() for m in M).max() / 2)))
    print(p, len(q), round(time.time() - t), "s", flush=True)
R = pd.DataFrame(R, columns=["who", "yes", "well", "style", "s"]); X = "_smoke" if SM else ""; R.to_csv(f"ready2_scores{X}.csv", index=False)
C = np.unique(np.quantile(R.s, np.linspace(.005, .998, 400))); ps = [p for p in big if R[(R.who == p) & R.yes].size and R[(R.who == p) & ~R.yes & R.well].size]
def tab(d): return np.array([[(g.s[g.yes].values > c).mean() - (g.s[~g.yes].values > c).mean() for c in C] for p in ps for g in [d[d.who == p]]]), np.array([[(g.s[g.yes].values > c).mean() for c in C] for p in ps for g in [d[d.who == p]]])
o = {"people": len(ps), "pictures": int(len(R) / 4)}; al, _ = tab(R[R.well]); cut = float(C[int(np.argmax(al.mean(0)))]); pick = [int(np.argmax(np.delete(al, i, 0).mean(0))) for i in range(len(ps))]
for k in ["original", *S]:
    d = R[R["style"] == k]; o[k] = {}
    for n, e in (("well marked", d[d.well]), ("all", d)): g, f = tab(e); g, f = [np.mean([v[i, pick[i]] for i in range(len(ps))]) for v in (g, f)]; o[k][n] = dict(found=round(float(f), 3), false=round(float(f - g), 3), agreement=round(float(g), 3))
o["cut"] = cut; o["READY"] = bool(all(o[k]["well marked"]["agreement"] >= .8 and o[k]["all"]["agreement"] >= .7 for k in ["original", *S])); json.dump(o, open(f"ready2{X}.json", "w"), indent=1); print(json.dumps(o, indent=1))
