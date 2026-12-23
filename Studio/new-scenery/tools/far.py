# far.py world.png next.png out.png [kind] : the far end of the water path and the small round door: real water (the owner's own slide water, seen from far away) instead of a flat piece, and through the small door the next world itself, very small
from base import *
RI=.062;CX,CY=.5,.372
def far(p,B,lo,hi,keep=None):
    R=np.hypot(x-CX,(y-CY)*H/W);half=.115+.95*(y-.49)
    # water: the picture of the slide between .56 and .72 of the height, taken again and again towards the far point: the depth 1/(y-far) decides
    d=np.clip(y-.369,1e-3,1);u=(x-.5)/np.maximum(.95*d,1e-4);z=.045/d;sy=.545+.17*np.abs(((z*1.7)%2)-1);hs=.95*(sy-.369);side=np.where(u<0,-1,1);au=.62+.36*np.clip(np.abs(u),0,1);sx=.5+side*au*hs
    q=cv2.remap(a,(sx*W).astype(np.float32),(sy*H).astype(np.float32),cv2.INTER_LINEAR);wht=np.clip((q[...,2:]-55)/150,0,1);g=(q@np.array([.114,.587,.299],np.float32))[...,None];lum=np.clip(g/118,.7,1.3)
    f=ss(.392,.505,y)[...,None];col=np.array(hi,np.float32)*(1-f)+np.array(lo,np.float32)*f;w=col*lum*(1-wht*.55)+np.array([255,250,244],np.float32)*wht*.55
    m=(ss(half+.006,half-.006,np.abs(x-.5))*ss(.402,.410,y)*ss(.545,.505,y))[...,None];edge=(np.exp(-((np.abs(x-.5)-half)/.006)**2)*ss(.402,.41,y)*ss(.55,.50,y)*.55)[...,None]
    if keep is not None:m=m*(1-keep);edge=edge*(1-keep)
    p=p*(1-m)+w*m;p=p*(1-edge)+np.array([255,251,246],np.float32)*edge
    inn=ss(RI+.0025,RI-.0025,R)[...,None]
    if keep is not None:inn=inn*(1-keep)
    s=.23;b=cv2.warpAffine(B,np.array([[s,0,CX*W*(1-s)],[0,s,CY*H*(1-s)]],np.float32),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101);b=b*.86+np.array(hi,np.float32)*.14*1.1;sh=(np.exp(-((R-RI)/.010)**2)*.35)[...,None];p=p*(1-inn)+b*(1-sh)*inn
    return p
if __name__=='__main__':
    A,B=(cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32) for f in sys.argv[1:3]);kind=sys.argv[4]
    lo,hi={'wash':((150,170,14),(250,205,80)),'rinse':((210,130,20),(225,110,150)),'spin':((215,90,80),(120,190,250))}[kind];p=him(far(A,B,lo,hi));cv2.imwrite(sys.argv[3],p.clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/far.jpg',cv2.resize(p[int(.30*H):int(.60*H),int(.18*W):int(.82*W)].clip(0,255).astype(np.uint8),None,fx=1,fy=1),[1,93]);print('far ready')
