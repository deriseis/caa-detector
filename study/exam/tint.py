"""One rule for every picture from every hospital: anything stained a warm colour (pink, red, orange, brown, yellow-brown) is given the same brown hue. How dark and how strong the stain is stays as it was. Blue cells are left alone."""
import cv2, numpy as np
HUE=62.
def brownify(im,hue=HUE):
    x=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype("f4"); a,b=x[...,1]-128,x[...,2]-128; c=np.hypot(a,b); h=np.degrees(np.arctan2(b,a)); w=np.clip((c-6)/8,0,1)*np.clip((h+50)/15,0,1)*np.clip((110-h)/15,0,1); g=np.radians(hue)
    x[...,1]=128+a*(1-w)+w*c*np.cos(g); x[...,2]=128+b*(1-w)+w*c*np.sin(g); return cv2.cvtColor(x.clip(0,255).astype("u1"),cv2.COLOR_LAB2BGR)
