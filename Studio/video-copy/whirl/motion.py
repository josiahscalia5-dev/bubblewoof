from pol import *
C=(242,343)
# rough mask: him and the rope = pink or strong purple wool near the middle column; here only a first look, so use whole rings and robust matching
def feat(n):
    p=topolar(load(n),C);g=cv2.cvtColor(p,cv2.COLOR_BGR2GRAY).astype(np.float32)
    v=topolar(np.full((848,480),255,np.uint8),C)>250
    return g-cv2.GaussianBlur(g,(0,0),18),v
bands=[(100,150),(150,190),(190,225),(225,255),(255,285),(285,315)]
print('radius', [f'{R0*np.exp(a/NR*LR):.0f}-{R0*np.exp(b/NR*LR):.0f}' for a,b in bands])
F={}
def get(n):
    if n not in F:F[n]=feat(n)
    return F[n]
import itertools
for n in range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])):
    (a,va),(b,vb)=get(n),get(n+1);out=[]
    for r0,r1 in bands:
        best=(-9,)
        for dr in range(-14,15,2):
            q0,q1=max(0,r0),min(NR,r1)
            A=a[q0:q1];VA=va[q0:q1]
            B=b[q0+dr:q1+dr];VB=vb[q0+dr:q1+dr]
            if B.shape!=A.shape:continue
            # correlation over the angle through FFT, with both masks
            fa=np.fft.rfft(A*VA,axis=1);fb=np.fft.rfft(B*VB,axis=1);fa2=np.fft.rfft(A*A*VA,axis=1);fb2=np.fft.rfft(B*B*VB,axis=1);ma=np.fft.rfft(VA.astype(np.float32),axis=1);mb=np.fft.rfft(VB.astype(np.float32),axis=1)
            cc=np.fft.irfft((np.conj(fa)*fb).sum(0),NT);na=np.fft.irfft((np.conj(fa2)*mb).sum(0),NT);nb=np.fft.irfft((np.conj(ma)*fb2).sum(0),NT)
            c=cc/np.sqrt(np.maximum(na*nb,1e-3));k=np.r_[np.arange(0,100),np.arange(NT-100,NT)];i=k[np.argmax(c[k])]
            if c[i]>best[0]:best=(c[i],(i if i<NT/2 else i-NT)/2,dr)
        out.append(f'{best[1]:+5.1f}deg {best[2]:+3d} ({best[0]:.2f})')
    print(n,' | '.join(out),flush=True)
