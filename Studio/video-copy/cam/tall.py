# tall.py a|b [last] : the camera-move pictures without him, tall for phones: ext/NNN.png (864x1680 = video x -48..528, y -104..1016 at 1.5)
#  a: from picture 180 back to 154, b: from 181 on to 206 (b waits for 180).
#  sides: real, from the pictures in which the place comes in or goes out. Above: what a neighbour shows travels along exactly with the wall (topmove.npz), only what no picture
#  shows is painted by the free tool LaMa, once. Below: the picture's own water, a little closer (1.4 times), softly joined.
import sys,time;sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/cam")
from cl import *
src=open(S+'/cam/fill.py').read().split("if __name__=='__main__':")[0];exec(src)
MX,MT,MB=48,104,168;CW,CH=864,1680;E=np.load(S+'/cam/border.npz');A=np.load(S+'/cam/topmove.npz')
yy,xx=np.mgrid[0:CH,0:CW].astype(np.float32);xx=(xx+.5)/K-MX;yy=(yy+.5)/K-MT
inn=lambda g:cv2.imread(f'{S}/cam/inn/{g}.png').astype(np.float32)/255
def at(P,X,Y,x0=0.,y0=0.,b=cv2.BORDER_REPLICATE,m=cv2.INTER_LANCZOS4): return cv2.remap(P,((X-x0)*K-.5).astype(np.float32),((Y-y0)*K-.5).astype(np.float32),m,borderMode=b).clip(0,1)
def side(g,I,right):
    """the 48 px beside the video: the wall from the pictures before (left) or after (right); the water is the same water 62 px further in"""
    c=np.s_[:,768:] if right else np.s_[:,:96];X,Y=xx[c].copy(),yy[c].copy();own=I[c];o=own.copy();done=np.zeros(X.shape,bool);way,k,d=('fwd','right',1) if right else ('back','left',-1)
    Q=I[156:1428,72:792];o_=(xx[c]-480) if right else -xx[c];cop=at(Q,xx[c]+(-62 if right else 62),yy[c].clip(1,846));wall=cop.copy()
    for n in range(1,9):
        q=E.get(f'{way}_{k}_{g+(n-1)*d}')
        if q is None or not os.path.exists(f'{S}/cam/inn/{g+n*d}.png'): break
        X=X+np.interp(Y,np.arange(848),q[:,0]);Y=Y+np.interp(Y,np.arange(848),q[:,1]);ok=((X<476) if right else (X>4))&(Y>3)&(Y<844)&~done
        if ok.any(): wall[ok]=at(inn(g+n*d),X,Y)[ok];done|=ok
    m=ss(418,452,yy[c])[...,None];new=wall*(1-m)+cop*m;w=np.where(m[...,0]>.5,ss(-16,-1,o_),ss(-7,-1,o_))[...,None];return c,own*(1-w)+new*w
def below(P):
    """the water below the video: the same water 1.4 times closer"""
    y0,ya,z=796.,684.,1.4;r=np.s_[round((y0+MT)*K):];X,Y=240+(xx[r]-240)/z,ya+(yy[r]-y0)/z;p=at(P,X,Y,-MX,-MT);w=ss(y0+2,846,yy[r]);n=round((846-y0)*K)
    d=(P[r][:n]-p[:n]).mean(0,keepdims=True);d=cv2.GaussianBlur(d,(0,0),sigmaX=60,sigmaY=.1);d=(.6*d.mean(-1,keepdims=True)+.4*d).clip(-.07,.07);p=p+d*(1-.8*ss(846,1000,yy[r]))[...,None];o=P.copy();o[r]=P[r]*(1-w[...,None])+p*w[...,None];return o.clip(0,1)
def whole(s,P,k):
    a=cv2.resize(P[:864],(512,512),interpolation=cv2.INTER_AREA);m=(cv2.resize(k[:864],(512,512),interpolation=cv2.INTER_AREA)>.02).astype(np.float32);r=cv2.resize(lama(s,a,m),(864,864),interpolation=cv2.INTER_CUBIC)
    r=r+(r-lp(r,2.))*.7;w=np.maximum(lp(k[:864],2.),k[:864])[...,None];o=P.copy();o[:864]=o[:864]*(1-w)+r*w;return o.clip(0,1)
def edge(s,P,k,right):
    """the few new columns at one end of the strip: painted at full size, with the known wall mirrored beyond the edge, so that the free tool sees wall on every side"""
    c=np.flatnonzero(k[:150].mean(0)>.5);n=(len(c)/K if len(c) else 0)+3;v,u=np.mgrid[0:512,0:512].astype(np.float32);y=v-MT-90+.5;x=(528+110-512+u+.5) if right else (-MX-110+u+.5)
    if right: xk=528-n;X=np.where(x>528,xk-(x-528),x);un=(x>xk)&(x<=528)
    else: xk=-MX+n;X=np.where(x<-MX,xk+(-MX-x),x);un=(x<xk)&(x>=-MX)
    t=k[:150][:,(np.arange(CW)<CW-round(n*K)) if right else (np.arange(CW)>round(n*K))];tn=np.flatnonzero(t.mean(1)>.05);yk=-MT+((tn.max()+1)/K+2 if len(tn) else 0);Y=np.where(y<yk,2*yk-y,y)       # rows above that nobody saw: mirrored too, but painted where they show
    un=(un&(y<17))|((y<yk)&(y>=-MT-1));q=at(P,X,Y,-MX,-MT,m=cv2.INTER_LINEAR);r=lama(s,q,un.astype(np.float32));r=r+(r-lp(r,1.3))*.6
    U,V=(xx+.5-(528+110-512) if right else xx+MX+110)-.5,yy+MT+90-.5;R=cv2.remap(r.astype(np.float32),U[:186].astype(np.float32),V[:186].astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);w=np.maximum(lp(k[:186],2.5),k[:186])[...,None];w=w*((U[:186]>=0)&(U[:186]<=511))[...,None]
    o=P.copy();o[:186]=o[:186]*(1-w)+R*w;return o.clip(0,1)
def go(s,g,nb,way):
    I=np.zeros((CH,CW,3),np.float32);I[156:1428,72:792]=inn(g)
    for right in (False,True): c,v=side(g,I,right);I[c]=v
    t=np.s_[:186];out=(xx[t]<2)|(xx[t]>478);w=np.where(out,ss(9,17,yy[t]),ss(0,4,yy[t]));known=np.ones((CH,CW),np.float32);known[t]=w>.5
    if nb is None: return below(whole(s,I*known[...,None],1-known)),1-known.mean()
    m=A[f'{way}_{g}'];X,Y=m[0,0]*xx[t]+m[0,1]*yy[t]+m[0,2],m[1,0]*xx[t]+m[1,1]*yy[t]+m[1,2];ok=(X>-47)&(X<527)&(Y>-103);c=at(nb,X,Y,-MX,-MT);I[t]=I[t]*w[...,None]+c*(1-w[...,None]);known[t]=np.maximum(known[t],ok);k=1-known
    return below(edge(s,I,k,way=='back') if k.sum()>30 else I),k.mean()
def write(g,P):
    t=f'ext/{g}.{os.getpid()}.png';cv2.imwrite(t,(P*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2]);os.replace(t,f'ext/{g}.png')
if __name__=='__main__':
    os.makedirs('ext',exist_ok=True);s=sess();c=sys.argv[1]
    if c=='a': P,seq,way=None,range(180,int(sys.argv[2])-1 if len(sys.argv)>2 else 153,-1),'fwd'
    else:
        while not os.path.exists('ext/180.png'): time.sleep(1)
        time.sleep(.3);P,seq,way=cv2.imread('ext/180.png').astype(np.float32)/255,range(181,int(sys.argv[2])+1 if len(sys.argv)>2 else 207),'back'
    for g in seq:
        t=time.time();P,q=go(s,g,P,way);write(g,P);print(g,f'painted {q*100:.1f} %',round(time.time()-t,1),'s',flush=True)
