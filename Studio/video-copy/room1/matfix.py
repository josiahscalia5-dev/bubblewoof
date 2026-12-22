# matfix.py [first last] : Room 1's final cut-outs -> mat/NNN.png
# The free cut-out program does him very well here. Only now and then it takes along a gold button behind the pompom or a wedge of foam under a paw:
# those stand outside his usual outline (the middle value of the pictures before and after) and go.
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
from concurrent.futures import ThreadPoolExecutor
N=512;E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
END=331;GOLD_END=128                                                         # after this no floating button touches him any more
FLASH=[(183,190),(216,223),(234,242),(257,264),(272,279),(289,296)]
def rgb(f): return cv2.resize(raw(f)[HY:HY+HS,HX:HX+HS],(N,N),interpolation=cv2.INTER_LINEAR)
def gold(f):
    n=lp(rgb(f),.8);b,g,r=n[...,0],n[...,1],n[...,2];return ((r-b>.26)&(g-b>.07)&(r>.42)).astype(np.uint8)
yy,xx=np.mgrid[0:N,0:N]
def naive(f):
    a=cv2.imread(f'matte/{f:03d}.png',0)
    if a is None: return None
    m=(a>127).astype(np.uint8)
    if f<=GOLD_END:
        g=cv2.dilate(gold(f),E(3));g[yy>(505-HY)*1.6]=0;m[g>0]=0               # above the brim nothing of him is gold
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,E(3));n,l,s,_=cv2.connectedComponentsWithStats(m)
    return (l==1+s[1:,4].argmax()).astype(np.uint8) if n>1 else m
if __name__=='__main__':
    a,b=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,END)
    lo,hi=max(0,a-9),min(END,b+9)
    with ThreadPoolExecutor(2) as T: M=dict(zip(range(lo,hi),T.map(naive,range(lo,hi))))
    for f in range(a,b):
        k=5 if f>150 else 8
        P=np.stack([M[min(max(f+i,lo),hi-1)] for i in range(-k,k+1)]);c=P.mean(0)       # how often this place belongs to him
        base=(c>.5).astype(np.uint8);d_out=cv2.distanceTransform(1-base,cv2.DIST_L2,5);d_in=cv2.distanceTransform(base,cv2.DIST_L2,5)
        own=cv2.imread(f'matte/{f:03d}.png',0).astype(np.float32)/255
        lim=1-ss(5,9,d_out) if f!=19 else 1-ss(1.5,4,d_out)                                                      # his own hair may stand out a little, no more
        low=yy>np.nonzero(base.any(1))[0].max()-34;lim=np.where(low,1-ss(3.,6.,d_out),lim)
        if f<=GOLD_END:
            g=cv2.dilate(gold(f),E(3)).astype(np.float32);g[yy>(505-HY)*1.6]=0;g[d_in>6]=0;lim=lim*(1-lp(g,1.2))
        o=own*lim;u=(o>.3).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(u)
        if n>2: q=(l==1+s[1:,4].argmax()).astype(np.uint8);o=o*cv2.dilate(q,E(3))
        o=np.maximum(o,(ss(8,13,d_in)))                                          # never a hole in the middle of him
        cv2.imwrite(f'mat/{f:03d}.png',(o.clip(0,1)*255+.5).astype(np.uint8))
        x=np.nonzero((o>.5).any(0))[0];y=np.nonzero((o>.5).any(1))[0]
        if abs((o>.5).sum()-(own>.5).sum())>500: print(f,int((o>.5).sum()-(own>.5).sum()),end='; ',flush=True)
