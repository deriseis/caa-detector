"""Second pass of full.py with the colour step fitted on 16-pixel block averages (single pixels had washed the brown out). Square positions are reused. usage: recolour.py 5001 ..."""
import sys; sys.path.insert(0, "E:/CAA Tissue Explorer/caa-detector/v2"); from full import *
Z = zipfile.ZipFile(Zp); nm = {"/".join(i.split("/")[-2:]).replace("/neg_", "/"): i for i in Z.namelist() if i.lower().endswith(".jpg")}; W_ = lambda x: cv2.resize(lab(x), (16, 16), interpolation=cv2.INTER_AREA).reshape(-1, 3)
for p in sys.argv[1:]:
    s = openslide.OpenSlide(glob.glob(SL + f"*{p}*.svs")[0]); f = 2 if float(s.properties.get("openslide.objective-power", 20)) > 30 else 1; S = pd.read_csv(OUT + p + "/squares.csv"); rc = lambda k: tuple(map(int, re.search(r"_(\d+)_(\d+)$", k).groups())); q = S[S.match > .95].sample(150, random_state=0)
    def pair(v): t = cv2.imdecode(np.frombuffer(Z.read(nm[v.imagename]), "u1"), 1); return W_(raw(s, *rc(v.pic), f)[v.y:v.y + 256, v.x:v.x + 256]), W_(t)
    with ThreadPoolExecutor(4) as ex: X = list(ex.map(pair, q.itertuples()))
    A, B = [np.concatenate(x).astype("f8") for x in zip(*X)]; K = [np.polyfit(A[:, i], B[:, i], 1) for i in range(3)]
    def two(k):
        x = lab(raw(s, *rc(k), f)); im = (cv2.cvtColor(np.dstack([np.polyval(K[i], x[..., i]).astype("f4") for i in range(3)]), cv2.COLOR_LAB2BGR).clip(0, 1) * 255).round().astype("u1"); cv2.imwrite(OUT + f"{p}/{k.split('/')[-1]}.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    with ThreadPoolExecutor(4) as ex: list(ex.map(two, S.pic.unique()))
    C = np.concatenate([W_(cv2.imread(OUT + f"{p}/{v.pic.split('/')[-1]}.png")[v.y:v.y + 256, v.x:v.x + 256]) for v in q.head(40).itertuples()]); b = B[:len(C)]; print(p, "steps", [np.round(k, 2).tolist() for k in K], "| mine v theirs", np.abs(C - b).mean(0).round(2), "| spread theirs", b.std(0).round(2), "mine", C.std(0).round(2), flush=True)
