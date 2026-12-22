# gold.py look out.jpg pictures... | make out.mp4 : the laundry room's file once more, with
#   1. the three big gold buttons as crisp, warm gold ones (the same button as everywhere), in the same place and size as in the owner's video (giants.npy)
#   2. all gold rings in the same strong, warm gold (the ones without lamps were brownish)
#   3. the brown glassy shapes beside him gone (blobs.py, painted by the film painter)
#   4. the big button he hops over is a whole one, also behind him (lie.py); no hard edge between the video and the strips beside it (sidefix.py)
# It works on the finished file (Game/web/art/tube.mp4), so nothing else of the room changes: he, his trail, the water, the numbers and the sound stay.
import sys,os,subprocess,json;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'bw/pylib');sys.path.insert(0,D+'gold');sys.path.insert(0,D+'vace')
import cv2,numpy as np
import sidefix,lie
cv2.setNumThreads(1);SRC=os.environ.get('SRC',D+'gold/tube.first.mp4');PW,PH=1920,1088;BOX=(77,358,283,315)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def smooth_giants():
    g=np.load(D+'gold/giants.npy');o={}
    for i in (0,1,2):
        q=g[g[:,0]==i];f=q[:,1];last={0:122,1:310,2:336}[i];w=np.ones(len(f))
        # nearness 1/r runs evenly; what is left over is smoothed over a few pictures
        for n in range(3):
            c=np.polyfit(f,1/q[:,4],2,w=w*q[:,4]);e=np.abs(np.polyval(c,f)*q[:,4]-1);w=1/(1+(e/.02)**2)
        def sm(v,f0,s=1.6):
            k=np.exp(-(f-f0)**2/2/s/s)*w;A=np.c_[np.ones(len(f)),f-f0];return np.linalg.lstsq(A*k[:,None]**.5,v*k**.5,rcond=None)[0][0]
        for F in range(int(f[0]),last+1):
            r=1/sm(1/q[:,4],F);o[F]=(i,sm(q[:,2],F,4),sm(q[:,3],F),r)
    return o
GI=smooth_giants();ON={0:(84,88),1:(290,293),2:(317,321)}                                # first pictures: it comes in softly over the video's own small one
COIN=cv2.imread(D+'coin/new.png',-1).astype(np.float32)/255
LAMP=np.load(D+'gold/lamp.npy')                    # the lamp ring that crosses the second pair at its beginning
def blob(f,a,x,y,him):
    """brown glassy shapes left and right of him (blobs.py knows where): calm water in the colours round them instead, a little of the streaks stays"""
    import blobs
    for k,(p,q) in blobs.R.items():
        if p<=f<=q:
            m=blobs.mask(k,f)
            if m.max()==0:return a
            full=m.astype(np.float32)/255;w=cv2.remap(cv2.GaussianBlur(full,(0,0),4),(x-.5).astype(np.float32),(y-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);w=np.clip(w*1.5,0,1)*(1-him)
            if w.max()<.02:return a
            kx=a.shape[1]/576.;b=a.astype(np.float32);V=b.max(-1);soft=cv2.GaussianBlur(b,(0,0),1.6*kx);ice=ss(.50,.62,soft.max(-1))*ss(.06,.16,soft[...,0]-soft[...,2]);edge=np.abs(x-240)<30+.583*(y-390)+7;ice=cv2.GaussianBlur((ice*edge).astype(np.float32),(0,0),1.2*kx);inside=1-ss(-14,-6,np.abs(x-240)-(30+.583*(y-390)));dull=soft[...,0]-soft[...,2];e=k=='b' and f<=294 or k=='c' and f>=326;dull=(1-ss(.17,.27,dull))*(1-(ss(.44,.56,-dull) if e else ss(.34,.46,-dull)))*(1-(ss(.86,.95,soft.max(-1)) if e else ss(.68,.80,soft.max(-1))));dull=np.clip(cv2.GaussianBlur(cv2.dilate(dull.astype(np.float32),np.ones((5,5),np.uint8)),(0,0),2.2*kx)*1.5,0,1);w=w*(1-np.maximum(np.clip(ice*1.4,0,1),inside))*dull
            if k=='b' and f<=297:
                g=[np.interp(f,LAMP[:,0],LAMP[:,i]) for i in (1,2,3)];w=w*float(ss(288,295.5,f))*ss(6.5,10,np.abs(np.hypot(x-g[0],y-g[1])-g[2]))*(1-np.clip(cv2.GaussianBlur(cv2.dilate(ss(.74,.84,soft.max(-1)).astype(np.float32),np.ones((9,9),np.uint8)),(0,0),2*kx)*1.3,0,1))
            sea=ss(.16,.30,b[...,0]-b[...,2])*(1-ss(.62,.80,V))*(1-np.clip(w*4,0,1))*(1-np.clip(him*8,0,1));num=0;den=0
            for sg,g in ((7,1.),(16,.05),(40,.002)):
                r=1/4;S=lambda v:cv2.GaussianBlur(cv2.resize(v,None,fx=r,fy=r,interpolation=cv2.INTER_AREA),(0,0),sg*kx*r);num=num+g*S(b*sea[...,None]);den=den+g*S(sea.astype(np.float32))
            L=cv2.resize(num/np.maximum(den,1e-6)[...,None],(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC);d=b-cv2.GaussianBlur(b,(0,0),3*kx);d=d.mean(-1,keepdims=True)*.12
            return b*(1-w[...,None])+(L+d)*w[...,None]
    return a
def wings(f,x,y):
    """where the pale glassy shapes are (not the lamp ring): no gold there"""
    import blobs
    for k,(p,q) in blobs.R.items():
        if p-1<=f<=q+1:
            m=blobs.mask(k,min(max(f,p),q)).astype(np.float32)/255;w=cv2.remap(cv2.GaussianBlur(m,(0,0),3),(x-.5).astype(np.float32),(y-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);w=np.clip(w*1.6,0,1)
            if k=='b' and f<=297:g=[np.interp(f,LAMP[:,0],LAMP[:,i]) for i in (1,2,3)];w=w*ss(6.5,10,np.abs(np.hypot(x-g[0],y-g[1])-g[2]))
            return w
    return np.zeros_like(x,np.float32)
NEAR={100:(101,),160:(159,161),331:(332,),345:(346,)}      # the strip below the video had a hard sandy patch there (the ring under the water): its colour is taken from the pictures next to it, the lines of the water stay
_foot={}
def foot(f,L,M):
    """L: strip below (y 840..1016, 576 wide), M: the video (K 1.5)"""
    if f==196:                                              # one small patch beside the rainbow: blue water
        y,x=np.mgrid[0:L.shape[0],0:576].astype(np.float32);w=(1-ss(.62,1.12,np.hypot((x-253-(y-60)*.25)/62,(y-62)/40)))*(1-ss(286,300,x-(y-40)*.55));w=cv2.GaussianBlur(w.astype(np.float32),(0,0),3)[...,None];C=np.median(L[40:100,150:190].reshape(-1,3),0);return L*(1-w)+(C+(L-cv2.GaussianBlur(L,(0,0),5))*.6)*w,M
    if f not in NEAR:return L,M
    if not _foot:
        z=np.load(D+'gold/foot.npz');_foot.update({k:z[k].astype(np.float32)/255 for k in z.files})
    B=lambda v,q:cv2.GaussianBlur(v,(0,0),q);N=np.mean([_foot[f'l{k}'] for k in NEAR[f]],0);w=ss(4,22,np.arange(L.shape[0],dtype=np.float32))[:,None,None]
    if f in (331,345):                                      # there it begins in the last rows of the video already
        r=slice(1200,1272);n=_foot[f'm{NEAR[f][0]}'];M=M.copy();M[r]+=(B(n,9)-B(M[r],9))*ss(0,30,np.arange(72,dtype=np.float32))[:,None,None];w=np.ones_like(w)
    return L+(B(N,7)-B(L,7))*w,M
def lamps(T):
    """lamps in the strip above the video that came out greenish: warm white. A lamp is one bright spot of a certain size that is less blue than the foam"""
    b,g,r=T[...,0],T[...,1],T[...,2];m=((g>.78)&(r>.50)&(b<g+.05)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(m);w=np.zeros(m.shape,np.float32)
    for i in range(1,n):
        q=l==i;c=T[q].mean(0)
        if 250<st[i,4]<4500 and c[0]<.895 and st[i,2]<95:
            h=cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8));w=np.maximum(w,h.astype(np.float32))
    if not w.any():return T
    w=cv2.GaussianBlur(cv2.dilate(w,np.ones((3,3),np.uint8)),(0,0),1.6)[...,None];v=T.max(-1);t=np.stack([v*.80,v*.955,np.minimum(v*1.04,1)],-1);return T*(1-w)+t*w
# (used only where the button is half hidden or in the flash; otherwise far_list)
FAR=[[(56,336.7,5.5),(60,336.7,6),(64,338,6.8),(70,340,8.6),(76,342.5,10),(83,346.8,12)],[(272,297,7),(274,291,8.5),(276,284,10),(278,280,11),(280,277,12),(282,276,13.2),(284,276.6,14.2),(286,279.5,16),(288,285,17.6),(289,288,18)],
     [(286,217,8),(288,221,9),(290,233,9.5),(291,238,9.8),(293,253,10.5),(295,271,11),(297,288,11.5),(299,303,12),(301,316,12.5),(303,327.5,13.5),(305,334,15),(307,340,16),(309,342.5,16),(311,345,16),(313,352,16),(315,358,16)]]      # the big buttons while they are still far away: picture, middle y, radius (middle x 240.5)
def far(a,x,y,f,free=None):
    """brown small buttons far away: the same bright gold as the near ones, their own light and shade stays"""
    for t in FAR:
        t=np.array(t,float)
        if not t[0,0]-1<=f<=t[-1,0]:continue
        cy=np.interp(f,t[:,0],t[:,1]);r=np.interp(f,t[:,0],t[:,2]);d=np.hypot(x-240.5,y-cy);w=1-ss(r+1,r+4,d)
        if w.max()<=0:continue
        b,g,q=a[...,0],a[...,1],a[...,2];w=w*ss(.07,.20,q-b)*ss(-.01,.05,q-g)*(1-ss(.80,.92,g))
        if free is not None:w=w*free
        w=cv2.GaussianBlur(w.astype(np.float32),(0,0),.7)[...,None];v=np.clip((cv2.GaussianBlur(q,(0,0),.5)-.40)/.55,0,1);P=np.array([[.03,.38,.74],[.05,.54,.90],[.08,.68,.98],[.42,.88,1.]],np.float32);k=np.array([0,.35,.7,1.]);t2=np.stack([np.interp(v,k,P[:,c]) for c in range(3)],-1).astype(np.float32);a=a*(1-w)+t2*w
    return a
def bow(M):
    """0..1: how much of the whole picture is rainbow (143..149, 268..290): then every pastel yellow in it belongs to the rainbow, also at the edges and in the strips"""
    a=cv2.resize(M[:900].astype(np.float32),(144,150),interpolation=cv2.INTER_AREA);h=cv2.cvtColor(a.clip(0,1),cv2.COLOR_BGR2HSV);H,S,V=h[...,0],h[...,1],h[...,2];ok=(S>.17)&(V>.62);return float(ss(.030,.075,min((ok&(H>72)&(H<175)).mean(),(ok&(H>280)&(H<345)).mean())))
def iris(H,S,V,all_=0.):
    """where a real rainbow is (green and pink close together: the rainbow rings, his trail): its yellow and orange are no gold"""
    n=max(1,H.shape[1]//144);q=lambda m:cv2.resize(m.astype(np.float32),(H.shape[1]//n,H.shape[0]//n),interpolation=cv2.INTER_AREA);ok=ss(.10,.20,S)*ss(.55,.70,V)
    g=cv2.GaussianBlur(q(ok*((H>72)&(H<175))),(0,0),6.5);p=cv2.GaussianBlur(q(ok*((H>280)&(H<352))),(0,0),6.5);z=np.maximum(ss(.012,.05,np.minimum(g,p)),all_).astype(np.float32);return cv2.resize(z,(H.shape[1],H.shape[0]),interpolation=cv2.INTER_LINEAR)
def warm(a,keep=None,rb=0.):
    """gold as strong as in the first room: brownish and olive gold becomes warm gold; blue water, pink, purple and white stay. The metal keeps its own light and shade"""
    h=cv2.cvtColor(a.astype(np.float32),cv2.COLOR_BGR2HSV);H,S,V=h[...,0],h[...,1],h[...,2]                    # H 0..360
    w=ss(14,24,H)*(1-ss(56,70,H))*ss(.22,.42,S)*ss(.10,.24,V)
    if keep is not None:w=w*(1-keep)
    w=w*(1-iris(H,S,V,rb)*np.maximum((1-ss(.50,.66,S))*ss(.80,.90,V),ss(47,53,H)))
    w=cv2.GaussianBlur(w,(0,0),.8);shade=V-cv2.GaussianBlur(V,(0,0),5)
    S2=np.clip(S*(1+.15*w)+.03*w,0,1);V2=np.clip(V*(1+.20*w*(1-ss(.70,.98,V)))+.45*w*shade*(1-ss(.85,1,V)),0,1);H2=H-w*np.clip(H-39,0,30)*.70+w*np.clip(38-H,0,12)*.55
    return cv2.cvtColor(np.dstack([H2,S2,V2]).astype(np.float32),cv2.COLOR_HSV2BGR)
PL={}
for q in np.load(D+'gold/plain.npy'):PL.setdefault(int(q[0]),[]).append(q[1:])
RAMP=np.array([[0,.30,.165,.03],[.28,.58,.345,.075],[.55,.86,.56,.145],[.8,.99,.76,.32],[1,1,.92,.62]])           # deep gold .. shine (r g b)
def plain(a,x,y,f,free=1.):
    """the two rings without lamps in the bends were brown and grey: the same shapes, light and shade in real gold"""
    for n,cx,cy,ro,ri in PL.get(f,()):
        rho=np.hypot(x-cx,y-cy);z=2.5+.02*ro;zone=ss(ri-2.2*z,ri-.8*z,rho)*(1-ss(ro+.6*z,ro+2*z,rho))
        if zone.max()<.02:continue
        kx=a.shape[1]/576.;b=cv2.GaussianBlur(a.astype(np.float32),(0,0),(.55+.0045*ro)*kx);q=b[...,2]-b[...,0];V=a.max(-1);L=.11*a[...,0]+.59*a[...,1]+.30*a[...,2];g=b[...,1]-b[...,0]
        S=(V-a.min(-1))/np.maximum(V,.05);foam=ss(.44,.56,L)*(1-ss(.16,.30,S));w=zone*ss(-.24,-.05,q)*ss(-.16,-.03,g)*(1-ss(.66,.80,L))*(1-foam)*free*float(ss(166 if n==0 else 179,172 if n==0 else 186,f));w=cv2.GaussianBlur(w.astype(np.float32),(0,0),.9*kx)
        L=cv2.GaussianBlur(L,(0,0),(1.0+.004*ro)*kx);D_=L-cv2.GaussianBlur(L,(0,0),5*kx);t=np.clip((L-.20)/.36+.6*D_,0,1);r=np.stack([np.interp(t,RAMP[:,0],RAMP[:,k]) for k in (3,2,1)],-1).astype(np.float32);a=a*(1-.92*w[...,None])+r*(.92*w[...,None])
    return a
TP=dict(np.load(D+'gold/thinp.npz'));TF={int(f):i for i,f in enumerate(TP['f'])}
def thin(a,x,y,f,free=1.):
    """the one thin grey ring in the bend: a thin ring of gold like the others, exactly on its own line (thinp.py)"""
    if f not in TF:return a
    i=TF[f];cx,cy,r=TP['c'][i];rho=np.hypot(x-cx,y-cy);k=(np.rad2deg(np.arctan2(y-cy,x-cx))%360)*2;z=np.zeros_like(k,np.float32);look=lambda v:cv2.remap(np.r_[v,v[:2]].astype(np.float32)[None],k.astype(np.float32),z,cv2.INTER_LINEAR)
    old=rho-r-look(TP['off'][i]);d=rho-r-look(TP['line'][i]);t=.013*r+1.15;al=np.exp(-(np.abs(d)/t)**2.6);see=look(ss(.003,.022,TP['con'][i]));mn=a.min(-1);on=free*(1-ss(.66,.82,mn))*float(ss(205.5,210,f)*(1-ss(221.6,223.4,f)));al=al*see*on
    h=2.1*t+.8;gone=(see*on*(1-ss(.75*h,h,np.abs(old)))).astype(np.float32)                                    # the grey line itself: water from both sides of it
    if gone.max()>.02:
        ux,uy=(x-cx)/np.maximum(rho,1),(y-cy)/np.maximum(rho,1);x0,y0,kx,ky=x[0,0],y[0,0],x[0,1]-x[0,0],y[1,0]-y[0,0];side=lambda m:cv2.remap(a.astype(np.float32),((x+ux*(m-old)-x0)/kx).astype(np.float32),((y+uy*(m-old)-y0)/ky).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        v=np.clip(old/h*.5+.5,0,1)[...,None];a=a*(1-gone[...,None])+(side(-h)*(1-v)+side(h)*v)*gone[...,None]
    if al.max()<.02:return a
    lum=look(TP['lum'][i]);u=d/t;up=np.clip(-(y-cy)/r,-1,1);s=np.clip(.52+.22*up-.42*u+1.3*(lum-lum.mean()),0,1);g=np.stack([np.interp(s,RAMP[:,0],RAMP[:,k]) for k in (3,2,1)],-1).astype(np.float32)
    return a*(1-.90*al[...,None])+g*(.90*al[...,None])
def grid(k,x0,y0,w,h):
    y,x=np.mgrid[0:h,0:w].astype(np.float32);return (x+.5)/k[0]+x0,(y+.5)/k[1]+y0
def far_list():
    """the same buttons while they are still far away (farfit.py measured them; they also spin there): f -> [(middle x, middle y, half width, half height, strength)]"""
    o={}
    if not os.path.exists(D+'gold/far.npy'):return o
    A=np.unique(np.load(D+'gold/far.npy').round(4),axis=0)
    for i,(p,q,e) in enumerate(((56,83,58),(277,289,279),(288,310,290))):
        t=A[(A[:,0]==i)&(A[:,1]>=p-2)&(A[:,1]<=q)];x=np.arange(t[0,1],t[-1,1]+1);v=np.stack([np.interp(x,t[:,1],t[:,c]) for c in (2,3,4,5)],1);v=cv2.GaussianBlur(np.pad(v,((4,4),(0,0)),mode='reflect',reflect_type='odd').astype(np.float32),(1,0),sigmaX=.01,sigmaY=1.1)[4:-4]
        for f,(cx,cy,rx,ry) in zip(x,v):
            if f>=p:o.setdefault(int(f),[]).append((float(cx),float(cy),float(rx*1.02+.25),float(ry*1.02+.25),float(ss(p-1,e,f))))
    return o
FL=far_list()
def lay(a,k,x0,y0,f,him):
    if f not in GI and f not in FL:return a
    kx,ky=k;x,y=grid(k,x0,y0,a.shape[1],a.shape[0]);W=list(FL.get(f,[]))
    if f in GI:i,cx,cy,r=GI[f];W.append((cx,cy,r,r,1. if i<2 else float(ss(ON[i][0]-1,ON[i][1],f))))
    for cx,cy,rx,ry,on in W:
        rx,ry=rx*1.035,ry*1.035;n=max(8,int(np.ceil(2*max(rx,ry)*max(k))));c=cv2.resize(COIN,(n,n),interpolation=cv2.INTER_AREA);q=1024/1004.;r=max(rx,ry)
        u=((x-cx)/(rx*q)+1)*n/2-.5;v=((y-cy)/(ry*q)+1)*n/2-.5;p=cv2.remap(np.dstack([c[...,:3]*c[...,3:],c[...,3]]).astype(np.float32),u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        al=p[...,3]*on;sh=cv2.GaussianBlur(al,(0,0),max(.6,r*.05*kx));free=1-him
        a=a*(1-(.16*np.clip(sh-al,0,1)*free)[...,None]);a=a*(1-(al*free)[...,None])+p[...,:3]*(on*free)[...,None]
    return a
def himat(o,x,y):
    a=o[662:1080,1288:1693,1];m=cv2.remap(a,((x-BOX[0])/BOX[2]*405-.5).astype(np.float32),((y-BOX[1])/BOX[3]*418-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype(np.float32)/255
    m=np.clip((m-.035)*1.075,0,1);m[(x<BOX[0]+.6)|(x>BOX[0]+BOX[2]-.6)|(y<BOX[1]+.6)|(y>BOX[1]+BOX[3]-.6)]=0;return m
X1,Y1=grid((1.5,1.5),-48,0,864,1272);X2,Y2=grid((520/576.,646/716.),-48,300,520,646)
XT,YT=grid((1,1),-48,-104,576,112)
STILL=np.load(D+'gold/still.npy')/255*1.1;STILLL=cv2.resize(STILL[135:],(576,100),interpolation=cv2.INTER_AREA)       # rows y 750.. at 1.5, and y 840..940 at 1
def put(o,x,y,a,pad=8):
    h,w=a.shape[:2];x0,y0,x1,y1=max(x-pad,0),max(y-pad,0),min(x+w+pad,PW),min(y+h+pad,PH);b=(a.clip(0,1)*255+.5).astype(np.uint8);o[y0:y1,x0:x1]=cv2.copyMakeBorder(b,y-y0,y1-y-h,x-x0,x1-x-w,cv2.BORDER_REPLICATE)[:y1-y0,:x1-x0]
PASS=dict(np.load(D+'gold/passby.npz')) if os.path.exists(D+'gold/passby.npz') else {}      # passby.py: the big button while it leaves the picture (130..139), rows y 736.. of the video and the strip below
RT=dict(np.load(D+'gold/ringtop.npz')) if os.path.exists(D+'gold/ringtop.npz') else {}
for _f in range(142,150):
    for _k in 'tlr':RT.pop(f'{_k}{_f}',None)      # here the big rainbow fills the ring: the strips as they were go on much better there
# ringtop.npz: ringtop.py, the gold rings while they leave the picture, in the strips above and beside the video
LOWA=np.load(D+'gold/lowA.npy') if os.path.exists(D+'gold/lowA.npy') else None      # low.py: the strip below the video, pictures 125..129
def fix(f,o,low=True):
    s=o.copy();M=cv2.transpose(o[0:864,0:1272]).astype(np.float32)/255;C=o[8:654,1288:1808].astype(np.float32)/255;Tp=o[880:992,600:1176].astype(np.float32)/255;L=o[880:1056,8:584].astype(np.float32)/255
    him=himat(o,X1,Y1);M=blob(f,M,X1,Y1,him);C=blob(f,C,X2,Y2,0*X2)
    pale=wings(f,X1,Y1);pal2=wings(f,X2,Y2)
    rb=bow(M);M=warm(M,np.maximum(him,pale),rb);C=warm(C,pal2,rb);Tp=warm(Tp,None,rb);Tp=Tp if rb>.5 else lamps(Tp);L=warm(L,None,rb);L,M=foot(f,L,M)
    m=1-ss(2,9,np.abs(np.clip(f,24,40)-f)) if not 24<=f<=40 else 1.;M[1125:]-=STILL[:147]*(1-m);L[:100]-=STILLL[:100]*(1-m)      # faint flat lines that stood still in the flowing water (still.py)
    M=thin(M,X1,Y1,f,1-him);C=thin(C,X2,Y2,f);Tp=thin(Tp,XT,YT,f)
    M=far(M,X1,Y1,f,1-him);C=far(C,X2,Y2,f)
    if f in PL:M=plain(M,X1,Y1,f,1-him);C=plain(C,X2,Y2,f);Tp=plain(Tp,XT,YT,f)
    if f in GI:                                             # what is left of the old brown button in the hidden world: water instead
        i,cx,cy,r=GI[f];g=(C[...,2]-C[...,0]);slide=(np.abs(X2-240)<.50*(Y2-320)+3)&(Y2>326 if i==0 else np.hypot(X2-cx,Y2-cy)<1.45*r);old=((g>-.02)&slide&(Y2<cy+1.5*r)&(Y2>cy-(3.2 if i==0 else 1.5)*r)).astype(np.uint8)
        old=cv2.dilate(old,np.ones((7,7),np.uint8));old[np.hypot(X2-cx,Y2-cy)<.90*r]=1
        if old.any():
            q=(C.clip(0,1)*255).astype(np.uint8);q=cv2.inpaint(q,old,7,cv2.INPAINT_TELEA);w=cv2.GaussianBlur(old.astype(np.float32),(0,0),1.5)[...,None];C=C*(1-w)+q.astype(np.float32)/255*w
    M=lay(M,(1.5,1.5),-48,0,f,him);C=lay(C,(520/576.,646/716.),-48,300,f,0*X2)
    if low and LOWA is not None and 125<=f<125+len(LOWA):L=LOWA[f-125].astype(np.float32)/255
    if low and f'l{f}' in PASS:M[1104:1272]=PASS[f'm{f}'].astype(np.float32)/255;L=PASS[f'l{f}'].astype(np.float32)/255
    if f't{f}' in RT:Tp=Tp.copy();Tp[:104]=RT[f't{f}'][:104]/255.;M[:1095,:72]=RT[f'l{f}'][:1095,:72]/255.;M[:1095,792:]=RT[f'r{f}'][:1095,6:]/255.
    M,Tp,L=sidefix.soften(M,Tp=Tp,L=L)                         # no hard edge between the video and the strips beside it (sidefix.py)
    if 123<=f<=133:                                         # the big button he hops over: whole, also behind him (lie.py)
        C,K3=lie.lie(f,M,L,C,o[662:841,1704:1848,1].astype(np.float32)/255);s[662:841,1704:1848]=(K3.clip(0,1)*255+.5).astype(np.uint8)
    put(s,600,880,Tp);put(s,8,880,L)
    m=(M.clip(0,1)*255+.5).astype(np.uint8);s[0:864,0:1272]=cv2.transpose(m);s[0:864,1272:1280]=s[0:864,1271:1272];s[864:872,0:1280]=s[863:864,0:1280]
    put(s,1288,8,C);return s
def frames(a=0,b=361):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=PW*PH*3)
    for f in range(b):
        d=p.stdout.read(PW*PH*3)
        if len(d)<PW*PH*3:break
        if f>=a:yield f,np.frombuffer(d,np.uint8).reshape(PH,PW,3)
def one(q):return fix(*q)
if __name__=='__main__':
    if sys.argv[1]=='foot':
        w=sorted({k for v in NEAR.values() for k in v});q={}
        for f,o in frames(0,max(w)+1):
            if f in w:q[f'l{f}']=o[880:1056,8:584].copy();q[f'm{f}']=cv2.transpose(o[0:864,0:1272])[1200:1272].copy()
        np.savez_compressed(D+'gold/foot.npz',**q);print(w)
    if sys.argv[1]=='look':
        want=[int(v) for v in sys.argv[3:]];R=[]
        for f,o in frames(0,max(want)+1):
            if f in want:
                s=fix(f,o);up=lambda z:cv2.resize(cv2.transpose(z[0:864,0:1272])[380:1010,72:792],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA);cl=lambda z:cv2.resize(z[8:380,1288:1808],(432,309),interpolation=cv2.INTER_AREA);R.append(np.vstack([cv2.resize(cv2.imread(D+f'bw/r2/n/{f:03d}.png')[253:673],(432,378),interpolation=cv2.INTER_AREA),up(o),up(s),cl(s)]))
        cv2.imwrite(sys.argv[2],np.hstack(R),[1,88])
    if sys.argv[1]=='make':
        from multiprocessing import Pool
        out=sys.argv[2];n=int(os.environ.get('PARTS','3'))
        code=['-c:v','libx264','-preset',os.environ.get('PRESET','slow'),'-crf',os.environ.get('CRF','16'),'-profile:v','high','-level','4.0','-g','48','-bf','2','-maxrate','18M','-bufsize','18M','-c:a','copy','-movflags','+faststart']
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{PW}x{PH}','-r','24','-i','-','-i',SRC,'-map','0:v','-map','1:a','-map_metadata','1','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-r','24']+code+[out],stdin=subprocess.PIPE)
        with Pool(n) as P:
            for i,s in enumerate(P.imap(one,frames(),chunksize=1)):
                p.stdin.write(s.tobytes())
                if i%60==0:print(i,flush=True)
        p.stdin.close();print('done',p.wait(),os.path.getsize(out))
