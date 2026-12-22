import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
a=cv2.imread('menu.png');f=a.astype(np.float32);G=1280/1774
def span(m,name):
    y,x=np.nonzero(m);b=[x.min(),x.max()+1,y.min(),y.max()+1];print(name,'px',b,' grid',[round(v*G,1) for v in (b[0],b[2],b[1]-b[0],b[3]-b[2])])
hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV)
def zone(m,x0,x1,y0,y1): z=np.zeros(m.shape,bool);z[y0:y1,x0:x1]=m[y0:y1,x0:x1];return cv2.morphologyEx(z.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
gold=(hsv[...,0]>12)&(hsv[...,0]<32)&(hsv[...,1]>90)&(hsv[...,2]>110)
span(zone(gold,150,740,1400,1640),'Play pill')
cream=(f.min(2)>170)&(f[...,2]>200);span(zone(cream,280,620,1620,1710),'Quick play')
span(zone(cream,760,860,30,130),'speaker')
dark=(f[...,1]<45)&(f[...,2]<78)&(f[...,2]>f[...,1]+8);span(zone(dark,730,887,10,160),'sound felt')
# the loose bubbles: strongest ring of edges round a guess
g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32);e=np.hypot(cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1));e=cv2.GaussianBlur(e,(0,0),1)
t=np.linspace(0,2*np.pi,240,endpoint=False)
for n,cx,cy,r0 in (('right big',759,599,42),('right small',817,678,22),('left low',67,1248,30),('big',430,945,395)):
    best=(0,)
    R=range(r0-5,r0+7) if r0<100 else range(382,410)
    for dx in range(-5,6):
        for dy in range(-5,6):
            for r in R:
                X=(cx+dx+r*np.cos(t)).astype(np.float32);Y=(cy+dy+r*np.sin(t)).astype(np.float32);s=np.median(cv2.remap(e,X[None],Y[None],1)[0]) if r0<100 else np.percentile(cv2.remap(e,X[None],Y[None],1)[0],35)
                if s>best[0]: best=(s,cx+dx,cy+dy,r)
    print(n,best)
p=f[900:970,750:820].sum(2);y,x=np.unravel_index(p.argmax(),p.shape);w=p-p.min();w=np.where(w>w.max()*.93,w,0);yy,xx=np.mgrid[900:970,750:820];print('glint',(xx*w).sum()/w.sum(),(yy*w).sum()/w.sum())
