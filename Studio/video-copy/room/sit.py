# sit.py [frames] : in the jump (pictures 229-253) he keeps sitting: his own lower half with both paw pads from picture 227 stays with him,
# also for the cut-out that is used when he is steered. Reads keep/*.jump.png, writes ext/ and mat/
import sys
sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r2")
from rl import *
from geo import gs,med
SRC,SEAM=227,-50.
Y,X=np.mgrid[0:CH,0:CW].astype(np.float32);X=(X+.5)/K-MX;Y=(Y+.5)/K-MT            # video coordinates of the stored picture
def old(d,f): p=f'keep/{d}/{f:03d}.jump.png';return cv2.imread(p if os.path.exists(p) else f'{d}/{f:03d}.png',1 if d=='ext' else 0).astype(np.float32)/255
def on(m): return samp(m,X,Y,512/320.,HX,HY,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT)
def world(f): return samp(cv2.imread(f'cw/{f:03d}.png').astype(np.float32)/255,X,Y,1.,-MX,300,cv2.INTER_CUBIC)
def E_(n): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1))
seat=np.load('seat.npy')
A0=on(old('mat',SRC));E0=old('ext',SRC);W0=world(SRC);s0=seat[SRC]
F0=np.where((A0>.35)[...,None],(E0-(1-A0[...,None])*W0)/np.maximum(A0,.35)[...,None],E0).clip(0,1)
core=(A0>.93).astype(np.float32);b=cv2.GaussianBlur(core,(0,0),2.2);F1=cv2.GaussianBlur(F0*core[...,None],(0,0),2.2)/(b[...,None]+1e-4);k=ss(.75,.97,A0)[...,None]
F0=np.where((b>.02)[...,None],F0*k+F1*(1-k),F0)                                    # no blue water sticks to the edge
def tips(f):                                                                       # middle between his two arms
    m=old('mat',f);r=np.nonzero((m[:int((seat[f][1]+SEAM-4-HY)*1.6)]>.5).any(0))[0];return HX+(r[0]+r[-1]+1)/2/1.6
def fur(f):                                                                        # colour of the fur on his back, low down
    e=old('ext',f);q=(np.abs(X-seat[f][0]-3)<38)&(Y-seat[f][1]>-46)&(Y-seat[f][1]<-20);p=e[q];p=p[(p[:,2]-p[:,1]>.2)&(p[:,2]-p[:,0]>.12)];return np.median(p,0) if len(p)>200 else np.full(3,np.nan)
fs=np.arange(SRC,257);t0=tips(SRC);cx=np.array([tips(f)-t0 for f in fs]);cx=seat[SRC][0]+gs(med(cx,3),1.)
G=np.array([fur(f) for f in fs])/fur(SRC)
for c in range(3): g=G[:,c];g[np.isnan(g)]=np.interp(fs[np.isnan(g)],fs[~np.isnan(g)],g[~np.isnan(g)]);G[:,c]=gs(med(g,3),1.2).clip(.72,1.45)
if __name__=='__main__':
    todo=[int(v) for v in sys.argv[1:]] or list(range(229,254))
    np.set_printoptions(precision=2,suppress=True);print('middle',cx-seat[fs,0]);print('light',G[::3])
    c0=seat[SRC][0]
    for f in todo:
        i=f-SRC;E=old('ext',f);A=on(old('mat',f));W=world(f);sy=float(seat[f][1]);d=Y-sy
        sc=float(np.interp(f,(228,244,250,253),(1,1,.97,.98)));h=72*sc
        rise=float(np.interp(f,(228,236,246,253),(0,6,6,0)));x=(X-cx[i])/sc;y=d/sc
        up=np.zeros_like(X);out=np.zeros_like(X)
        for q,(fx,fy) in ((-1,(-65.,-20.)),(1,(70.,-24.))):                       # feet a little up and out while he flies
            g=np.exp(-(((x-fx-q*2)/34.)**2+((y-fy+4)/33.)**2)**1.5);up+=g*rise;out+=g*q*rise*.35
        qx=c0+x-out;qy=s0[1]+y+up
        a=samp(A0,qx,qy,K,-MX,-MT,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT);c=samp(F0,qx,qy,K,-MX,-MT,cv2.INTER_CUBIC)
        pad=ss(.10,.02,c.max(-1)-c.min(-1))[...,None];c=(c*(G[i]*(1-pad)+(G[i]**.35)*pad)).clip(0,1)   # the white soles keep their white
        feet=np.maximum(ss(1.10,1.0,np.hypot((x+65)/36.,(y+22)/33.)),ss(1.10,1.0,np.hypot((x-70)/36.,(y+26)/33.)))*ss(-60.5,-57.5,y)
        inner=ss(h+3,h-3,np.abs(X-cx[i]));low=np.maximum(ss(SEAM-8,SEAM+8,d)*inner,feet);low=low*ss(118,106,np.abs(X-cx[i]))*ss(30,22,d)
        a=a*low
        lim={252:-38,253:-27}.get(f,-52);hang=ss(lim+2,lim-2,d)*(1-inner) if f<252 else ss(lim+2,lim-2,d)*(1-ss(h-2,h-10,np.abs(X-cx[i])))
        own=A*np.maximum(np.maximum((1-ss(SEAM-8,SEAM+8,d))*inner,hang),ss(SEAM-2,SEAM-8,d))
        An=np.maximum(a+own*(1-a),own).clip(0,1)
        near=np.abs(X-cx[i])
        gone=cv2.GaussianBlur(cv2.dilate((A>.03).astype(np.float32),E_(15)),(0,0),2.5)*ss(SEAM-14,SEAM-4,d)
        keep=np.maximum(ss(4,9,d),ss(-14,-4,d)*ss(47,40,near))                    # his rainbow starts right under him
        bg=E*(1-(gone*(1-keep))[...,None])+W*(gone*(1-keep))[...,None]
        o=np.where((own>0)[...,None],bg*(1-own[...,None])+E*own[...,None],bg)
        o=np.where((d<SEAM-9)[...,None],E,o)
        o=o*(1-a[...,None])+c*a[...,None]
        if f>=251:                                                                  # the splash comes up in front of him, his pads stay in sight
            s={251:.45,252:.7,253:.8}[f];fo=ss(.50,.78,E.min(-1))*s*ss(-20,4,d)*np.maximum(ss(48,40,near),ss(-8,6,d))*ss(140,120,near);o=o*(1-fo[...,None])+E*fo[...,None]
        save(f'ext/{f:03d}.png',o)
        g=np.arange(512,dtype=np.float32);gx,gy=np.meshgrid((g+.5)*320/512+HX,(g+.5)*320/512+HY);m=samp(An.astype(np.float32),gx,gy,K,-MX,-MT,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT)
        cv2.imwrite(f'mat/{f:03d}.png',(m.clip(0,1)*255+.5).astype(np.uint8))
