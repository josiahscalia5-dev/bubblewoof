# far.py world.png next.png out.png wash|rinse|spin : the far end of the water path and the small round door. The path gets the painted ripples of World 2 (same place, same shape) in the right colour, and through the small door we see the next world itself, very small and without him
from base import *
RI=.062;CX,CY=.5,.372;LOHI={'wash':((150,170,14),(250,205,80)),'rinse':((210,130,20),(225,110,150)),'spin':((215,90,80),(120,190,250))}
def zoom(B,s):return cv2.warpAffine(B,np.array([[s,0,CX*W*(1-s)],[0,s,CY*H*(1-s)]],np.float32),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
def alone(p,c=.58):                                        # the same world without him (only as far down as it is seen through a door): the path is the same at every size, so its far part, larger, fills his place
    m=cv2.dilate(k[...,0],np.ones((41,41)));m=np.maximum(m,cv2.GaussianBlur(m,(0,0),7));m=np.clip(cv2.GaussianBlur(m,(0,0),5)*1.5,0,1)*ss(.462,.468,y);half=.115+.95*(y-.49);m=(m*ss(half+.03,half-.0,np.abs(x-.5)))[...,None]
    q=cv2.remap(p,(W*(.5+(x-.5)*c)).astype(np.float32),(H*(CY+(y-CY)*c)).astype(np.float32),cv2.INTER_CUBIC);return p*(1-m)+q*m
def far(p,B,kind,ripples=None,keep=None):
    lo,hi=(np.array(v,np.float32) for v in LOHI[kind]);R=np.hypot(x-CX,(y-CY)*H/W);half=.115+.95*(y-.49)
    if ripples is not None:
        g=(ripples@np.array([.114,.587,.299],np.float32));bl=cv2.GaussianBlur(g,(0,0),28);dt=((g-bl)/60)[...,None];f=ss(.400,.500,y)[...,None];w=(hi*(1-f)+lo*f);w=w*(1+np.clip(dt,-.5,.0)*.7)+(255-w)*np.clip(dt,0,1)*.85
        m=(ss(half+.004,half-.006,np.abs(x-.5))*ss(.402,.410,y)*ss(.535,.485,y))[...,None];edge=(np.exp(-((np.abs(x-.5)-half)/.007)**2)*ss(.402,.41,y)*ss(.55,.50,y)*.6)[...,None];p=p*(1-m)+w*m;p=p*(1-edge)+np.array([255,251,246],np.float32)*edge
    inn=ss(RI+.0025,RI-.0025,R)[...,None]
    if keep is not None:inn=inn*(1-keep)
    b=zoom(B,.23);sh=(np.exp(-((R-RI)/.010)**2)*.35)[...,None];return p*(1-inn)+b*(1-sh)*inn
if __name__=='__main__':
    A,B=(cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32) for f in sys.argv[1:3]);kind=sys.argv[4];w2=alone(cv2.imread(S+'paint/fin/w2.png').astype(np.float32));p=him(far(A,alone(B),kind,ripples=w2 if kind=='wash' else None));cv2.imwrite(sys.argv[3],p.clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/far.jpg',p[int(.30*H):int(.60*H),int(.18*W):int(.82*W)].clip(0,255).astype(np.uint8),[1,93]);cv2.imwrite(S+'look/alone.jpg',cv2.resize(alone(B).clip(0,255).astype(np.uint8),(540,960),interpolation=cv2.INTER_AREA),[1,92]);print('far ready')
