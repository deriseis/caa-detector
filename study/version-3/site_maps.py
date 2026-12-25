"""Pictures and score maps for the webpage, each read by practice networks that never saw that person."""
import sys,json,numpy as np,cv2,torch; R="E:/CAA Tissue Explorer/release/caa-detector"; sys.path.insert(0,R); import caa_detect as t
D="D:/Research Data/CAA Tissue Explorer/caa-detector/v3/"; W="D:/Research Data/CAA Tissue Explorer/wong-2023-tool/code/amyloid-yolo-paper-1.0.0/prospective_validation_images/_srv_home_lminaud_tiles_backup_"
P=[("vessels","1s-58379-L-VCtx-Abeta40_0_4_17",.5,4,"UCLA"),("mixed","1s-71545-R-FCtx-Abeta42_0_17_12",.5,4,"UCLA"),("closeup","3s-27620-U-FCtx-beta_amyloid_0_2_26",.274,4,"UC Irvine"),("plaques","1s-54446-R-TCtx-Abeta42_0_16_13",.5,0,"UCLA"),("mistake","2s-51490-U-FCtx-4G8_(AB17-24)_0_6_16",.5,0,"UC Davis")]
hold={str(p):j for j in range(5) for p in np.load(D+f"A0_people{j}.npz",allow_pickle=True)["pic"]}; det=t.Detector.__new__(t.Detector); det.device="cuda"; det.mean=torch.tensor([.485,.456,.406],device="cuda").view(1,3,1,1); det.std=torch.tensor([.229,.224,.225],device="cuda").view(1,3,1,1); out=[]
for n,f,mpp,v,h in P:
    j=hold["_srv_home_lminaud_tiles_backup_"+f+".jpg"]; det.pairs=[]
    for k in range(3):
        q=[]
        for a in "AB": m=t.build(a); m.load_state_dict(torch.load(D+f"{a}{k}_people{j}.pth",weights_only=True)); q.append(m.cuda().eval())
        det.pairs.append(q)
    im=t.read(W+f+".jpg"); yes,s,cut,found=det.picture(im,mpp); H,Wd=im.shape[:2]; o=cv2.resize(im,(1200,1200),interpolation=cv2.INTER_AREA); cv2.imwrite(R+f"/site/img/{n}.webp",o,[cv2.IMWRITE_WEBP_QUALITY,82]); cv2.imwrite(R+f"/site/img/{n}-s.webp",cv2.resize(o,(160,160),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
    out.append(dict(id=n,hospital=h,experts=v,score=round(s,2),mm=round(Wd*mpp/1000,3),yes=yes,sq=[[round(x/Wd,4),round(y/H,4),round(b/Wd,4),round(q,2)] for x,y,b,q in found])); print(n,(Wd,H),yes,round(s,2),"flagged",sum(q>cut for *_,q in found),"of",len(found))
json.dump(out,open(R+"/site/maps.json","w"),separators=(",",":"))
