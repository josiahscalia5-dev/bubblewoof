# seam0.py : Room 1, pictures 44..53: the painted strip left of the owner's picture (film x -48..0, seen only when he steers left) did not carry on the golden cloud: a fine upright line. Next to the line the strip now
#   takes the picture itself, mirrored at x = 3 (the outermost 3 pixels of the video are darker), above his wave, and goes over softly into what was there. r1/ext (state before: edge/ext_before/)
import sys,os;sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib")
import cv2,numpy as np
W='/tmp/claude-0/s/518830892029/scratchpad/r1/ext/';D='/tmp/claude-0/s/518830892029/scratchpad/edge/ext_before/';os.makedirs(D,exist_ok=True);ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
for f in range(44,54):
    p=f'{f:03d}.png'
    if not os.path.exists(D+p):cv2.imwrite(D+p,cv2.imread(W+p),[cv2.IMWRITE_PNG_COMPRESSION,1])
    a=cv2.imread(D+p).astype(np.float32);n=77;y=np.arange(a.shape[0])/1.5-104;x=np.arange(n)+.5;m=a[:,n:2*n][:,::-1]                                 # mirrored at film x = 3.3
    top=np.interp(f,(44,46,53),(500,486,478));low=np.interp(f,(44,46,53),(596,606,612));w=(1-ss(6,50,n-x))[None]*(ss(top,top+16,y)*(1-ss(low,low+34,y)))[:,None]*float(np.interp(f,(44,45,51,54),(.8,1,1,0)))
    e=(ss(n-5.5,n-3.5,x)*1.)[None]*(ss(470,486,y)*(1-ss(760,800,y)))[:,None]*float(np.interp(f,(44,45,51,54),(1,1,1,0)));w=np.maximum(w,e)                       # the dark edge itself also further down
    a[:,:n]=a[:,:n]*(1-w[...,None])+m*w[...,None];cv2.imwrite(W+p,a.clip(0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
