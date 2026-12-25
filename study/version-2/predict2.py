"""Run once on the 200 test pictures, only if ready2.json says READY. Never opens the expert marks. See PLAN2.md. usage: predict2.py [smoke]"""
import sys, json; SM = "smoke" in sys.argv; sys.argv = sys.argv[:1]; sys.path[:0] = ["E:/CAA Tissue Explorer/caa-detector", "E:/CAA Tissue Explorer/caa-detector/v2"]
from scan import *; X = "_smoke" if SM else ""  # smoke = made-up noise pictures, never the test set
c = json.load(open(f"ready2{X}.json")); assert SM or c["READY"], "not ready: stop"; assert not os.path.exists(f"calls2{X}.csv"), "already run once"; I = W + "prospective_validation_images/"; M = [[model(a, k) for a in "AB"] for k in range(5)]; o = []
for f in (["noise1", "noise2"] if SM else sorted(os.listdir(I))):
    im = np.random.default_rng(len(o)).integers(0, 255, (1536, 1536, 3), "u1") if SM else cv2.imread(I + f); assert im.shape == (1536, 1536, 3), (f, im.shape)
    with torch.no_grad(), torch.autocast("cuda"): x = windows(im); s = torch.stack([sum(m(x)[:, 0].float() for m in ms) / 2 for ms in M]).cpu().numpy()
    b = s.max(1); j = int(s.mean(0).argmax()); o.append((f, float(np.median(b)), int(np.median(b) > c["cut"]), int((b > c["cut"]).sum()), j // 11 * 128, j % 11 * 128))
pd.DataFrame(o, columns=["picture", "score", "call", "votes", "top", "left"]).to_csv(f"calls2{X}.csv", index=False); print("done", len(o))
