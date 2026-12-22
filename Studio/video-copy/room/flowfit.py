# How the world moves from one picture to the next: dense motion, then a smooth model of it.
import sys
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
cv2.setNumThreads(1)
W,H=480,848
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def g(f): return cv2.imread(f'n/{f:03d}.png')
def flow(a,b):          # where every point of picture a went in picture b (half size)
    f=lambda i:cv2.cvtColor(cv2.resize(i,(240,424),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    return D.calc(f(a),f(b),None)*2
import time
fs=[int(v) for v in sys.argv[1:]]
out=[]
for f in fs:
    t=time.time();a,b=g(f),g(f+1);F=flow(a,b);R=flow(b,a)
    # agreement forwards and backwards
    y,x=np.mgrid[0:424,0:240].astype(np.float32)
    bx=cv2.remap(R,x+F[...,0]/2,y+F[...,1]/2,cv2.INTER_LINEAR,borderValue=(999,999))
    err=np.hypot(*(F+bx).transpose(2,0,1))
    ok=err<2.5
    hsv=np.zeros((424,240,3),np.uint8);m,an=cv2.cartToPolar(F[...,0],F[...,1],angleInDegrees=True)
    hsv[...,0]=an/2;hsv[...,1]=255;hsv[...,2]=(m*5).clip(0,255)*ok
    im=cv2.resize(a,(240,424),interpolation=cv2.INTER_AREA)
    out.append(np.vstack([im,cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)]))
    print(f,'trusted',round(float(ok.mean()),2),'time',round(time.time()-t,2))
cv2.imwrite('flow.jpg',np.hstack(out),[1,90])
