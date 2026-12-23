# ringcut.py : the round steel ring of the washing machine's door, cut out of the owner's opening film (picture 163) and made exactly round -> paint/refs/ring.png (outer radius 700 of 1500 pixels, inner 528)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import numpy as np,cv2
S='/tmp/claude-0/s/518830892029/scratchpad/';a=cv2.imread(S+'op/f/163.png').astype(np.float32);cx,cy,rx,ry=263.,382.,189.,225.
N=1440;th=np.linspace(0,2*np.pi,N,endpoint=False).astype(np.float32);rh=np.linspace(.60,1.12,520).astype(np.float32);T,R=np.meshgrid(th,rh);P=cv2.remap(a,cx+R*rx*np.cos(T),cy+R*ry*np.sin(T),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# outer edge: where the green machine begins (green clearly over red); inner edge: a constant share of it, the bright polished band only
G=cv2.GaussianBlur(P,(0,0),2);green=G[...,1]-G[...,2];o=np.zeros(N)
for i in range(N):
    j=np.where((green[:,i]>4)&(rh>.90))[0];o[i]=rh[j[0]] if len(j) else np.nan
def smooth(v,k=4):                                    # an ellipse that is a little off: only the slow waves
    ok=~np.isnan(v);A=np.stack([np.ones(N)]+[f(m*th) for m in range(1,k) for f in (np.cos,np.sin)],1);w=ok.copy()
    for _ in range(6):
        c=np.linalg.lstsq(A[w],v[w],rcond=None)[0];e=v-A@c;w=ok&(np.abs(np.nan_to_num(e,nan=9))<.02)
    return A@c
O=smooth(o)-.024;d=.5*(P[...,2]+P[...,1]);I=np.zeros(N)
g=np.gradient(cv2.GaussianBlur(d,(0,0),2),axis=0)
for i in range(N):
    m=(rh>O[i]*.76)&(rh<O[i]*.90);I[i]=rh[m][np.argmax(np.abs(g[m,i]))]
I=smooth(I)+.004;print('outer %.3f..%.3f inner %.3f..%.3f'%(O.min(),O.max(),I.min(),I.max()))
M=1500;Y,X=np.mgrid[0:M,0:M].astype(np.float32);r=np.hypot(X-M/2,Y-M/2);t=np.arctan2(Y-M/2,X-M/2)%(2*np.pi);ti=(t/(2*np.pi)*N);k=((r-528)/(700-528));i0=ti.astype(int)%N;Oi=O[i0].astype(np.float32);Ii=I[i0].astype(np.float32);rr=Ii+(Oi-Ii)*k
im=cv2.remap(a,(cx+rr*rx*np.cos(t)).astype(np.float32),(cy+rr*ry*np.sin(t)).astype(np.float32),cv2.INTER_CUBIC);al=np.clip((r-527)/3,0,1)*np.clip((701-r)/3,0,1)
cv2.imwrite(S+'paint/refs/ring.png',np.dstack([im,al*255]).clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/ring.jpg',cv2.resize(im*al[...,None]+60*(1-al[...,None]),(600,600),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8),[1,92])
