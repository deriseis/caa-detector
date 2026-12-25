"""Second half of same_answers.py: the packaged tool on the 200 used pictures, each read by practice networks that never saw that person."""
import sys, csv, zipfile, json, numpy as np; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
R="E:/CAA Tissue Explorer/release/caa-detector"; C="E:/CAA Tissue Explorer/caa-detector"; sys.path.insert(0,R); import caa_detect as t; import cv2, torch
D9="D:/Research Data/CAA Tissue Explorer/caa-detector/"; det=t.Detector(t.get_weights())
sys.path[:0]=[C,C+"/v2"]; sys.argv=["x"]; from score import *; K,E,_=truth(); V=E.sum(1); site=np.array([SITES[re.search(r"(\ds)-",k).group(1)] for k in K]); mpp={"UCLA":.5,"UC Davis":.5,"UC Irvine":.274}; import caa_detect as t
hold={}
for j in range(5):
    for p in np.load(D9+f"v3/A0_people{j}.npz",allow_pickle=True)["pic"]: hold[str(p)]=j
S=np.zeros(len(K))
for j in range(5):
    det.pairs=[]
    for k in range(3):
        q=[]
        for a in "AB": m=t.build(a); m.load_state_dict(torch.load(D9+f"v3/{a}{k}_people{j}.pth",weights_only=True)); q.append(m.cuda().eval())
        det.pairs.append(q)
    for i,k in enumerate(K):
        if hold[k]==j: S[i]=det.picture(t.read(W+"prospective_validation_images/"+k),mpp[site[i]])[1]
c=S>t.CUT_PICTURE; y,n=V>=3,V==0; o=dict(agreement=round(agree(c,E),3),bar=round(min(human(E)),3),found=f"{int((c&y).sum())}/{int(y.sum())}",false_alarms=f"{int((c&n).sum())}/{int(n.sum())}",by_hospital={h:round(agree(c[site==h],E[site==h]),3) for h in SITES.values()}); json.dump(o,open(C+"/v3/practice_tool.json","w"),indent=1); print("whole-picture mode, practice:",o)
