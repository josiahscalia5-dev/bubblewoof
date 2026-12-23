import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np
# do the parts fit together? A's last picture against B's first, B's last against the ride's picture 148, A's first against picture 0
def ride(k):
    p=cv2.imread(S+f"bw/nw/sn/{k:03d}.jpg"); m=p[0:864,0:1272].transpose(1,0,2)[:,72:792]; M=np.float32([[1,0,0],[0,1.5*826.8/832,15.9]]); return cv2.warpAffine(m,np.float32([[1.5,0,0],[0,1.5*826.8/832,15.9]]),(480,832),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP)
g=lambda a:cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
def cmp(n,a,b):
    d=cv2.DISOpticalFlow_create(1); f=d.calc(g(a),g(b),None); print(n,"mean colour",a.reshape(-1,3).mean(0).round(1),b.reshape(-1,3).mean(0).round(1),"| difference",round(float(np.abs(a.astype(int)-b).mean()),2),"| shift x %.2f y %.2f, spread %.2f"%(np.median(f[...,0]),np.median(f[...,1]),np.percentile(np.hypot(f[...,0],f[...,1]),90)))
R=lambda n:cv2.imread(S+f"wan/{n}.png")
cmp("A end / B start ",R("tA/057"),R("tB/001")); cmp("B end / ride 148",R("tB/065"),ride(148)); cmp("A start / ride 0",R("tA/001"),ride(0)); cmp("A56 / A57",R("tA/056"),R("tA/057")); cmp("B1 / B2",R("tB/001"),R("tB/002"))
cv2.imwrite(S+"wan/seam.jpg",np.hstack([R("tA/057"),R("tB/001"),R("tB/065"),ride(148)]),[1,92])
