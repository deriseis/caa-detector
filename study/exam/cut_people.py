"""Is one person dragging the cut-off? (first hospital only)"""
import numpy as np
z=np.load("D:/Research Data/CAA Tissue Explorer/caa-detector/v3/cut_scores.npz",allow_pickle=True); s,y,w,who=(z[k] for k in ("s","y","w","who")); w=w.astype(float); y=y.astype(bool); who=who.astype(str)
def kapw(c,y,w): t=w.sum(); p=(w*(c==y)).sum()/t; a,b=(w*c).sum()/t,(w*y).sum()/t; e=a*b+(1-a)*(1-b); return (p-e)/(1-e)
g=np.round(np.arange(-4,6.01,.1),1); P,n=np.unique(who[y],return_counts=True); o=np.argsort(-n); print("CAA per person",dict(zip(P[o][:8].tolist(),n[o][:8].tolist())),len(P),"people with CAA")
big=who==P[o][0]; C=np.array([kapw(s[~big]>t,y[~big],w[~big]) for t in g]); print("without the biggest: best cut",g[C.argmax()],round(C.max(),3),"| within 0.01 of best from",g[C>C.max()-.01].min(),"to",g[C>C.max()-.01].max(),"|",{float(t):round(float(c),3) for t,c in zip(g,C) if t in (-2,-1.3,-1,-.5,0,.5,1,1.5,2)})
A=np.array([kapw(s>t,y,w) for t in g]); print("everyone: best",g[A.argmax()],"within 0.01 from",g[A>A.max()-.01].min(),"to",g[A>A.max()-.01].max())
r=np.random.default_rng(0); U=np.unique(who); ix={u:np.flatnonzero(who==u) for u in U}; b=[]
for _ in range(200): j=np.concatenate([ix[u] for u in r.choice(U,len(U))]); b.append(g[int(np.argmax([kapw(s[j]>t,y[j],w[j]) for t in g[::3]]))*3])
print("best cut if other people had been in the set: 10/50/90%",np.percentile(b,[10,50,90]).round(1).tolist())
for t in (-1.3,-.5,0,.5): f=s>t; print("cut",t,"without biggest: found",round(float((s[~big&y]>t).mean()),3),"flags right",round(float((w*(f&y&~big)).sum()/(w*(f&~big)).sum()),3))
