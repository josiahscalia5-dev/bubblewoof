# key.py : the toy with a clean transparent edge. The water behind him is cyan (red < green), he is pink and purple (red > green): a natural blue screen
import numpy as np,cv2
cv2.setNumThreads(1)
S='/tmp/claude-0/s/248242175845/scratchpad/';a=cv2.imread(S+'ref/world-3-start-picture.png').astype(np.float32);H,W=a.shape[:2];x0,y0,x1,y1=230,850,850,1470;c=a[y0:y1,x0:x1];h,w=c.shape[:2]
def E(m,cx,cy,rx,ry,v=1): cv2.ellipse(m,(int(cx),int(cy)),(int(rx),int(ry)),0,0,360,v,-1)
def P(m,p,v=1): cv2.fillPoly(m,[np.array(p,np.int32)],v)
hull=np.zeros((h,w),np.uint8);core=np.zeros((h,w),np.uint8)
E(hull,305,123,103,75);P(hull,[(200,175),(178,200),(158,232),(148,258),(145,322),(120,332),(92,350),(74,382),(76,412),(100,430),(138,438),(100,452),(92,490),(104,530),(140,556),(200,560),(225,548),(265,556),(310,558),(360,556),(400,548),(425,560),(485,556),(520,530),(530,490),(520,452),(482,438),(522,430),(546,412),(548,382),(530,350),(500,332),(480,322),(476,258),(466,232),(444,200),(420,175)])
E(core,305,130,78,50);P(core,[(240,190),(205,225),(190,262),(182,310),(200,335),(165,360),(118,378),(112,398),(160,408),(178,440),(160,462),(128,480),(136,520),(170,534),(205,520),(240,535),(310,542),(380,535),(418,520),(452,534),(488,520),(494,480),(462,462),(444,440),(462,408),(510,398),(506,378),(458,360),(422,335),(440,310),(432,262),(418,225),(378,190)])
s=cv2.bilateralFilter(c.astype(np.uint8),5,18,3).astype(np.float32);k=s[...,2]-s[...,1]                       # red minus green
al=np.clip((k+4)/20,0,1);al[hull==0]=0
top=np.zeros((h,w),np.float32);cv2.ellipse(top,(305,124),(99,71),0,0,360,1,-1);al[:100]=np.minimum(al[:100],top[:100])   # in front of the shirt only his round pompom counts
al[:105]*=np.clip((s[:105,:,0]-s[:105,:,2]+22)/20,0,1)                                                  # the shirt is never bluer than red
al=np.maximum(al,core)
b=(al>.5).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(b);b=(l==1+np.argmax(st[1:,4])).astype(np.uint8);i=1-b;n,l,st,_=cv2.connectedComponentsWithStats(i);b=(l!=l[0,0]).astype(np.uint8)
b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)));b=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
al=cv2.GaussianBlur(b.astype(np.float32),(0,0),1.7);al=np.clip((al-.38)/.5,0,1)
ins=cv2.erode(b,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype(np.float32);num=cv2.GaussianBlur(c*ins[...,None],(0,0),5);den=cv2.GaussianBlur(ins,(0,0),5);near=num/np.maximum(den,1e-3)[...,None]
spill=np.clip(1-(k-6)/34,0,1)*(1-ins);spill=np.maximum(spill,(1-ins)*.35);foot=np.zeros((h,w),np.float32);E(foot,160,498,66,64);E(foot,464,498,66,64);spill=(spill*(1-.6*foot))[...,None];lum=lambda q:q@np.array([.114,.587,.299],np.float32)
nr=near*(np.clip(lum(c)/np.maximum(lum(near),1),.6,1.35)[...,None]);col=(c*(1-spill)+nr*spill).clip(0,255);col[den<1e-3]=c[den<1e-3]
A=np.zeros((H,W),np.float32);A[y0:y1,x0:x1]=al;F=a.copy();F[y0:y1,x0:x1]=col;cv2.imwrite(S+'paint/refs/him.png',np.dstack([F,A*255]).clip(0,255).astype(np.uint8))
z=[c]+[(col*al[...,None]+np.array(q)*(1-al[...,None])) for q in ((70,40,40),(120,190,235))];cv2.imwrite(S+'paint/refs/him_look.jpg',np.hstack(z).clip(0,255).astype(np.uint8),[1,93]);print('him',al.mean())
