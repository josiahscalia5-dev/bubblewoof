# track.py : follows the second golden arch and the scenery inside it through the reference (and the original), each against picture KEY
import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
cv2.setNumThreads(1)
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
kind=sys.argv[1];KEY=60;k=1.5;what=sys.argv[2]
pat=S+('orig1/%04d.png' if kind=='orig' else 'full/%04d.png')
def L(i):
    m=cv2.resize(cv2.imread(pat%i),(720,1272),interpolation=cv2.INTER_AREA)[:480];return cv2.GaussianBlur(m,(0,0),1.2).astype(np.float32)
y,x=np.mgrid[0:480,0:720].astype(np.float32);x=(x+.5)/k;y=(y+.5)/k
r=np.hypot(x-283,y-276)
M={'arch':((r>108)&(r<146)&(y<290)),'in':((r<104)&(y<272)&(y>150)&(x<368))}[what].astype(np.uint8)*255     # in picture 60
T=L(KEY);T=cv2.cvtColor(T,cv2.COLOR_BGR2GRAY)
def go(rng):
    W=np.eye(2,3,dtype=np.float32);out={}
    for i in rng:
        I=cv2.cvtColor(L(i),cv2.COLOR_BGR2GRAY)
        try:cc,W=cv2.findTransformECC(T,I,W.copy(),cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),M,5)
        except cv2.error as e:out[i]=(np.nan,)*7;print('lost',i);break
        out[i]=(cc,*W.ravel())
    return out
o=go(range(KEY,-1,-1));o.update(go(range(KEY,int(sys.argv[3])+1)))
A=np.array([[i,*o[i]] for i in sorted(o) if len(o[i])==7]);np.save(S+f'tr_{kind}_{what}.npy',A)
