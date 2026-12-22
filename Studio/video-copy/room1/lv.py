import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
s,l=np.load('seat.npy'),np.load('lean.npy');s0,l0=np.load('seat_old.npy'),np.load('lean_old.npy');r=[];n=8
for f in [int(v) for v in sys.argv[2:]]:
    a=cv2.imread(f'n/{f:03d}.png').copy()
    for (S_,L_,c) in((s0,l0,(0,255,255)),(s,l,(0,255,0))):
        p=S_[f];v=np.array([np.cos(L_[f]),np.sin(L_[f])]);q=np.array([np.sin(L_[f]),-np.cos(L_[f])]);t=lambda z:tuple(int(round(k)) for k in z)
        cv2.line(a,t(p-v*90),t(p+v*90),c,2);cv2.line(a,t(p),t(p+q*110),c,2)
    cv2.putText(a,str(f),(6,360),0,1,(255,255,255),2);r.append(cv2.resize(a[330:760],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
while len(r)%n: r.append(r[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,88])
