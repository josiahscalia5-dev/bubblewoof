# solid.py FROM TO: makes the cut-out solid: where foam or splashes made him half transparent in one picture, the pictures around it fill in; holes are closed
from geo import *
from multiprocessing import Pool
import os
cv2.setNumThreads(1); a0,b0=int(sys.argv[1]),int(sys.argv[2]); os.makedirs("s",exist_ok=True); X0,Y0,X1,Y1=30,340,450,760
def crop(n): return cv2.cvtColor(cv2.imread(f"n/{n:03d}.png")[Y0:Y1,X0:X1],cv2.COLOR_BGR2GRAY),cv2.imread(f"m/{n:03d}.png",0)[Y0:Y1,X0:X1].astype(np.float32)/255
def body(a):
    c,l,st,ce=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8),4)
    if c<2: return a*0
    k=1+int(np.argmax(st[1:,4])); return a*cv2.dilate((l==k).astype(np.uint8),np.ones((5,5),np.uint8))
def one(n):
    g,a=crop(n); a=body(np.clip((a-.08)/.82,0,1)); yy,xx=np.mgrid[0:Y1-Y0,0:X1-X0].astype(np.float32); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); L=[a]
    for k in(-5,-3,-2,-1,1,2,3,5):
        if a0<=n+k<b0:
            h,b=crop(n+k); f=d.calc(g,h,None); f=cv2.GaussianBlur(f,(0,0),4); L.append(cv2.remap(body(np.clip((b-.08)/.82,0,1)),xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR))
    p=np.percentile(np.stack(L),72,axis=0); o=np.maximum(a,np.where(p>.5,p,0)); b=(o>.5).astype(np.uint8); b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    c,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); full=np.zeros_like(b); cv2.drawContours(full,[max(c,key=cv2.contourArea)],-1,1,-1); inner=cv2.erode(full,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(np.float32)
    o=np.maximum(o*cv2.dilate(full,np.ones((5,5),np.uint8)),cv2.GaussianBlur(inner,(0,0),1.2)); m=np.zeros((H,W),np.uint8); m[Y0:Y1,X0:X1]=(np.clip(o,0,1)*255).round(); cv2.imwrite(f"s/{n:03d}.png",m)
if __name__=="__main__":
    with Pool(int(os.environ.get("P","3"))) as p: p.map(one,range(a0,b0))
