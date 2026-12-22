# shared by the camera-move tools. Video pixels 480x848, whirlpool pictures g = 1-based numbers
import sys,os
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
cv2.setNumThreads(1);K=1.5
lp=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nat(g): return cv2.imread(f'{S}/cam/n/{g}.png').astype(np.float32)/255
def big(g,k=K,mix=.72):
    """a whirlpool picture at k: free sharpener mixed with the untouched video, with the video's own colours"""
    n=nat(g);b=cv2.resize(n,(1080,1908),interpolation=cv2.INTER_CUBIC);u=cv2.imread(f'{S}/cam/up/{g}.png')
    if u is None: o=b
    else: u=u.astype(np.float32)/255;u=u+lp(b,9)-lp(u,9);o=b+(u-b)*mix
    return cv2.resize(o,(round(480*k),round(848*k)),interpolation=cv2.INTER_AREA).clip(0,1)
def him(g,w=480,h=848):
    """his cut-out on the whole picture"""
    m=cv2.resize(cv2.imread(f'{S}/cam/mat/{g}.png',0).astype(np.float32)/255,(480,480),interpolation=cv2.INTER_AREA);o=np.zeros((848,480),np.float32);o[230:710]=m
    return o if (w,h)==(480,848) else cv2.resize(o,(w,h),interpolation=cv2.INTER_LINEAR)
def tag(a,t,s=1.1):
    a=(a.clip(0,1)*255+.5).astype(np.uint8).copy() if a.dtype!=np.uint8 else a.copy();cv2.putText(a,str(t),(8,40),0,s,(0,0,0),6);cv2.putText(a,str(t),(8,40),0,s,(255,255,255),2);return a
def sheet(path,r,n,scale=1.,q=90):
    r=list(r)
    while len(r)%n: r.append(r[0]*0)
    o=np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]);cv2.imwrite(path,cv2.resize(o,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA) if scale!=1 else o,[1,q])
