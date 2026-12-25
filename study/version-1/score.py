"""The one scoring. usage: score.py calls.csv  (columns: picture, score, call). Everything here was fixed before any test picture was scored."""
import sys, re, json, numpy as np, pandas as pd, cv2
from common import *
from sklearn.metrics import roc_auc_score
def human(E): return [np.mean([kappa(E[:, i], E[:, j]) for j in range(4) if j != i]) for i in range(4)]
def agree(c, E): return float(np.mean([kappa(c, E[:, j]) for j in range(4)]))
def run(K, call, tool, E, brown, score=None, n=4000):
    who = np.array([re.search(r"\ds-(\d+)", k).group(1) for k in K]); site = np.array([SITES[re.search(r"(\ds)-", k).group(1)] for k in K]); clean = site != "UC Davis"; votes = E.sum(1); o = {}
    for nm, m in (("all", np.ones(len(K), bool)), ("no shared hospital", clean)):
        h = human(E[m]); o[nm] = dict(pictures=int(m.sum()), experts=[round(x, 3) for x in h], bar=round(min(h), 3), ours=round(agree(call[m], E[m]), 3), tool=round(agree(tool[m], E[m]), 3), brown_best=round(max(agree(brown[m] > t, E[m]) for t in np.unique(brown[m])), 3))
    r = np.random.default_rng(0); P = np.unique(who); ix = {p: np.flatnonzero(who == p) for p in P}; d = []; a = []
    for _ in range(n): j = np.concatenate([ix[p] for p in r.choice(P, len(P))]); x = agree(call[j], E[j]); d.append(x - agree(tool[j], E[j])); a.append(x)
    o["ours minus tool"] = dict(gap=round(o["all"]["ours"] - o["all"]["tool"], 3), low90=round(float(np.percentile(d, 5)), 3), high90=round(float(np.percentile(d, 95)), 3)); o["ours, 95% range"] = [round(float(x), 3) for x in np.percentile(a, [2.5, 97.5])]
    yes, no = votes >= 3, votes == 0
    for nm, c in (("ours", call), ("tool", tool)): o[nm + " detail"] = dict(found_of_clear=f"{int((c & yes).sum())}/{int(yes.sum())}", false_alarms=f"{int((c & no).sum())}/{int(no.sum())}", by_site={s: round(agree(c[site == s], E[site == s]), 3) for s in SITES.values()})
    if score is not None: o["ranking, clear yes v clear no"] = round(roc_auc_score(yes[yes | no], score[yes | no]), 3)
    A, C = o["all"], o["no shared hospital"]
    o["marks"] = {"1 agrees like an expert": A["ours"] >= A["bar"], "2 beats the existing tool": o["ours minus tool"]["low90"] > 0, "3 beats amount of brown": A["ours"] > A["brown_best"], "4 holds where no person can be shared": C["ours"] >= C["bar"]}; o["PASS"] = all(o["marks"].values()); return o
def truth():
    N = [load(W + f"prospective_annotations/NP{i}_annotations.pkl") for i in range(1, 5)]; K = sorted(N[0]); E = np.array([[any(c == "CAA" for _, c in n[k]) for n in N] for k in K])
    p = load(D + "wong-2023-tool/extra/prospective_validation_predictions.pkl"); assert set(K) <= set(p), "tool file does not cover all pictures"; return K, E, np.array([any(l == "CAA" for _, l in p[k]) for k in K])
def brown(K):
    o = []
    for k in K: x = cv2.cvtColor(cv2.imread(W + "prospective_validation_images/" + k), cv2.COLOR_BGR2HSV); o.append(((x[..., 0] < 25) & (x[..., 1] > 70) & (x[..., 2] < 170)).mean())
    return np.array(o)
if __name__ == "__main__":
    K, E, t = truth(); c = pd.read_csv(sys.argv[1]).set_index("picture").loc[K]; o = run(K, c.call.values.astype(bool), t, E, brown(K), c.score.values); json.dump(o, open("result.json", "w"), indent=1, default=bool); print(json.dumps(o, indent=1, default=bool))
