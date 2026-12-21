import sys
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from water import *
E=cv2.imread('ext/149.png').astype(np.float32)/255
A=matte(149);save('lay/a149.png',A)
x,y=grid();vy=320.;c=.0005
X,Y=x-VX,y-vy;r=np.hypot(X,Y);s=1/(1+3*c*r);sx,sy=VX+X*s,vy+Y*s
Wd=samp(frame(146),sx,sy)
# his outline in that earlier picture, as it lands here
q=1024/300.;m0=cv2.imread('matte/149.png',0).astype(np.float32)/255
A6=cv2.remap(m0,((sx-90)*q).astype(np.float32),((sy-370)*q).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
crown=poly([(60,372),(420,372),(452,470),(470,560),(470,640),(10,640),(10,560),(28,470)])
crown=cv2.GaussianBlur(crown,(0,0),10*K/2)
P=E*(1-crown[...,None])+Wd*crown[...,None]
# colours of the water low down, without the white lines and the trail
sat=E.max(-1)-E.min(-1);lum=E.min(-1)
w=(1-ss(.52,.70,lum))*(y>590)*(1-(np.abs(x-240)<(y-324)*.17))+1e-4
sm=lambda a:cv2.resize(a.astype(np.float32),(CW//6,CH//6),interpolation=cv2.INTER_AREA)
n=sm(w);d=sm(E*w[...,None]);col=None
for sg in (60,26,12):
    nn=lp(n,sg)+1e-5;o=lp(d,sg)/nn[...,None];qq=(nn/(nn+.06))[...,None]
    col=o if col is None else col+(o-col)*qq
col=cv2.resize(col,(CW,CH),interpolation=cv2.INTER_CUBIC)
u=(x-240)/np.maximum((y-324)*.6,1);C=clean(u.clip(-1.3,1.3)*.8,y);C=C-lp(C,22)
low=(col+C*.7).clip(0,1)
m=ss(596,640,y)
P=P*(1-m[...,None])+low*m[...,None]
hole=np.maximum(grow(A6>.03,12)*(y<652),((y>560)&(y<640)&(np.abs(x-240)<215)).astype(np.float32))
b=box(0,330,480,810)
P[b]=lama(P[b],hole[b],2)
save('lay/p149.png',P)
