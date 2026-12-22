# gold1.py : finds the gold buttons floating on the water in every picture (Room 1) -> gold1.npy (picture, x, y, half width, half height, area)
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
yy,xx=np.mgrid[0:848,0:480].astype(np.float32)
def find(f):
    a=cv2.imread(f'n/{f:03d}.png').astype(np.float32)/255;b=cv2.GaussianBlur(a,(0,0),1.0);B,G,R=b[...,0],b[...,1],b[...,2]
    m=((R-B)>.42)&(G-B>.22)&(R-G>.02)&(R-G<.52)&(R>.55)
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n,l,s,c=cv2.connectedComponentsWithStats(m,connectivity=4);o=[]
    for i in range(1,n):
        x,y,w,h,A=s[i]
        if A<14 or y<270 or w<6 or w>140 or h>70 or h<3: continue
        r=w/max(h,1);fill=A/(w*h)
        # water all around it (teal: blue above red)
        x0,x1,y0,y1=max(0,x-6),min(480,x+w+6),max(0,y-5),min(848,y+h+6);ring=np.ones((y1-y0,x1-x0),bool);ring[max(0,y-2-y0):y+h+2-y0,max(0,x-2-x0):x+w+2-x0]=False
        q=a[y0:y1,x0:x1][ring];teal=((q[:,0]-q[:,2])>.08).mean()
        if 1.05<r<6 and fill>.42 and teal>.45: o.append((f,x+w/2,y+h/2,w/2,h/2,A,teal))
    return o
if __name__=='__main__':
    P=[]
    for f in range(0,150): P+=find(f)
    P=np.array(P);np.save('gold1.npy',P);print(P.shape)
    r=[]
    for f in range(0,144,6):
        a=cv2.imread(f'n/{f:03d}.png')
        for q in P[P[:,0]==f]: cv2.ellipse(a,(int(q[1]),int(q[2])),(int(q[3])+3,int(q[4])+3),0,0,360,(0,255,0),1);cv2.putText(a,'%d'%q[2],(int(q[1])+int(q[3])+4,int(q[2])+4),0,.36,(255,255,255),1)
        a=a[260:640].copy();cv2.putText(a,str(f),(6,24),0,.8,(255,255,255),2);r.append(cv2.resize(a,None,fx=.68,fy=.68,interpolation=cv2.INTER_AREA))
    cv2.imwrite('/tmp/claude-0/s/058206007938/scratchpad/bw/bw/gold.jpg',np.vstack([np.hstack(r[i:i+6]) for i in range(0,24,6)]),[1,88])
