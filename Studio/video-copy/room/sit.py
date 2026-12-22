# sit.py [frames] : in the jump (pictures 229-253) he keeps sitting: his own lower half with both paw pads from picture 227 stays with him,
# also for the cut-out that is used when he is steered. Reads keep/*.jump.png, writes ext/ and mat/
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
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
    def spread(v,m):                                                                # carry the values from the places m into the others, softly
        h,w=m.shape;st=[(v*m[...,None],m)]
        while min(st[-1][1].shape)>6: st.append((cv2.pyrDown(st[-1][0]),cv2.pyrDown(st[-1][1])))
        o=st[-1][0]/(st[-1][1][...,None]+1e-4)
        for v_,m_ in st[-2::-1]: o=cv2.pyrUp(o,dstsize=(m_.shape[1],m_.shape[0]));t=np.minimum(m_*3,1)[...,None];o=o*(1-t)+v_/(m_[...,None]+1e-4)*t
        return o
    for f in todo:
        i=f-SRC;E=old('ext',f);A=on(old('mat',f));sy=float(seat[f][1]);d=Y-sy;xc=X-cx[i];near=np.abs(xc)
        sc=float(np.interp(f,(228,244,250,253),(1,1,.97,.98)));rise=float(np.interp(f,(228,236,246,253),(0,5,5,0)));x=xc/sc;y=d/sc
        up=np.zeros_like(X);out=np.zeros_like(X)
        for q,(fx,fy) in ((-1,(-65.,-20.)),(1,(70.,-24.))):                       # feet a little up and out while he flies
            g=np.exp(-(((x-fx-q*2)/34.)**2+((y-fy+4)/33.)**2)**1.5);up+=g*rise;out+=g*q*rise*.35
        qx=c0+x-out;qy=s0[1]+y+up
        a=samp(A0,qx,qy,K,-MX,-MT,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT);c=samp(F0,qx,qy,K,-MX,-MT,cv2.INTER_CUBIC)
        fur_=ss(.16,.34,c.max(-1)-c.min(-1))[...,None];c=(c*(1+(G[i]-1)*np.array([.45,.45,.6],np.float32)*fur_)).clip(0,1)            # the white soles keep their white
        # where his own upper half ends and the sitting lower half begins: soft across the fur, between arm and paw at the sides
        r=ss(50,64,near);line=SEAM*(1-r)+np.where(xc<0,-46.5-rise*.6,-54.-rise*.6)*r;s_=8*(1-r)+1.4*r;w=ss(line-s_,line+s_,d)*ss(124,112,near)*ss(32,24,d)
        lim={252:-38,253:-27}.get(f);arm=ss(lim+2,lim-2,d)*ss(60,68,near)*A if lim else np.zeros_like(A)
        # behind him: the clean slide in this picture's own light, and his rainbow, which starts right under him
        gone=cv2.GaussianBlur(cv2.dilate(((A>.03)&(d>line-3)).astype(np.float32),E_(28 if f==232 else 19 if f<234 else 14)),(0,0),2.5)
        W=world(f);far=(cv2.dilate((A>.03).astype(np.float32),E_(14))<.5)&(near<150)&(d<60)&(d>-70)&~((near<62)&(d>-10));y0,y1,x0,x1=[int(v) for v in((sy-80+MT)*K,(sy+70+MT)*K,(cx[i]-160+MX)*K,(cx[i]+160+MX)*K)]
        b=np.s_[y0:y1,x0:x1];df=np.zeros_like(E);df[b]=spread(cv2.GaussianBlur(E[b]-W[b],(0,0),2),far[b].astype(np.float32));W=(W+df.clip(-.25,.25)).clip(0,1)
        lo=float(np.interp(f,(247,249,251,252),(9,17,17,11)));under=samp(E,X,sy+np.maximum(d,lo),K,-MX,-MT,cv2.INTER_LINEAR);t=ss(76,56,near)*ss(-24,-8,d);B=W*(1-t[...,None])+under*t[...,None]
        g=(np.maximum(gone*ss(14,8,d),t*ss(lo+5,lo-1,d)*(gone>.02)))[...,None];bg=E*(1-g)+B*g
        low=bg*(1-arm[...,None])+E*arm[...,None];low=low*(1-a[...,None])+c*a[...,None]
        o=E*(1-w[...,None])+low*w[...,None];An=A*(1-w)+w*(a+(1-a)*arm)
        if f>=251:                                                                  # the splash comes up in front of him, his pads stay in sight
            s={251:.45,252:.7,253:.8}[f];fo=ss(.50,.78,E.min(-1))*s*ss(-20,4,d)*np.maximum(ss(48,40,near),ss(-8,6,d))*ss(140,120,near);o=o*(1-fo[...,None])+E*fo[...,None]
        save(f'ext/{f:03d}.png',o)
        g=np.arange(512,dtype=np.float32);gx,gy=np.meshgrid((g+.5)*320/512+HX,(g+.5)*320/512+HY);m=samp(An.astype(np.float32),gx,gy,K,-MX,-MT,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT)
        cv2.imwrite(f'mat/{f:03d}.png',(m.clip(0,1)*255+.5).astype(np.uint8))
