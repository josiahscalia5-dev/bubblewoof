# putat.py world1080.png out.png top bottom centre grow [flag: x y length] : the owner's exact toy and rainbow put where the painted toy sits (parts of the picture)
import sys,numpy as np,cv2
cv2.setNumThreads(4)
S='/tmp/claude-0/s/248242175845/scratchpad/paint/';p=cv2.imread(sys.argv[1]).astype(np.float32);out=sys.argv[2];t,b,c,g=map(float,sys.argv[3:7]);H,W=p.shape[:2];ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
T,B,C=.4715,.7305,.5005;s=(b-t)/(B-T)*g;A=np.array([[s,0,c*W-C*W*s],[0,s,(t+b)/2*H-(T+B)/2*H*s]],np.float32);Y,X=np.mgrid[0:H,0:W].astype(np.float32);y=Y/H;x=X/W
a=cv2.imread(S+'../ref/world-3-start-picture.png').astype(np.float32);q=(y-.727)/(1-.727);l,r=.402+(.325-.402)*q,.603+(.680-.603)*q;m=ss(l-.02,l+.02,x)*ss(r+.02,r-.02,x)*ss(.715,.735,y);tr=np.dstack([a*m[...,None],m]);h=cv2.imread(S+'refs/him.png',-1).astype(np.float32);k=h[...,3:]/255;hi=np.dstack([h[...,:3]*k,k])
for L in (tr,hi):
    v=cv2.warpAffine(L,A,(W,H),flags=cv2.INTER_AREA if s<.9 else cv2.INTER_LINEAR);p=p*(1-v[...,3:])+v[...,:3]
if len(sys.argv)>9:
    fx,fy,n=map(int,sys.argv[7:10]);f=cv2.imread(S+'refs/flag.png',-1).astype(np.float32);f[...,:3]*=f[...,3:]/255;f=cv2.resize(f,(n,int(n*f.shape[0]/f.shape[1])),interpolation=cv2.INTER_AREA);hh,ww=f.shape[:2];al=f[...,3:]/255;z=p[fy:fy+hh,fx:fx+ww];p[fy:fy+hh,fx:fx+ww]=z*(1-al)+f[...,:3]*np.array([1.02,.95,.93],np.float32)
cv2.imwrite(out,p.clip(0,255).astype(np.uint8));print('putat',out,'%.3f'%s)
