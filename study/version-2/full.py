"""Rebuild the authors' full 1536-pixel pictures from the original slides and find where each labelled square sits in them. Colour step and blob finder follow keiserlab/plaquebox-paper notebooks 1.1 and 1.2. Teaching slides only. usage: full.py 4930 5001 ..."""
import sys, glob, zipfile, re, numpy as np, pandas as pd, cv2, openslide; sys.path.insert(0, "E:/CAA Tissue Explorer/caa-detector/v2")
from concurrent.futures import ThreadPoolExecutor
SL = "D:/Research Data/CAA Tissue Explorer/caa-detector/slides/"; OUT = "D:/Research Data/CAA Tissue Explorer/caa-detector/pictures/"; Zp = "WORK/ssd/joined.zip"
def lab(x): return cv2.cvtColor(x.astype("f4") / 255, cv2.COLOR_BGR2LAB)
def raw(s, r, c, f):
    n = 1536 * f; w, h = s.dimensions; a = np.asarray(s.read_region((c * n, r * n), 0, (n, n))); o = a[..., 2::-1].copy(); o[a[..., 3] == 0] = 255; return o if f == 1 else cv2.resize(o, (1536, 1536), interpolation=cv2.INTER_AREA)
def blobs(im):
    """Centres of the authors' candidate spots."""
    s = cv2.resize(im, (768, 768)); k = cv2.getStructuringElement(cv2.MORPH_CROSS, (5, 5)); m = cv2.inRange(cv2.cvtColor(s, cv2.COLOR_BGR2HSV), np.array([0, 10, 0]), np.array([40, 255, 220])); nz = cv2.countNonZero(m)
    if nz > .25 * m.size: m = cv2.erode(m, k)
    M = lambda x, o: cv2.morphologyEx(x, o, k); c = M(M(m, cv2.MORPH_CLOSE), cv2.MORPH_OPEN)
    if cv2.countNonZero(c) > nz: c = M(M(m, cv2.MORPH_OPEN), cv2.MORPH_CLOSE)
    n, l, st, _ = cv2.connectedComponentsWithStats(c, connectivity=8); o = []; big = np.zeros_like(c)
    for i in range(1, n):
        if st[i, 4] > 1600: big[l == i] = 255
        elif st[i, 4] > 100: o.append(st[i, :4])
    if big.any():
        e = np.ones((8, 8), "u1"); g = cv2.morphologyEx(big, cv2.MORPH_CLOSE, e); d = cv2.distanceTransform(g, cv2.DIST_L2, 5); fg = (d > .4 * d.max()).astype("u1") * 255; u = cv2.subtract(cv2.dilate(g, e, iterations=3), fg); _, q = cv2.connectedComponents(fg); q += 1; q[u == 255] = 0; q = cv2.watershed(s, q)
        for i in range(2, q.max() + 1):
            y, x = np.where(q == i)
            if len(y) > 100: o.append((x.min(), y.min(), x.max() - x.min(), y.max() - y.min()))
    return [(int(np.clip(2 * a + w, 128, 1408)) - 128, int(np.clip(2 * b + h, 128, 1408)) - 128) for a, b, w, h in o]
if __name__ == "__main__":
    from real import D; import os; os.makedirs(OUT, exist_ok=True); Z = zipfile.ZipFile(Zp); nm = {"/".join(i.split("/")[-2:]).replace("/neg_", "/"): i for i in Z.namelist() if i.lower().endswith(".jpg")}
    for p in sys.argv[1:]:
        s = openslide.OpenSlide(glob.glob(SL + f"*{p}*.svs")[0]); f = 2 if float(s.properties.get("openslide.objective-power", 20)) > 30 else 1; g = D[D.who == int(p)].copy(); rc = g.pic.str.extract(r"_(\d+)_(\d+)$").astype(int).values; g["r"], g["c"] = rc[:, 0], rc[:, 1]; print(p, s.dimensions, "shrink", f, len(g), "squares", g.pic.nunique(), "pictures", flush=True)
        dec = lambda n: cv2.imdecode(np.frombuffer(Z.read(nm[n]), "u1"), 1); G = lambda x: x.astype("f4").mean(2); P = [(k, int(v.r.iloc[0]), int(v.c.iloc[0]), v.imagename.tolist()) for k, v in g.groupby("pic")]; r = np.random.default_rng(0)
        def place(im, t):  # find a square inside a picture by its light and dark pattern, coarse then fine
            a, b = [cv2.resize(G(x), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA) for x in (im, t)]; q = cv2.minMaxLoc(cv2.matchTemplate(a, b, cv2.TM_CCOEFF_NORMED)); x, y = q[3][0] * 4, q[3][1] * 4; x0, y0 = max(0, x - 8), max(0, y - 8); w = G(im)[y0:y0 + 272, x0:x0 + 272]; q = cv2.minMaxLoc(cv2.matchTemplate(w, G(t), cv2.TM_CCOEFF_NORMED)); return q[1], x0 + q[3][0], y0 + q[3][1]
        def one(q):  # one picture at a time, so little memory is held
            im = raw(s, q[1], q[2], f); o = []
            for n in q[3]:
                t = dec(n); m, x, y = place(im, t); o.append((n, q[0], m, x, y, lab(im[y:y + 256, x:x + 256])[::16, ::16].reshape(-1, 3), lab(t)[::16, ::16].reshape(-1, 3)))
            return o
        with ThreadPoolExecutor(6) as ex: L = [x for o in ex.map(one, P) for x in o]
        ok = [x for x in L if x[2] > .9]; print("  squares found in the slide:", len(ok), "of", len(L), "| median match", round(float(np.median([x[2] for x in L])), 3), flush=True)
        A, B = np.concatenate([x[5] for x in ok]).astype("f8"), np.concatenate([x[6] for x in ok]).astype("f8"); K = [np.polyfit(A[:, i], B[:, i], 1) for i in range(3)]; print("  colour step recovered, left-over error", [round(float(np.abs(np.polyval(K[i], A[:, i]) - B[:, i]).mean()), 2) for i in range(3)], "steps", [np.round(k, 2).tolist() for k in K], flush=True); os.makedirs(OUT + p, exist_ok=True)
        def two(q):
            x = lab(raw(s, q[1], q[2], f)); im = (cv2.cvtColor(np.dstack([np.polyval(K[i], x[..., i]).astype("f4") for i in range(3)]), cv2.COLOR_LAB2BGR).clip(0, 1) * 255).round().astype("u1"); cv2.imwrite(OUT + f"{p}/{q[0].split('/')[-1]}.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 1]); return q[0], blobs(im)
        with ThreadPoolExecutor(6) as ex: Bl = dict(ex.map(two, P))
        h = np.array([min([max(abs(a - x[3]), abs(b - x[4])) for a, b in Bl[x[1]]], default=999) for x in ok if "neg_" not in nm[x[0]]]); print("  my copy of their spot finder lands within 12 pixels:", round(float((h <= 12).mean()), 3), "of", len(h), "| spots in all", sum(map(len, Bl.values())), "labelled", len(L), flush=True)
        pd.DataFrame([(k, i, *b) for k, v in Bl.items() for i, b in enumerate(v)], columns=["pic", "i", "x", "y"]).to_csv(OUT + p + "/spots.csv", index=False); pd.DataFrame([x[:5] for x in L], columns=["imagename", "pic", "match", "x", "y"]).to_csv(OUT + p + "/squares.csv", index=False); print("  saved", len(P), "pictures", flush=True)
