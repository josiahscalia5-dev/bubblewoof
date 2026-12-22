# drop.py out_dir first last : what is behind him at the drop, built from the rings the video itself shows there (seen above his hat a moment later)
import sys;sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r2")
from rl import *
X0,Y0=-48,300;_c={}
def ext(f):
    if f not in _c: _c[f]=cv2.GaussianBlur(cv2.imread(f'ext/{f:03d}.png'),(0,0),.6).astype(np.float32)/255
    return _c[f]
T=lambda f,q,v:float(np.interp(f,q,v))
line=lambda f,f0,a,s:1/(a+s*(f-f0)/2)                       # a ring grows as 1/distance
A=lambda f:(T(f,(226,230,234,238),(239,241,242,242.7)),T(f,(226,228,230,232,234,236,238,240,242),(482.7,475,465.6,454.2,442.2,429.6,415.4,400,383)),line(f,226,.01217,-.001218))
B=lambda f:(241.5,T(f,(228,230,232,234,236,238,240,242,244,246,248,250,252),(517,510,502,493,483,472,460,446.5,430.7,412.6,391.4,366.6,338)),line(f,242,.01054,-.00142))
Yr=lambda f:(T(f,(240,250,256),(241.5,243.5,244)),T(f,(230,232,234,236,238,240,242,244,246,248,250,252,254,256),(526,519,512,504,495,485,473,460,444,425.5,406.8,389,377,369.2)),line(f,246,.0149,-.00143))
C=lambda f:(241.,T(f,(230,232,234,236,238,240,242,244,246,248,250),(535,528,519,510,500,490,479,466,453,436,415)),line(f,246,.00617,-.00078))
yy,xx=np.mgrid[0:716,0:576].astype(np.float32);xx=xx+.5+X0;yy=yy+.5+Y0
def ring(f,p,src,s):                                        # the ring as it stands in picture src, upper half mirrored down
    u=(xx-p[0])/p[2];v=-np.abs((yy-p[1])/p[2]);return cv2.remap(ext(src),((s[0]+u*s[2]+48)*K-.5).astype(np.float32),((s[1]+v*s[2]+104)*K-.5).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).clip(0,1)
rad=lambda p:np.hypot(xx-p[0],yy-p[1])/p[2]
def pull(img,w,levels=8):
    a=[(img*w[...,None],w)]
    for i in range(levels): q,v=a[-1];a.append((cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(v,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)))
    o=a[-1][0]/np.maximum(a[-1][1],1e-6)[...,None]
    for q,v in a[-2::-1]:
        o=cv2.resize(o,(v.shape[1],v.shape[0]),interpolation=cv2.INTER_CUBIC);t=np.minimum(1,v*1.)[...,None];o=o*(1-t)+q/np.maximum(v,1e-6)[...,None]*t
    return o
def make(f):
    old=cv2.imread(f'cw0/{f:03d}.png').astype(np.float32)/255 if os.path.exists(f'cw0/{f:03d}.png') and os.environ.get('OLD') else cv2.imread(f'cw/{f:03d}.png').astype(np.float32)/255
    m=cv2.imread(f'cw/{f:03d}_m.png').astype(np.float32)/255;M,S=m[...,0],m[...,1]
    a,b,y,c=A(f),B(f),Yr(f),C(f)
    TB=ring(f,b,248,(241.4,391.4,158.3));TY=ring(f,y,254,(244.1,377.,109.7));TA=ring(f,a,238,(242.7,415.4,205.7))
    rb,ry,ra,rc=rad(b),rad(y),rad(a),rad(c)
    haze=np.median(TB[(rb>.70)&(rb<.80)],0) if f>=232 else np.array([.60,.40,.22],np.float32)
    # far to near
    deep=pull(old,((M<.02)&(S<.02)).astype(np.float32)*np.exp(-np.maximum(0,old.max(-1)-.62)*18))      # calm water from round about
    k=ss(231,241,np.float32(f));o=deep*(1-ss(1.06,.72,rc)[...,None]*k*.75)+haze*ss(1.06,.72,rc)[...,None]*k*.75
    t=ss(1.34,1.10,ry)*(.25+.75*ss(236,246,np.float32(f)))*ss(230,236,np.float32(f));o=o*(1-t[...,None])+TY*t[...,None]
    # the slide goes on beyond the edge
    top=np.array([np.nonzero(S[:,x]>.5)[0].min() if (S[:,x]>.5).any() else 716 for x in range(576)],np.float32)+Y0;edge=float(np.median(top[int(b[0]+48)-26:int(b[0]+48)+26]))
    p=((yy-y[1])/(edge-y[1])).clip(0,1.2);hw=4+34*p**1.5;d=np.abs(xx-(y[0]*(1-p)+b[0]*p));s=ss(hw+1.5,hw-1.5,d)*ss(0,.16,p)*(yy>y[1])*ss(231,238,np.float32(f))*.88
    blue=np.array([.86,.70,.36],np.float32)*(1-p[...,None]*.25)+np.array([.10,.09,.06],np.float32)*(ss(.6,1.,d/np.maximum(hw,1)))[...,None];o=o*(1-s[...,None])+blue*s[...,None]
    t=ss(.72,.80,rb)*ss(1.16,1.10,rb)*ss(231,237,np.float32(f));o=o*(1-t[...,None])+TB*t[...,None]
    t=ss(.86,.91,ra)*ss(1.13,1.09,ra)*(f<241);o=o*(1-t[...,None])+TA*t[...,None]
    # fits the video's own colours where the two meet
    band=((M>.0)&(M<.35)).astype(np.float32)*(S<.05)*0+cv2.dilate((M>.02).astype(np.float32),np.ones((11,11)))*(M<.02)*(S<.02);diff=pull(np.clip(old-o,-.25,.25),band);o=(o+cv2.GaussianBlur(diff,(0,0),6)).clip(0,1)
    where=ss(1.10,1.0,ra)*(f<234)+(f>=234)*np.maximum(ss(1.12,1.02,rc),ss(edge-46,edge-26,yy)*ss(1.3,1.1,rc));w=(M*(1-S)*where).clip(0,1)
    # the water's edge itself stays: a soft light line, as elsewhere on the slide
    return old*(1-w[...,None])+o*w[...,None],edge
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    for f in range(int(sys.argv[2]),int(sys.argv[3])):
        r,e=make(f);save(f'{out}/{f:03d}.png',r);print(f,'edge',round(e,1),end=' ',flush=True)
