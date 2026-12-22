# around.py : the scenery goes on round the owner's start picture, for phones that are taller or wider than it. Nothing of the picture itself is changed.
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
A=cv2.imread('menu.png').astype(np.float32)/255;H0,W0=A.shape[:2];MX=260;MY=300
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
L=np.load('side.npy').astype(np.float32)                                     # H0 x (W0+2*MX): what the fill-in program saw left and right
P=np.zeros_like(L);P[:,MX:MX+W0]=A;w=P.shape[1];x=np.arange(w,dtype=np.float32)
def side(sgn):
    e=A[:,:10] if sgn<0 else A[:,-10:];Sx=e.mean(1,keepdims=True)             # the colour of each row at the edge
    far=cv2.GaussianBlur(Sx,(0,0),sigmaX=.1,sigmaY=26,borderType=cv2.BORDER_REPLICATE);near=cv2.GaussianBlur(Sx,(0,0),sigmaX=.1,sigmaY=1.2,borderType=cv2.BORDER_REPLICATE)
    d=(MX-x) if sgn<0 else (x-(MX+W0-1));sel=d>0;d=np.maximum(d,0)[None,:,None]
    base=near+(far-near)*ss(6,150,d)
    lo=cv2.GaussianBlur(L,(0,0),34);tex=L-lo                                  # clouds and streaks only, colours from the picture
    drift=(lo-far)*np.exp(-d/90)*ss(0,40,d)
    o=base+(tex*.95*ss(0,26,d)+drift*.8)*(1-ss(120,232,d))
    # the fine streaks of the water next to the edge, mirrored
    Q=A if sgn<0 else A[:,::-1];hf=Q-cv2.GaussianBlur(Q,(0,0),7);m=np.zeros((H0,W0),np.float32);m[985:1190,:12]=1;m[1330:,:150]=1;m=cv2.GaussianBlur(m,(0,0),9)[...,None]
    k=np.clip(d[0,:,0].astype(int)-1,0,W0-1);o=o+(hf*m)[:,k]*(1-ss(30,190,d))
    P[:,sel]=o[:,sel]
side(-1);side(1)
T=np.zeros((H0+2*MY,w,3),np.float32);T[MY:MY+H0]=P
def grow(up):
    q=P if up else P[::-1];r=cv2.GaussianBlur(q[:14].mean(0,keepdims=True),(0,0),sigmaX=26,sigmaY=.1,borderType=cv2.BORDER_REPLICATE)
    n=np.arange(1,MY+1,dtype=np.float32)[:,None,None];deep=r*np.float32([.80,.84,.88] if up else [.78,.78,.80])
    b=r+(deep-r)*ss(0,300,n)
    k=np.minimum(np.arange(MY),16 if up else 62);hf=q[:70]-cv2.GaussianBlur(q[:70],(0,0),sigmaX=30,sigmaY=9)     # the last rows run out, mirrored
    b=b+(q[k]-r)*np.exp(-n/(7 if up else 16))*(1-ss(6,16,n) if up else 1-ss(24,60,n))
    if not up:                                                                  # quiet streaks, as in the picture's own dark water
        src=A[1640:1770,8:150];src=src-cv2.GaussianBlur(src,(0,0),12);rng=np.random.default_rng(3)
        st=cv2.resize(rng.normal(size=(MY//5,w//170)).astype(np.float32),(w,MY),interpolation=cv2.INTER_CUBIC);b=b+st[...,None]*np.float32([.013,.008,.004])*ss(8,60,n)*(1-ss(150,300,n))
    return b[::-1] if up else b
T[:MY]=grow(True);T[MY+H0:]=grow(False)
rng=np.random.default_rng(1);g=rng.normal(size=T.shape[:2]).astype(np.float32);g=(g-cv2.GaussianBlur(g,(0,0),1.2))*.0034
G=T+g[...,None];G[MY:MY+H0,MX:MX+W0]=A
np.save('around.npy',G);cv2.imwrite('around.png',(G*255+.5).clip(0,255).astype(np.uint8))
cv2.imwrite('around.webp',(G*255+.5).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]);print(os.path.getsize('around.webp'),G.shape)
v=G.copy();cv2.imwrite('around.jpg',cv2.resize((v*255+.5).clip(0,255).astype(np.uint8),None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA),[1,92])
