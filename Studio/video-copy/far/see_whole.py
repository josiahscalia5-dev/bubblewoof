# whole.py room a b : reference against the game's film, picture by picture: mean difference and where bigger areas differ (480x848 grid)
import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);S='/tmp/claude-0/s/518830892029/scratchpad/'
def ref(n):                       # video area of the reference, 720x1272
    m=cv2.imread(S+f'ref/hd/{n:04d}.jpg');return m[4:1276]
def game(n):
    if n<318:
        f=n-12
        if f<0:return None
        o=cv2.imread(S+f'bw/r1/stage/sn/{f:03d}.jpg')
    else:o=cv2.imread(S+f'bw/r2/stage/sn/{n-317:03d}.jpg')
    return cv2.transpose(o[0:864,0:1272])[:,72:792]
def orig(n):
    m=cv2.imread(S+(f'ref/orig1/{n:04d}.png' if n<318 else f'ref/orig2/{n-317:04d}.png'));return cv2.resize(m,(720,1272),interpolation=cv2.INTER_CUBIC)
g=lambda v,s=3.:cv2.GaussianBlur(v.astype(np.float32),(0,0),s)
def one(n):
    r=ref(n);q=game(n);o=orig(n)
    if q is None:q=o
    d=np.abs(g(r)-g(q)).max(2);e=np.abs(r.astype(np.float32)-q).mean();eo=np.abs(r.astype(np.float32)-o).mean();bias=(g(r,8.)-g(q,8.)).reshape(-1,3).mean(0)
    m=cv2.resize(d,(480,848),interpolation=cv2.INTER_AREA);b=cv2.morphologyEx((m>18).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8));k,_,s,_=cv2.connectedComponentsWithStats(b)
    bs=sorted([tuple(int(v) for v in z) for z in s[1:] if z[4]>200],key=lambda z:-z[4])[:3];return n,e,eo,bias,int(b.sum()),bs
if __name__=='__main__':
    ids=list(range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])))
    with ThreadPoolExecutor(4) as ex:
        for n,e,eo,bias,a,bs in ex.map(one,ids):print(f'{n:3d} to game {e:5.2f}  to original {eo:5.2f}  colour BGR {np.round(bias,1)}  differs {a:6d} px  {bs}')
