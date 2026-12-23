# phase.py : which picture of the approved ride does each raw picture of the new part look like, up at the right (arch and wall round the yellow sock), and how far is it shifted? -> phase.json
import sys,json; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np; from multiprocessing import Pool
cv2.setNumThreads(1); X0,Y0,X1,Y1=250,0,480,190
def ride(k):      # ride picture in the raw picture's measure (480x832)
    m=cv2.imread(S+f"bw/nw/sn/{k:03d}.jpg")[0:864,0:1272].transpose(1,0,2)[:,72:792]; return cv2.warpAffine(m,np.float32([[1.5,0,0],[0,1.5*826.8/832,15.9]]),(480,832),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP)
def prep(a):
    g=cv2.cvtColor(a[Y0:Y1,X0:X1],cv2.COLOR_BGR2GRAY).astype(np.float32); h=cv2.cvtColor(a[Y0:Y1,X0:X1],cv2.COLOR_BGR2HSV); y=((h[...,0]>=15)&(h[...,0]<=28)&(h[...,1]>120)&(h[...,2]>120)).astype(np.uint8); y=cv2.dilate(y,np.ones((9,9),np.uint8))
    g=cv2.GaussianBlur(g,(0,0),1.2); d=g-cv2.GaussianBlur(g,(0,0),14); return d,1-y      # yellow things (the sock) do not count
def raw(p,i): return cv2.imread(S+f"wan/t{p}/{i+1:03d}.png")
def one(a):
    p,i,g=a; N,mn=prep(raw(p,i)); best=(-1,)
    for k in sorted({int(round(g+d))%48 for d in range(-7,8)}):
        R,mr=prep(ride(k)); W=np.float32([[1,0,0],[0,1,0]])
        try: c,W=cv2.findTransformECC(N,R,W,cv2.MOTION_TRANSLATION,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,60,1e-4),(mn*255).astype(np.uint8),5)
        except cv2.error: continue
        if c>best[0]: best=(float(c),k,float(-W[0,2]),float(-W[1,2]))      # new picture = ride picture moved by (dx,dy)
    return p,i,g,best
if __name__=="__main__":
    Z=json.load(open(S+"wan/speed.json")); r=Z["ride"]; q=sorted(map(int,r)); R=np.r_[0,np.cumsum(np.interp(np.arange(0,120),q,[r[str(i)] for i in q])/30)]
    a=np.r_[0,np.cumsum([Z["tA"][str(i)]/16 for i in range(1,57)])]; b=a[-1]+np.r_[0,np.cumsum([Z["tB"][str(i)]/16 for i in range(1,65)])]; f=lambda z:float(np.interp(z%R[48],R,np.arange(len(R)))+48*(z//R[48]))
    J=[("A",i,f(a[i])) for i in range(0,57)]+[("B",i,f(b[i])) for i in range(0,14)]
    with Pool(4) as P: O=P.map(one,J,2)
    out={}
    for p,i,g,B in O:
        if B[0]<0: print(p,i,"no fit"); continue
        c,k,dx,dy=B; n=round((g-k)/48); ph=k+48*n; out[f"{p}{i}"]=dict(phase=ph,dx=dx,dy=dy,fit=c); print(f"{p}{i}: guess {g:.1f} -> ride picture {k} (phase {ph}), moved {dx:+.1f} {dy:+.1f}, fit {c:.2f}")
    json.dump(out,open(S+"wan/phase.json","w"))
