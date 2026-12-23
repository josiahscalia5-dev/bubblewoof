# lay_a.py : rough layout for the start picture of the new World 1: the painted laundry landscape (mountains), moved so that the river leads from him under the sock arch; his exact pixels, his rainbow and his wake from the end of World 2 on top
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import numpy as np,cv2
S='/tmp/claude-0/s/518830892029/scratchpad/';H,W=1920,1080;Y,X=np.mgrid[0:H,0:W].astype(np.float32);y=Y/H;x=X/W;ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
a=cv2.imread(S+'ref/world-3-start-picture.png').astype(np.float32);h=cv2.imread(S+'paint/refs/him.png',-1).astype(np.float32);k=h[...,3:]/255
q=(y-.727)/(1-.727);l,r=.402+(.325-.402)*q,.603+(.680-.603)*q;bow=(ss(l-.02,l+.02,x)*ss(r+.02,r-.02,x)*ss(.715,.735,y))[...,None]
def him(p):p=p*(1-bow)+a*bow;return p*(1-k)+h[...,:3]*k
def turq(c):                                          # the blue slide water becomes the turquoise wash water of the opening film
    g=c@np.array([.114,.587,.299],np.float32);w=np.clip((c.min(2)-90)/120,0,1)[...,None];t=np.stack([g*1.02+38,g*1.06+34,g*.42-6],2);return t*(1-w)+c*w
def warp(m,sx,sy,dx,dy,s):                            # point (sx,sy) of the painting comes to (dx,dy), s times larger
    hh,ww=m.shape[:2];return cv2.remap(m,((sx+(x-dx)/s)*ww-.5).astype(np.float32),((sy+(y-dy)/s)*hh-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
if __name__=='__main__':
    src=cv2.imread(sys.argv[1]).astype(np.float32);out=sys.argv[2];sx,sy,dx,dy,s=map(float,sys.argv[3:8]);p=warp(src,sx,sy,dx,dy,s)
    ax=np.abs(x-.5);v=.215+.70*np.clip(y-.665,0,1);wob=.012*np.sin(y*46)+.008*np.sin(y*97+1);m=ss(v+.045,v-.02,ax+wob)*ss(.655,.72,y);t=turq(a);p=p*(1-m[...,None])+t*m[...,None]
    fo=(np.exp(-((ax+wob-v)/.030)**2)*ss(.68,.76,y)*.9)[...,None];n=cv2.resize(np.random.default_rng(5).random((H//14,W//14)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)[...,None];fo=np.clip(fo*(.55+.8*n),0,1);p=p*(1-fo)+np.array([255,250,246],np.float32)*fo
    c=him(p);cv2.imwrite(out,c.clip(0,255).astype(np.uint8));kp=(k[...,0]*255).astype(np.uint8);cv2.imwrite(S+'paint/refs/keep_him.png',cv2.erode(kp,np.ones((25,25),np.uint8)));print('layout',out)
