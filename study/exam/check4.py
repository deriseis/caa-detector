"""Does the scoring behave? Made-up callers with known skill, on the real marks. Never touches a picture."""
import sys; sys.path.insert(0,"E:/CAA Tissue Explorer/caa-detector/exam4"); from score4 import *
K,sl,h,E,part,box,pl=marks(); v=E.sum(1); r=np.random.default_rng(0); br=r.random(len(K))
def t(nm,c): o=run(c,c+r.random(len(K))*.1,br,sl,h,E,part,pl,200); print(nm,"PASS" if o["PASS"] else "miss",o["two new hospitals"]["ours"],"bar",o["two new hospitals"]["bar"],list(o["marks"].values()),"flags right",o["two new hospitals"]["flagged_right"])
t("majority of experts",v>=3); [t(f"expert {i+1} copied",E[:,i]) for i in range(5)]; t("says no to all",v<0); t("says yes to all",v>=0)
t("majority, but misses 20%",(v>=3)&(r.random(len(K))>.2)); t("majority + 0.5% false alarms",(v>=3)|(r.random(len(K))<.005)); t("majority + 1% false alarms",(v>=3)|(r.random(len(K))<.01)); t("shuffled",r.permutation(v>=3))
