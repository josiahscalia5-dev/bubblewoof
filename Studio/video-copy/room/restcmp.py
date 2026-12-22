# restcmp.py folder step : the game at rest against the owner's video (middle part, mean difference in %)
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from rl import *
d,step=sys.argv[1],int(sys.argv[2]);r=[]
for f in range(0,361,step):
    p=f'{d}/{f:03d}.png'
    if not os.path.exists(p): continue
    g=cv2.imread(p).astype(np.float32);n=cv2.imread(f'n/{f:03d}.png').astype(np.float32);h=g.shape[0]
    y0=round((h-848)*.5) if h>848 else 0;best=None
    for dy in range(-70,40,1):
        q=g[y0+dy:y0+dy+848] if 0<=y0+dy and y0+dy+848<=h else None
        if q is None: continue
        e=np.abs(cv2.GaussianBlur(q,(0,0),1)-cv2.GaussianBlur(n,(0,0),1)).mean()/2.55
        if best is None or e<best[0]: best=(e,y0+dy)
    r.append((f,round(best[0],2),best[1]))
print(r);print('mean',np.mean([a[1] for a in r]))
