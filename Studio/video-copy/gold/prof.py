import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/'
C={176:(168,336,137),180:(164,330,205),182:(149,330,290),196:(319,335,131),202:(335,330,232),204:(335,335,313)}
for f,(x,y,R) in C.items():
    a=cv2.imread(D+f'bw/r2/n/{f:03d}.png')[...,::-1]
    for ang in ((-90,-50) if f<190 else (-90,-130)):
        print(f,ang,[ (round(q,2),)+tuple(int(v) for v in a[int(np.clip(y+R*q*np.sin(np.deg2rad(ang)),0,847)),int(np.clip(x+R*q*np.cos(np.deg2rad(ang)),0,479))]) for q in np.arange(.80,1.10,.03)])
