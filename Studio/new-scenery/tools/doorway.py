# doorway.py here.png there.png out.png [inner radius .30] : right in front of the round door. Outside the ring the world he is in, inside the ring the next one. Both pictures have the same camera and the same water path (place.py), so the slide runs on through the door. His exact pixels on top
from base import *
CX,CY=.5,.372
def doorway(A,B,RI):
    R=np.hypot(x-CX,(y-CY)*H/W);RO=RI*700/528;hw=.115+.95*(y-.49);ax=np.abs(x-.5)
    inn=ss(RI+.002,RI-.002,R)[...,None];rimsh=(np.exp(-((R-RI)/.035)**2)*inn[...,0]*.38)[...,None];p=A*(1-(np.exp(-(np.clip(R-RO,0,9)/.035)**2)*.45)[...,None]);p=p*(1-inn)+B*(1-rimsh)*inn
    glow=np.median(B[int(.20*H):int(.40*H),int(.35*W):int(.65*W)].reshape(-1,3),axis=0);glow=glow/max(glow.max(),1)*255
    rg=cv2.imread(S+'paint/refs/ring.png',-1).astype(np.float32);m=RI*W/528;rg[...,:3]*=rg[...,3:]/255;M=np.array([[m,0,CX*W-750*m],[0,m,CY*H-750*m]],np.float32);z=cv2.warpAffine(rg,M,(W,H),flags=cv2.INTER_AREA if m<1 else cv2.INTER_LINEAR);al=z[...,3:]/255;st=z[...,:3];g=(st@np.array([.114,.587,.299],np.float32))[...,None]
    st=st*.35+g*np.array([1.13,1.06,1.02],np.float32)*.72;e=np.exp(-((R-RI)/.020)**2)[...,None]*al;st=st*(1-e*.55)+glow*e*.55;p=p*(1-al)+st                              # polished steel, its inner edge shines in the light of the next world
    f=(np.exp(-(np.clip(R-RO,0,9)/.07)**2)*(R>RO)*.22)[...,None];p=p+(glow-p)*f
    yr=CY+RI*W/H;w=(ss(hw+.008,hw-.008,ax)*ss(yr-.018,yr+.030,y))[...,None];p=p*(1-w)+A*w                                                                        # the water runs over the lower edge of the ring
    return p
if __name__=='__main__':
    A,B=(cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32) for f in sys.argv[1:3]);out=sys.argv[3];RI=float(sys.argv[4]) if len(sys.argv)>4 else .30
    p=him(doorway(A,B,RI));cv2.imwrite(out,p.clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/doorway.jpg',cv2.resize(p.clip(0,255).astype(np.uint8),(540,960),interpolation=cv2.INTER_AREA),[1,92]);print('doorway',out)
