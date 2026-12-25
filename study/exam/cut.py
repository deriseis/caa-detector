"""The one cut-off for a single square. Uses only the first hospital's people, each read by networks that never saw them, weighted back to how common each kind of square really is."""
import sys, os, json; sys.path[:0]=["E:/CAA Tissue Explorer/caa-detector","E:/CAA Tissue Explorer/caa-detector/v3","E:/CAA Tissue Explorer/caa-detector/v2","E:/CAA Tissue Explorer/caa-detector/exam4"]; os.chdir(sys.path[0]); import train_parts as tp; import numpy as np; from common import *; from scan import model; from tint import brownify; from concurrent.futures import ThreadPoolExecutor
D3="D:/Research Data/CAA Tissue Explorer/caa-detector/v3/"; s,y,w,who,old=[],[],[],[],[]
n_all=tp.pd.Series(tp.who[tp.plq]).value_counts(); n_in=tp.pd.Series(tp.who[tp.plq&tp.inn]).value_counts()
def read(k,q):  # every square goes through the one-shade-of-brown rule first, as in the exam
    M=[]; z=[]
    for c in "AB": m=model(c,k); m.load_state_dict(torch.load(D3+f"{c}{k}_final.pth",weights_only=True)); M.append(m.cuda().eval())
    f=lambda j: brownify(cv2.resize(cv2.imdecode(np.frombuffer(tp.J[j],"u1"),1),(256,256)))
    with ThreadPoolExecutor(8) as ex, torch.no_grad(), torch.autocast("cuda"):
        for a0 in range(0,len(q),200): x=to_x(list(ex.map(f,q[a0:a0+200]))); z.append((sum(m(x)[:,0].float() for m in M)/2).cpu().numpy())
    return np.concatenate(z)
for k in range(5):
    a,b=(np.load(D3+f"{c}{k}_final.npz") for c in "AB"); assert (a["square"]==b["square"]).all(); q=a["square"]; assert (tp.F[q]==k).all(); s.append(read(k,q)); old.append((a["old"]+b["old"])/2); y.append(tp.caa[q]); who.append(tp.who[q]); w.append(np.where(tp.plq[q],[n_all.get(p,0)/n_in.get(p,1) for p in tp.who[q]],1.))
s,old,y,w,who=map(np.concatenate,(s,old,y,w,who))
def kapw(c,y,w): t=w.sum(); p=(w*(c==y)).sum()/t; a,b=(w*c).sum()/t,(w*y).sum()/t; e=a*b+(1-a)*(1-b); return (p-e)/(1-e)
np.savez(D3+"cut_scores.npz",s=s,old=old,y=y,w=w,who=who); g=np.arange(-4,8.01,.1); C=[kapw(s>t,y,w) for t in g]; cut=float(round(g[int(np.argmax(C))],1)); o={"squares":int(len(s)),"cut":cut,"agreement at cut":round(max(C),3),"by cut":{str(round(t,1)):round(c,3) for t,c in zip(g,C) if abs(t*2-round(t*2))<1e-6},"version 2 best":round(max(kapw(old>t,y,w) for t in g),3)}
o["found"]=round(float((s[y]>cut).mean()),3); o["share of flagged that are CAA"]=round(float((w*((s>cut)&y)).sum()/(w*(s>cut)).sum()),3); big=who==tp.R.who[tp.caa].value_counts().index[0]; o["without the person with most CAA"]=round(kapw(s[~big]>cut,y[~big],w[~big]),3); json.dump(o,open("exam4/cut.json","w"),indent=1); print(json.dumps(o,indent=1))
