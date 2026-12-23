# sit3.py : puts his exact toy (sitting, from the owner's own film) into the emptied river (look/empty.png), with real foam of the same picture around his lowest edge
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
S='/tmp/claude-0/s/518830892029/scratchpad/';A=cv2.imread('/home/user/bubblewoof/Studio/originals/new-world-1-look-the-owner-likes.png').astype(np.float32);E=cv2.imread(S+'look/empty.png').astype(np.float32);H,W=A.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
SC,CX,BOT=1.02,458.,1300.                                                         # size against 1080x1920, middle, lowest point
p=E.copy()
def detail(p,box,dx,dy,k=1.):                                                       # living water again where the fill is smooth: the fine light of the river next to it
    x0,x1,y0,y1=box;q=cv2.remap(A,(X+dx).astype(np.float32),(Y+dy).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101);hf=q-cv2.GaussianBlur(q,(0,0),16);m=(ss(x0-14,x0+22,X)*ss(x1+14,x1-22,X)*ss(y0-14,y0+22,Y)*ss(y1+14,y1-22,Y))[...,None]*k;return p+hf*m
p=detail(p,(560,700,800,1080),118,60,.9);p=detail(p,(318,440,800,960),64,-100,.7);p=p.clip(0,255)
h=cv2.imread(S+'paint/refs/him-sharp.png',-1).astype(np.float32);h0=cv2.resize(cv2.imread(S+'paint/refs/him.png',-1)[888:1424,296:784],(h.shape[1],h.shape[0]),interpolation=cv2.INTER_CUBIC).astype(np.float32)
a0=h[...,3]/255;inn=cv2.erode((a0>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19))).astype(np.float32);low=np.clip((np.arange(h.shape[0],dtype=np.float32)[:,None]-1330)/40,0,1)*np.ones((1,h.shape[1]),np.float32);mix=.45*inn*(1-low);mix=cv2.GaussianBlur(mix,(0,0),4)[...,None];h[...,:3]=h[...,:3]*(1-mix)+h0[...,:3]*mix
c=h[...,:3]*inn[...,None];w=inn.copy();bl=cv2.GaussianBlur(c,(0,0),6)/np.maximum(cv2.GaussianBlur(w,(0,0),6),1e-4)[...,None];e=cv2.GaussianBlur(inn,(0,0),3)[...,None];h[...,:3]=h[...,:3]*e+(bl*.8+h[...,:3]*.2)*(1-e)
h[...,3]=cv2.GaussianBlur(cv2.erode((a0>.5).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))).astype(np.float32),(0,0),2.2);h=cv2.resize(h,None,fx=SC/3*1.0,fy=SC/3*1.0,interpolation=cv2.INTER_AREA);h[...,:3]*=h[...,3:]/255;M=np.array([[1,0,CX-(540.5-296)*SC],[0,1,BOT-(1403-888)*SC]],np.float32);z=cv2.warpAffine(h,M,(W,H),flags=cv2.INTER_CUBIC);al=(z[...,3]/255).clip(0,1);col=z[...,:3].clip(0,255)
for cx,d in((631,-15),(284,15)):
    q=cv2.warpAffine(col,np.float32([[1,0,-d],[0,1,0]]),(W,H));n=(np.exp(-((X-cx)/8.5)**4)*ss(1158,1166,Y)*ss(1192,1184,Y))[...,None];col=col*(1-n)+q*al[...,None]*n*.93
sh=cv2.GaussianBlur(cv2.warpAffine(al,np.float32([[1.02,0,-.02*CX],[0,1,16]]),(W,H)),(0,0),13)*ss(1130,1290,Y)*.42;p=p*(1-(sh*(1-al))[...,None])                       # his shadow on the water
p=p*(1-al[...,None])+col
F=A.min(2);W8=np.clip((F-138)/75,0,1)*np.clip((A[...,1]-A[...,2]+42)/26,0,1);cv2.circle(W8,(849,1443),40,0,-1);cv2.circle(W8,(808,1194),18,0,-1);W8=cv2.GaussianBlur(W8,(0,0),.8)
def foam(p,sx,sy,w_,h_,dx,dy,s,flip=False,rot=0.,k=1.,soft=26):                       # real foam of the picture: middle, size, comes to (dx,dy)
    t=np.deg2rad(rot);u=(X-dx)/s;v=(Y-dy)/s;a=np.cos(t)*u+np.sin(t)*v;b=-np.sin(t)*u+np.cos(t)*v;a=-a if flip else a;mx,my=(sx+a).astype(np.float32),(sy+b).astype(np.float32);q=cv2.remap(A,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101);m=cv2.remap(W8.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderValue=0)
    e=ss(w_/2,w_/2-soft,np.abs(a))*ss(h_/2,h_/2-soft,np.abs(b));m=(m*e*k)[...,None];return p*(1-m)+q*m
if len(sys.argv)>1 and sys.argv[1]=='plain':pass
else:
    # real foam of the right wave lies in a small arc around his feet and his lowest edge; the paw prints stay free
    p=foam(p,820,1372,210,130,462,1322,.70,False,-24,1.);p=foam(p,820,1372,210,130,398,1322,.58,True,-18,1.);p=foam(p,820,1372,210,130,530,1322,.58,False,-18,1.)
    p=foam(p,850,1385,150,90,430,1312,.62,False,-20,1.);p=foam(p,850,1385,150,90,490,1312,.62,True,-20,1.);p=foam(p,742,1300,190,150,318,1318,.60,True,-12,1.);p=foam(p,742,1300,190,150,602,1318,.60,False,12,1.);p=foam(p,700,1235,120,140,236,1286,.50,True,14,.95);p=foam(p,700,1235,120,140,684,1286,.50,False,-14,.95)
cv2.imwrite(S+'look/sit.png',p.clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/sit-crop.jpg',p[760:1440,110:830].clip(0,255).astype(np.uint8),[1,92]);print('ok')
