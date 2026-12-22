# base.py : shared helpers for the start of Room 1. Working pictures: r1/ext (864x1680, 1.5 pixels per video pixel, video (0,0) at pixel (72,156)). Approved video: ref/full/NNNN.png (1080x1920)
import sys,os
S='/tmp/claude-0/s/518830892029/scratchpad';sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
REF=os.environ.get('REF','/tmp/claude-0/s/518830892029/scratchpad/ref/full/%04d.png')
K=1.5
# the piece everything happens in: video x -48..400, y 60..360
X0,Y0,X1,Y1=-48,60,400,360
W,H=int((X1-X0)*K),int((Y1-Y0)*K)
def ext(i,folder=S+'/r1/ext'):
    m=cv2.imread(f'{folder}/{i:03d}.png');return m[int((Y0+104)*K):int((Y1+104)*K),int((X0+48)*K):int((X1+48)*K)].astype(np.float32)
def ref(i,dx=0.,dy=0.):
    """approved video, same piece, same size (pixel centres: ext u -> video (u+.5)/1.5 -> ref 2.25*video)"""
    m=cv2.imread(REF%i).astype(np.float32)
    m=cv2.GaussianBlur(m,(0,0),.55)                 # 2.25 -> 1.5: a little smoothing against stairs
    s=2.25/K;M=np.float32([[s,0,(.5*s+2.25*X0-.5)+dx],[0,s,(.5*s+2.25*Y0+6-.5)+dy]])
    return cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def lin(a):return a
def show(p,m,q=92):cv2.imwrite(p,np.clip(m,0,255).astype(np.uint8),[1,q])
def px(x,y):return (x-X0)*K-.5,(y-Y0)*K-.5
