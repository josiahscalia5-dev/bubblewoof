# endpic.py world1080.png out.png lift [flag: x y length] : the end picture for KLING. The painted world is lifted so that the toy sits in exactly
# the same place and size as in the start picture. The toy, his rainbow and his white wake are the owner's own pixels from the start picture.
import sys,numpy as np,cv2
cv2.setNumThreads(4)
S='/tmp/claude-0/s/248242175845/scratchpad/paint/';w=cv2.imread(sys.argv[1]).astype(np.float32);out=sys.argv[2];lift=int(sys.argv[3]);H,W=w.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);y=Y/H;x=X/W
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
if len(sys.argv)>6:
    fx,fy,n=map(int,sys.argv[4:7]);f=cv2.imread(S+'refs/flag.png',-1).astype(np.float32);f[...,:3]*=f[...,3:]/255;f=cv2.resize(f,(n,int(n*f.shape[0]/f.shape[1])),interpolation=cv2.INTER_AREA);hh,ww=f.shape[:2];al=f[...,3:]/255;z=w[fy:fy+hh,fx:fx+ww];w[fy:fy+hh,fx:fx+ww]=z*(1-al)+f[...,:3]*np.array([1.02,.95,.93],np.float32)
# lift; the river's lowest part is made longer instead of mirrored: from y0 on it is stretched down to the edge
y0=1500.;src=np.where(Y+lift<y0,Y+lift,y0+(Y+lift-y0)*(H-1-y0)/(H-1+lift-y0));p=cv2.remap(w,X,src.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
a=cv2.imread(S+'../ref/world-3-start-picture.png').astype(np.float32)
# the painted toy's mirror image and rainbow in the water go away: the calm water beside them is folded in (never over the picture's edge)
q0=np.clip((y-.725)/.275,0,1);half=.232+.035*q0;ax=np.abs(x-.5);fold=np.where(ax<half,half+(half-ax)*.80,ax);fx_=np.where(x<.5,.5-fold,.5+fold)*W
cal=cv2.remap(p,np.clip(fx_,2,W-3).astype(np.float32),Y,cv2.INTER_LINEAR);cal=cv2.GaussianBlur(cal,(0,0),sigmaX=5,sigmaY=2)*.7+cal*.3;m=ss(half+.030,half-.015,ax)*ss(.698,.735,y);p=p*(1-m[...,None])+cal*m[...,None]
# his wake: the white foam of the start picture on night water, everything that is brighter than the blue slide around it
r=a[...,2];g=cv2.GaussianBlur(r,(0,0),1.0);loc=cv2.GaussianBlur(r,(0,0),70);fo=np.clip((g-loc*.62-34)/118,0,1);v=.20+.72*np.clip(y-.655,0,1);area=ss(v+.13,v-.05,ax)*ss(.672,.745,y);area*=1-.50*ss(.80,1.0,y);fo=(fo*area*.92)[...,None]
sh=np.array([246,214,206],np.float32)*(1-fo)+np.array([255,248,246],np.float32)*fo;p=p*(1-fo)+sh*fo
# rainbow and toy, untouched
q=(y-.727)/(1-.727);l,r=.402+(.325-.402)*q,.603+(.680-.603)*q;t=ss(l-.02,l+.02,x)*ss(r+.02,r-.02,x)*ss(.715,.735,y);p=p*(1-t[...,None])+a*t[...,None]
h=cv2.imread(S+'refs/him.png',-1).astype(np.float32);k=h[...,3:]/255;p=p*(1-k)+h[...,:3]*k;cv2.imwrite(out,p.clip(0,255).astype(np.uint8));print('end picture',out)
