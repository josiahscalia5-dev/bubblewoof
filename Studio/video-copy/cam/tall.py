# tall.py a|b [last] : the camera-move pictures without him, tall for phones: ext/NNN.png (864x1680 = video x -48..528, y -104..1016 at 1.5)
#  a: from picture 180 back to 154, b: from 181 on to 206 (b waits for 180).
#  sides: real, from the pictures in which the place comes in or goes out. Above: what a neighbour shows travels along exactly with the wall (topmove.npz), only what no picture
#  shows is painted by the free tool LaMa, once. Below: the picture's own water, a little closer (1.4 times), softly joined.
import sys,time;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam")
from cl import *
src=open(S+'/cam/fill.py').read().split("if __name__=='__main__':")[0];exec(src)
MX,MT,MB=48,104,168;CW,CH=864,1680;E=np.load(S+'/cam/border.npz');A=np.load(S+'/cam/topmove.npz')
yy,xx=np.mgrid[0:CH,0:CW].astype(np.float32);xx=(xx+.5)/K-MX;yy=(yy+.5)/K-MT
inn=lambda g:cv2.imread(f'{S}/cam/inn/{g}.png').astype(np.float32)/255
def at(P,X,Y,x0=0.,y0=0.,b=cv2.BORDER_REPLICATE,m=cv2.INTER_LANCZOS4): return cv2.remap(P,((X-x0)*K-.5).astype(np.float32),((Y-y0)*K-.5).astype(np.float32),m,borderMode=b).clip(0,1)
B=np.load(S+'/cam/wallmove.npz');EX=132;TW,TH=round((576+2*EX)*K),768                       # the wide wall: x -180..660, y -104..408
ty,tx=np.mgrid[0:TH,0:TW].astype(np.float32);tx=(tx+.5)/K-MX-EX;ty=(ty+.5)/K-MT
def step(g,way,X,Y):
    """where a place of the wall is in the next (or last) picture"""
    m,n=A[f'{way}_{g}'],B[f'{way}_{g}'];w=ss(40,230,Y);f=lambda q:q[0]*(1-w)+q[1]*w
    return f((m[0,0]*X+m[0,1]*Y+m[0,2],n[0,0]*X+n[0,1]*Y+n[0,2])),f((m[1,0]*X+m[1,1]*Y+m[1,2],n[1,0]*X+n[1,1]*Y+n[1,2]))
def wide(g):
    """the wall of picture g, also to the left and right of it, as the pictures before and after show it (y from 0 on)"""
    T=np.zeros((TH,TW,3),np.float32);T[156:]=at(inn(g),tx[156:].clip(1,479),ty[156:]);x0,x1=round((MX+EX)*K),round((MX+EX+480)*K)
    for right in (False,True):
        c=np.s_[156:,x1-12:] if right else np.s_[156:,:x0+12];X,Y=tx[c].copy(),ty[c].copy();o_=(X-480) if right else -X;own=T[c].copy();new=at(inn(g),X+np.where(True,(-62 if right else 62)*np.ceil(np.maximum(o_,0)/62+.02),0),Y);done=np.zeros(X.shape,bool);way,d=('fwd',1) if right else ('back',-1)
        for n in range(1,12):
            q=g+(n-1)*d
            if not 154<=q<=206 or not os.path.exists(f'inn/{q+d}.png'): break
            X,Y=step(q,way,X,Y);ok=((X<476) if right else (X>4))&(Y>2)&(Y<844)&~done
            if ok.any(): new[ok]=at(inn(q+d),X,Y)[ok];done|=ok
        w=ss(-7,-1,o_)[...,None];T[c]=own*(1-w)+new*w
    return T
def window(s,T,k,x0):
    """512 px of the wide wall from place x0 on: what is unknown (k) is painted"""
    i=round((x0+MX+EX)*K);q=np.s_[:,i:i+768];m=(cv2.resize(k[q],(512,512),interpolation=cv2.INTER_AREA)>.02).astype(np.float32);r=lama(s,cv2.resize(T[q],(512,512),interpolation=cv2.INTER_AREA),m)
    r=r+(r-lp(r,1.3))*.6;r=cv2.resize(r,(768,768),interpolation=cv2.INTER_CUBIC);w=np.maximum(lp(k[q],2.5),k[q])[...,None];o=T.copy();o[q]=o[q]*(1-w)+r*w;return o.clip(0,1)
def below(P):
    """the water below the video: the same water once more, larger, drawn out from the point under him where the lines of his wake begin"""
    z,ay=.622,560.;r=np.s_[round((796+MT)*K):];X,Y=xx[r],yy[r];p=at(P,240+(X-240)*z,ay+(Y-ay)*z,-MX,-MT);w=ss(799,846,Y);n=round(50*K)
    d=(P[r][:n]-p[:n]).mean(0,keepdims=True);d=cv2.GaussianBlur(d,(0,0),sigmaX=60,sigmaY=.1);d=(.6*d.mean(-1,keepdims=True)+.4*d).clip(-.07,.07);p=p+d*(1-.8*ss(846,1000,Y))[...,None];o=P.copy();o[r]=P[r]*(1-w[...,None])+p*w[...,None];return o.clip(0,1)
def go(s,g,nb,way):
    T=wide(g);t=np.s_[:162];k=np.zeros((TH,TW),np.float32);k[:158]=1
    if nb is None: T=window(s,T,k,-180);k[:,:round((250+MX+EX)*K)]=0;T=window(s,T,k,148)
    else:
        X,Y=step(g,way,tx[t],ty[t]);ok=(X>-MX+1)&(X<527)&(Y>-103);c=at(nb,X,Y,-MX,-MT);w=np.where(ok,ss(0,4,ty[t]),1)[...,None];T[t]=T[t]*w+c*(1-w);k[t]=((~ok)&(ty[t]<1)).astype(np.float32);x=T
        T=window(s,T,k,-180 if way=='fwd' else 148)
    I=np.zeros((CH,CW,3),np.float32);I[156:1428,72:792]=inn(g);a=round(EX*K);r=np.s_[:TH];sd=np.s_[156:1428]
    W0=T[:,a:a+CW];Q=inn(g);o_=np.maximum(xx-480,-xx);cop=at(Q,np.where(xx>240,xx-62,xx+62)[sd],yy[sd]);w=ss(-16,-1,o_[sd])[...,None];I[sd]=I[sd]*(1-w)+cop*w          # the water beside: the same water 62 px further in
    m=1-ss(385,406,yy[r]);I[r]=I[r]*(1-m[...,None])+W0*m[...,None]
    u,l=I[129:153].min(-1).mean(0),I[159:183].min(-1).mean(0);d=cv2.GaussianBlur((l-u).clip(-.08,.08)[None].astype(np.float32),(0,0),sigmaX=45,sigmaY=.1)[0].clip(-.05,.05);t=np.s_[:156]
    I[t]=(I[t]+d[None,:,None]*np.exp(yy[t]/75)[...,None]).clip(0,1)          # the strip takes on the brightness of the wall just below it (lamps and stars do not count)
    return below(I),(k[:,a:a+CW]).mean()*TH/CH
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
