# disc.py: the golden swirl's edge (circle) in the film pictures 132..171 -> disc.json
from geo import *
cv2.setNumThreads(1)
key={130:(273,274,67),140:(256,280,93),148:(248.5,288,110),156:(242.6,289.5,125.5),162:(239.5,287.6,141),166:(239,284.5,152),172:(238,285,172)}; ks=sorted(key)
an=np.radians(np.concatenate([np.arange(-196,-140,4),np.arange(-138,-40,3),np.arange(-38,17,4)])); ca,sa=np.cos(an),np.sin(an)
def fit(n):
    P=cv2.imread(f"c/{n:03d}.png").astype(np.float32); C=cv2.GaussianBlur(P[...,2]-P[...,0],(0,0),1.); x,y,r=[np.interp(n,ks,[key[k][i] for k in ks]) for i in(0,1,2)]
    def sc(x,y,r):
        f=lambda q:cv2.remap(C,(x+ca*q).astype(np.float32)[None],(y+sa*q).astype(np.float32)[None],cv2.INTER_LINEAR)[0]; g=f(r-2)-f(r+2); return np.clip(g,-10,60).mean()
    best=(sc(x,y,r),x,y,r)
    for step in(4,2,1,.5,.25):
        for it in range(6):
            b0=best
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    for dr in(-1,0,1): q=(best[1]+dx*step,best[2]+dy*step,best[3]+dr*step); s=sc(*q); b0=max(b0,(s,)+q)
            if b0[0]<=best[0]: break
            best=b0
    return n,[round(float(v),2) for v in best]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex: R=list(ex.map(fit,range(132,172,2)))
for r in R: print(*r)
json.dump({n:b[1:] for n,b in R},open("disc.json","w"))
