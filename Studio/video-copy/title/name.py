import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
b=cv2.imread('lg/big.png').astype(np.float32)/255;m=cv2.imread('lg/m_lite.png',0).astype(np.float32)/255;H_,W_=m.shape;Y,X=np.mgrid[0:H_,0:W_].astype(np.float32)
# the old pompom left purple light on the lower hem of the ribbon: the clean hem beside it goes on there instead
sol0=m>.5;edge=np.array([np.where(sol0[600:,x])[0].max()+600 if sol0[600:,x].any() else 0 for x in range(W_)],np.float32);edge=cv2.GaussianBlur(edge[None],(0,0),3)[0]
N=70;K_=np.arange(-6,N,dtype=np.float32);xx=np.arange(490,790,dtype=np.float32)
def hem(xs): return cv2.remap(b,np.repeat(xs[None].astype(np.float32),len(K_),0),(np.interp(xs,np.arange(W_),edge)[None]-K_[:,None]).astype(np.float32),cv2.INTER_CUBIC)
L_,R_=hem(1000-xx),hem(1570-xx);t=ss(625,655,xx)[None,:,None];H2=(L_*(1-t)+R_*t).clip(0,1)
side=(ss(490,512,xx)*ss(790,768,xx))[None,:,None]*ss(N-1,N-16,K_)[:,None,None];q=np.zeros_like(b);w=np.zeros((H_,W_,1),np.float32)
for i,x in enumerate(range(490,790)):
    ys=np.arange(int(edge[x])-N+2,int(edge[x])+6);k=(edge[x]-ys);j=np.interp(k,K_,np.arange(len(K_)));lo=np.floor(j).astype(int).clip(0,len(K_)-2);f=(j-lo)[:,None];q[ys,x]=H2[lo,i]*(1-f)+H2[lo+1,i]*f;w[ys,x]=side[lo,i]*(1-f)+side[lo+1,i]*f
b=(b*(1-w)+q*w).astype(np.float32)
# the two little gaps under the crown show the old picture: felt there too
g=((X>664)&(X<736)&(Y>196)&(Y<236)&(b[...,1]>b[...,2]+.02)&(b[...,1]>.16)).astype(np.float32);print('gap',int(g.sum()));g=cv2.GaussianBlur(cv2.dilate(g,np.ones((7,7))),(0,0),1.5)[...,None];b=b*(1-g)+np.array([.36,.10,.20],np.float32)*g
# no blue light of the old picture round the edge
sol=(cv2.erode(m,np.ones((7,7)))>.98).astype(np.float32);cs=[b*sol[...,None]];ws=[sol]
for i in range(6): cs.append(cv2.resize(cs[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));ws.append(cv2.resize(ws[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
o=cs[-1]/np.maximum(ws[-1],1e-6)[...,None]
for a_,b_ in zip(cs[-2::-1],ws[-2::-1]): o=cv2.resize(o,(b_.shape[1],b_.shape[0]));q=np.clip(b_*4,0,1)[...,None];o=o*(1-q)+a_/np.maximum(b_,1e-6)[...,None]*q
q=cv2.GaussianBlur(sol,(0,0),1.2)[...,None];b=b*q+o*(1-q);al=ss(.12,.90,m)
ys,xs=np.where(al>.02);x0,x1,y0,y1=xs.min()-2,xs.max()+3,ys.min()-2,ys.max()+3;x0,y0=max(0,x0),max(0,y0);c=np.dstack([b,al])[y0:y1,x0:x1];print('name',c.shape,'aspect',c.shape[0]/c.shape[1])
cv2.imwrite('/home/user/bubblewoof/Game/web/art/name.webp',(c*255+.5).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,92])
v=c[...,:3]*c[...,3:]+np.array([.30,.12,.24])*(1-c[...,3:]);cv2.imwrite('name.jpg',(v*255).clip(0,255).astype(np.uint8),[1,92])
# a soap bubble: only its shine, to be laid over any picture
a=cv2.imread('cover.png')[4:80,80:156];cv2.imwrite('bb/001.png',a)
