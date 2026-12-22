# mock.py : idea pictures (only to show the owner, not in the game): the grumpy lint monster on the water in both rooms
import sys;sys.path.insert(0,'/tmp/claude-0/s/383958245476/scratchpad/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/383958245476/scratchpad/idea/';rng=np.random.default_rng(3)
def grey(f,eyes=(40,200,255)):                      # purple fluff -> dark grey lint, eyes stay and glow
    v=cv2.imread(D+f+'.png',-1);b=v[:,:,:3].astype(np.float32);h=cv2.cvtColor(v[:,:,:3],cv2.COLOR_BGR2HSV).astype(np.float32)
    warm=((h[:,:,0]<25)&(h[:,:,1]>120)&(h[:,:,2]>70)).astype(np.float32);warm=cv2.GaussianBlur(cv2.dilate(warm,np.ones((3,3))),(0,0),1.2)
    l=b@np.array([.25,.35,.4],np.float32);l=255*(np.clip(l/255,0,1)**.82);l=np.where(l>150,150+(l-150)*.45,l)
    g=np.dstack([l*1.02+10,l*.90+4,l*.94+6]);g=g*(1-warm[...,None])+warm[...,None]*np.clip(b*np.array([.6,1.35,1.15])+np.array([0,30,20]),0,255)
    return np.dstack([g.clip(0,255),v[:,:,3]]).astype(np.uint8)
def noise(h,w,s):
    n=cv2.resize(rng.random((max(2,h//s),max(2,w//s))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);return (n-n.min())/(n.max()-n.min())
def put(img,fig,cx,wl,size,sink=.2,tint=(1,1,1)):
    img=cv2.copyMakeBorder(img,0,0,300,300,cv2.BORDER_REPLICATE);return put_(img,fig,cx+300,wl,size,sink,tint)[:,300:-300]
def put_(img,fig,cx,wl,size,sink=.2,tint=(1,1,1),glow=None):  # wl: height of the water line, size: height of the ball
    ys,xs=np.where(fig[:,:,3]>40);fig=fig[ys.min():ys.max()+1,xs.min():xs.max()+1];s=size/fig.shape[0];f=cv2.resize(fig,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(np.float32)
    h,w=f.shape[:2];x0=int(cx-w/2);y0=int(wl-h*(1-sink));H,Wd=img.shape[:2];out=img.astype(np.float32)
    r=f[::-1,:,:].copy();r=cv2.GaussianBlur(r,(0,0),size*.02);rh=int(h*.55)                            # reflection
    for y in range(rh):
        Y=int(wl+y-h*sink*.2);
        if not 0<=Y<H:continue
        dx=int(size*.035*np.sin(y/ (size*.05)+1));a=(r[int(h*sink*.8)+y if int(h*sink*.8)+y<h else h-1,:,3]/255*.42*(1-y/rh))[:,None]
        out[Y,x0+dx:x0+dx+w]=out[Y,x0+dx:x0+dx+w]*(1-a)+r[min(h-1,int(h*sink*.8)+y),:,:3]*a*.8
    a=f[:,:,3]/255;yy=np.arange(h)+y0;n=noise(1,w,max(2,w//9))[0]
    line=wl+size*.05*np.sqrt(np.clip(1-((np.arange(w)-w/2)/(w*.5))**2,0,1))+(n-.5)*size*.05
    a=a*np.clip((line[None,:]-yy[:,None])/(size*.03)+.5,0,1)
    if glow is not None:                                                                              # light from the lamps above
        pass
    out[y0:y0+h,x0:x0+w]=out[y0:y0+h,x0:x0+w]*(1-a[...,None])+f[:,:,:3]*np.array(tint)*a[...,None]
    W2=int(w*1.35);H2=int(size*.34);n=noise(H2,W2,max(2,int(size*.05)))*.6+noise(H2,W2,max(2,int(size*.02)))*.4                     # foam around him
    X,Y=np.meshgrid(np.linspace(-1,1,W2),np.linspace(-1,1,H2));rr=np.sqrt(X**2+(Y*1.05)**2);ring=np.exp(-((rr-.74)/.13)**2)*(Y>-.35)+.5*np.exp(-((rr-.93)/.06)**2)*(Y>-.2)
    fo=np.clip((n-.38)*3.2,0,1)*np.clip(ring,0,1);fo=cv2.GaussianBlur(fo.astype(np.float32),(0,0),size*.006)[...,None]*.95
    fx=int(cx-W2/2);fy=int(wl-H2*.42);out[fy:fy+H2,fx:fx+W2]=out[fy:fy+H2,fx:fx+W2]*(1-fo)+np.array([255,250,245])*fo
    return out.clip(0,255).astype(np.uint8)
A=cv2.imread(D+'a.jpg');B=cv2.imread(D+'b.jpg');cw=A.shape[1]//4
cell=lambda M,i:M[3:-3,i*cw+3:(i+1)*cw-3].copy()
g=grey('red11');cv2.imwrite(D+'lint.png',g)
a=put(cell(A,2),g,168,900,215,.18,(1.02,.98,1.06));b=put(cell(B,0),g,505,985,205,.16,(1.12,1.0,.92))
cv2.imwrite(D+'m1.jpg',a,[1,93]);cv2.imwrite(D+'m2.jpg',b,[1,93]);cv2.imwrite(D+'m.jpg',np.hstack([a,b]),[1,90]);print(a.shape,b.shape)
