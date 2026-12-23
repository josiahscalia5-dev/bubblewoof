# worlds.py : the owner's own World 1 and World 2 with the drum of the washing machine as walls. Water, toy, rainbow, lights, foam, rings and socks stay the owner's own pixels
import sys;sys.path.insert(0,'/tmp/claude-0/s/248242175845/scratchpad/paint/tools')
import numpy as np,cv2
from machine import drum,ss
S='/tmp/claude-0/s/248242175845/scratchpad/';P=S+'paint/mach/';H,W=1920,1080;Y,X=np.mgrid[0:H,0:W].astype(np.float32);x=(X+.5)/W;y=(Y+.5)/H;k=480.;px=x*480;py=y*848
bl=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def sprite(p,q,cx,cy,w,turn,tint=(1,1,1),flip=False,shade=.35,light=0):          # q = colours already multiplied with their cover, plus cover
    if flip:q=q[:,::-1]
    h,v=q.shape[:2];s=w/v;R=int(np.hypot(h,v)*s)+8;M=cv2.getRotationMatrix2D((v/2,h/2),turn,s);M[:,2]+=[R/2-v/2,R/2-h/2];r=cv2.warpAffine(q,M,(R,R),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);x0,y0=int(cx-R/2),int(cy-R/2);X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+R),min(H,y0+R);r=r[Y0-y0:Y1-y0,X0-x0:X1-x0];al=r[...,3:].clip(0,1);sh=bl(al[...,0],16)[...,None]*shade;z=p[Y0:Y1,X0:X1]*(1-sh);p[Y0:Y1,X0:X1]=z*(1-al)+r[...,:3]*np.array(tint,np.float32)
def wallmask1(a,rail):                               # 1 on the knitted walls: they have more blue than green and are not bright; lamps, neon, foam, water and gold are left out
    b,g,r=[bl(a[...,i],2) for i in range(3)];m=ss(4,20,b-g)*ss(128,104,g)*ss(470,400,r+b);m=np.maximum(m,((px<62)&(py<56)).astype(np.float32));return m*rail
def world1(n='r1_224',vp=(.5,345/848),ay=.30,turn=0.,go=0.,blanket=1.):
    a=cv2.imread(P+n+'.png').astype(np.float32);line=(vp[1]*848+14)+np.abs(px-vp[0]*480)*.50;rail=ss(4,-4,py-line)
    lamps=[(1.05,1.15,.22,.7),(2.35,1.2,.25,.8),(1.75,2.2,.3,.7),(2.8,1.7,.3,.6),(.40,1.9,.3,.7)]
    d,z,th,ho=drum(W,H,vp[0],vp[1],1.,ay,'wash',lamps=lamps,paddles=(2.35,.80),turn=turn,go=go);m=bl(wallmask1(a,rail),1.0)
    # his knitted blanket stays: rolled up along both sides
    e=(.02+.13*np.sin(z*3.3+.5)+.07*np.sin(z*7.7+1))*blanket;el=np.where(np.cos(th)<0,np.pi-th,th);el=(el+np.pi)%(2*np.pi)-np.pi;bk=ss(e+.025,e-.01,el)
    edge=np.clip(bl(bk,10),0,1)*(1-bk);d=d*(1-.75*edge[...,None]);roll=np.exp(-((el-(e-.05))/.035)**2)*bk;kn=a*(1-.30*ss(e-.02,e+.02,el)[...,None])+roll[...,None]*np.array([38,22,34],np.float32);d=d*(1-bk[...,None])+kn*bk[...,None]
    # lamps and neon shine on the steel
    lit=a*(np.clip(1-m,0,1)*rail*ss(330,520,a.sum(2)))[...,None];gl=bl(lit,14)*.55+bl(lit,46)*.50;st=(1-bk)[...,None];d=d+(gl*(1-d/330.)*(1-ho[...,None]*.6))*st
    o=a*(1-m[...,None])+d*m[...,None];return a,o.clip(0,255),m
def world2():
    a=cv2.imread(P+'r2_60.png').astype(np.float32);b,g,r=a[...,0],a[...,1],a[...,2]
    d,z,th,ho=drum(W,H,.5,318/848,.95,.06,'rinse',turn=.35,paddles=(1.75,.0),N=26,hole=.22,fog=3.2)
    bg=cv2.inpaint(cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8),(cv2.resize(objects2(a),(270,480),interpolation=cv2.INTER_AREA)>.12).astype(np.uint8),6,cv2.INPAINT_TELEA);bg=bl(cv2.resize(bg,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32),14)
    ob=objects2(a);dm=np.array([150,92,20],np.float32);lt=bl(((px<62)&(py<56)).astype(np.float32),5);w=np.maximum(.86*(1-ob),lt)[...,None]
    # steel seen through clear water: the film's own light from above, the drum's shape
    lum=(d@np.array([.114,.587,.299],np.float32))[...,None]/118.;s=np.clip(bg*(.30+.78*lum),0,255);s=s*.55+d*.45*(bg@np.array([.114,.587,.299],np.float32))[...,None]/105.
    # water jets out of some holes
    o=a*(1-w)+s*w;return a,o,w[...,0]
def objects2(a):
    b,g,r=a[...,0],a[...,1],a[...,2];warm=ss(-62,-28,bl(r-g,1.2));dark=ss(.0,1.,(bl(g,60)-bl(g,1.5)-26)/20)*ss(-100,-70,bl(r-g,1.5));bright=ss(16,42,bl(g,1.2)-bl(g,40))
    sl=ss(0,.012,(y-.392))*ss(.010,-.010,np.abs(x-.5)-(.012+(y-.392)*.93));o=np.maximum.reduce([warm,dark,bright*.9,sl]);return np.clip(bl(o,2.5)*1.25,0,1)
if __name__=='__main__':
    a,o,m=world1();cv2.imwrite(P+'w1_rough.png',o.clip(0,255).astype(np.uint8));cv2.imwrite(P+'w1_mask.png',(m*255).astype(np.uint8))
    c,q,w=world2();cv2.imwrite(P+'w2_rough.png',q.clip(0,255).astype(np.uint8));cv2.imwrite(P+'w2_mask.png',(w*255).astype(np.uint8))
    cv2.imwrite(P+'test.jpg',cv2.resize(np.hstack([a,o,c,q]).clip(0,255).astype(np.uint8),None,fx=.44,fy=.44,interpolation=cv2.INTER_AREA),[1,90])
