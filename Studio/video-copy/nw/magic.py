# magic.py: the river without him, the giant soap bubble he flies in, sparkles, drops, small bubbles. Colours and light come from the film's own pictures.
exec(open("door.py").read().split('if __name__')[0])
# ---------- the river without him ----------
def bigmask():
    k=np.interp(np.arange(H),[352,380,430,480,560,640,700,770],[20,62,84,122,166,186,176,120])[:,None]; m=(1-smooth((np.abs(xx-238)-k+14)/34))*smooth((yy-362)/22)*(1-smooth((yy-690)/70)); return m.astype(np.float32)
BIG=bigmask(); GS=8; gh,gw=H//GS,W//GS
def _solver():
    m=cv2.resize(BIG,(gw,gh),interpolation=cv2.INTER_AREA)>.03; idx=-np.ones((gh,gw),int); idx[m]=np.arange(m.sum()); n=m.sum(); A=np.zeros((n,n)); B=np.zeros((n,gh*gw))
    for y,x in np.argwhere(m):
        i=idx[y,x]
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            Y,X=y+dy,x+dx
            if not(0<=Y<gh and 0<=X<gw): continue
            A[i,i]+=1
            if m[Y,X]: A[i,idx[Y,X]]-=1
            else: B[i,Y*gw+X]+=1
    return m,np.linalg.solve(A,B)
_sol=[]
def lowfill(P):
    if not _sol: _sol.extend(_solver())
    m,A=_sol; p=cv2.resize(P,(gw,gh),interpolation=cv2.INTER_AREA); f=p.copy(); f[m]=(A@p.reshape(-1,3).astype(np.float64)); f=cv2.GaussianBlur(f.astype(np.float32),(0,0),.8)*m[...,None]+f*(1-m[...,None]); return cv2.resize(f.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
def tiles(D,vp,y0=706,lo=120,hi=392):
    """the water of the lowest strip again and again further away, each time smaller, as a flat river really looks; all light lines keep running to the heading point"""
    a,b=y0-vp[1],H-3-vp[1]; s=b/a; dy=np.maximum(yy-vp[1],8); u=np.log(dy/a)/np.log(s); th0=(lo-vp[0])/b; TH=(hi-vp[0])/b-th0; th=((xx-vp[0])/dy-th0)/TH; o=0; n=0
    for ou in(0,.5):
        f=(u+ou)%1; d2=a*s**f; wu=1-np.abs(2*f-1)
        for ot in(0,.5): g=(th+ot+.37*ou)%1; w=wu*(1-np.abs(2*g-1)); o=o+grab(D,vp[0]+(th0+TH*g)*d2,vp[1]+d2)*w; n=n+w*w
    return o/np.sqrt(n)
_rb=[]
def rainbow():
    """the river's own colours at his place: the stripes simply go through, in exactly the row of colours the film's river has"""
    if _rb: return _rb[0]
    hs=[]
    for n in range(0,43,3):
        c=(cv2.resize(nocoin(n),(gw,gh),interpolation=cv2.INTER_AREA)/255).astype(np.float32); p=cv2.cvtColor(c,cv2.COLOR_BGR2HSV); h=np.where((p[...,0]>300)|((p[...,0]>215)&(np.arange(gw)[None]<22)),p[...,0]-360,p[...,0]); q=np.dstack([h,c]); q[(p[...,1]<.40)|(p[...,2]<.5)]=np.nan; hs.append(q)
    import warnings; warnings.simplefilter("ignore"); hs=np.stack(hs); ok=(~np.isnan(hs[...,0])).sum(0)>=4; med=np.nanmedian(hs,0)
    row=np.nanmedian(hs[:,88:99].reshape(-1,gw,4),0); good=~np.isnan(row[:,0]); row=np.array([np.interp(np.arange(gw),np.flatnonzero(good),row[good,i]) for i in range(4)]).T; row=cv2.GaussianBlur(row.astype(np.float32),(1,5),0,sigmaY=1.2); hh=np.maximum.accumulate(row[:,0]+np.arange(gw)*1e-3)          # the row of colours from left to right
    pos=np.interp(med[...,0],hh,np.arange(gw)); big=cv2.dilate((cv2.resize(BIG,(gw,gh),interpolation=cv2.INTER_AREA)>.03).astype(np.uint8),np.ones((3,3),np.uint8))>0
    box=np.zeros((gh,gw),bool); box[44:98,4:56]=True; known=ok&~big&box; unk=box&~known; idx=-np.ones((gh,gw),int); idx[unk]=np.arange(unk.sum()); n=unk.sum(); A=np.zeros((n,n)); b=np.zeros(n)
    for y,x in np.argwhere(unk):
        i=idx[y,x]
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            Y,X=y+dy,x+dx
            if not(0<=Y<gh and 0<=X<gw) or not box[Y,X]: continue
            A[i,i]+=1
            if unk[Y,X]: A[i,idx[Y,X]]-=1
            else: b[i]+=pos[Y,X]
    f=np.where(known,pos,0); f[unk]=np.linalg.solve(A,b); f=cv2.GaussianBlur(f.astype(np.float32),(0,0),1.); f=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC); _rb.append(np.dstack([np.interp(f,np.arange(gw),row[:,i]) for i in(1,2,3)]).astype(np.float32)*255); return _rb[0]
def detail(P): L=P.mean(2); return np.clip(L-cv2.GaussianBlur(L,(0,0),16),-60,110)
def nohim(P,vp,gain=.8,low=None,D=None):
    """picture P with the river going on where he sat. low = its calm colours there, D = the fine light lines to use"""
    F=(lowfill(P) if low is None else low)+gain*tiles(detail(P) if D is None else D,vp)[...,None]; return lerp(P,F,BIG[...,None]).astype(np.float32)
# ---------- the giant soap bubble ----------
def noise(x,y,t): return (np.sin(x*2.1+t*1.3+1.7*np.sin(y*1.6-t*.7))+np.sin(y*2.7-t*1.1+1.3*np.sin(x*1.9+t*.5))+np.sin((x+y)*1.7+t*.9))/3
def screen(P,A): return 255-(255-P)*(255-np.clip(A,0,255))/255
def bubble(bg,cx,cy,R,him=None,t=0.,wob=.02,water=None,alpha=1.,env=None):
    """bg with a soap bubble (centre, radius) and, inside it, him. him = (colour already multiplied, cover) as big as the picture"""
    pad=int(R*1.35)+6; x0,x1,y0,y1=max(0,int(cx-pad)),min(W,int(cx+pad)+1),max(0,int(cy-pad)),min(H,int(cy+pad)+1)
    if x1-x0<4 or y1-y0<4: return bg
    X,Y=xx[y0:y1,x0:x1]-cx,yy[y0:y1,x0:x1]-cy; ph=np.arctan2(Y,X); Rp=R*(1+wob*np.cos(2*(ph-t*2.2))+.6*wob*np.cos(3*ph+t*3.1)); r=np.hypot(X,Y)/Rp; u,v=X/Rp,Y/Rp
    cov=np.clip((1-r)*R+.5,0,1)
    if water is not None: cov=cov*(1-smooth((yy[y0:y1,x0:x1]-water)/26))
    cov=cov*alpha; nz=np.sqrt(np.clip(1-r*r,0,1)); B=bg[y0:y1,x0:x1]
    k=1+.16*np.clip((r-.62)/.38,0,1)**2; lens=grab(bg,cx+X*k,cy+Y*k)                                                   # the world bends a little at the rim
    o=lens
    if him is not None: a=him[y0:y1,x0:x1,3:]/255; o=o*(1-a)+him[y0:y1,x0:x1,:3]
    e=cv2.GaussianBlur(bg if env is None else env,(0,0),7); rx,ry=2*nz*u,2*nz*v
    E1=grab(e,W/2-rx*W*.46,H*.40+ry*H*.34); E2=grab(e,W/2+rx*W*.40,H*.46-ry*H*.36)                                           # mirror pictures: front skin upright, back skin upside down
    d=1.35+.62*v+.34*noise(u*2.2,v*2.2,t*1.5); ph3=2*np.pi*d[...,None]*np.array([1.62,1.30,1.05],np.float32)*(.55+.45*nz[...,None]); film3=(.5+.5*np.cos(ph3))*255      # colours of a thin soap film (blue, green, red)
    film3=lerp(film3,np.full_like(film3,255),.12); F=(.06+.24*r**2+.44*np.clip((r-.66)/.34,0,1)**2)[...,None]
    o=o*(1-.10*np.clip((r-.5)/.5,0,1)[...,None]); o=screen(o,(E1*.55+E2*.35)*F*1.15); o=screen(o,film3*F*.92)
    rim=np.exp(-((1-r)*R/ (1.6+R*.010))**2*.9)+.42*np.exp(-np.abs(1-r)*R/(2.5+R*.045)); ang=ph[...,None]*1.5+np.array([0,2.1,4.2],np.float32)+t*1.2; rc=255*(.80+.20*np.cos(ang)); o=screen(o,rc*np.clip(rim,0,1)[...,None]*.92)
    def patch(a0,a1,r0,r1,s,soft=.05): da=np.abs((ph-(a0+a1)/2+np.pi)%(2*np.pi)-np.pi); return s*(1-smooth((da-(a1-a0)/2)/.10))*smooth((r-r0)/soft)*(1-smooth((r-r1+soft)/soft))
    rad=np.radians; hi=patch(rad(-152),rad(-112),.70,.86,.80)+patch(rad(-104),rad(-96),.74,.84,.55)+patch(rad(28),rad(56),.76,.86,.42)+.95*np.exp(-(((u+.36)/.055)**2+((v+.42)/.04)**2))+.5*np.exp(-(((u-.45)/.03)**2+((v-.50)/.03)**2))
    o=screen(o,255*np.clip(hi,0,1)[...,None]); out=bg.copy(); out[y0:y1,x0:x1]=lerp(B,o,cov[...,None]); return out
def place(C,cx,cy,s,deg=0.,mid=(238.,519.)):
    """his cut-out (colour ready multiplied + cover) at another place, smaller or larger, turned"""
    a=np.radians(deg); ca,sa=np.cos(a)/s,np.sin(a)/s; dx,dy=xx-cx,yy-cy; f=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR; src=C if s>.6 else cv2.GaussianBlur(C,(0,0),.42/s-.3); return cv2.remap(src,(mid[0]+dx*ca+dy*sa).astype(np.float32),(mid[1]-dx*sa+dy*ca).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
over=lambda P,C:P*(1-C[...,3:]/255)+C[...,:3]
pre=lambda C:np.dstack([C[...,:3]*C[...,3:]/255,C[...,3]])
def crisp(C):
    """cut-out (colour + cover) with a cleaner edge: a hair smaller, and the edge takes the colour from inside"""
    a=C[...,3]/255; in_=np.clip((cv2.GaussianBlur(a,(0,0),1.3)-.62)/.30,0,1); core=np.clip((cv2.GaussianBlur(a,(0,0),2.0)-.80)/.15,0,1)[...,None]; b=cv2.GaussianBlur(C[...,:3]*core,(0,0),2.6)/np.maximum(cv2.GaussianBlur(core,(0,0),2.6)[...,None],1e-3); col=lerp(np.where(cv2.GaussianBlur(core,(0,0),2.6)[...,None]>.02,b,C[...,:3]),C[...,:3],core); return np.dstack([col,in_*255])
