# water.py a b out : how fast the water runs towards us in every picture (Room 1), measured on the foam below him and beside him
#  a point at distance r below the horizon was at r/(1+kw*r) one picture earlier
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(0)
g=lambda f:cv2.cvtColor(cv2.resize(cv2.imread(f'n/{f:03d}.png'),(360,636),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
Y,X=np.mgrid[0:636,0:360].astype(np.float32);PX,PY=(X+.5)*4/3,(Y+.5)*4/3
him=((np.abs(PX-240)<140)&(PY<700)&(PY>400))
R=[];ga=g(max(a-1,0))
for t in range(max(a,1),b):
    gb=g(t);U=D.calc(gb,ga,None);F=D.calc(ga,gb,None);bx=cv2.remap(F,X+U[...,0],Y+U[...,1],cv2.INTER_LINEAR,borderValue=(99,99))
    ok=(np.hypot(*(U+bx).transpose(2,0,1))<1.5)&(cv2.GaussianBlur(np.abs(cv2.Laplacian(gb,cv2.CV_32F,ksize=3)),(0,0),3)>1.)&~him&~((PX>360)&(PY>812))
    r=[t]
    for lo,hi in((470,600),(600,700),(700,770),(770,840)):
        q=ok&(PY>lo)&(PY<hi)
        if q.sum()<150: r+=[np.nan]*4;continue
        rho=PY[q]-300;v=U[q][:,1]*4/3;u=U[q][:,0]*4/3;k=1/np.maximum(rho+v,5)-1/rho
        # sideways: towards the middle by the same share, plus a turn of the camera
        w=u-(PX[q]-240)*(v/rho);r+=[np.median(k)*1e4,np.median(w),np.percentile(k,30)*1e4,q.sum()]
    R.append(r);ga=gb
np.save(out,np.array(R))
