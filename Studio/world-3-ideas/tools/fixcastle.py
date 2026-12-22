# fixcastle.py world1080.png out.png : tidies the painted kingdom before it becomes the end picture for KLING
# 1. the castle had two doors on top of each other: the upper one becomes a big golden window, so there is one gate (the golden water gate)
# 2. the painted "gold cans" on the river become the real gold buttons of World 1 (refs/button.png, cut from the owner's own video)
import sys,numpy as np,cv2
cv2.setNumThreads(4)
S='/tmp/claude-0/s/248242175845/scratchpad/paint/';w=cv2.imread(sys.argv[1]).astype(np.float32)
def paste(p,img,al,x,y):
    h,v=al.shape[:2];z=p[y:y+h,x:x+v];p[y:y+h,x:x+v]=z*(1-al[...,None])+img*al[...,None]
# --- window: glass colours measured on the small tower window
k=4;x0,y0,x1,y1=484,698,598,828;W,H=(x1-x0),(y1-y0);cx,cy,r=(540.5-x0)*k,(757-y0)*k,50.5*k
def arch(rad,foot):
    m=np.zeros((H*k,W*k),np.uint8);cv2.circle(m,(int(cx),int(cy)),int(rad),255,-1);cv2.rectangle(m,(int(cx-rad),int(cy)),(int(cx+rad),int(foot)),255,-1);return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
foot=(823-y0)*k;outer=arch(r,foot);inner=arch(r-5*k,foot-4*k)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);d=np.clip(np.hypot((X-cx/k)/52,(Y-(cy/k+14))/74),0,1)[...,None]
glass=np.array([128,236,255],np.float32)*(1-d**1.6)+np.array([52,168,252],np.float32)*d**1.6
bars=np.zeros((H*k,W*k),np.uint8)
for a,b in (((cx,0),(cx,H*k)),((0,cy),(W*k,cy)),((0,cy+33*k),(W*k,cy+33*k))):cv2.line(bars,tuple(map(int,a)),tuple(map(int,b)),255,int(3.6*k))
for sx in (-1,1):cv2.line(bars,(int(cx+sx*25*k),int(cy)),(int(cx+sx*25*k),int(foot)),255,int(2.6*k))
bars=cv2.resize(bars,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
frame=np.array([38,112,214],np.float32)*(1-.25*(Y/H)[...,None]);win=frame*(1-inner[...,None])+(glass*(1-bars[...,None])+frame*bars[...,None])*inner[...,None]
win=cv2.GaussianBlur(win,(0,0),.7);paste(w,win,cv2.GaussianBlur(outer,(0,0),.8),x0,y0)
# --- the painted cans go, the owner's buttons come (x, y of the middle on the water line, width)
u=w.clip(0,255).astype(np.uint8);m=np.zeros(u.shape[:2],np.uint8)
for (a,b,c,e) in ((672,1116,746,1166),(632,1062,696,1114),(666,1032,712,1072),(712,1024,760,1076),(750,1024,774,1050)):cv2.ellipse(m,((a+c)//2,(b+e)//2),((c-a)//2+3,(e-b)//2+3),0,0,360,255,-1)
f=cv2.inpaint(u,m,5,cv2.INPAINT_TELEA).astype(np.float32);f=cv2.GaussianBlur(f,(0,0),1.0);s=cv2.GaussianBlur(m,(0,0),2.5).astype(np.float32)[...,None]/255
# the small white stone beside the foam: plain water (colour of the water just left of it)
e=np.zeros(u.shape[:2],np.float32);cv2.ellipse(e,(757,1038),(15,15),0,0,360,1,-1);e=cv2.GaussianBlur(e,(0,0),2.5)[...,None];f=f*(1-e)+w[1004:1016,728:744].reshape(-1,3).mean(0)*e;w=w*(1-s)+f*s
B=cv2.imread(S+'refs/button.png',-1).astype(np.float32);B[...,:3]*=B[...,3:]/255
for x,yb,n in ((736,1064,44),(690,1070,50),(664,1104,68),(712,1160,90)):
    hh=int(n*B.shape[0]/B.shape[1]*.80);b=cv2.resize(B,(n,hh),interpolation=cv2.INTER_AREA);al=b[...,3]/255;c=b[...,:3]/np.maximum(al[...,None],.02)*np.array([.98,.93,.95],np.float32)
    rf=cv2.GaussianBlur(np.dstack([c*al[...,None],al])[::-1],(0,0),sigmaX=2.2,sigmaY=1.0);ra=rf[...,3]*np.linspace(.50,.05,hh)[:,None];paste(w,rf[...,:3]/np.maximum(rf[...,3:],.02)*.75,ra,x-n//2,yb-int(hh*.10));paste(w,c,al,x-n//2,yb-hh)
cv2.imwrite(sys.argv[2],w.clip(0,255).astype(np.uint8));print('tidy',sys.argv[2])
