"""One real square (UC Irvine, Wong 2023, MIT) through every step of the released detector, for the webpage. Scored at the detector's zoom; shown at the slide's own, sharper zoom."""
import sys,numpy as np,cv2,torch; R="E:/CAA Tissue Explorer/release/caa-detector"; sys.path.insert(0,R); import caa_detect as t
big=t.read("D:/Research Data/CAA Tissue Explorer/wong-2023-tool/code/amyloid-yolo-paper-1.0.0/prospective_validation_images/_srv_home_lminaud_tiles_backup_3s-29028-U-FCtx-beta_amyloid_0_40_18.jpg"); Z=.548; im=cv2.resize(big,None,fx=Z,fy=Z,interpolation=cv2.INTER_AREA); det=t.Detector(t.get_weights())
x,y=256,256; b=t.one_shade_of_brown(im[y:y+256,x:x+256]); z=(torch.from_numpy(b[...,::-1].copy())[None].to(next(det.pairs[0][0].parameters()).device).permute(0,3,1,2).float()/255-det.mean)/det.std
with torch.no_grad(): p=[round(float((A(z)[0,0]+B(z)[0,0])/2),1) for A,B in det.pairs]
print(p,"middle",sorted(p)[2]); a,c=round(x/Z),round((x+256)/Z); sq=big[a:c,a:c]; br=t.one_shade_of_brown(sq); print(sq.shape)
l=(255-(sq[...,2]*.3+sq[...,1]*.59+sq[...,0]*.11))*1.35; l=l.clip(0,255); lit=np.stack([4+l*.42,20+l*.86,34+l*1.2],-1).clip(0,255).astype("u1")  # the same amber the viewer uses, fully lit
for n,i in (("step1",sq),("step2",br),("step4",lit)): cv2.imwrite(f"{R}/site/img/{n}.jpg",i,[1,88])
cv2.imwrite("WORK/steps.png",np.hstack([sq,br,lit]))
