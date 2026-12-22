# put.py world1080.png out.png top bottom centre [trail 0..1] : moves the painted world so that its toy lies under the owner's exact toy, then puts the exact toy (and rainbow) on top. top, bottom, centre = the painted toy, as parts of the picture
import sys,numpy as np,cv2
cv2.setNumThreads(2)
S='/tmp/claude-0/s/248242175845/scratchpad/paint/';w=cv2.imread(sys.argv[1]).astype(np.float32);out=sys.argv[2];t,b,c=map(float,sys.argv[3:6]);tr=float(sys.argv[6]) if len(sys.argv)>6 else 1.;H,W=w.shape[:2]
T,B,C=.4715,.7305,.5005;s=(B-T)/(b-t)*.985;Y,X=np.mgrid[0:H,0:W].astype(np.float32);p=cv2.remap(w,(c*W+(X-C*W)/s).astype(np.float32),((t+b)/2*H+(Y-(T+B)/2*H)/s).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));y=Y/H;x=X/W;a=cv2.imread(S+'../ref/world-3-start-picture.png').astype(np.float32)
q=(y-.727)/(1-.727);l,r=.402+(.325-.402)*q,.603+(.680-.603)*q;m=ss(l-.02,l+.02,x)*ss(r+.02,r-.02,x)*ss(.715,.735,y)*tr;p=p*(1-m[...,None])+a*m[...,None]
h=cv2.imread(S+'refs/him.png',-1).astype(np.float32);k=h[...,3:]/255;p=p*(1-k)+h[...,:3]*k;cv2.imwrite(out,p.clip(0,255).astype(np.uint8));print('put',out,'scale %.3f'%s)
