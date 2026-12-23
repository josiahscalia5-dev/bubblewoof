# jumps.py FOLDER FROM TO: is any picture suddenly different from its neighbours?
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib")
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); cv2.setNumThreads(1)
def d(i):
    p,q=[cv2.resize(cv2.imread(f"{f}/{k:03d}.png"),(240,424),interpolation=cv2.INTER_AREA).astype(np.int16) for k in(i,i+1)]; e=np.abs(p-q).mean(2); return i,float(e.mean()),float(e[190:350,50:190].mean()),float(e[:165].mean())
with ThreadPoolExecutor(4) as ex: R=list(ex.map(d,range(a,b-1)))
for k,nm in((1,"whole"),(2,"around him"),(3,"upper")):
    m=np.array([r[k] for r in R]); print(nm,"median %.1f"%np.median(m),"jumps:",[(r[0],round(r[k],1),round(float(np.median(m[max(0,i-4):i+5])),1)) for i,r in enumerate(R) if r[k]>1.45*np.median(m[max(0,i-4):i+5])+1])
