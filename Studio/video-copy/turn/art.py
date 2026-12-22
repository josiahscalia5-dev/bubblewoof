import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
A='/home/user/bubblewoof/Game/web/art/'
ims=[]
for n in ('cover','smile','plush','basket','nest','return'):
    im=cv2.imread(A+n+'.webp',cv2.IMREAD_UNCHANGED);print(n,im.shape)
    if im.shape[2]==4: a=im[...,3:]/255.;im=(im[...,:3]*a+np.array([110,90,90])*(1-a)).astype(np.uint8)
    k=min(520/im.shape[1],640/im.shape[0]);ims.append(cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
def row(l):
    h=max(i.shape[0] for i in l);return np.hstack([np.pad(i,((0,h-i.shape[0]),(0,8),(0,0))) for i in l])
a,b=row(ims[:3]),row(ims[3:]);w=max(a.shape[1],b.shape[1]);cv2.imwrite('art.jpg',np.vstack([np.pad(i,((0,8),(0,w-i.shape[1]),(0,0))) for i in (a,b)]),[1,88])
