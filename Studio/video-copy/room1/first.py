# first.py : the surroundings of Room 1's first picture (nothing has left the video yet) -> start0.png (864 x 1680)
# The free fill-in program sees the picture on one side of each gap and its mirror image on the other, so lamps, windows and wool close up naturally.
import sys
sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r1")
import tall
from tall import *
k=4/3.;P=120                                                               # working scale (512 px see 384 video pixels), how much mirror image
N=cv2.resize(canvas0(0)[round(MT*K):round((MT+H)*K),round(MX*K):round((MX+W)*K)],(round(W*k),round(H*k)),interpolation=cv2.INTER_CUBIC).clip(0,1);N=N[:-4]
g=[round(v*k) for v in(MT,MB,MX,MX)];p=round(P*k);h,w=N.shape[:2]
B=np.zeros((h+g[0]+g[1]+2*p,w+g[2]+g[3]+2*p,3),np.float32);M=np.ones(B.shape[:2],np.float32);oy,ox=g[0]+p,g[2]+p
rows=[(slice(0,p),N[:p][::-1]),(slice(oy,oy+h),N),(slice(oy+h+g[1],oy+h+g[1]+p),N[-p:][::-1])]
for r,v in rows:
    for c,q in((slice(0,p),v[:,:p][:,::-1]),(slice(ox,ox+w),v),(slice(ox+w+g[3],ox+w+g[3]+p),v[:,-p:][:,::-1])): B[r,c]=q;M[r,c]=0
def run(y0,x0):
    y0=int(np.clip(y0,0,B.shape[0]-512));x0=int(np.clip(x0,0,B.shape[1]-512));s=np.s_[y0:y0+512,x0:x0+512]
    if M[s].max()<=0: return
    L=lama(B[s],M[s]);e=(M[s]>.5);o=B[s].copy();o[e]=L[e];keep=np.zeros((512,512),bool);keep[60:-60,60:-60]=True     # only the middle of each look counts
    if y0==0: keep[:60,60:-60]=True
    if y0==B.shape[0]-512: keep[-60:,60:-60]=True
    if x0==0: keep[:,:60]=keep[:,60:61]
    if x0==B.shape[1]-512: keep[:,-60:]=keep[:,-61:-60]
    u=e&keep;t=B[s];t[u]=o[u];m=M[s];m[u]=0
for x0 in range(0,B.shape[1]-511+300,200): run(oy-g[0]//2-256,x0)          # above
for x0 in range(0,B.shape[1]-511+300,200): run(oy+h+g[1]//2-256,x0)        # below
for y0 in range(0,B.shape[0]-511+300,200): run(y0,ox-g[2]//2-256);run(y0,ox+w+g[3]//2-256)
C_=B[p:-p,p:-p];C_=cv2.resize(C_,(CW,round(C_.shape[0]*CW/C_.shape[1])),interpolation=cv2.INTER_CUBIC);O=np.zeros((CH,CW,3),np.float32);n=min(CH,C_.shape[0]);O[:n]=C_[:n];O[n:]=C_[n-1:n]
E=canvas0(0);q=(ss(0,3.,DO)*IN)[...,None];P0=(E*q+O*(1-q)).astype(np.float32)
# below: his wake runs on along its own rays (they all start at one point under him), first mirrored at the border, then the same wake once more, larger
ay=565.;d=np.maximum(y-848,0);f1=(848-d*.85-ay)/np.maximum(y-ay,1);z=.63;w=1-ss(14,64,d)
A1=samp(P0,240+(x-240)*f1,ay+(y-ay)*f1,K,-MX,-MT);A2=samp(P0,240+(x-240)*z,ay+(y-ay)*z,K,-MX,-MT)
lo=lambda a:np.dstack([lp(a[...,i],40) for i in range(3)]);A2=A2+(lo(A1)-lo(A2))*.5
R=A1*w[...,None]+A2*(1-w)[...,None];s=ss(844,849,y)[...,None];save('start0.png',P0*(1-s)+R*s);print('left open',int((M[p:-p,p:-p]>0).sum()))
# second look: wool instead of the leftovers above the gold star
Z=cv2.imread('start0.png').astype(np.float32)/255;x0,y0,n=10,-104,384;r=np.s_[round((y0+MT)*K):round((y0+MT+n)*K),round((x0+MX)*K):round((x0+MX+n)*K)]
hx,hy=x[r],y[r];h=((hx>128)&(hx<292)&(hy<-5)).astype(np.float32);L=lama(Z[r],cv2.dilate(h,np.ones((5,5))));b=lp(h,3.)[...,None];b=np.maximum(b,h[...,None]*.0);Z[r]=Z[r]*(1-b)+L*b;save('start0.png',Z)
