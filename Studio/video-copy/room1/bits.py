# bits.py out.webp : small pictures for the live parts, cut from the owner's video (gold button, foam) and simple lights
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
A=np.zeros((1024,1536,4),np.float32)                           # b g r a, not multiplied
def put(x,y,rgb,a): h,w=a.shape;A[y:y+h,x:x+w,:3]=rgb;A[y:y+h,x:x+w,3]=a
n=256;v,u=np.mgrid[0:n,0:n].astype(np.float32);u=(u+.5-n/2)/124;v=(v+.5-n/2)/124;r=np.hypot(u,v)
# the button's face: picture 130, where it lies flat; straightened to a round front view
b=.191;w=1-b*v;px=232+176.7*u*.985/w;py=707+106*v*.985/w
up=cv2.imread('up/130.png').astype(np.float32)/255
face=samp(up,px,py,2.25);face=face*(1-.0*v[...,None])
# the far side of the face was a little dark from his own reflection: even the light out gently
L=lp(face.mean(-1),26);face=face*(np.clip(.72/np.maximum(L,.2),.8,1.35)[...,None]);put(0,0,face.clip(0,1),1-ss(.985,1.015,r))
rim=np.stack([.04+.05*(1-r),.36+.18*(1-np.abs(v+.25)),.66+.22*(1-np.abs(v+.25))],-1);put(256,0,rim.clip(0,1),1-ss(.985,1.015,r))
m=128;v,u=np.mgrid[0:m,0:m].astype(np.float32);u=(u+.5-m/2)/62;v=(v+.5-m/2)/62;r=np.hypot(u,v)
put(512,0,np.ones((m,m,3)),(np.clip(1-r,0,1)**2.2))
v,u=np.mgrid[0:64,0:128].astype(np.float32);u=(u+.5-64)/60;v=(v+.5-32)/28;r=np.hypot(u*(1+.25*u),v)
put(640,0,np.ones((64,128,3)),np.clip(1-r,0,1)**1.3)
v,u=np.mgrid[0:64,0:64].astype(np.float32);u=(u+.5-32)/28;v=(v+.5-32)/28;r=np.hypot(u,v)
put(640,64,np.dstack([np.ones((64,64)),1-.06*r,1-.16*r]).clip(0,1),1-ss(.35,1.,r))
v,u=np.mgrid[0:128,0:256].astype(np.float32);u=(u+.5-128)/124;v=(v+.5-64)/60;r=np.hypot(u,v)      # shade on the water under him
put(768,0,np.ones((128,256,3)),1-ss(.0,1.,r)*1.)
if os.path.exists('foam.npy'):
    F=np.load('foam.npy')
    for i in range(6): put(2+444*(i%3),258+376*(i//3),F[i][...,:3],F[i][...,3])
o=(A.clip(0,1)*255+.5).astype(np.uint8);cv2.imwrite('bits.png',o);cv2.imwrite(sys.argv[1],o,[cv2.IMWRITE_WEBP_QUALITY,95])
bg=np.full((1024,1536,3),(140,90,30),np.float32);a=A[...,3:];cv2.imwrite('z.jpg',(bg*(1-a)+A[...,:3]*255*a).astype(np.uint8),[1,90])
