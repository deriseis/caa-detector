"""Real practice exam: squares regrouped into the 1536-pixel pictures they were cut from (slide_row_column_blob). Teaching pictures only."""
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
B="E:/CAA Tissue Explorer/caa-detector/"; T="D:/Research Data/CAA Tissue Explorer/caa-detector/tang/"
H=pd.read_csv(B+"heldout.csv"); R=pd.concat([pd.read_csv(T+k+".csv") for k in("train","dev","test")]).drop_duplicates("imagename"); D=H.merge(R,on="imagename")
D["pic"]=D.imagename.str.extract(r"^(.*_\d+_\d+)(?:\.jpg)?_\d+\.jpg$")[0]; D["doubt"]=(D.CAA<.5)&((D.CAA>0)|(D.notsure>0))
D["yes_"]=D.CAA>=.5; D["pl_"]=D.kind=="plaque"
def pictures(col="p"):
    P=D.groupby("pic").agg(who=("who","first"),n=("p","size"),yes=("yes_","max"),doubt=("doubt","max"),plaque=("pl_","max"),s=(col,"max")); P["state"]=np.where(P.yes,"yes",np.where(P.doubt,"doubt","no")); return P
def kappa(a,b): p=(a==b).mean(); e=a.mean()*b.mean()+(1-a.mean())*(1-b.mean()); return (p-e)/(1-e) if e<1 else 0.
if __name__=="__main__":
    print("names not matched",int(D.pic.isna().sum())); print(D.imagename.iloc[[0,1000,50000]].tolist()); P=pictures(); print(len(P),"pictures; squares each",P.n.describe().round(1).to_dict()); print(P.state.value_counts().to_dict())
    t=P.pivot_table(index="who",columns="state",values="s",aggfunc="size",fill_value=0).sort_values("yes",ascending=False); print(t.head(20).to_string()); C=P[P.state!="doubt"]
    for p in t.index[t.yes>=10]: g=C[C.who==p]; print(p,"rank",round(roc_auc_score(g.yes,g.s),3) if g.yes.nunique()>1 else None,"found",round((g.s[g.yes]>.973).mean(),2),"false",round((g.s[~g.yes]>.973).mean(),3))
