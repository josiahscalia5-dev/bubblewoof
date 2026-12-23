# silk.py : the water as in the film: long silky strands that run with the current, and thin bright lines of light on them. Writes tex/wave.png (1024 x 1024, tileable):
# red, green = slope across and along, blue = height, fourth = lines of light
import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2
cv2.setNumThreads(4); n=1024
def noise(cells,seed,octaves=2):
    r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1.
    for k in range(octaves):
        c=cells*2**k; g=np.pad(r.random((c,c)).astype(np.float32),2,mode="wrap"); z=cv2.resize(g,None,fx=n/c,fy=n/c,interpolation=cv2.INTER_CUBIC); m=int(2*n/c); o+=a*z[m:m+n,m:m+n]; a*=.5
    lo,hi=np.percentile(o,1),np.percentile(o,99); return np.clip((o-lo)/(hi-lo),0,1)
def blur(a,s): m=int(4*s+2); return cv2.GaussianBlur(np.pad(a,m,mode="wrap"),(0,0),s)[m:-m,m:-m]
def n01(a,lo=1,hi=99): p,q=np.percentile(a,[lo,hi]); return np.clip((a-p)/(q-p),0,1)
y,x=np.mgrid[0:n,0:n].astype(np.float32)
def strands(width,length,bend,seed):                    # noise drawn out along a slowly winding current
    r=np.random.default_rng(seed); f=blur(r.standard_normal((n,n)).astype(np.float32),width/2.4); an=(noise(3,seed+1)-.5)*bend+(noise(7,seed+2)-.5)*bend*.5; dx=np.sin(an)*2.5; dy=np.cos(an)*2.5; o=f.copy(); w=1.
    for sg in (1,-1):
        px,py=x.copy(),y.copy()
        for k in range(1,int(length/2.5)):
            sx=cv2.remap(np.pad(dx,1,mode="wrap"),(px%n)+1,(py%n)+1,cv2.INTER_LINEAR); sy=cv2.remap(np.pad(dy,1,mode="wrap"),(px%n)+1,(py%n)+1,cv2.INTER_LINEAR); px+=sg*sx; py+=sg*sy
            h=.5+.5*np.cos(np.pi*k*2.5/length); o+=h*cv2.remap(np.pad(f,1,mode="wrap"),(px%n)+1,(py%n)+1,cv2.INTER_LINEAR); w+=h
    return n01(o/w)
big,mid,fine=strands(34,230,.95,3),strands(15,170,1.05,11),strands(6,110,1.15,23)
H=n01(.55*big+.33*mid+.14*fine); hs=blur(H,1.2)
gx=(np.roll(hs,-1,1)-np.roll(hs,1,1))*.5; gy=(np.roll(hs,-1,0)-np.roll(hs,1,0))*.5; k=.5/np.percentile(np.abs(gx),99.5)
# lines of light: thin contour lines of the strands, only here and there, brighter on the crests
def lines(f,level,w): g=np.hypot((np.roll(f,-1,1)-np.roll(f,1,1))*.5,(np.roll(f,-1,0)-np.roll(f,1,0))*.5)+1e-4; return np.exp(-(np.abs(f-level)/g/w)**1.6)
a=blur(mid,1.5); b=blur(big,2.)
L=np.maximum(lines(a,.60,2.6)*np.clip((noise(6,41)-.42)*3,0,1),lines(b,.66,3.4)*np.clip((noise(5,43)-.40)*3,0,1)); L=np.maximum(L,.75*lines(blur(fine,1.4),.72,1.8)*np.clip((noise(8,47)-.55)*3.4,0,1))
L=np.clip(L*(.55+.45*noise(24,5))+.35*blur(L,5),0,1)
o=np.stack([.5+gy*k*2.6,.5+gx*k,H],-1); o=np.dstack([H,.5+np.clip(gy*k*2.6,-.5,.5),.5+np.clip(gx*k,-.5,.5),L]); cv2.imwrite(S+"v3/tex/wave.png",(o*255).round().astype(np.uint8))
print("lines",[round(float(np.percentile(L,p)),2) for p in (50,75,90,95,99)],"height",[round(float(np.percentile(H,p)),2) for p in (5,50,95)])
cv2.imwrite(S+"v3/sheets/silk.jpg",np.hstack([(H*255).astype(np.uint8),(L*255).astype(np.uint8)]))
