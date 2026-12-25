"""Run once on the 200 test pictures, only if ready.json says READY. Never opens the expert marks. A picture's score = its highest 256-pixel square, squares every 128 pixels, average of the five networks."""
import json, sys, pandas as pd; from common import *
SM = "smoke" in sys.argv; X = "_smoke" if SM else ""  # smoke = made-up noise pictures, never the test set
c = json.load(open(f"ready{X}.json")); assert SM or c["READY"], "not ready: stop"; assert not os.path.exists(f"calls{X}.csv"), "already run once"; P = W + "prospective_validation_images/"; M = []
for k in range(5): m = net(); m.load_state_dict(torch.load(T + f"../models/m{k}{X}.pth", weights_only=True)); M.append(m.cuda().eval())
o = []; g = range(0, 1281, 128)
for f in (["noise1", "noise2"] if SM else sorted(os.listdir(P))):
    im = np.random.default_rng(len(o)).integers(0, 255, (1536, 1536, 3), "u1") if SM else cv2.imread(P + f); x = to_x([im[a:a + 256, b:b + 256] for a in g for b in g])
    with torch.no_grad(), torch.autocast("cuda"): s = torch.stack([torch.sigmoid(m(x))[:, 0].float() for m in M]).mean(0).cpu().numpy()
    j = int(s.argmax()); o.append((f, s.max(), int(s.max() > c["cut"]), j // len(g) * 128, j % len(g) * 128, int((s > c["cut"]).sum())))
pd.DataFrame(o, columns=["picture", "score", "call", "top", "left", "squares_over"]).to_csv(f"calls{X}.csv", index=False); print("done", len(o))
