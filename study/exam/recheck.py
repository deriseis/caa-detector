"""Written separately from score4.py: plain csv reading and sklearn's own kappa. Plus: a random sample rescored one picture at a time, and pictures of the mistakes."""
import csv, sys, io, zipfile, random, numpy as np; from collections import Counter; from sklearn.metrics import cohen_kappa_score as ck
D="D:/Research Data/CAA Tissue Explorer/caa-detector/"; M=D+"exam4-SEALED/marks/"; call={r["imagename"]:r for r in csv.DictReader(open("E:/CAA Tissue Explorer/caa-detector/exam4/calls4.csv"))}; E=[{} for _ in range(5)]
for i in range(5):
    for r in csv.DictReader(open(M+f"f{i+1}.csv")): E[i].setdefault(r["imagename"],float(r["CAA"])>.99)
new=[k for k in call if k.startswith("cw") or "UTSW" in k]; print("squares",len(new),"slides",len({k.split('/')[0] for k in new}))
for nm,K in (("both",new),("Pittsburgh",[k for k in new if k.startswith("cw")]),("UTSW",[k for k in new if "UTSW" in k])):
    c=[int(call[k]["call"]) for k in K]; e=[[int(x[k]) for k in K] for x in E]; each=[ck(c,x) for x in e]; h=[np.mean([ck(e[i],e[j]) for j in range(5) if j!=i]) for i in range(5)]; print(nm,"ours with each expert",np.round(each,3).tolist(),"mean",round(np.mean(each),3),"| experts",np.round(h,3).tolist(),"| our rank among the six:",1+sum(x>np.mean(each) for x in h))
v={k:sum(x[k] for x in E) for k in call}; print("calls against votes",sorted(Counter((v[k],int(call[k]["call"])) for k in new).items()))
fa=[k for k in new if v[k]==0 and call[k]["call"]=="1"]; mi=[k for k in new if v[k]>=3 and call[k]["call"]=="0"]; print("false alarms by slide",Counter(k.split('/')[0] for k in fa).most_common(8)); print("misses by slide",Counter(k.split('/')[0] for k in mi).most_common(8))
part=[k for k in fa]; F=[{} for _ in range(5)]
for i in range(5):
    for r in csv.DictReader(open(M+f"f{i+1}.csv")): F[i].setdefault(r["imagename"],float(r["CAA"]))
print("false alarms where an expert had marked PART of a CAA vessel in the square:",sum(any(0<f[k]<=.99 for f in F) for k in fa),"of",len(fa))
sys.path[:0]=["E:/CAA Tissue Explorer/caa-detector","E:/CAA Tissue Explorer/caa-detector/v2","E:/CAA Tissue Explorer/caa-detector/exam4"]; sys.argv=["x"]
import cv2, torch, torchvision; from tint import brownify; from common import net; Z=zipfile.ZipFile(D+"exam4-SEALED/tile_seg.zip"); raw=lambda k: cv2.imdecode(np.frombuffer(Z.read("tile_seg/blobs/"+k),"u1"),1)
def mk(a,k): m=net() if a=="A" else torchvision.models.convnext_tiny(); (a=="B") and m.classifier.__setitem__(2,torch.nn.Linear(768,3)); m.load_state_dict(torch.load(D+f"v3/{a}{k}_final.pth",weights_only=True)); return m.cuda().eval()
N=[[mk(a,k) for a in "AB"] for k in range(5)]; random.seed(1); smp=random.sample(new,60)+random.sample(fa,10)+random.sample(mi,10); mean=torch.tensor([.485,.456,.406]).view(1,3,1,1); sd=torch.tensor([.229,.224,.225]).view(1,3,1,1); d=[]; fl=0
with torch.no_grad():
    for k in smp: x=((torch.from_numpy(brownify(raw(k))[...,::-1].copy()).permute(2,0,1)[None].float()/255-mean)/sd).cuda(); s=float(np.median([np.mean([m(x)[0,0].item() for m in g]) for g in N])); d.append(abs(s-float(call[k]["score"]))); fl+=(s>0)!=(call[k]["call"]=="1")
print("rescored one at a time:",len(smp),"biggest difference",round(max(d),3),"answers changed",fl)
def sheet(K,p,n=36):
    K=random.sample(K,min(n,len(K))); t=[]
    for k in K: i=raw(k).copy(); cv2.putText(i,f"{'Pitt' if k.startswith('cw') else 'UTSW'} {v[k]}/5 {float(call[k]['score']):.1f}",(4,18),0,.55,(0,0,0),2); t.append(cv2.resize(i,(190,190),interpolation=cv2.INTER_AREA))
    while len(t)%9: t.append(np.full((190,190,3),255,"u1"))
    return np.vstack([np.hstack(t[j:j+9]) for j in range(0,len(t),9)])
bar=np.zeros((10,1710,3),"u1"); cv2.imwrite("E:/CAA Tissue Explorer/caa-detector/exam4/after/look.png",np.vstack([sheet([k for k in new if v[k]>=3 and call[k]["call"]=="1"],0,18),bar,sheet(fa,0,27),bar,sheet(mi,0,27)]))
