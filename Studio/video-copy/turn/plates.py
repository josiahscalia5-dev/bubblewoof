# plates.py : the two worlds without him, and his trail as a layer on the water
import sys
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
cv2.imwrite('tex/plateA.png',cv2.imread('up/153.png'));R=S+'/r2/'
ext=cv2.imread(R+'ext/000.png').astype(np.float32)/255;cw=cv2.imread(R+'cw/000.png').astype(np.float32)/255;m=cv2.imread(R+'cw/000_m.png').astype(np.float32)/255
print(ext.shape,cw.shape,m.shape,m.reshape(-1,m.shape[2] if m.ndim>2 else 1).max(0))
def up(a):                                                       # stored part (x -48..528, y 300..1016) on the whole canvas
    o=np.zeros((1680,864,a.shape[2]),np.float32);y=round((300+104)*1.5);o[y:y+1074]=cv2.resize(a,(864,1074),interpolation=cv2.INTER_CUBIC);return o
cw,m=up(cw).clip(0,1),up(m).clip(0,1)
him=np.zeros((1680,864),np.float32);a=cv2.resize(cv2.imread(R+'mat/000.png',0).astype(np.float32)/255,(480,480),interpolation=cv2.INTER_AREA);y,x=round((350+104)*1.5),round((80+48)*1.5);him[y:y+480,x:x+480]=a
g=cv2.GaussianBlur(cv2.dilate(np.maximum(m[...,0],him),np.ones((9,9))),(0,0),2)[...,None];g[:round(404*1.5)//1]=0 if False else g[:606];cw=np.where(np.arange(1680)[:,None,None]<606,ext,ext*(1-g)+cw*g);cv2.imwrite('tex/plateE.png',(cw*255+.5).clip(0,255).astype(np.uint8))
h=cv2.dilate(him,np.ones((7,7)));t=ext.copy();k=(1-h);w=k*m[...,0]
# under him the trail goes on as it is next to him
c=[t*w[...,None]];ws=[w]
for i in range(8): c.append(cv2.resize(c[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));ws.append(cv2.resize(ws[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
o=c[-1]/np.maximum(ws[-1],1e-6)[...,None]
for a_,b_ in zip(c[-2::-1],ws[-2::-1]): o=cv2.resize(o,(b_.shape[1],b_.shape[0]));q=np.clip(b_*4,0,1)[...,None];o=o*(1-q)+a_/np.maximum(b_,1e-6)[...,None]*q
al=np.maximum(m[...,0],h);cv2.imwrite('tex/trail.png',np.dstack([(o.clip(0,1)*255+.5).astype(np.uint8),(m[...,0]*255+.5).astype(np.uint8)]))
cv2.imwrite('plates.jpg',np.hstack([cv2.resize(v,(432,840),interpolation=cv2.INTER_AREA) for v in((ext*255).astype(np.uint8),(cw*255).astype(np.uint8),(o*255).clip(0,255).astype(np.uint8),(np.dstack([m[...,0]]*3)*255).astype(np.uint8),(np.dstack([him]*3)*255).astype(np.uint8))]),[1,85])

# him, cut out of both real pictures: for the first and the last moment of the move
a=cv2.imread('up/152.png').astype(np.float32)/255;mt=cv2.imread('S_matte.png',0).astype(np.float32)/255;k=2.25;n=round(410*k);y,x=round(262*k),round(36*k);c=a[y:y+n,x:x+n];m1=cv2.resize(mt,(n,n),interpolation=cv2.INTER_AREA)
def solid(c,m):                                                   # his own colour right up to the edge
    w=(cv2.erode(m,np.ones((5,5)))>.97).astype(np.float32);cs=[c*w[...,None]];ws=[w]
    for i in range(7): cs.append(cv2.resize(cs[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));ws.append(cv2.resize(ws[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    o=cs[-1]/np.maximum(ws[-1],1e-6)[...,None]
    for a_,b_ in zip(cs[-2::-1],ws[-2::-1]): o=cv2.resize(o,(b_.shape[1],b_.shape[0]));q=np.clip(b_*4,0,1)[...,None];o=o*(1-q)+a_/np.maximum(b_,1e-6)[...,None]*q
    q=cv2.GaussianBlur(w,(0,0),1.5)[...,None];return c*q+o*(1-q)
cv2.imwrite('tex/spriteA.png',np.dstack([solid(c,m1)*255,m1*255]).clip(0,255).astype(np.uint8))
e=cv2.imread(R+'up/000.png').astype(np.float32)/255;y,x=round(350*k),round(80*k);n=round(320*k);c=e[y:y+n,x:x+n];m2=cv2.resize(cv2.imread(R+'mat/000.png',0).astype(np.float32)/255,(n,n),interpolation=cv2.INTER_AREA)
cv2.imwrite('tex/spriteE.png',np.dstack([solid(c,m2)*255,m2*255]).clip(0,255).astype(np.uint8));fm=cv2.GaussianBlur(cv2.dilate(np.maximum(m[...,0],him),np.ones((21,21))),(0,0),4);cv2.imwrite('tex/fullE.png',np.dstack([ext*255+.5,fm*255]).clip(0,255).astype(np.uint8))
# the small badge of the video: not on the moving wall
b=(cw*255).clip(0,255).astype(np.uint8);h_=np.zeros(b.shape[:2],np.uint8);h_[round((104+8)*1.5):round((104+62)*1.5),round((48+6)*1.5):round((48+64)*1.5)]=255;cv2.imwrite('tex/plateE.png',cv2.inpaint(b,h_,9,cv2.INPAINT_TELEA))
cv2.imwrite('tex/rawA.png',cv2.resize(cv2.imread('in/152.png'),(960,1696),interpolation=cv2.INTER_CUBIC))
