# machine.py : the inside of the washing machine's drum, drawn exactly for the camera of a picture (all lengths in drum radii, all screen lengths in parts of the picture's width)
import numpy as np,cv2
cv2.setNumThreads(3)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
STEEL=dict(wash=dict(d=(58,16,42),m=(150,66,122),l=(242,178,232),w=(105,185,255),h=(32,8,24),g=(120,195,255),f=(140,90,215)),
 rinse=dict(d=(100,52,6),m=(196,138,44),l=(255,242,190),w=(190,245,255),h=(78,36,4),g=(255,252,225),f=(225,190,90)),
 spin=dict(d=(58,20,14),m=(170,92,70),l=(255,225,205),w=(255,235,225),h=(255,250,245),g=(255,252,250),f=(230,150,120)))
def noise1(v,scale,seed):                            # soft one-dimensional noise
    r=np.random.default_rng(seed).random(4096).astype(np.float32);u=v*scale+500;i=np.floor(u).astype(np.int32);t=u-i;t=t*t*(3-2*t);return r[i%4096]*(1-t)+r[(i+1)%4096]*t
def drum(W,H,vx,vy,f,ay,kind,turn=0.,go=0.,N=30,hole=.20,seam=1.25,band=.62,lamps=(),paddles=(1.95,.62),S=2,fog=5.5,light=1.):
    """vx,vy far point (parts of width and height), f focal length, ay height of the drum's middle over the eye, turn = angle, go = way driven, returns picture (0..255), z, angle"""
    c=STEEL[kind];w,h=W*S,H*S;X=(np.arange(w,dtype=np.float32)+.5)/w-vx;Y=vy*H/W-(np.arange(h,dtype=np.float32)+.5)/w
    dx=(X/f)[None,:].repeat(h,0);dy=(Y/f)[:,None].repeat(w,1);q=np.maximum(dx*dx+dy*dy,1e-7);t=(ay*dy+np.sqrt(ay*ay*dy*dy+q*(1-ay*ay)))/q;th=np.arctan2(dy*t-ay,dx*t);z=t+go;u=(th+turn)%(2*np.pi)
    px=f/np.maximum(t,1e-3)**2*w                      # how many small pixels one radius of depth has here
    A=.5+.23*np.cos(2*th+.9)+.16*np.cos(5*th-.6)+.09*np.cos(11*th+2.1);n1=noise1(z,3.1,1);n2=noise1(z,13.,2);n3=noise1(z,47.,3);k=ss(3,14,px/13)*.5;k3=ss(3,14,px/47)*.35
    L=A*(.55+.55*n1)+(n2-.5)*k*.34+(n3-.5)*k3*.25
    s=2*np.pi/N;sz=s*.92;iz=np.round(z/sz);o=(iz%2)*.5;iu=np.round(u/s-o);du=(u/s-o-iu)*s;dv=z-iz*sz;r=np.hypot(du,dv);R=s*hole;aa=np.maximum(1.2/np.maximum(px,1e-3),.003)
    g=(z/seam)%1.;zone=ss(.03,.05,g)*ss(band+.02,band,g);rows=np.floor((iz*sz/seam)%1./band+1e-6)<1;vis=ss(2.2,7,px*sz)*rows*zone     # rows of holes, then a smooth polished belt with fine rings
    belt=1-ss(band-.03,band+.02,g)*0-zone                                                       # far away the holes melt into the steel
    L=L+np.clip(belt,0,1)*(.16*np.cos((g-band)*seam*2*np.pi/.115)*ss(3,9,px*.115)+.06)
    # paddles: three long round ribs that lift the laundry
    P=np.zeros_like(z);Q=np.zeros_like(z);l=1.9
    for a in paddles:
        d=(u-a+np.pi)%(2*np.pi)-np.pi;zz=(z/l)%1.;hw=.155*np.sqrt(np.clip(1-((zz-.5)/.44)**8,0,1));m=ss(hw+.012,hw-.012,np.abs(d))*(hw>.02);P=np.maximum(P,m);Q=np.where(m>.01,d/.155,Q)
    ho=ss(R+aa,R-aa,r)*vis*(1-P);rim=ss(R*1.42+aa,R*1.18,r)*ss(R*.92,R*1.05,r)*vis*(1-P);face=(-du*np.sin(th*0+.8)-dv*.7)/np.maximum(r,1e-4)
    L=L*(1-P)+P*(.50+.55*np.exp(-((Q+.35)/.28)**2)-.42*ss(.25,1.,Q)+.10*(n2-.5))
    sh=np.zeros_like(z)
    for a in paddles:d=(u-a+np.pi)%(2*np.pi)-np.pi;sh=np.maximum(sh,np.exp(-((d-.23)/.075)**2))
    L=L*(1-.45*sh*(1-P))
    zz=(z/seam)%1.;zz=np.minimum(zz,1-zz)*seam;L=L-.45*np.exp(-(zz/.013)**2)*ss(2,6,px*.03)+.34*np.exp(-((zz-.034)/.014)**2)*ss(2,6,px*.03)     # where the drum's sheets meet
    L=np.clip(L,0,1.15)[...,None]*light;D,M_,G=(np.array(c[i],np.float32) for i in 'dml');p=np.where(L<.5,D+(M_-D)*L*2,M_+(G-M_)*(np.clip(L,.5,1.1)-.5)*2)
    p=p+np.clip(rim*(.30+.75*np.clip(face,0,1)),0,1)[...,None]*(np.array(c['w'],np.float32)-p)*.85
    for a,zz0,ww,st in lamps:                         # warm lights that mirror in the steel: angle, place, length, strength
        d=(th-a+np.pi)%(2*np.pi)-np.pi;g=np.exp(-(d/.055)**2-((t-zz0)/ww)**2)*st;g2=np.exp(-(d/.17)**2-((t-zz0)/(ww*1.7))**2)*st*.35;p=p+(np.clip(g+g2,0,1)*(1-ho))[...,None]*(np.array(c['w'],np.float32)*1.0-p*.3)
    H0=np.array(c['h'],np.float32);p=p*(1-ho[...,None])+H0*ho[...,None]
    fo=(1-np.exp(-np.maximum(t-.6,0)/fog))[...,None];p=p*(1-fo)+np.array(c['f'],np.float32)*fo
    f2=lambda v:cv2.resize(v,(W,H),interpolation=cv2.INTER_AREA);return f2(p.clip(0,255)),f2(t),th[S//2::S,S//2::S],f2(ho.astype(np.float32))
if __name__=='__main__':
    import time;t0=time.time();S='/tmp/claude-0/s/248242175845/scratchpad/paint/mach/'
    L=[(a,1.5+.9*i,.32,.9) for i,a in enumerate((1.2,2.5,.35,1.75,2.9))]
    a=drum(540,960,.5,.403,1.,.335,'wash',lamps=L)[0];b=drum(540,960,.5,.375,.9,.05,'rinse',turn=.5)[0];c=drum(540,960,.49,.39,.9,.05,'spin',turn=1.)[0]
    cv2.imwrite(S+'test.jpg',np.hstack([a,b,c]).astype(np.uint8),[1,92]);print('%.0f s'%(time.time()-t0))
