# tall.py part parts first last [folder] : the whirlpool without him and without the rope, and higher: places x 0..480, y -104..1016 of the film.
# Every place that is hidden (he, the rope) or outside the film gets the same water from the pictures before and after, moved by the rule in move.py.
from move import *
import os,glob
X0,X1,Y0,Y1=0,480,-104,1016;TW,TH_=X1-X0,Y1-Y0;G=8;PAD=4
CO={}
for f in glob.glob('move_*.npz'):
    z=np.load(f)
    for n,c in zip(z['n'],z['co']):CO[int(n)]=c
gx=(np.arange(-PAD,TW//G+PAD+1)*G+X0).astype(np.float32);gy=(np.arange(-PAD,TH_//G+PAD+1)*G+Y0).astype(np.float32);GX,GY=np.meshgrid(gx,gy)
yyT,xxT=np.mgrid[Y0:Y1,X0:X1].astype(np.float32);UX=(xxT-gx[0])/G;UY=(yyT-gy[0])/G
def up(g):return cv2.remap(g.astype(np.float32),UX,UY,cv2.INTER_CUBIC)
def back(n,x,y):
    c=CO[n-1];qx,qy=x.copy(),y.copy()
    for _ in range(6):
        a,b=shift(c,qx,qy);qx=(qx+(x-a)).astype(np.float32);qy=(qy+(y-b)).astype(np.float32)
    return qx,qy
IM={};HI={}
def im(n):
    if n not in IM:IM[n]=load(n)
    return IM[n]
def hidden(n):                          # what must not be taken over from picture n
    if n not in HI:
        m=mask(n,17 if n<71 else 12);m[12:68,8:64]=1;m[796:846,304:482]=1;HI[n]=m.astype(np.float32)
    return HI[n]
def spread(D,k,q=4):
    # carry the values D (known where k) softly over the whole sheet
    h,w=k.shape;s=(w//q,h//q);num=cv2.resize(D*k[...,None],s,interpolation=cv2.INTER_AREA);den=cv2.resize(k.astype(np.float32),s,interpolation=cv2.INTER_AREA)
    out=np.zeros_like(num);got=np.zeros(den.shape,np.float32)
    for g in (3,7,14,28,60):
        a=cv2.GaussianBlur(num,(0,0),g,borderType=cv2.BORDER_REPLICATE);b=cv2.GaussianBlur(den,(0,0),g,borderType=cv2.BORDER_REPLICATE)
        c=np.clip(b/.05,0,1);z=c*(1-got);out+=z[...,None]*a/np.maximum(b,1e-6)[...,None];got+=z
    return cv2.resize(out/np.maximum(got,1e-6)[...,None],(w,h),interpolation=cv2.INTER_CUBIC)
def soft(m,g):                          # an edge that goes from 0 to 1 inside m
    d=cv2.distanceTransform(cv2.copyMakeBorder((m>0).astype(np.uint8),1,1,1,1,cv2.BORDER_REPLICATE),cv2.DIST_L2,5)[1:-1,1:-1];return np.clip(d/g,0,1).astype(np.float32)
def world(n,far=14,first=1,last=111):
    I=np.zeros((TH_,TW,3),np.float32);inside=np.zeros((TH_,TW),np.uint8);I[-Y0:-Y0+H]=im(n);inside[-Y0:-Y0+H]=1
    M=np.zeros((TH_,TW),np.uint8);M[-Y0:-Y0+H]=mask(n,8);own=(inside>0)&(M==0)
    near=(cv2.dilate((~own).astype(np.uint8),np.ones((49,49),np.uint8))>0)&own;near[-Y0+12:-Y0+68,8:64]=0;near[-Y0+796:-Y0+846,304:]=0
    L=[]
    for step in (back,shift):
        x,y=GX,GY;m=n
        for k in range(1,far+1):
            nx=m-1 if step is back else m+1
            if not first<=nx<=last or min(m,nx) not in CO:break
            x,y=(back(m,x,y) if step is back else shift(CO[m],x,y));m=nx;u,v=up(x),up(y)
            ok=(u>4)&(u<W-5)&(v>4)&(v<H-5);ok&=cv2.remap(hidden(m),u,v,cv2.INTER_LINEAR,borderValue=1)<.02
            if (ok&~own).sum()<40:continue
            F=cv2.remap(im(m),u,v,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);ring=near&ok
            if ring.sum()>300:F=F+np.clip(spread(np.where(ring[...,None],I-F,0),ring),-60,60)
            L.append((k+(0 if step is back else .5),F,ok))
    out=np.zeros_like(I);got=np.zeros((TH_,TW),np.float32);age=np.full((TH_,TW),99.,np.float32)
    for k,F,ok in sorted(L,key=lambda q:-q[0]):
        a=soft(ok,14.)
        a=np.where(got<=0,(ok>0).astype(np.float32),a)          # nothing there yet: take it as it is
        out=out*(1-a[...,None])+F*a[...,None];got=np.maximum(got,(ok>0).astype(np.float32));age[a>.5]=k
    a=soft(own,7.);a=np.where(got<=0,own.astype(np.float32),a);out=out*(1-a[...,None])+I*a[...,None]
    empty=((got<=0)&~own).astype(np.uint8);return np.clip(out+.5,0,255).astype(np.uint8),empty,age,own
if __name__=='__main__':
    p,q,a,b=[int(v) for v in sys.argv[1:5]];D=sys.argv[5] if len(sys.argv)>5 else 'world';os.makedirs(D,exist_ok=True)
    for n in range(a+p,b,q):
        o,e,k,own=world(n);cv2.imwrite(f'{D}/{n:04d}.png',o);cv2.imwrite(f'{D}/{n:04d}_e.png',e*255);z=k[~own&(k<99)];print(n,'middle',np.median(z),'most',z.max(),'empty',int(e.sum()),'of it in the film',int(e[-Y0:-Y0+H].sum()),flush=True)
