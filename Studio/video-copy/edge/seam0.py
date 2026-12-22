# seam0.py : Room 1, pictures 43..53: the painted strip left of the owner's picture (film x -48..0, seen only when he steers left) did not carry on the golden cloud: a fine upright line. Next to the line the strip now
#   takes the picture itself, mirrored at x = 3 (the outermost 3 pixels of the video are darker), above his wave, and goes over softly into what was there. r1/ext (state before: edge/ext_before/)
import sys,os;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib")
import cv2,numpy as np
W='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1/ext/';D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/edge/ext_before/';os.makedirs(D,exist_ok=True);ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
for f in range(45,54):
    p=f'{f:03d}.png'
    if not os.path.exists(D+p):cv2.imwrite(D+p,cv2.imread(W+p),[cv2.IMWRITE_PNG_COMPRESSION,1])
    a=cv2.imread(D+p).astype(np.float32);n=77;y=np.arange(a.shape[0])/1.5-104;x=np.arange(n)+.5;m=a[:,n:2*n][:,::-1]                                 # mirrored at film x = 3.3
    top=np.interp(f,(44,46,53),(500,486,478));low=np.interp(f,(44,46,53),(596,606,612));w=(1-ss(6,50,n-x))[None]*(ss(top,top+16,y)*(1-ss(low,low+34,y)))[:,None]*float(np.interp(f,(44,45,51,54),(0,1,1,0)))
    e=(ss(n-5.5,n-3.5,x)*1.)[None]*(ss(470,486,y)*(1-ss(760,800,y)))[:,None]*float(np.interp(f,(44,45,51,54),(1,1,1,0)));w=np.maximum(w,e)                       # the dark edge itself also further down
    a[:,:n]=a[:,:n]*(1-w[...,None])+m*w[...,None];cv2.imwrite(W+p,a.clip(0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
# pictures 43 and 44: the big button itself reaches beyond the left edge of the owner's picture: its last piece comes from the video's own clean button (43) and the same one full of light (44, as in burstline.py)
os.chdir('/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1');sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1');sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/edge')
import btnfit
B=np.load('btnfit.npy');A,m,ray=btnfit.sprite()
for f in (43,44):
    p=f'{f:03d}.png'
    if not os.path.exists(D+p):cv2.imwrite(D+p,cv2.imread(W+p),[cv2.IMWRITE_PNG_COMPRESSION,1])
    a=cv2.imread(D+p).astype(np.float32)/255;v,u=np.mgrid[0:a.shape[0],0:160].astype(np.float32);x=(u+.5)/1.5-48;y=(v+.5)/1.5-104
    if f==44:X,Y,R=63.5,551.,83.
    else:X,Y,R=[float(q) for q in B[(B[:,0]==1)&(B[:,1]==43)][0][2:5]]
    c,q=btnfit.lay(A,m,X,Y,R,x,y)
    if f==44:
        d=np.hypot((x-X)/(R*.86),(y-(Y-.07*R))/(R*.60));g=(.90-.45*ss(.55,1.05,d))[...,None];L=np.array([.66,.97,1.],np.float32)*(1-ss(.0,.9,d))[...,None]+np.array([.25,.90,1.],np.float32)*ss(.0,.9,d)[...,None];c=((c*(1-g)+L*g)*1.12).clip(0,1);h=cv2.GaussianBlur(q,(0,0),10)*.55*(1-q)
    else:h=q*0
    k=(1-ss(1.,7.,x));o=a[:,:160];N=o*(1-(q+h)[...,None])+c*q[...,None]+np.array([.30,.80,1.],np.float32)*h[...,None];a[:,:160]=o*(1-k[...,None])+N*k[...,None];cv2.imwrite(W+p,(a.clip(0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
