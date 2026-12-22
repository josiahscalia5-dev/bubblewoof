# shared: the whirlpool in polar places: columns = angle (half degrees), rows = ln(radius)
import sys
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
cv2.setNumThreads(1)
NT,NR,R0,R1=720,360,10.,640.
LR=np.log(R1/R0)
def load(n):return cv2.imread(f'{S}/t2/w/{n:04d}.png')
def rows(r):return np.log(np.maximum(r,1e-3)/R0)/LR*NR
def topolar(im,c,flags=cv2.INTER_LINEAR,border=cv2.BORDER_CONSTANT,value=0):
    th=(np.arange(NT)+0)*2*np.pi/NT;r=R0*np.exp((np.arange(NR)+0)/NR*LR)
    x=c[0]+np.cos(th)[None]*r[:,None];y=c[1]+np.sin(th)[None]*r[:,None]
    return cv2.remap(im,x.astype(np.float32),y.astype(np.float32),flags,borderMode=border,borderValue=value)
def frompolar(p,c,w=480,h=848,x0=0,y0=0):
    y,x=np.mgrid[0:h,0:w].astype(np.float32);x+=x0;y+=y0;dx,dy=x-c[0],y-c[1]
    r=np.hypot(dx,dy);a=(np.degrees(np.arctan2(dy,dx))%360)*NT/360
    q=np.concatenate([p,p[:,:2]],1)
    return cv2.remap(q,a.astype(np.float32),np.clip(rows(r),0,NR-1).astype(np.float32),cv2.INTER_LINEAR)
