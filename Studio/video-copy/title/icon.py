import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
R='/home/user/bubblewoof/Game/app/src/main/res/mipmap-xxxhdpi/';os.makedirs(R,exist_ok=True);N=432
u=cv2.imread(S+'/turn/up/152.png').astype(np.float32)/255;m=cv2.imread(S+'/turn/S_matte.png',0).astype(np.float32)/255
b=cv2.GaussianBlur(u,(0,0),2.4);u=(u+(u-b)*.8).clip(0,1);k=274/370.;Y,X=np.mgrid[0:N,0:N].astype(np.float32);nx=(X+.5-N/2)/k+237.8;ny=(Y+.5-N/2)/k+470
U=cv2.GaussianBlur(u,(0,0),1.1);c=cv2.remap(U,nx*2.25-.5,ny*2.25-.5,cv2.INTER_CUBIC).clip(0,1);M=cv2.GaussianBlur(m,(0,0),1.1);a=ss(.10,.93,cv2.remap(M,((nx-36)*1024/410-.5),((ny-262)*1024/410-.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT))
cv2.imwrite(R+'pip_front.webp',(np.dstack([c,a])*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,95])
w=cv2.imread('clean_a.png')[472:972,63:563];w=cv2.resize(w,(N,N),interpolation=cv2.INTER_AREA);cv2.imwrite(R+'pip_back.webp',w,[cv2.IMWRITE_WEBP_QUALITY,90])
o=w/255.*(1-a[...,None])+c*a[...,None];g=o[72:360,72:360];y,x=np.mgrid[0:288,0:288];r=np.hypot(x-143.5,y-143.5);q=1-ss(142,144,r)[...,None];cv2.imwrite('icon.jpg',np.hstack([(g*q+.12*(1-q)),g])*255,[1,93])
