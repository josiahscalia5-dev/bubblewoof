# track2.py kind what : follows a part of the picture step by step, each picture against a key picture at most STEP away (key renewed on the way), so nothing gets lost.
# what: arch = ring of the second golden arch; in = scenery inside it. Mask is given in picture 60 and carried along. Result: affine maps picture 60 -> picture i (video pixels)
import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
cv2.setNumThreads(1)
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
kind,what,lo,hi=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);KEY=60;k=2.25;STEP=6
pat=S+('orig1/%04d.png' if kind=='orig' else 'full/%04d.png')
memo={}
def L(i):
    if i not in memo:
        m=cv2.imread(pat%i);m=cv2.resize(m,(1080,1908),interpolation=cv2.INTER_CUBIC)[:760];g=cv2.cvtColor(m,cv2.COLOR_BGR2GRAY).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),1.6);memo[i]=g
    return memo[i]
y,x=np.mgrid[0:760,0:1080].astype(np.float32);x=(x+.5)/k;y=(y+.5)/k;r=np.hypot(x-283,y-276)
M0={'arch':((r>108)&(r<146)&(y<290)),'in':((r<102)&(y<274)&(y>150)&(x<366))}[what].astype(np.uint8)*255
h=lambda W:np.vstack([W,[0,0,1]])
def go(rng):
    key=KEY;Wk=np.eye(3);W=np.eye(3);out={};cur=np.eye(2,3,dtype=np.float32)
    for i in rng:
        Mk=M0 if key==KEY else cv2.warpAffine(M0,Wk[:2].astype(np.float32),(1080,760),flags=cv2.INTER_NEAREST)
        if what=='in' and i<60:                 # what the picture's border or the pink lamp cover does not count
            Mk=Mk.copy()
        ok=True
        try:cc,cur=cv2.findTransformECC(L(key),L(i),cur.copy(),cv2.MOTION_AFFINE,(3,120,1e-6),Mk,5)
        except cv2.error:ok=False
        if not ok:print(kind,what,'lost at',i);break
        T=h(cur)@Wk;out[i]=(cc,*T[:2].ravel())
        if abs(i-key)>=STEP:key=i;Wk=T;cur=np.eye(2,3,dtype=np.float32)
    return out
o=go(range(KEY,lo-1,-1));o.update(go(range(KEY,hi+1)))
np.save(S+f't2_{kind}_{what}.npy',np.array([[i,*o[i]] for i in sorted(o)]))
