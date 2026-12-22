# tall.py a|b [last] : the camera-move pictures without him, tall for phones: ext/NNN.png (864x1680 = video x -48..528, y -104..1016 at 1.5)
#  a: from picture 180 back to 154, b: from 181 on to 206 (b waits for 180). What lies outside the video is taken from the neighbour picture, where it was or will be seen,
#  moved the way the border moves (border.npz); only what no picture ever shows is painted by the free tool LaMa, once, and then travels along.
import time
import sys;sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/cam")
from cl import *
src=open(S+'/cam/fill.py').read().split("if __name__=='__main__':")[0];exec(src)
MX,MT,MB=48,104,168;CW,CH=864,1680;E=np.load(S+'/cam/border.npz')
yy,xx=np.mgrid[0:CH,0:CW].astype(np.float32);xx=(xx+.5)/K-MX;yy=(yy+.5)/K-MT
IN=(xx>1.2)&(xx<478.8)&(yy>1.6)&(yy<846.4)
def inner(g):
    """the video picture at 1.5, sharp, without him"""
    a=big(g);h=hole(g).astype(np.float32);h=cv2.resize(np.maximum(lp(cv2.dilate(h,np.ones((5,5))),2.),h),(720,1272),interpolation=cv2.INTER_LINEAR)[...,None];f=cv2.imread(f'{S}/cam/fil/{g}.png').astype(np.float32)/255
    f=cv2.resize(f,(720,1272),interpolation=cv2.INTER_CUBIC);f=(f+(f-lp(f,1.6))*.5).clip(0,1);return a*(1-h)+f*h
def flow(g,way):
    """how every place of the tall picture g has to move to be in its neighbour (way 'fwd' = g+1, 'back' = g-1): the border's movement, carried on outside"""
    q=lambda k,p:np.stack([np.interp(p,np.arange(E[f'{way}_{k}_{g}'].shape[0]),E[f'{way}_{k}_{g}'][:,i]) for i in(0,1)],-1).astype(np.float32)
    t,b=q('top',xx[0]),q('bot',xx[0]);l,r=q('left',yy[:,0]),q('right',yy[:,0]);o=np.zeros((CH,CW,2),np.float32)
    o[:]=np.where((xx<240)[...,None],l[:,None],r[:,None]);up=(1-ss(-6,14,yy))[...,None];lo=ss(834,854,yy)[...,None];g_=1+np.maximum(yy-848,0)[...,None]/500
    return (o*(1-up-lo)+t[None]*up+b[None]*g_*lo).astype(np.float32)
def paint(s,P,k):
    """unknown places (k) painted; two square pieces, above and below"""
    o=P.copy()
    for r0,r1 in ((0,864),(816,1680)):
        h=k[r0:r1]
        if h.sum()<40: continue
        a=cv2.resize(o[r0:r1],(512,512),interpolation=cv2.INTER_AREA);m=(cv2.resize(h,(512,512),interpolation=cv2.INTER_AREA)>.02).astype(np.float32);r=lama(s,a,m)
        r=cv2.resize(r,(864,864),interpolation=cv2.INTER_CUBIC);w=np.maximum(lp(h,2.),h)[...,None];o[r0:r1]=o[r0:r1]*(1-w)+r*w
    return o.clip(0,1)
def go(s,g,nb,way):
    """picture g from its finished neighbour nb"""
    I=np.zeros((CH,CW,3),np.float32);a=inner(g);I[156:1428,72:792]=a;known=IN.astype(np.float32)
    if nb is not None:
        f=flow(g,way);X,Y=(xx+f[...,0]+MX)*K-.5,(yy+f[...,1]+MT)*K-.5;c=cv2.remap(nb,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).clip(0,1);ok=((X>1)&(X<CW-2)&(Y>1)&(Y<CH-2))
        d=np.minimum(np.minimum(xx-1,479-xx),np.minimum(yy-1.5,846.5-yy));w=ss(0,5,d)*IN;I=I*w[...,None]+c*(1-w[...,None]);known=np.maximum(IN,ok).astype(np.float32)          # 5 px of soft passage
    k=(known<.5).astype(np.float32);t=k.sum()/k.size;return (paint(s,I,k) if k.any() else I),t
def write(g,P):
    t=f'ext/{g}.{os.getpid()}.png';cv2.imwrite(t,(P*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2]);os.replace(t,f'ext/{g}.png')
if __name__=='__main__':
    os.makedirs('ext',exist_ok=True);s=sess();c=sys.argv[1]
    if c=='a': P,seq,way=None,range(180,int(sys.argv[2]) if len(sys.argv)>2 else 153,-1),'fwd'
    else:
        while not os.path.exists('ext/180.png'): time.sleep(1)
        time.sleep(.3);P,seq,way=cv2.imread('ext/180.png').astype(np.float32)/255,range(181,int(sys.argv[2]) if len(sys.argv)>2 else 207),'back'
    for g in seq:
        t=time.time();P,q=go(s,g,P,way);write(g,P);print(g,f'painted {q*100:.1f} %',round(time.time()-t,1),'s',flush=True)
