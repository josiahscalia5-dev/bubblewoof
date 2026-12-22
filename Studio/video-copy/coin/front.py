# front.py : up.png (the crisp gold button, seen at a slant) -> front.png, the same button seen from the front (1024x1024, see-through outside)
import sys;S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/';sys.path.insert(0,S+'pylib')
import cv2,numpy as np
a=cv2.imread('up.png').astype(np.float32);X,Y=110,180;cx,cy,A,B=401+X,282+Y,333.,186.
hsv=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2HSV);m=((hsv[...,0]<34)&(hsv[...,1]>120)&(hsv[...,2]>90)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((31,31),np.uint8))
n=720;th=np.arange(n)*2*np.pi/n;R=np.ones(n)
for i,t in enumerate(th):                                          # the real outline of the upper half (rays of light left out), an ellipse below
    if np.sin(t)>.12:continue
    p=[m[int(round(cy+B*k*np.sin(t))),int(round(cx+A*k*np.cos(t)))] for k in np.arange(.86,1.10,.004)];k=np.flatnonzero(np.array(p)==0);R[i]=.86+.004*(k[0] if len(k) else 60)-.004
R=np.clip(R,.88,1.06);k=np.exp(-np.arange(-60,61)**2/2/14.**2);k/=k.sum();R=np.convolve(np.r_[R[-60:],R,R[:60]],k,'valid')
print('outline',R[::60].round(3))
N=1024;g=np.linspace(-1,1,N)*1.02;u,v=np.meshgrid(g,g);rot=np.deg2rad(15.5);u1,v1=u*np.cos(rot)-v*np.sin(rot),u*np.sin(rot)+v*np.cos(rot)       # upright holes
# the four holes onto an exact square (full in the middle, nothing at the rim)
H=np.array([(365,238),(488,251),(317,310),(442,322)],float)-(401,282);H/=(A,B);s=.2;want=np.array([(-s,-s),(s,-s),(-s,s),(s,s)]);c,z=np.cos(rot),np.sin(rot);want=want@np.array([[c,z],[-z,c]])
M=np.linalg.lstsq(np.c_[want,np.ones(4)],H,rcond=None)[0];r=np.hypot(u,v);w=np.clip((.8-r)/.42,0,1);w=w*w*(3-2*w)
q=np.stack([u1,v1,np.ones_like(u1)],-1)@M;U=u1*(1-w)+q[...,0]*w;V=v1*(1-w)+q[...,1]*w
t=np.arctan2(V,U)%(2*np.pi);k=np.interp(t.ravel(),np.r_[th,2*np.pi],np.r_[R,R[0]]).reshape(t.shape);k=1+(k-1)*np.clip((r-.3)/.5,0,1)
f=cv2.remap(a,(cx+A*U*k*.992).astype(np.float32),(cy+B*V*k*.992).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,255)
al=np.clip((1-r)*N/2/1.02/1.6+.5,0,1);cv2.imwrite('front.png',np.dstack([f,al*255]).astype(np.uint8))
def on(c,s,bg=(150,110,40)):
    c=cv2.resize(c,(s,s),interpolation=cv2.INTER_AREA).astype(np.float32);x=c[...,3:]/255;return c[...,:3]*x+np.array(bg,np.float32)*(1-x)
F=np.dstack([f,al*255]).astype(np.float32);old=cv2.imread('/home/user/bubblewoof/Game/web/art/bits.webp',-1)
import subprocess
o=old[0:256,0:256].astype(np.float32);rows=[]
for s in (480,):rows.append(np.hstack([on(F,s),on(o,s)]))
cv2.imwrite('check.jpg',np.vstack(rows),[1,92])
