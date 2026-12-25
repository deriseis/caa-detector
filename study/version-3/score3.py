"""Practice score of version 3 against version 2, both read the same way (A and B averaged, middle of the same three splits, pictures at the same zoom). Rules in PLAN3.md. usage: score3.py [splits, default 3]"""
import sys, os, json; NS = int(sys.argv[1]) if len(sys.argv) > 1 else 3; sys.argv = sys.argv[:1]; sys.path[:0] = ["E:/CAA Tissue Explorer/caa-detector", "E:/CAA Tissue Explorer/caa-detector/v2"]; os.chdir(sys.path[0])
from score import *; from scan import model, windows, O as V2; D3 = V2 + "../v3/"; Zm = json.load(open("v3/zoom.json")); K, E, tool = truth(); V = E.sum(1); ix = {k: i for i, k in enumerate(K)}; site = np.array([SITES[re.search(r"(\ds)-", k).group(1)] for k in K]); who = np.array([re.search(r"\ds-(\d+)", k).group(1) for k in K]); cut = json.load(open("ready2.json"))["cut"]
f = D3 + "v2_zoomed.npy"
if not os.path.exists(f):
    M = [[model(a, k) for a in "AB"] for k in range(5)]; o = []
    for k, s in zip(K, site):
        x = cv2.imread(W + "prospective_validation_images/" + k); x = x if Zm[s] == 1 else cv2.resize(x, None, fx=Zm[s], fy=Zm[s], interpolation=cv2.INTER_AREA)
        with torch.no_grad(), torch.autocast("cuda"): w = windows(x); o.append([(sum(m(w)[:, 0].float() for m in ms) / 2).max().item() for ms in M])
    np.save(f, np.array(o))
v2 = np.load(f); base = np.median(v2[:, :NS], 1)
def v3(sets):
    o = np.full((len(K), NS), np.nan)
    for k in range(NS):
        for n in sets:
            a, b = (np.load(D3 + f"{c}{k}_{n}.npz", allow_pickle=True) for c in "AB"); assert list(a["pic"]) == list(b["pic"])
            for p, x, y in zip(a["pic"], a["s"], b["s"]): assert np.isnan(o[ix[str(p)], k]); o[ix[str(p)], k] = ((np.asarray(x, "f4") + np.asarray(y, "f4")) / 2).max()
    assert not np.isnan(o).any(); return np.median(o, 1)
def outcut(s, g):  # cut-off for each held-back group chosen on everyone else
    c = np.zeros(len(s), bool)
    for q in np.unique(g): m = g != q; t = np.unique(s[m]); t = (t[1:] + t[:-1]) / 2; b = t[int(np.argmax([agree(s[m] > z, E[m]) for z in t]))]; c[~m] = s[~m] > b
    return c
R = {}
def show(nm, call, s=None):
    y, n = V >= 3, V == 0; r = dict(agreement=round(agree(call, E), 3), found=f"{int((call & y).sum())}/{int(y.sum())}", false_alarms=f"{int((call & n).sum())}/{int(n.sum())}", ranking=None if s is None else round(roc_auc_score(y[y | n], s[y | n]), 3), by_hospital={h: dict(agreement=round(agree(call[site == h], E[site == h]), 3), found=int((call & y & (site == h)).sum()), false=int((call & n & (site == h)).sum())) for h in SITES.values()}); R[nm] = r; print(nm, json.dumps(r)); return r
print("experts with each other", [round(x, 3) for x in human(E)]); show("published tool", tool); show("version 2 as tested (no zoom fix)", pd.read_csv("calls2.csv").set_index("picture").loc[K].call.values.astype(bool))
b = show("version 2, zoom fixed", base > cut, base); P = v3([f"people{j}" for j in range(5)]); p = show("version 3, people held back", P > cut, P); H = v3([h.replace(" ", "") for h in SITES.values()]); h = show("version 3, whole hospital held back", H > cut, H)
show("version 2 zoom fixed, cut chosen on other people", outcut(base, who), base); show("version 3 people held back, cut chosen on other people", outcut(P, who), P); show("version 2 zoom fixed, cut chosen at other hospitals", outcut(base, site), base); show("version 3 hospital held back, cut chosen at other hospitals", outcut(H, site), H)
r = np.random.default_rng(0); U = np.unique(who); w = {u: np.flatnonzero(who == u) for u in U}; d = [agree(P[j] > cut, E[j]) - agree(base[j] > cut, E[j]) for j in (np.concatenate([w[u] for u in r.choice(U, len(U))]) for _ in range(2000))]; R["gap v3 people - v2"] = [round(float(x), 3) for x in np.percentile(d, [5, 50, 95])]; print("gap, people held back minus version 2, 90% range", R["gap v3 people - v2"])
q = lambda x: int(x["found"].split("/")[0]); T = {"agreement higher, people held back": p["agreement"] > b["agreement"], "still finds 70 of 72": q(p) >= 70, "UC Irvine false alarms not up": p["by_hospital"]["UC Irvine"]["false"] <= b["by_hospital"]["UC Irvine"]["false"], "new hospital not worse by more than 0.03": h["agreement"] >= b["agreement"] - .03}; R["rules"] = T; R["take version 3 on"] = all(T.values()); print(T, "TAKE VERSION 3 ON:", R["take version 3 on"])
pd.DataFrame(dict(picture=K, votes=V, hospital=site, v2=base, v3_people=P, v3_hospital=H)).to_csv(f"v3/practice_scores{'' if NS == 3 else NS}.csv", index=False); json.dump(R, open(f"v3/practice{'' if NS == 3 else NS}.json", "w"), indent=1, default=bool)
