import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
cl=cv2.imread('clean_a.png').astype(np.float32)/255;H_,W_=cl.shape[:2];Y,X=np.mgrid[0:H_,0:W_].astype(np.float32)
z=np.load('him.npz');c,al=z['c'],z['al'];cx,base=313.,1003.
# as crisp as the artwork round him
b=cv2.GaussianBlur(c,(0,0),1.1);c=(c+(c-b)*.95);b=cv2.GaussianBlur(c,(0,0),9);c=(c+(c-b)*.16).clip(0,1)
# the light of the water along his edge, as in the video
ins=cv2.GaussianBlur(al.astype(np.float32),(0,0),4.);rim=(al*(1-ss(.50,.97,ins)))[...,None]*(.55+.45*ss(300,-60,Y-600))[...,None];tint=np.where((X<cx)[...,None],np.array([1.,.93,.70],np.float32),np.array([.93,.90,1.],np.float32));c=1-(1-c)*(1-rim*tint*.42)
a=cl.copy()
q=((X-cx)/250)**2+((Y-(base-34))/62)**2;glow=np.exp(-q*1.6)[...,None];a=1-(1-a)*(1-glow*np.array([.62,.60,.30],np.float32)*.55)
sh=np.exp(-(((X-cx)/175)**2+((Y-(base-4))/20)**2)*1.3)[...,None];a=a*(1-.34*sh)+np.array([.42,.33,.05],np.float32)*.34*sh
o=a*(1-al[...,None])+c*al[...,None]
# foam from the picture itself, laid round his seat: it rises a little over the bottom of his feet
def patch(o,sx,sy,w,h,dx,dy,flip=False,s=1.,cut=(.58,.80)):
    p=cl[sy:sy+h,sx:sx+w];g=ss(cut[0],cut[1],cv2.GaussianBlur(p.min(-1),(0,0),2.5));v,u=np.mgrid[0:h,0:w].astype(np.float32);e=ss(0,.22,u/w)*ss(1,.78,u/w)*ss(0,.16,v/h)*ss(1,.70,v/h);g=(g*e).astype(np.float32)
    if flip:p,g=p[:,::-1],g[:,::-1]
    if s!=1:p=cv2.resize(p,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);g=cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    h,w=g.shape;R=o[dy:dy+h,dx:dx+w];R[:]=R*(1-g[...,None])+p*g[...,None]
if len(sys.argv)>1:
    patch(o,455,1085,170,120,120,962,s=.85);patch(o,455,1085,170,120,360,966,flip=True,s=.80);patch(o,185,985,150,110,225,975,s=.9)
fm=ss(.55,.80,cv2.GaussianBlur(cl.min(-1),(0,0),2.2))*ss(base-22,base+6,Y);fm=cv2.GaussianBlur(fm.astype(np.float32),(0,0),1.6)[...,None];o=o*(1-fm)+cl*fm
cv2.imwrite('new.png',(o*255+.5).clip(0,255).astype(np.uint8));cv2.imwrite('e.jpg',(o*255).clip(0,255).astype(np.uint8)[440:1130],[1,93])
