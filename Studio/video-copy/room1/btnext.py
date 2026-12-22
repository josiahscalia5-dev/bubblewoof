# btnext.py part parts [first last] : the video's own gold buttons C to K get the crisp button of the video itself (B, where it is near), exactly in their place; he and his foam stay in front. Pictures before: ext_g/
import sys,shutil;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from btnfit import *
os.makedirs('ext_g',exist_ok=True);a,b=int(sys.argv[1]),int(sys.argv[2]);lo,hi=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (14,138)
F={(chr(65+int(r[0])),int(r[1])):r[2:5] for r in np.load('btnfit.npy')};S=sprite();Yk,Xk=np.mgrid[0:1680,0:864].astype(np.float32);Xk=(Xk+.5)/K-MX;Yk=(Yk+.5)/K-MT
for f in range(lo,hi):
    if f%b!=a: continue
    n=f'ext_g/{f:03d}.png'
    if not os.path.exists(n): shutil.copyfile(f'ext/{f:03d}.png',n)
    I=cv2.imread(n).astype(np.float32)/255;h=cv2.remap(cv2.imread(f'mat/{f:03d}.png',0).astype(np.float32)/255,(Xk-HX)*1.6-.5,(Yk-HY)*1.6-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    for (k,g),(x,y,r) in sorted(F.items(),key=lambda e:e[1][1]):
        if g!=f or k in 'AB' or f>=ARR[k]-1: continue
        x0,y0=int((x+MX-r*1.3)*K),int((y+MT-r*1.1)*K);sl=np.s_[max(y0,0):y0+int(2.2*r*K),max(x0,0):x0+int(2.6*r*K)];O=I[sl];c,q=lay(S[0],S[1],x,y,r,Xk[sl],Yk[sl])
        L=cv2.GaussianBlur(O,(0,0),1.2);foam=ss(.46,.62,L.min(-1))*(1-ss(.06,.16,L[...,2]-L[...,0]));w=q*(1-h[sl])*(1-cv2.GaussianBlur(foam.astype(np.float32),(0,0),1.))*float(ss(352,380,y) if k!='K' else ss(113,118,f))
        T=L[...,:].copy();lum=float((L.mean(-1)*q).sum()/(q.sum()+1e-6))/float((c.mean(-1)*q).sum()/(q.sum()+1e-6));c=c*np.clip(lum,.92,1.12)
        I[sl]=O*(1-w[...,None])+c*w[...,None]
    cv2.imwrite(f'ext/{f:03d}.png',(I.clip(0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
