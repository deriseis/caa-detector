"""The one scoring, fixed before any exam square is scored. usage: score4.py calls.csv"""
import sys, os, json; sys.path.insert(0,"E:/CAA Tissue Explorer/caa-detector/exam4"); from marks import *; from sklearn.metrics import roc_auc_score, average_precision_score
def ours(c,E): return float(np.mean([kap(c,E[:,j]) for j in range(E.shape[1])]))
def block(c,s,br,E,m):
    v=E[m].sum(1); c,s,br=c[m],s[m],br[m]; x=experts(E[m]); yes,no=v>=3,v==0; q=np.unique(np.quantile(br,np.linspace(0,1,201)))
    return dict(squares=int(m.sum()),experts=[round(z,3) for z in x],bar=round(min(x),3),ours=round(ours(c,E[m]),3),brown_best=round(max(ours(br>t,E[m]) for t in q),3),found_of_clear=f"{int((c&yes).sum())}/{int(yes.sum())}",found=float((c&yes).sum()/max(1,yes.sum())),flagged=int(c.sum()),flagged_right=round(float((c&(v>=2)).sum()/max(1,c.sum())),3),flagged_nobody=int((c&no).sum()),no=int(no.sum()),ranking=round(roc_auc_score(yes[yes|no],s[yes|no]),4),precision_recall_area=round(average_precision_score(yes[yes|no],s[yes|no]),3))
def run(c,s,br,sl,h,E,part,pl,n=2000):
    new=h!="UC Davis"; o={"two new hospitals":block(c,s,br,E,new)}|{g:block(c,s,br,E,h==g) for g in ("Pittsburgh","UT Southwestern","UC Davis")}|{"two new, without part-CAA squares":block(c,s,br,E,new&~part.any(1))}
    r=np.random.default_rng(0); S=np.unique(sl[new]); ix={z:np.flatnonzero(sl==z) for z in S}; b=[]
    for _ in range(n): j=np.concatenate([ix[z] for z in r.choice(S,len(S))]); b.append(ours(c[j],E[j])-min(experts(E[j]))) if E[j].any(0).all() else None
    o["ours minus lowest expert, 95% range by slide"]=[round(float(x),3) for x in np.percentile(b,[2.5,50,97.5])]
    v=E.sum(1); f=new&c&(v==0); o["false alarms: most experts said plaque"]=int((f&(pl.sum(1)>=3)).sum()); o["false alarms, all"]=int(f.sum())
    A=o["two new hospitals"]; o["marks"]={"1 agrees like an expert at two new hospitals":A["ours"]>=A["bar"],"2 holds at each new hospital":all(o[g]["ours"]>=o[g]["bar"]-.10 for g in ("Pittsburgh","UT Southwestern")),"3 useful: finds 80% and half of flags right":A["found"]>=.8 and A["flagged_right"]>=.5,"4 beats amount of brown":A["ours"]>A["brown_best"]}; o["PASS"]=all(o["marks"].values()); return o
if __name__=="__main__":
    K,sl,h,E,part,box,pl=marks(); c=pd.read_csv(sys.argv[1]).set_index("imagename").loc[K]; o=run(c.call.values.astype(bool),c.score.values,c.brown.values,sl,h,E,part,pl); json.dump(o,open("exam4/result4.json","w"),indent=1,default=bool); print(json.dumps(o,indent=1,default=bool))
