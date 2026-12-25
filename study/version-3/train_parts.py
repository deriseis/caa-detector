"""The first hospital's teaching squares (Tang), kept in every lesson so nothing is forgotten. Same people split and labels as version 2."""
import sys, zipfile, collections, pandas as pd; from common import *
from concurrent.futures import ThreadPoolExecutor
C = ["CAA", "cored", "diffuse"]; Z = zipfile.ZipFile(T + "joined.zip"); nm = {"/".join(i.filename.split("/")[-2:]): i.filename for i in Z.infolist() if i.filename.lower().endswith(".jpg")}
R = pd.concat([pd.read_csv(T + f"{k}.csv") for k in ("train", "dev", "test")]).drop_duplicates("imagename"); R[C] = R[C].fillna(0).clip(0, 1); neg = {k.replace("/neg_", "/"): v for k, v in nm.items() if "/neg_" in k}
R = R[~(R.imagename.isin(neg) & R.imagename.isin(nm))]; nm = {**neg, **nm}; R = R[R.imagename.isin(nm)].reset_index(drop=True); R["who"] = R.imagename.map(person)
Y = R[C].values.astype("f4"); caa_ = Y[:, 0] >= .5; plq_ = ~caa_ & (Y[:, 1:].max(1) >= .5); doubt = (R.CAA.values < .5) & ((R.CAA.values > 0) | (R.notsure.values > 0))
caa, plq, bg = caa_ & (R.notsure.values == 0), plq_ & ~doubt, ~caa_ & ~plq_ & ~doubt & (R.negative.values >= .5); assert (caa.sum(), plq.sum(), bg.sum()) == (2266, 65469, 8613), "not the same lists as version 2"
h = pd.read_csv("E:/CAA Tissue Explorer/caa-detector/heldout.csv"); F = R.imagename.map(dict(zip(h.imagename, h.fold))).values; who = R.who.values
keep = np.flatnonzero(caa | bg); r = np.random.default_rng(0); pw = pd.Series(who[plq]).value_counts(); ix = np.flatnonzero(plq); keep = np.sort(np.concatenate([keep, r.choice(ix, 9000, False, p=(lambda w: w / w.sum())(np.array([pw[p] ** -.5 for p in who[ix]])))]))
J = {}; order = sorted(keep, key=lambda i: Z.getinfo(nm[R.imagename[i]]).header_offset)  # read in the order they lie on the disk
for i in order: J[i] = Z.read(nm[R.imagename[i]])
print("first hospital squares", len(J), round(sum(map(len, J.values())) / 1e9, 2), "GB in memory", flush=True); inn = np.zeros(len(R), bool); inn[keep] = True; G = {}
for k in range(5):
    G[k] = []
    for m in (caa, plq & inn, bg): j = np.flatnonzero(m & (F != k)); n = collections.Counter(who[j]); w = np.array([n[p] ** -.5 for p in who[j]]); G[k].append((j, w / w.sum()))
def batch(r, k, n): b = np.concatenate([r.choice(j, n // 3, p=w) for j, w in G[k]]); return [cv2.imdecode(np.frombuffer(J[i], "u1"), 1) for i in b], Y[b]
src = open("E:/CAA Tissue Explorer/caa-detector/train.py", encoding="utf-8").read(); a, b_ = src.index("def rgb2lab"), src.index("def batches"); exec(src[a:b_])  # the very same random picture changes as before
