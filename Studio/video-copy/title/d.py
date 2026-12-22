import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
a=cv2.imread('clean_a.png').astype(np.float32)/255;H_,W_=a.shape[:2]
u=cv2.imread(S+'/turn/up/152.png').astype(np.float32)/255;m=cv2.imread(S+'/turn/S_matte.png',0).astype(np.float32)/255
k=float(sys.argv[1]) if len(sys.argv)>1 else 1.42;cx,base=313.,float(sys.argv[2]) if len(sys.argv)>2 else 1003.
Y,X=np.mgrid[0:H_,0:W_].astype(np.float32);nx=(X-cx)/k+237.8;ny=(Y-base)/k+654.4                 # cover pixel -> the whirlpool picture
f=1/(k/2.25);U=cv2.GaussianBlur(u,(0,0),max(.01,.42*f)) if f>1.1 else u
c=cv2.remap(U,nx*2.25-.5,ny*2.25-.5,cv2.INTER_CUBIC).clip(0,1);al=cv2.remap(m,((nx-36)*1024/410-.5),((ny-262)*1024/410-.5),cv2.INTER_LINEAR);al=ss(.10,.93,al)
np.savez('him.npz',c=c,al=al)
# the light the water throws on the picture round him, and his shade in it
q=((X-cx)/250)**2+((Y-(base-34))/62)**2;glow=np.exp(-q*1.6)[...,None];a=1-(1-a)*(1-glow*np.array([.62,.60,.30],np.float32)*.62)
sh=np.exp(-(((X-cx)/170)**2+((Y-(base-8))/20)**2)*1.3)[...,None];a=a*(1-.30*sh)+np.array([.42,.33,.05],np.float32)*.30*sh
# the foam at the bottom lies in front of him
o=a*(1-al[...,None])+c*al[...,None]
cl=cv2.imread('clean_a.png').astype(np.float32)/255;wh=cv2.GaussianBlur(cl.min(-1),(0,0),2.2);fm=ss(.55,.80,wh)*ss(base-22,base+6,Y);fm=cv2.GaussianBlur(fm.astype(np.float32),(0,0),1.6)[...,None];o=o*(1-fm)+cl*fm
cv2.imwrite('new.png',(o*255+.5).clip(0,255).astype(np.uint8));old=cv2.imread('cover.png')[:,:627]
cv2.imwrite('d.jpg',np.hstack([old,(o*255).clip(0,255).astype(np.uint8)]),[1,92])
