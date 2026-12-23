# net.py : the net of light on the water, new: thin connected lines, thicker where they meet, fading in and out. Goes into the fourth channel of tex/wave.png (now 1024 x 1024). Tileable.
import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2
n=1024; rng=np.random.default_rng(8)
def noise(cells,seed,octaves=3):                        # smooth tileable noise 0..1
    r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1.
    for k in range(octaves):
        c=cells*2**k; g=r.random((c,c)).astype(np.float32); g=np.pad(g,2,mode="wrap"); z=cv2.resize(g,None,fx=n/c,fy=n/c,interpolation=cv2.INTER_CUBIC); m=int(2*n/c); o+=a*z[m:m+n,m:m+n]; a*=.5
    lo,hi=np.percentile(o,1),np.percentile(o,99); return np.clip((o-lo)/(hi-lo),0,1)
def net(points,seed,warp,width):
    r=np.random.default_rng(seed); k=int(np.sqrt(points)); g=(np.stack(np.meshgrid(np.arange(k),np.arange(k)),-1).reshape(-1,2)+.5+r.uniform(-.42,.42,(k*k,2)))/k
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n; wx=(noise(4,seed+1)-.5)*warp+(noise(11,seed+3)-.5)*warp*.35; wy=(noise(4,seed+2)-.5)*warp+(noise(11,seed+4)-.5)*warp*.35; px=(x+wx)%1; py=(y+wy)%1
    d1=np.full((n,n),9.,np.float32); d2=d1.copy()
    for gx,gy in g:
        dx=np.abs(px-gx); dx=np.minimum(dx,1-dx); dy=np.abs(py-gy); dy=np.minimum(dy,1-dy); d=np.sqrt(dx*dx+dy*dy); q=d<d1; d2=np.where(q,d1,np.minimum(d2,d)); d1=np.where(q,d,d1)
    e=(d2-d1)*k; w=width*(.35+1.5*noise(5,seed+5)**1.5); line=np.exp(-(e/w)**1.3); glow=np.exp(-(e/(w*3.2))**1.1)*.22; return np.clip(line+glow,0,1)*(.25+.75*noise(3,seed+6)),d1*k
a,c1=net(64,3,.10,.050); b,_=net(196,21,.05,.060); L=np.clip(a+.42*b*(.3+.7*noise(4,77)),0,1)
w=cv2.imread(S+"v3/tex/wave.png",-1); w=cv2.resize(w,(n,n),interpolation=cv2.INTER_CUBIC) if w.shape[0]!=n else w; w[...,3]=(L*255).round().astype(np.uint8); cv2.imwrite(S+"v3/tex/wave.png",w); print("net",[round(float(np.percentile(L,p)),2) for p in (25,50,75,90,95,99)])
cv2.imwrite(S+"v3/sheets/net.jpg",np.tile(w[...,3],(1,2)))
