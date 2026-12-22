# shared tools for one room. All positions are in video pixels (480 x 848).
import sys,os
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
cv2.setNumThreads(1)
W,H=480,848
MX,MT,MB=48,104,168                       # room round the video for tall phones and for the camera to follow him
K=1.5                                      # stored pixels per video pixel
CW,CH=round((W+2*MX)*K),round((H+MT+MB)*K) # 864 x 1680
HX,HY,HS=80,380,320                        # the square he always stays in
def lp(a,s): return cv2.GaussianBlur(a,(0,0),s)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def grid(k=K,x0=-MX,y0=-MT,w=W+2*MX,h=H+MT+MB):
    y,x=np.mgrid[0:round(h*k),0:round(w*k)].astype(np.float32)
    return (x+.5)/k+x0,(y+.5)/k+y0         # video coordinates of every pixel's middle
def samp(img,x,y,k,x0=0.,y0=0.,mode=cv2.INTER_CUBIC,border=cv2.BORDER_REPLICATE):
    return cv2.remap(img,((x-x0)*k-.5).astype(np.float32),((y-y0)*k-.5).astype(np.float32),mode,borderMode=border)
def raw(f): return cv2.imread(f'n/{f:03d}.png').astype(np.float32)/255
def matte(f):                              # his cut-out in the 320 square, 0..1, 512 px
    return cv2.imread(f'matte/{f:03d}.png',0).astype(np.float32)/255
def matte_on(f,x,y):
    return samp(matte(f),x,y,512/320.,HX,HY,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT)
def frame(f,mix=.72):
    """the video picture at K: free sharpener mixed with the untouched video, with the video's own colours"""
    n=raw(f);b=cv2.resize(n,(1080,1908),interpolation=cv2.INTER_CUBIC)
    u=cv2.imread(f'up/{f:03d}.png')
    if u is None: o=b
    else:
        u=u.astype(np.float32)/255;u=u+lp(b,9)-lp(u,9)
        y,x=np.mgrid[0:1908,0:1080].astype(np.float32);a=matte_on(f,(x+.5)/2.25,(y+.5)/2.25)
        o=b+(u-b)*(mix-(mix-.45)*lp(a,3))[...,None]     # gentler on him: his hat keeps its soft stitches
    return cv2.resize(o,(720,1272),interpolation=cv2.INTER_AREA).clip(0,1)
def save(p,a):
    t=p[:-4]+f'.{os.getpid()}.tmp.png';cv2.imwrite(t,(a.clip(0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2]);os.replace(t,p)
