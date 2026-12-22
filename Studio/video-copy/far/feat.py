# feat.py : single points of the scenery behind the arch, followed in the game's own pictures 54..84 (template of picture 60, scaled), and where they stand in relation to the ring of lamps
from base import *
R={int(r[0]):r[1:4] for r in np.load('ring.npy')}
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(np.clip(ext(i),0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),.8)
G={i:g(i) for i in range(52,86)}
P={'yellow star':(230.5,262),'pink star':(271,241),'lamp a':(313.5,293),'lamp b':(319,277.5),'lamp c':(327,262),'lamp d':(337.5,251),'peach cloud':(224,300),'wool left':(200,238),'wool top':(262,212)}
if __name__=='__main__':
    T={}
    for n,(x,y) in P.items():
        cur=np.array(px(x,y));s=1.;h=15 if 'lamp' in n else 21;t={60:(*cur,1.)};
        for d in(-1,1):
            cur=np.array(px(x,y));s=1.;M=np.float32([[1,0,0],[0,1,0]]);X=np.arange(-h,h+1,dtype=np.float32)
            tp=cv2.getRectSubPix(G[60],(2*h+1,2*h+1),tuple(map(float,cur)))
            W=np.float32([[1,0,cur[0]-h],[0,1,cur[1]-h]])
            for i in range(60+d,53 if d<0 else 85,d):
                try:cc,W=cv2.findTransformECC(tp,G[i],W.copy(),cv2.MOTION_AFFINE,(3,80,1e-5),None,3)
                except cv2.error:break
                if cc<.93:break
                q=W@np.array([h,h,1.]);t[i]=(q[0],q[1],np.sqrt(abs(np.linalg.det(W[:,:2]))))
        T[n]=t
    np.save('feat.npy',T,allow_pickle=True)
    for n,t in T.items():
        print(n);
        for i in (54,56,58,60,64,68,72,76,80):
            if i in t:
                x,y,s=t[i];X,Y=x/K+X0+.33,y/K+Y0+.33;print(f'   {i}: ({X:.1f},{Y:.1f}) size {s:.3f}',end='')
        print()
