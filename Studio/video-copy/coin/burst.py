# burst.py : the owner's own burst as stamps for the game: 'lit' (the big button when it lights up, picture 44 of the video) and 'star' (one golden sparkle, picture 55) -> into art/bits.webp
#   lit at (1024,0) 256x192, star at (1280,0) 128x128 of the atlas (premultiplied by the game when it loads; the file holds plain colours with alpha)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
from PIL import Image
W='/tmp/claude-0/s/518830892029/scratchpad/r1/';ART='/home/user/bubblewoof/Game/web/art/bits.webp';ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
def cut(f,cx,cy,rx,ry,w,h):
    """the film round (cx,cy), +-rx, +-ry film pixels, as w x h picture (0..1, rgb)"""
    im=cv2.imread(W+f'ext/{f:03d}.png');K=im.shape[1]/576;x=(cx-rx+(np.arange(w)+.5)/w*2*rx+48)*K-.5;y=(cy-ry+(np.arange(h)+.5)/h*2*ry+104)*K-.5
    X,Y=np.meshgrid(x.astype(np.float32),y.astype(np.float32));return cv2.remap(im,X,Y,cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255
def matte(o,B,lo,hi=1.):
    """light over water: how much of the water it covers (red channel), and its own colour"""
    a=np.clip((o[...,0]-B[...,0]-lo)/(hi-B[...,0]-lo),0,1);P=np.clip(o-B*(1-a[...,None]),0,1);return a,P
# the star
n=128;R=25.;o=cut(55,111.9,665.6,R,R,n,n);v,u=np.mgrid[0:n,0:n];u=(u+.5)/n*2-1;v=(v+.5)/n*2-1;d=np.hypot(u,v)
B=np.median(o[(d>.86)&(d<1.)],0)[None,None]*np.ones_like(o);a,P=matte(o,B,.06);k=1-ss(.72,.97,d);a*=k;P*=k[...,None]
# the glow round it: soft and round, so that no edge of the cut can be seen
star=np.dstack([np.where(a[...,None]>1e-3,P/np.maximum(a,1e-3)[...,None],[1,.75,.35]).clip(0,1),a])
# the lit button: its left half is free of his foam; the right half is the same, mirrored
w,h=256,192;cx,cy=64.,552.;o=cut(44,cx,cy,96,72,w,h);v,u=np.mgrid[0:h,0:w].astype(np.float32);x=cx-96+(u+.5)*.75;y=cy-72+(v+.5)*.75
L=o.copy();L[:,w//2:]=o[:,:w//2][:,::-1];e=np.hypot((x-cx)/77,(y-(cy-2))/56);B=np.ones_like(o)*np.array([.06,.50,.62],np.float32)
a,P=matte(L,B,.10,.95);body=1-ss(.98,1.10,np.maximum(np.hypot((x-cx)/74,(y-(cy-8))/45),0*e));low=1-ss(.96,1.08,np.hypot((x-cx)/74,(y-(cy+10))/47));solid=np.maximum(body,low);a=np.maximum(a,solid);P=L*solid[...,None]+P*(1-solid[...,None]);k=1-ss(1.05,1.24,e);a*=k;P*=k[...,None]
warm=ss(-.10,.12,L[...,0]-L[...,2]);a*=warm;P*=warm[...,None]                                                       # no blue water at its foot
lit=np.dstack([np.where(a[...,None]>1e-3,P/np.maximum(a,1e-3)[...,None],[1,.8,.4]).clip(0,1),a])
if __name__=='__main__':
    im=Image.open(ART).convert('RGBA');A=np.array(im);print(A.shape,'was there anything?',A[0:192,1024:1536,3].max())
    if len(sys.argv)>1 and sys.argv[1]=='put':
        A[0:192,1024:1280]=(lit*255+.5).astype(np.uint8);A[0:128,1280:1408]=(star*255+.5).astype(np.uint8);Image.fromarray(A).save(ART,'WEBP',quality=92,method=6,exact=True,alpha_quality=100)
    c=np.zeros((192,1024,3),np.float32)+np.array([.03,.48,.70],np.float32);c[:,512:]=[.8,.3,.5];S=[]
    for x0 in (0,512):
        c[:,x0:x0+256]=c[:,x0:x0+256]*(1-lit[...,3:])+lit[...,:3]*lit[...,3:];c[32:160,x0+290:x0+418]=c[32:160,x0+290:x0+418]*(1-star[...,3:])+star[...,:3]*star[...,3:]
    cv2.imwrite('burst.jpg',cv2.resize((c[...,::-1]*255).astype(np.uint8),None,fx=1.8,fy=1.8,interpolation=cv2.INTER_CUBIC),[1,93])
