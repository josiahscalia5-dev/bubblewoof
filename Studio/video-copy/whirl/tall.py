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
def world(n,far=(27,14),first=1,last=111):
    I=np.zeros((TH_,TW,3),np.float32);inside=np.zeros((TH_,TW),np.uint8);I[-Y0:-Y0+H]=im(n);inside[-Y0:-Y0+H]=1
    M=np.zeros((TH_,TW),np.uint8);M[-Y0:-Y0+H]=mask(n,8);own=(inside>0)&(M==0)
    near=(cv2.dilate((~own).astype(np.uint8),np.ones((49,49),np.uint8))>0)&own;near[-Y0+12:-Y0+68,8:64]=0;near[-Y0+796:-Y0+846,304:]=0
    L=[]
    for step in (back,shift):
        x,y=GX,GY;m=n
        for k in range(1,far[step is shift]+1):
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
# ---- what is still empty ---------------------------------------------------------------------------------------------
yT,xT=np.mgrid[Y0:Y1,X0:X1].astype(np.float32)
def light(n):                           # the middle of the gold light, from picture 86 on: the circle the bright rings have in common
    t=np.clip((n-86)/9.,0,1);return np.array([242-7*t,345+33*t])
def rings(o,e,n):
    # the gold light is the same all around its middle: every distance from it gets the light that is seen at that distance elsewhere
    c=light(n);r=np.hypot(xT-c[0],yT-c[1]);lim=min(230,int(48*1.19**(n-86)));k=(e==0)&(r<lim+4);q=np.clip(r.astype(int),0,lim+3)
    w=np.bincount(q[k],minlength=lim+4).astype(np.float32);prof=np.stack([np.bincount(q[k],o[...,i][k].astype(np.float32),minlength=lim+4) for i in range(3)],1)
    have=w>6;
    if have.sum()<8:return o,e
    prof=np.stack([np.interp(np.arange(lim+4),np.flatnonzero(have),prof[have,i]/w[have]) for i in range(3)],1);prof[0:3]=prof[3]
    f=np.stack([np.interp(r,np.arange(lim+4),prof[:,i]) for i in range(3)],-1).astype(np.float32);m=(e>0)&(r<lim)
    known=(e==0)&(cv2.dilate(m.astype(np.uint8),np.ones((41,41),np.uint8))>0)&(r<lim)
    if known.sum()>200:f+=np.clip(spread(np.where(known[...,None],o.astype(np.float32)-f,0),known),-40,40)
    o=o.astype(np.float32);a=cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8),np.ones((7,7),np.uint8)).astype(np.float32),(0,0),3.)*(r<lim);a=np.maximum(a,m)[...,None]
    return np.clip(o*(1-a)+f*a+.5,0,255).astype(np.uint8),np.where(m,0,e).astype(np.uint8)
def turned(o,e,s=1.3,tell=None):
    # outside: a whirlpool looks the same a size larger and turned a little. The turn that fits best is looked for.
    c=C;dx,dy=xT-c[0],yT-c[1];r=np.hypot(dx,dy);th=np.arctan2(dy,dx);O=o.astype(np.float32);sm=cv2.GaussianBlur(O,(0,0),2.5);sm-=cv2.GaussianBlur(O,(0,0),30)
    def at(b,img,how=cv2.INTER_LINEAR):
        return cv2.remap(img,(c[0]+np.cos(th+b)*r/s-X0).astype(np.float32),(c[1]+np.sin(th+b)*r/s-Y0).astype(np.float32),how,borderMode=cv2.BORDER_CONSTANT,borderValue=[0]*4)
    ee=e.astype(np.float32);zone=(e==0)&(r>300);best=(-9,0)
    for b in np.radians(np.arange(-70,71,2.)):
        k=zone&(at(b,1-ee)>.99);x,y=sm[k][::7],at(b,sm)[k][::7]
        if len(x)<3000:continue
        v=float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()));best=max(best,(v,b))
    if tell is not None:tell.append((round(best[0],2),round(float(np.degrees(best[1])))))
    F=O.copy();E=e.copy()
    for _ in range(3):
        if not E.any():break
        k=at(best[1],1-E.astype(np.float32))>.98;f=at(best[1],F,cv2.INTER_CUBIC);ring=(E==0)&k&(cv2.dilate(E,np.ones((49,49),np.uint8))>0)
        if ring.sum()>300:f=f+np.clip(spread(np.where(ring[...,None],F-f,0),ring),-60,60)
        m=(E>0)&k;a=np.where(E>0,0,1-soft((E==0).astype(np.uint8),16.))*k;a=np.maximum(a,m)[...,None];F=F*(1-a)+f*a;E=np.where(m,0,E).astype(np.uint8)
    F=np.clip(F+.5,0,255).astype(np.uint8)
    if E.any():F=cv2.inpaint(F,E,4,cv2.INPAINT_TELEA)
    return F
def whole(n,tell=None):
    o,e,k,own=world(n)
    if n>=87:o,e=rings(o,e,n)
    return turned(o,e,tell=tell) if e.any() else o
if __name__=='__main__':                # first step: only real water. world/NNNN.png and the empty places world/NNNN_e.png
    p,q,a,b=[int(v) for v in sys.argv[1:5]];os.makedirs('world',exist_ok=True)
    for n in range(a+p,b,q):
        o,e,k,own=world(n)
        if n>=87:o,e=rings(o,e,n)
        cv2.imwrite(f'world/{n:04d}.png',o);cv2.imwrite(f'world/{n:04d}_e.png',e*255);print(n,'empty',int(e.sum()),'of it in the film',int(e[-Y0:-Y0+H].sum()),flush=True)
