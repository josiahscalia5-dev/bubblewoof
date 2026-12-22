# face.py : the face of the Cycle Dial (enamel over engraved gold, like an expensive watch): colour, glow and relief pictures for Blender. face.py active(0..3) [warn] -> face_c.png face_e.png face_b.png in the scratch folder bl/
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
O='/tmp/claude-0/s/518830892029/scratchpad/bl/';N=2048;act=int(sys.argv[1]);warn=float(sys.argv[2]) if len(sys.argv)>2 else 0.
ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
y,x=np.mgrid[0:N,0:N].astype(np.float32);x=(x+.5)/N*2-1;y=1-(y+.5)/N*2;r=np.hypot(x,y);th=np.degrees(np.arctan2(y,x))        # radius 1 = edge of the face
C=[(180,(.02,.34,.98),(.25,.80,1.)),(90,(.0,.60,.58),(.35,1.,.86)),(0,(.95,.0,.22),(1.,.20,.50)),(-90,(1.,.36,.0),(1.,.72,.12))]      # wash rinse spin dry : where, deep colour, light colour
g=np.sin(np.radians(th)*150+5*np.sin(r*46))*.5+.5;g2=np.sin(r*190)*.5+.5;relief=.62*g+.38*g2
col=np.zeros((N,N,3),np.float32);em=np.zeros((N,N,3),np.float32)
rng=np.random.default_rng(3)
for i,(a,deep,light) in enumerate(C):
    d=np.abs((th-a+180)%360-180);w=ss(45.4,44.6,d)[...,None] if False else (d<=45).astype(np.float32)[...,None]
    t=np.clip((r-.30)/.66,0,1)[...,None];c=np.array(deep)*(1-t*.75)+np.array(light)*t*.75;c=c*(.80+.34*relief[...,None])
    vig=(1-.38*ss(26,45,d))[...,None];c=c*vig
    on=1. if i==act else warn if i==2 else 0.
    lit=np.exp(-((r-.64)/.36)**2)[...,None]*vig
    col+=w*c*(.66+.30*on);em+=w*(np.array(light)*.62+np.array(deep)*.75)*lit*on*(.72+.4*relief[...,None])
# little pictures inside the enamel: bubbles (wash), ripples (rinse), a whirl (spin), warm air (dry)
def add(m,i,k=.5):
    on=1. if i==act else warn if i==2 else 0.;L=np.array(C[i][2],np.float32);col[:]=col*(1-m[...,None]*k*.55)+L*m[...,None]*k*.55*(.45+.55*on);em[:]+=L*m[...,None]*k*on*.8
m=np.zeros((N,N),np.float32)
for _ in range(46):
    a=np.radians(180+rng.uniform(-40,40));q=rng.uniform(.38,.93);R=rng.uniform(.012,.045);d=np.hypot(x-q*np.cos(a),y-q*np.sin(a));m=np.maximum(m,ss(R*.28,0,np.abs(d-R))*.9+ss(R,R*.2,np.hypot(x-q*np.cos(a)+R*.35,y-q*np.sin(a)-R*.35)/.45)*.6*(d<R))
add(m*((np.abs((th-180+180)%360-180)<44)),0)
d=np.hypot(x,(y-.30)*1.0);m=(np.sin(d*62)*.5+.5)**5*ss(44,30,np.abs(th-90));add(m,1,.42)
s=np.sin(np.radians(th)*7+np.log(np.maximum(r,.05))*15)*.5+.5;m=s**4*ss(44,32,np.abs(th));add(m,2,.62)
s=np.sin((x*1.0+.045*np.sin(y*22))*44)*.5+.5;m=s**6*ss(44,30,np.abs(th+90));add(m,3,.42)
edge=ss(.985,.93,r)[...,None]*.35+.65;col*=edge;em*=edge
S=lambda n,a:cv2.imwrite(O+n,(np.clip(a[...,::-1] if a.ndim==3 else a,0,1)*255+.5).astype(np.uint8))
n=sys.argv[3] if len(sys.argv)>3 else 'face';S(n+'_c.png',col);S(n+'_e.png',em*.5);S(n+'_b.png',relief)
