"""Before locking: same zoom at every hospital? Uses only squares NOBODY marked. Measures round blue cell nuclei. Also shows a few of them, to know what the stains look like."""
import sys, zipfile; sys.path.insert(0,"E:/CAA Tissue Explorer/caa-detector"); from common import *; import pandas as pd; from concurrent.futures import ThreadPoolExecutor
D4="D:/Research Data/CAA Tissue Explorer/caa-detector/exam4-SEALED/"; Z=zipfile.ZipFile(D4+"tile_seg.zip"); used=set(pd.read_csv(D4+"marks/b1.csv",usecols=["imagename"]).imagename); pre="tile_seg/blobs/"; A=set(Z.namelist()); print("all marked squares present:",all(pre+n in A for n in used)); ph1={n.split("/")[0] for n in used}
# a square nobody marked can still overlap a marked one, so only pictures (big tiles) with no marked square are used
big=lambda n: n.rsplit("_",1)[0]; busy={big(n) for n in used}; free=[n[len(pre):] for n in A if n.startswith(pre) and n.endswith(".jpg")]; free=[n for n in free if n.split("/")[0] in ph1 and n not in used and big(n) not in busy]; H=lambda n: "Pittsburgh" if n.startswith("cw") else "UT Southwestern" if "UTSW" in n else "UC Davis"
r=np.random.default_rng(0); T=[]
def width(im):
    x=cv2.cvtColor(cv2.GaussianBlur(im,(0,0),1.2),cv2.COLOR_BGR2LAB).astype("f4"); m=np.median(x.reshape(-1,3),0); d=((x[...,2]<m[2]-7)&(x[...,0]<m[0]-15)).astype("u1"); d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((3,3),"u1")); o=[]
    for c in cv2.findContours(d,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]:
        a=cv2.contourArea(c)
        if a>=40 and a/cv2.contourArea(cv2.convexHull(c))>.9 and 4*np.pi*a/cv2.arcLength(c,True)**2>.75: o.append(2*np.sqrt(a/np.pi))
    return o
for h in ("UC Davis","Pittsburgh","UT Southwestern"):
    f=[n for n in free if H(n)==h]; by={}; [by.setdefault(n.split("/")[0],[]).append(n) for n in f]; pick=[n for s in sorted(by) for n in r.choice(sorted(by[s]),min(250,len(by[s])),False)]; J=[Z.read(pre+n) for n in pick]
    with ThreadPoolExecutor(6) as ex: I=list(ex.map(lambda b: cv2.imdecode(np.frombuffer(b,"u1"),1),J)); w=list(ex.map(width,I))
    a=np.concatenate([q for q in w if len(q)]); lab=np.array([cv2.cvtColor(i,cv2.COLOR_BGR2LAB).reshape(-1,3).mean(0) for i in I]); print(h,"free squares",len(f),"slides",len(by),"looked at",len(pick),"| nuclei",len(a),"width px 25/50/75/90%",np.percentile(a,[25,50,75,90]).round(1).tolist(),"| average colour (LAB)",lab.mean(0).round(1).tolist(),flush=True); T.append(np.hstack([cv2.resize(I[j],(150,150),interpolation=cv2.INTER_AREA) for j in r.choice(len(I),12,False)])); T.append(np.hstack([cv2.resize(I[j],(150,150),interpolation=cv2.INTER_AREA) for j in r.choice(len(I),12,False)]))
cv2.imwrite("E:/CAA Tissue Explorer/caa-detector/exam4/unmarked-squares.png",np.vstack(T))
