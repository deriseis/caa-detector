"""Teaching pictures of people the networks never saw: as they are, turned red like Texas, and each after the brown rule. No exam square is used."""
import sys, os, json; sys.path[:0]=["E:/CAA Tissue Explorer/caa-detector","E:/CAA Tissue Explorer/caa-detector/v2","E:/CAA Tissue Explorer/caa-detector/v3","E:/CAA Tissue Explorer/caa-detector/exam4"]; os.chdir(sys.path[0]); import train_parts as tp; from common import *; from scan import model; from tint import *; from sklearn.metrics import roc_auc_score; from concurrent.futures import ThreadPoolExecutor
D3="D:/Research Data/CAA Tissue Explorer/caa-detector/v3/"; r=np.random.default_rng(0); red=lambda i: brownify(i,12.); ways={"as they are":lambda i:i,"as they are + brown rule":brownify,"turned red":red,"turned red + brown rule":lambda i:brownify(red(i))}; S={w:[] for w in ways}; y=[]; fr=[]
for k in (1,2,3):
    M=[]
    for a in "AB": m=model(a,k); m.load_state_dict(torch.load(D3+f"{a}{k}_final.pth",weights_only=True)); M.append(m.cuda().eval())
    ho=np.array([j for j in tp.keep if tp.F[j]==k]); c=ho[tp.caa[ho]]; n=ho[~tp.caa[ho]]; q=np.concatenate([r.choice(c,min(300,len(c)),False),r.choice(n,900,False)]); I=[cv2.resize(cv2.imdecode(np.frombuffer(tp.J[j],"u1"),1),(256,256)) for j in q]; y.append(tp.caa[q]); fr.append(np.full(len(q),k))
    with ThreadPoolExecutor(6) as ex, torch.no_grad(), torch.autocast("cuda"):
        for w,f in ways.items(): X=list(ex.map(f,I)); S[w].append(np.concatenate([(sum(m(to_x(X[a:a+150]))[:,0].float() for m in M)/2).cpu().numpy() for a in range(0,len(X),150)]))
y,fr=np.concatenate(y),np.concatenate(fr)
for w in ways: s=np.concatenate(S[w]); print(f"{w:26s} ranking",round(np.mean([roc_auc_score(y[fr==k],s[fr==k]) for k in (1,2,3)]),4),"| found at 0.5",round(float((s[y]>.5).mean()),3),"| false alarms",round(float((s[~y]>.5).mean()),4),"| middle score CAA / other",round(float(np.median(s[y])),2),round(float(np.median(s[~y])),2),flush=True)
im=cv2.imread("exam4/unmarked-squares.png"); cv2.imwrite("exam4/unmarked-after-brown-rule.png",brownify(im))
