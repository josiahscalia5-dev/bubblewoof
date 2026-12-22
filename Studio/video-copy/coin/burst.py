# burst.py : the owner's own burst as stamps for the game: 'lit' (the big button when it lights up, picture 44 of the video) and 'star' (one golden sparkle, picture 55) -> into art/bits.webp
#   lit at (1024,0) 256x192, star at (1280,0) 128x128 of the atlas (premultiplied by the game when it loads; the file holds plain colours with alpha)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,os,numpy as np
from PIL import Image
W='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1/';ART='/home/user/bubblewoof/Game/web/art/bits.webp';ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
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
C=np.where(a[...,None]>1e-3,P/np.maximum(a,1e-3)[...,None],[1,.75,.35]).clip(0,1);t=(1-ss(.45,.95,a))[...,None];C=C*(1-t)+np.array([1.,.78,.30],np.float32)*t;a=a**1.35      # the glow round it: golden, and a little less of it, because many of them lie over each other
star=np.dstack([C,a])
# the lit button: the video's own clean button (btnfit.sprite), full of light like in picture 44, with a soft golden glow round it. It spans x -1.4..1.4 and y -1.05..1.05 half widths
sys.path.insert(0,W);os.chdir(W);import btnfit
w,h=256,192;spr,m,ray=btnfit.sprite();v,u=np.mgrid[0:h,0:w].astype(np.float32);x=(u+.5)/w*2.8-1.4;y=(v+.5)/h*2.1-1.05
Q=w/2.8;c,q=btnfit.lay(spr,m,0.,0.,Q,x*Q,y*Q);d=np.hypot(x/.86,(y+.07)/.60);g=(.90-.45*ss(.55,1.05,d))[...,None];L=np.array([.66,.97,1.],np.float32)*(1-ss(0,.9,d))[...,None]+np.array([.25,.90,1.],np.float32)*ss(0,.9,d)[...,None]
o=((c*(1-g)+L*g)*1.12).clip(0,1);halo=cv2.GaussianBlur(q,(0,0),8.);a=np.maximum(q,.75*halo);e=np.minimum(np.minimum(u,w-1-u),np.minimum(v,h-1-v));a=a*ss(0,14,e)
o=o*q[...,None]+np.array([.30,.80,1.],np.float32)*(1-q[...,None]);lit=np.dstack([o[...,::-1],a])
if __name__=='__main__':
    im=Image.open(ART).convert('RGBA');A=np.array(im);print(A.shape,'was there anything?',A[0:192,1024:1536,3].max())
    if len(sys.argv)>1 and sys.argv[1]=='put':
        A[0:192,1024:1280]=(lit*255+.5).astype(np.uint8);A[0:128,1280:1408]=(star*255+.5).astype(np.uint8);Image.fromarray(A).save(ART,'WEBP',quality=92,method=6,exact=True,alpha_quality=100)
    c=np.zeros((192,1024,3),np.float32)+np.array([.03,.48,.70],np.float32);c[:,512:]=[.8,.3,.5];S=[]
    for x0 in (0,512):
        c[:,x0:x0+256]=c[:,x0:x0+256]*(1-lit[...,3:])+lit[...,:3]*lit[...,3:];c[32:160,x0+290:x0+418]=c[32:160,x0+290:x0+418]*(1-star[...,3:])+star[...,:3]*star[...,3:]
    cv2.imwrite('/tmp/claude-0/s/336304574931/scratchpad/bw/bw/coin/burst.jpg',cv2.resize((c[...,::-1]*255).astype(np.uint8),None,fx=1.8,fy=1.8,interpolation=cv2.INTER_CUBIC),[1,93])
