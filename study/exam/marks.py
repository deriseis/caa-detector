"""The five experts' own answers for the 20,099 squares (Wong 2022, phase one). Counts only when run by itself."""
import pandas as pd, numpy as np
M="D:/Research Data/CAA Tissue Explorer/caa-detector/exam4-SEALED/marks/"
def kap(a,b): p=(a==b).mean(); e=a.mean()*b.mean()+(1-a.mean())*(1-b.mean()); return (p-e)/(1-e) if e<1 else 0.
def marks():
    B=[pd.read_csv(M+f"b{i}.csv").drop_duplicates("imagename").set_index("imagename") for i in range(1,6)]; F=[pd.read_csv(M+f"f{i}.csv").drop_duplicates("imagename").set_index("imagename") for i in range(1,6)]; K=B[0].index; assert len(K)==20099 and all(set(b.index)==set(K) for b in B+F)
    box=np.stack([b.loc[K].CAA.values>0 for b in B],1); fl=np.stack([f.loc[K].CAA.values for f in F],1); assert not np.isnan(fl).any(); sl=np.array([k.split("/")[0] for k in K]); h=np.where([s.startswith("cw") for s in sl],"Pittsburgh",np.where(["UTSW" in s for s in sl],"UT Southwestern","UC Davis"))
    pl=np.stack([(b.loc[K][["cored","diffuse"]].max(axis=1).values>0) for b in B],1); return np.array(K),sl,h,fl>.99,(fl>0)&(fl<=.99),box,pl
def experts(E): return [float(np.mean([kap(E[:,i],E[:,j]) for j in range(E.shape[1]) if j!=i])) for i in range(E.shape[1])]
if __name__=="__main__":
    K,sl,h,E,part,box,pl=marks(); v=E.sum(1); new=h!="UC Davis"
    for keep,nm in ((np.ones(len(K),bool),"all squares"),(~part.any(1),"without squares holding part of a CAA box")):
        print("==",nm)
        for g in ("Pittsburgh","UT Southwestern","UC Davis","two new"): m=keep&(new if g=="two new" else h==g); print(g,"squares",m.sum(),"votes 0-5",np.bincount(v[m],minlength=6).tolist(),"slides with 3+",len(set(sl[m&(v>=3)])),"experts",np.round(experts(E[m]),3).tolist(),"yes each",E[m].sum(0).tolist())
    m=new&(v>=3); print("clear yes by slide",pd.Series(sl[m]).value_counts().to_dict())
