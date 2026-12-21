# splits one moment into: world / trail+foam / him  (stored ready to draw), and checks they add up to the video again
import sys
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lama import *
f=int(sys.argv[1]);n=f'{f:03d}'
rd=lambda p:cv2.imread(p).astype(np.float32)/255
E,P,B=rd(f'ext/{n}.png'),rd(f'lay/p{n}.png'),rd(f'lay/b{n}.png');M=matte(f)
x,y=grid();out='game/art/'
def split(top,back,base=None,gain=1.0):
    d=top-back
    a=np.where(d>0,d/np.maximum(1-back,1e-3),-d/np.maximum(back,.05)).max(-1).clip(0,1)
    a=np.where(np.abs(d).max(-1)<1.2/255,0,(a*gain).clip(0,1))
    if base is not None: a=np.maximum(a,base)
    col=back+d/np.maximum(a,1e-4)[...,None]
    return a,(col*a[...,None]).clip(0,1)
def store(name,a,pm):
    im=np.dstack([pm,a]);cv2.imwrite(out+name,(im.clip(0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,3])
if f==59:                         # the gold button far ahead becomes its own live thing
    b=box(208,300,272,364);h=np.zeros_like(M);cv2.circle(h,(round((240+MX)*K),round((337.5+MT)*K)),round(9.5*K),1,-1)
    P2=P.copy();P2[b]=lama(P[b],h[b],1)
    g=cv2.GaussianBlur(h,(0,0),2)
    ab,cb=split(E,P2);ab=ab*(h>0)
    # exact inside the little circle, nothing outside
    cb=cb*(h>0)[...,None];store('button059.png',ab[b],cb[b]);P=np.where((h>0)[...,None],P2,P);B=np.where((h>0)[...,None],P2,B)
live=ss(500,530,y) if f!=149 else ss(338,352,y)
B=B*live[...,None]+P*(1-live[...,None])
near=grow(M>.03,13)
B=np.where(((near<.5)&(live>=1))[...,None],E if f!=59 else np.where((np.hypot(x-240,y-337.5)<10)[...,None],B,E),B)
if f!=149:
    # the clean water underneath: no bright specks, and the video's own blue wherever the video shows bare water
    z=ss(560,620,y)[...,None]
    P=P*(1-z)+np.minimum(P,cv2.resize(lp(cv2.resize(P,(CW//4,CH//4),interpolation=cv2.INTER_AREA),6),(CW,CH),interpolation=cv2.INTER_LINEAR)+.035)*z
    hs=cv2.cvtColor(B.astype(np.float32),cv2.COLOR_BGR2HSV)
    wb=((1-ss(.02,.10,np.abs(hs[...,0]/360-.55)-.03))*ss(.45,.65,hs[...,1])*(np.abs(x-240)>(y-324)*.19))[...,None]
    wb=cv2.GaussianBlur(wb,(0,0),2)[...,None]*z
    P=P+wb*(B-P)
ab,cb=split(B,P,gain=1.0)
ap,cp=split(E,B,base=M)
ap=ap*(near>.5);cp=cp*(near>.5)[...,None]
cv2.imwrite(out+f'world{n}.png',(P*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,3])
store(f'trail{n}.png',ab,cb)
b=box(60,330,420,690);store(f'him{n}.png',ap[b],cp[b])
R=P*(1-ab[...,None])+cb;R=R*(1-ap[...,None])+cp
if f==59:
    pass
e=np.abs(R-E).max(-1)*255
if f==59: e[np.hypot(x-240,y-337.5)<11]=0
print(n,'biggest left-over',round(float(e.max()),1),'average',round(float(e.mean()),3),'over 6:',int((e>6).sum()))
cv2.imwrite(f'lay/r{n}.png',(R.clip(0,1)*255+.5).astype(np.uint8));cv2.imwrite(f'lay/e{n}.png',(e*8).clip(0,255).astype(np.uint8))
