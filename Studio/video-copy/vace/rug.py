# rug.py : the cream knitted tip at the lower left of the girl's first pictures (1..24) was cut by the seam. It gets its lower half (its own upper half, turned over, a little darker) and a soft shadow, painted into the big
#   floor picture strip/still_low_big.png -> strip/still_low_rug.png; glide.py then takes that one. (The film painter invented other things there: a basket, a shoe.)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from glide import *
ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1));Q=4                           # worked out at 4 x film size
f=cv2.imread(D+'bw/open/up/0001.png').astype(np.float32);w=96;S0=820                                    # film picture 1 at K 1.5 : the piece x 0..96, y 820..848
a=cv2.resize(f[int(S0*1.5):,:int(w*1.5)],(w*Q,(848-S0)*Q),interpolation=cv2.INTER_CUBIC);b,g,r=a[...,0]/255,a[...,1]/255,a[...,2]/255
m=((b>.60)&(g>.74)&(r-b<.36)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(m);k=max(range(1,n),key=lambda i:st[i,4]);m=(l==k).astype(np.uint8);h=m.shape[0]
top=np.array([np.nonzero(m[:,x])[0][0] if m[:,x].any() else h for x in range(w*Q)],np.float32);X=np.arange(w*Q);on=np.nonzero(top<h)[0];tip=on.max();print('tip reaches x',tip/Q,'height at the edge',(h-top[0])/Q)
top=cv2.GaussianBlur(top[None],(0,0),5)[0]
H=40*Q;C=np.zeros((h+H,w*Q,3),np.float32);C[:h]=a;yy,xx=np.mgrid[0:h+H,0:w*Q].astype(np.float32);end=tip+3.*Q
low=15.*Q*np.sqrt(np.clip(1-(X/end)**2,0,1)).astype(np.float32)                                         # a soft round lower side
t=yy-h+.5;xs=xx*(1-.50*ss(0,7*Q,t));th=np.interp(xs.ravel(),X,h-top).reshape(xs.shape).astype(np.float32);ys=h-1-np.clip(t/np.maximum(low,1)[None],0,1)*(th*.80)
B=cv2.remap(a,xs.astype(np.float32),ys.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);d=np.clip(t/np.maximum(low,1)[None],0,1.2);C[h:]=(B*(1-.24*d**1.6)[...,None])[h:]
rough=cv2.GaussianBlur(np.random.default_rng(3).normal(size=w*Q).astype(np.float32)[None],(0,0),1.1*Q)[0];rough*=1.0*Q/rough.std()                          # little loops along its edge
A=ss(-1.6,1.6,(h+low+rough*np.clip(low/(4*Q),0,1))[None]-yy)*ss(-1.6,1.6,yy-top[None])*(xx<end)
sh=cv2.GaussianBlur(np.roll(A,int(3*Q),0),(0,0),2.4*Q)*(1-A)
C=cv2.resize(C,(w,(h+H)//Q),interpolation=cv2.INTER_AREA);A=cv2.resize(A,(w,(h+H)//Q),interpolation=cv2.INTER_AREA);sh=cv2.resize(sh.astype(np.float32),(w,(h+H)//Q),interpolation=cv2.INTER_AREA)
E=cv2.imread('strip/still_low_big.png').astype(np.float32);y0=848-296;G=np.array([[1,0,16],[0,1,-y0],[0,0,1.]])@np.vstack([par(0)(1),[0,0,1]])@np.array([[1,0,0],[0,1,S0],[0,0,1.]])       # piece -> picture 1 -> picture 41 -> big floor picture
W=lambda q:cv2.warpPerspective(q.astype(np.float32),G,(512,512),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
al=W(np.pad(A,((0,0),(0,0)))).clip(0,1);co=W(C*A[...,None]);s2=W(sh).clip(0,1)
# left of the picture's own edge: go on straight
x0=int(np.ceil(G[0,2]))+1
for q in (al,s2):q[:,:x0]=q[:,x0:x0+1]
co[:,:x0]=co[:,x0:x0+1]
E=E*(1-.34*s2[...,None]);E=E*(1-al[...,None])+co;cv2.imwrite('strip/still_low_rug.png',E.clip(0,255).round().astype(np.uint8))
