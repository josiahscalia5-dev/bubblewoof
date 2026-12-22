# btnfit.py : finds the exact place and size of the video's own gold buttons in every picture (one clean button is laid over the real one until both agree) -> btnfit.npy  (button, picture, x, y, r)
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from calm import *
cv2.setNumThreads(1);NS=288
def sprite(k='B',f=36):
    """one clean button from the video: colour, how solid it is, and its little light rays (added as light)"""
    x,y=tracks()[k][f] if not os.path.exists('btnfit.npy') else [r[2:4] for r in np.load('btnfit.npy') if r[0]==ord(k)-65 and r[1]==f][0];r=(y-HZ)*.29;q=f'ext_g/{f:03d}.png';im=cv2.imread(q if os.path.exists(q) else f'{EXT}/{f:03d}.png').astype(np.float32)/255;v,u=np.mgrid[0:NS,0:NS].astype(np.float32);u=(u+.5)/NS*3-1.5;v=(v+.5)/NS*3-1.5
    a=samp(im,x+u*r,y+v*r,K,-MX,-MT);g=a[...,2]-a[...,0];m=((g>.22)&(np.hypot(u/1.12,(v-.02)/.86)<1)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(8));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,E(int(NS*.035)));_,l,s,_=cv2.connectedComponentsWithStats(m);m=(l==1+s[1:,4].argmax()).astype(np.uint8)
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len);m=cv2.drawContours(m*0,[cv2.convexHull(c)],-1,1,-1);m=cv2.GaussianBlur(cv2.erode(m,E(1)).astype(np.float32),(0,0),1.3)
    out=1-cv2.dilate((m>.02).astype(np.float32),E(2));w=(out*(g<.12)).astype(np.float32);bg=np.dstack([cv2.GaussianBlur(a[...,i]*w,(0,0),14)/(cv2.GaussianBlur(w,(0,0),14)+1e-3) for i in range(3)])
    ray=(a-bg).clip(0,1);ray=ray*(ray[...,2:3]>.05);ray[v>-.25]=0;ray=ray*((np.hypot(u/1.1,v)<.95)&(u<.87))[...,None];ray=ray*(1-cv2.dilate((m>.02).astype(np.float32),E(2)))[...,None]*(cv2.morphologyEx(ray.max(-1),cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_RECT,(15,1)))>.05)[...,None];ray=cv2.GaussianBlur(ray,(0,0),.7)*(1-m)[...,None]*1.25
    fill=cv2.dilate(a*(m>.97)[...,None],E(4));a=np.where((m>.97)[...,None],a,np.where(fill>0,fill,a));return a,m,ray
def lay(a,m,x,y,r,X,Y):
    u=(((X-x)/r+1.5)/3*NS-.5).astype(np.float32);v=(((Y-y)/r+1.5)/3*NS-.5).astype(np.float32);i=cv2.INTER_LINEAR;b=.5*NS/3/max(r,1)
    if b>1: a,m=cv2.GaussianBlur(a,(0,0),b*.5),cv2.GaussianBlur(m,(0,0),b*.5)
    return cv2.remap(a,u,v,i,borderMode=cv2.BORDER_REPLICATE),cv2.remap(m,u,v,i,borderMode=cv2.BORDER_CONSTANT)
if __name__=='__main__':
    S=[sprite()];R=[];gold=lambda p:ss(.10,.26,p[...,2]-p[...,0])
    rho=lambda y:float(np.interp(y-HZ,(60,90,115,300),(.325,.31,.288,.279)))
    KY=[(114,381),(118,395),(120,403),(122,412),(124,421),(128,441),(132,466),(136,500),(138,520)];KX=[(114,248),(120,240),(124,234),(138,224)]
    START=dict(A=0,B=0,C=14,D=30,E=46,F=58,G=70,H=80,I=88,J=98,K=110);STOP=dict(A=35,B=43)         # from where a button stands free of the ones beside it; B glows from 44 on
    done={}
    for k,t in tracks().items():
        last=None
        for f in range(max(START[k],min(t)),int(np.floor(STOP.get(k,ARR[k])))+1):
            if last is None: x,y=t[f] if k!='K' else (248.,381.);p=[x,y,(y-HZ)*rho(y)]
            else:
                X,Y=flow.fore(f-1,last[0],last[1],1);p=[float(X),float(Y),(float(Y)-HZ)*rho(float(Y))*last[3]]
            if k=='K': p[0]=float(np.interp(f,*zip(*KX)));p[1]=float(np.interp(f,*zip(*KY)));p[2]=(p[1]-HZ)*.268
            O=patch(f);A=cv2.dilate((him(f)>.03).astype(np.float32),E(2));foam=cv2.dilate(((O.min(-1)>.62)).astype(np.float32),E(2));oth=np.zeros_like(xx)
            for kk,tt in tracks().items():
                if kk!=k and f in tt:
                    xo,yo=done[(kk,f)][:2] if (kk,f) in done else tt[f];ro=(yo-HZ)*.29;oth=np.maximum(oth,(np.hypot((xx-xo)/(ro*1.12+2),(yy-yo+.1*ro)/(ro*.98+2))<1)*1.)
            own=np.hypot((xx-p[0])/(p[2]*1.0),(yy-p[1])/(p[2]*.7))<1;oth=oth*(1-own)
            w=int(p[2]*1.35)+6;x0,y0=int(p[0]-PX0-w),int(p[1]-PY0-w);X0,Y0=max(x0,0),max(y0,0);sl=np.s_[Y0:max(y0+2*w,Y0+1),X0:max(x0+2*w,X0+1)]
            Xx,Yy,Ow=xx[sl],yy[sl],O[sl];V=((A[sl]<.5)&(foam[sl]<.5)&(oth[sl]<.5)).astype(np.float32)*((Xx>-46)&(Xx<526));Go=gold(Ow);a,m=S[0][:2]
            c,b=lay(a,m,*p,Xx,Yy);seen=float((V*b).sum()/(b.sum()+1e-6));tot=np.pi*.74*p[2]**2;n=float(V.sum()+1)
            def err(q):
                c,b=lay(a,m,*q,Xx,Yy);e=float((V*((Go-b)**2*1.6+b*((c-Ow)**2).sum(-1)*1.2)).sum())/tot
                return e+.012*(((q[0]-p[0])/4)**2+((q[1]-p[1])/3)**2+((q[2]/p[2]-1)/.05)**2)
            q=list(p);best=-1
            if seen>.06 and k!='K':
                best=err(p)
                for st in (4.,2.,1.,.5,.25,.12):
                    for _ in range(12):
                        go=False
                        for d in ((st,0,0),(-st,0,0),(0,st,0),(0,-st,0),(0,0,st*.5),(0,0,-st*.5)):
                            z=[q[i]+d[i] for i in range(3)];e=err(z)
                            if e<best-1e-7: best,q,go=e,z,True
                        if not go: break
            u=min(1.,max(0.,(seen-.06)/.2))*(k!='K') if last is not None else 1.
            s1=q[2]/((q[1]-HZ)*rho(q[1]));s0=last[3] if last is not None else 1.;q=[p[i]*(1-u)+q[i]*u for i in range(3)];sc=s0*(1-.35*u)+s1*.35*u
            last=q+[sc];done[(k,f)]=q;R.append([ord(k)-65,f,*q,seen,best])
        z=[r for r in R if r[0]==ord(k)-65];print(k,len(z),' '.join(f'{int(r[1])}:{r[2]:.0f},{r[3]:.0f},{r[4]:.0f}({r[5]:.1f}|{r[6]*100:.0f})' for r in z[::2]),flush=True)
    np.save('btnfit.npy',np.array(R))
