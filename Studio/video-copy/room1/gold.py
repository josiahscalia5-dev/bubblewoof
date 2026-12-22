# gold.py : finds the video's gold buttons on the water in every picture -> gold.npy (picture, x, y, w, h, pixels, touches him)
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from rl import *
o=[]
for f in range(0,146):
    im=cv2.imread(f'n/{f:03d}.png');h=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2HSV);H,S_,V=h[...,0],h[...,1],h[...,2]
    m=((H>30)&(H<54)&(S_>.62)&(V>.62)).astype(np.uint8)
    y,x=np.mgrid[0:848,0:480]
    m[:300]=0;m[600:]=0
    hm=np.zeros((848,480),np.float32)
    p=f'matte/{f:03d}.png'
    if os.path.exists(p): hm[HY:HY+320,HX:HX+320]=cv2.resize(cv2.imread(p,0).astype(np.float32)/255,(320,320),interpolation=cv2.INTER_AREA)
    m[hm>.5]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,l,s,c=cv2.connectedComponentsWithStats(m)
    near=cv2.dilate((hm>.5).astype(np.uint8),np.ones((7,7),np.uint8))
    for i in range(1,n):
        x0,y0,w,hh,a=s[i]
        if a<40 or w<9 or w<1.15*hh and a<400: continue
        o.append([f,x0+w/2,y0+hh/2,w,hh,a,int(near[l==i].any())])
np.save('gold.npy',np.array(o));np.set_printoptions(suppress=True,precision=1,linewidth=170)
for f in range(0,146,4): print(f,[tuple(int(round(v)) for v in r[1:]) for r in o if r[0]==f])
