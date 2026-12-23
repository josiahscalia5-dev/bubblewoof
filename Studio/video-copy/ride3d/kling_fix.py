# fix.py : takes the far coins (world 1) and the bits left over from old coins (world 2) out of the clean pictures; free fill-in model LaMa
import sys,os; os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); K="/tmp/claude-0/s/518830892029/scratchpad/v3/kling/"
_a=sys.argv; sys.argv=["x"]; exec(open("g/lama.py").read().split('if __name__=="__main__"')[0]); sys.argv=_a
import cv2,numpy as np; os.makedirs(K+"f",exist_ok=True); show=[]; E=lambda a,b:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(a,b)); y,x=np.mgrid[0:848,0:480]
def z(a,x0,y0,w,h_,f): return cv2.resize(a[y0:y0+h_,x0:x0+w],None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
def go(n,u,y0,crop):
    P=cv2.imread(K+f"c/{n:03d}.png"); him=cv2.dilate((cv2.imread(K+f"c/{n:03d}a.png",0)>20).astype(np.uint8),E(5,5)); u=u*(him==0)
    Q=lama(P.astype(np.float32),(u*255).astype(np.uint8),y0).clip(0,255); w=cv2.GaussianBlur(cv2.dilate(u.astype(np.uint8),E(3,3)).astype(np.float32),(0,0),1.2)[...,None]*(him==0)[...,None]; Q=(P*(1-w)+Q*w).round().astype(np.uint8)
    cv2.imwrite(K+f"f/{n:03d}.png",Q); V=P.copy(); V[u>0]=(0,255,0); show.append(np.hstack([z(a,*crop) for a in(P,V,Q)]))
P=cv2.imread(K+"c/000.png"); h=cv2.cvtColor(P,cv2.COLOR_BGR2HSV).astype(int); far=(x>306)&(x<363)&(y>278)&(y<306)
u=cv2.dilate((far&(h[...,0]>=10)&(h[...,0]<=27)&(h[...,1]>120)&(h[...,2]>185)).astype(np.uint8),E(7,7)); go(0,u,20,(290,240,110,90,6))
u=np.zeros((848,480),np.uint8); cv2.fillPoly(u,[np.array([(172,424),(186,398),(214,376),(236,349),(278,343),(303,362),(322,384),(320,404),(292,436),(235,440),(190,440)])],1); go(148,u,200,(120,330,220,180,3))
for n in (318,326): cv2.imwrite(K+f"f/{n}.png",cv2.imread(K+f"c/{n}.png"))
cv2.imwrite(K+"fix.jpg",np.vstack(show),[1,92])
