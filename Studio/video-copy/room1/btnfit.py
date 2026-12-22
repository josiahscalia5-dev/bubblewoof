# btnfit.py : finds the exact place and size of the video's own gold buttons in every picture (one clean button is laid over the real one until both agree) -> btnfit.npy  (button, picture, x, y, r)
import sys;sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r1")
from calm import *
cv2.setNumThreads(1);NS=288
def sprite(k='B',f=36):
    x,y=tracks()[k][f];r=(y-HZ)*.29;im=cv2.imread(f'{EXT}/{f:03d}.png').astype(np.float32)/255;v,u=np.mgrid[0:NS,0:NS].astype(np.float32);u=(u+.5)/NS*3-1.5;v=(v+.5)/NS*3-1.5
    a=samp(im,x+u*r,y+v*r,K,-MX,-MT);g=a[...,2]-a[...,0];m=((g>.22)&(np.hypot(u/1.12,(v-.02)/.86)<1)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(8));_,l,s,_=cv2.connectedComponentsWithStats(m);m=(l==1+s[1:,4].argmax()).astype(np.uint8)
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len);m=cv2.drawContours(m*0,[cv2.convexHull(c)],-1,1,-1);return a,cv2.GaussianBlur(cv2.erode(m,E(1)).astype(np.float32),(0,0),1.3)
def lay(a,m,x,y,r,X,Y):
    u=(((X-x)/r+1.5)/3*NS-.5).astype(np.float32);v=(((Y-y)/r+1.5)/3*NS-.5).astype(np.float32);i=cv2.INTER_LINEAR;b=.5*NS/3/max(r,1)
    if b>1: a,m=cv2.GaussianBlur(a,(0,0),b*.5),cv2.GaussianBlur(m,(0,0),b*.5)
    return cv2.remap(a,u,v,i,borderMode=cv2.BORDER_REPLICATE),cv2.remap(m,u,v,i,borderMode=cv2.BORDER_CONSTANT)
if __name__=='__main__':
    S=[sprite()];R=[];gold=lambda p:ss(.10,.26,p[...,2]-p[...,0])
    for k,t in tracks().items():
        last=None
        for f in sorted(t):
            x,y=t[f]
            if y<335 or f>ARR[k]+1 or x<-90: continue
            O=patch(f);A=cv2.dilate((him(f)>.03).astype(np.float32),E(2));foam=cv2.dilate(((O.min(-1)>.62)).astype(np.float32),E(2))
            r0=(y-HZ)*.29;p=[x,y,r0]
            if last is not None:
                X,Y=flow.fore(f-1,last[0],last[1],1);p=[float(X),float(Y),last[2]*(float(Y)-HZ)/(last[1]-HZ)]
            w=int(r0*1.6)+6;x0,y0=int(p[0]-PX0-w),int(p[1]-PY0-w);X0,Y0=max(x0,0),max(y0,0);sl=np.s_[Y0:max(y0+2*w,Y0+1),X0:max(x0+2*w,X0+1)]
            Xx,Yy,Ow=xx[sl],yy[sl],O[sl];V=((A[sl]<.5)&(foam[sl]<.5)).astype(np.float32)*((Xx>-46)&(Xx<526));Go=gold(Ow);a,m=S[0]
            def err(q):
                c,b=lay(a,m,*q,Xx,Yy);return float((V*((Go-b)**2*1.6+b*((c-Ow)**2).sum(-1)*1.2)).sum()/(V.sum()+1))+.0004*((q[0]-p[0])/2)**2*.1
            c,b=lay(a,m,*p,Xx,Yy);seen=float((V*b).sum()/(np.pi*.74*p[2]**2+1e-6))
            if seen>.10:
                best=err(p);q=list(p)
                for st in (6.,3.,1.5,.7,.3,.15):
                    for _ in range(12):
                        go=False
                        for d in ((st,0,0),(-st,0,0),(0,st,0),(0,-st,0),(0,0,st*.6),(0,0,-st*.6)):
                            z=[q[i]+d[i] for i in range(3)]
                            if not p[2]*.8<z[2]<p[2]*1.25: continue
                            e=err(z)
                            if e<best-1e-7: best,q,go=e,z,True
                        if not go: break
                if seen<.3: j=(seen-.1)/.2;q=[p[i]*(1-j)+q[i]*j for i in range(3)]
            else: q,best=p,-1
            last=q;R.append([ord(k)-65,f,*q,seen,best])
        z=[r for r in R if r[0]==ord(k)-65];print(k,len(z),' '.join(f'{int(r[1])}:{r[2]:.0f},{r[3]:.0f},{r[4]:.0f}({r[5]:.1f}|{r[6]*1000:.0f})' for r in z[::3]),flush=True)
    np.save('btnfit.npy',np.array(R))
