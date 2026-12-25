"""Run ONCE on the 20,099 marked squares. Reads no marks except the list of names. usage: predict4.py [smoke]"""
import sys, os, json, zipfile; SM="smoke" in sys.argv; sys.argv=sys.argv[:1]; sys.path[:0]=["E:/CAA Tissue Explorer/caa-detector","E:/CAA Tissue Explorer/caa-detector/v2","E:/CAA Tissue Explorer/caa-detector/exam4"]; os.chdir(sys.path[0])
from common import *; import pandas as pd; from scan import model; from tint import brownify; from concurrent.futures import ThreadPoolExecutor
X="_smoke" if SM else ""; OUT=f"exam4/calls4{X}.csv"; assert SM or os.path.exists("LOCK4.txt"),"not locked"; assert SM or not os.path.exists(OUT),"already run once"; cut=json.load(open("exam4/cut.json"))["cut"] if not SM else 0.; D3="D:/Research Data/CAA Tissue Explorer/caa-detector/v3/"; D4="D:/Research Data/CAA Tissue Explorer/caa-detector/exam4-SEALED/"
def net3(a,k): m=model(a,k); m.load_state_dict(torch.load(D3+f"{a}{k}_final.pth",weights_only=True)); return m.cuda().eval()
M=[[net3(a,k) for a in "AB"] for k in range(5)]; hsv=lambda im:(lambda x:((x[...,0]<25)&(x[...,1]>70)&(x[...,2]<170)).mean())(cv2.cvtColor(im,cv2.COLOR_BGR2HSV))
if SM: N=[f"noise{i}" for i in range(600)]; rd=lambda n: np.random.default_rng(int(n[5:])).integers(0,255,(256,256,3),"u1")
else:
    N=pd.read_csv(D4+"marks/b1.csv",usecols=["imagename"]).imagename.drop_duplicates().tolist(); Z=zipfile.ZipFile(D4+"tile_seg.zip"); have=set(Z.namelist()); pre="tile_seg/blobs/"; miss=[n for n in N if pre+n not in have]; assert len(N)==20099; assert not miss,(len(miss),miss[:3])
    J={n:Z.read(pre+n) for n in sorted(N,key=lambda n:Z.getinfo(pre+n).header_offset)}; rd=lambda n: cv2.imdecode(np.frombuffer(J[n],"u1"),1)
o=[]; odd=0
with ThreadPoolExecutor(6) as ex, torch.no_grad(), torch.autocast("cuda"):
    for a in range(0,len(N),200):
        im=list(ex.map(rd,N[a:a+200])); odd+=sum(i.shape!=(256,256,3) for i in im); im=list(ex.map(brownify,im)); br=list(ex.map(hsv,im)); x=to_x([i if i.shape[:2]==(256,256) else cv2.resize(i,(256,256)) for i in im]); s=torch.stack([sum(m(x)[:,0].float() for m in ms)/2 for ms in M]).cpu().numpy(); md=np.median(s,0); o+=[(n,float(v),int(v>cut),float(b)) for n,v,b in zip(N[a:a+200],md,br)]
pd.DataFrame(o,columns=["imagename","score","call","brown"]).to_csv(OUT,index=False); print("done",len(o),"squares; not 256 wide:",odd,"; cut",cut)
