import sys
import os
S=os.environ['BW_WORK']
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
K=2.25                     # working pixels per video pixel (1080 wide)
W,H=480,848                # the video
MX,MT,MB=48,104,168        # extra room round the video, in video pixels
CW,CH=round((W+2*MX)*K),round((H+MT+MB)*K)   # 1296 x 2520
VX=240.
def lp(a,s): return cv2.GaussianBlur(a,(0,0),s)
def frame(f,mix=.72):
    """video frame at 1080 wide: free sharpener + the untouched video, same colours as the video"""
    n=cv2.imread(f'{S}/room2/n/{f:03d}.png').astype(np.float32)/255
    b=cv2.resize(n,(1080,1908),interpolation=cv2.INTER_CUBIC)
    u=cv2.imread(f'{S}/room2/up/{f:03d}.png')
    if u is None: return b.clip(0,1)
    u=u.astype(np.float32)/255
    u=u+lp(b,9)-lp(u,9)
    m=cv2.imread(f'{S}/room2/matte/{f:03d}.png',0)
    if m is not None:                      # gentler on him: his hat keeps the soft stitches of the video
        q=1024/300.;y,x=np.mgrid[0:1908,0:1080].astype(np.float32)/K
        a=cv2.remap(m.astype(np.float32)/255,(x-90)*q,(y-370)*q,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
        mix=(mix-(mix-.45)*lp(a,3))[...,None]
    return (b+(u-b)*mix).clip(0,1)
def grid():
    y,x=np.mgrid[0:CH,0:CW].astype(np.float32)
    return x/K-MX, y/K-MT     # video pixel coordinates of every canvas pixel
def samp(img,x,y):
    return cv2.remap(img,(x*K).astype(np.float32),(y*K).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def ss(a,b,x):
    t=((x-a)/(b-a)).clip(0,1); return t*t*(3-2*t)
def save(p,a):
    cv2.imwrite(p,(a.clip(0,1)*255+.5).astype(np.uint8))
