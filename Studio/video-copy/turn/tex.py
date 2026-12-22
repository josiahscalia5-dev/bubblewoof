# tex.py : complete, flat pictures of every part of him (light taken out), and his shape, for the renderer
from bake import *
import json
PX=TH/384;RNG=4.5                                                       # stored detail = (d/RNG)**.5
def pull(c,w,levels=9):
    """fill what is missing from what is near"""
    cs=[c*w[...,None]];ws=[w]
    for i in range(levels):
        if min(cs[-1].shape[:2])<4: break
        cs.append(cv2.resize(cs[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));ws.append(cv2.resize(ws[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    o=cs[-1]/np.maximum(ws[-1],1e-6)[...,None]
    for a,b in zip(cs[-2::-1],ws[-2::-1]):
        o=cv2.resize(o,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_LINEAR);k=np.clip(b*4,0,1)[...,None];o=o*(1-k)+a/np.maximum(b,1e-6)[...,None]*k
    return o
def at(d,w,phi,dv=0):
    """the flat picture read at other angles (degrees), same height"""
    y=np.repeat(np.arange(TH,dtype=np.float32)[:,None],TW,1)+dv;x=((phi+180)/360*(TW-1)).astype(np.float32)*np.ones((TH,1),np.float32)
    return cv2.remap(d,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.remap(w,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
PHI=np.linspace(-180,180,TW,dtype=np.float32)[None]
def tufts(ln,wd,gap,jit,low,high,seed,lean=.35):
    """fur, tuft by tuft, the upper ones lying over the lower ones: 1 = middle light"""
    rng=np.random.default_rng(seed);sx,sy=TW/754.,TH/384.;pad=60;o=np.full((TH+2*pad,TW+2*pad),low,np.float32);n=48;s,c=np.meshgrid(np.linspace(0,1,n),np.linspace(-1,1,n),indexing='ij')
    prof=np.sin(np.pi*np.clip(s,0,1)**.62)**.85;al=np.clip((prof-np.abs(c))*7,0,1);sh=(low+(high-low)*ss(.0,.75,s))*(1-.30*np.clip(np.abs(c)/np.maximum(prof,.05),0,1)**2.2)
    H,W_=o.shape;y=-ln
    while y<384+ln:
        m=int(754/(wd*.80));xs=(np.arange(m)+rng.random(m)*.9)/m*754
        for x in rng.permutation(xs):
            L=ln*(1+jit*rng.normal());w=wd*(1+jit*rng.normal())/2;a=lean*rng.normal();yr=y+gap*rng.random()+L                     # root above, tip below
            ux=np.array([np.sin(a),-np.cos(a)]);vx=np.array([np.cos(a),np.sin(a)]);C=lambda S,Q:(np.array([x,yr])+ux*S*L+vx*Q*w)*np.array([sx,sy])+pad
            p0,p1,p2=C(0,-1),C(1,-1),C(0,1);M=cv2.getAffineTransform(np.float32([[0,0],[0,n-1],[n-1,0]]),np.float32([p0,p1,p2]))
            q=np.array([p0,p1,p2,C(1,1)]);x0,y0=np.floor(q.min(0)-3).astype(int);x1,y1=np.ceil(q.max(0)+3).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W_),min(y1,H)
            if x1-x0<2 or y1-y0<2: continue
            M[:,2]-=[x0,y0];A=cv2.warpAffine(al.astype(np.float32),M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);V=cv2.warpAffine((sh*(1+.10*rng.normal())).astype(np.float32),M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            r=o[y0:y1,x0:x1];S=cv2.GaussianBlur(A,(0,0),1.6);r*=1-.30*np.roll(S,-2,0);r[:]=r*(1-A)+V*A
        y+=gap
    o[:,pad:2*pad]=o[:,pad:2*pad]*np.linspace(0,1,pad)+o[:,TW+pad:]*np.linspace(1,0,pad) if False else o[:,pad:2*pad];r=o[pad:-pad,pad:-pad]
    k=np.linspace(0,1,80)[None];r[:,:80]=r[:,:80]*k+r[:,-80:][:,::-1]*(1-k);return r/np.median(r)
def over(d,w,d2,w2): return d*w[...,None]+d2*(w2*(1-w))[...,None],w+w2*(1-w)
def tile(d,w,lo,hi,side):
    """the angles lo..hi of one side, folded back and forth over all angles"""
    a=np.abs(PHI) if side==0 else PHI*side;L=hi-lo;t=np.mod(a-lo,2*L);t=np.where(t>L,2*L-t,t)+lo
    p=np.sign(PHI)*t if side==0 else t*side;return at(d,w,p)
if __name__=='__main__':
    zA,zB=zbuf('A',CA,False),zbuf('B',CB,True);bare=['body','arm_l','arm_r','foot_l','foot_r'];zA0=zbuf('A',CA,False,bare);raw={n:(take(n,'A',CA,False,A_,MA,zA0 if n=='body' else zA),take(n,'B',CB,True,B_,MB,zB)) for n in NAMES}
    L={k:cv2.resize(cv2.imread(f'tex/look_{k}.png').astype(np.float32)/255,(G,G),interpolation=cv2.INTER_AREA) for k in('bodyA','bodyB','hatA','hatB')}
    out={};meta={}
    def gold(c): return ss(.02,.14,c[...,1]-c[...,0])*ss(.45,.7,c[...,2])
    # the two buttons on his hat: where they sit, which way they face, and their own picture
    def button(pose,c,back,img,cx,cy,rad,face=None):
        best=None
        for n in(('brim',) if face else ('brim','crown')):
            P=flat(mesh(n,pose));N=flat(normals(mesh(n,pose)));q=project(P,c,back);cam=np.array([0,c['h'],-c['d'] if back else c['d']]);f=((cam-P)*N).sum(-1)
            e=np.hypot(q[...,0]-cx,q[...,1]-cy)+np.where(f>0,0,1e4)+q[...,2]*.02;i=np.unravel_index(e.argmin(),e.shape)
            if best is None or e[i]<best[0]: best=(e[i],P[i],N[i])
        _,p,n=best;n=unit(face if face else n);ax=frame(n);p=p+n*3.;s=np.linspace(-1,1,160);u,v=np.meshgrid(s,-s);X=p+rad*(u[...,None]*ax[0]+v[...,None]*ax[1])
        q=project(X,c,back);t=cv2.remap(img,(q[...,0]*K-.5).astype(np.float32),(q[...,1]*K-.5).astype(np.float32),cv2.INTER_CUBIC).clip(0,1);return dict(c=p.tolist(),x=ax[0].tolist(),y=ax[1].tolist(),n=n.tolist(),r=rad),t
    bA,tA=button('A',CA,False,A_,312.5,385,21.,(.42,.40,.81));bB,tB=button('B',CB,True,B_,296.5,503.5,19.5)
    meta['btnA'],meta['btnB']=bA,bB
    cv2.imwrite('tex/btnA.png',(tA*255).astype(np.uint8));cv2.imwrite('tex/btnB.png',(tB*255).astype(np.uint8))
    def shift(d,w,by): return at(d,w,(PHI+by+180)%360-180)
    def neutral(c,w,amt=.02): return pull((c*w[...,None]+amt)/(w+amt)[...,None],np.minimum(w+amt,1))
    yy=np.arange(TH)[:,None]/TH
    def fold(c,w,sel):
        l=(c.mean(-1)*w)[:,sel].sum(1)/np.maximum(w[:,sel].sum(1),1);l=cv2.GaussianBlur(l[:,None].astype(np.float32),(1,0),0,sigmaX=1,sigmaY=3)[:,0] if False else np.convolve(l,np.ones(int(9*PX))/int(9*PX),'same');d=l-np.convolve(l,np.ones(int(61*PX))/int(61*PX),'same');r=slice(int(.35*TH),int(.72*TH));return r.start+int(d[r].argmax())
    fa,fb=fold(raw['brim'][0][0],raw['brim'][0][1],(PHI[0]>-46)&(PHI[0]<20)),fold(raw['brim'][1][0],raw['brim'][1][1],(np.abs(PHI[0])>150));FOLD=dict(brim=float(fa-fb),crown=0.);print('cuff edge rows',fa/TH,fb/TH)
    # where his feet, arms and trail are on the ride's picture: not his back
    fm=np.zeros((848,480),np.float32)
    for sx in(-1,1): cv2.ellipse(fm,(int(240+sx*75),607),(38,42),sx*-22,0,360,1.,-1)
    fm=cv2.GaussianBlur(fm,(0,0),2)
    for n in ('body','brim','crown'):
        (ca,wa,na,qa,fa),(cb,wb,nb,qb,fb)=raw[n];hat=n!='body';LA_,LB_=(L['hatA'],L['hatB']) if hat else (L['bodyA'],L['bodyB'])
        da=((ca+.02)/(look(LA_,na)+.02)).clip(0,RNG);db=((cb+.02)/(look(LB_,nb)+.02)).clip(0,RNG);ap=np.abs(PHI)
        if hat:
            for d,c,w in((da,ca,wa),(db,cb,wb)):
                g=cv2.dilate((gold(c)*(w>.02)).astype(np.float32),np.ones((int(13*PX)|1,13)));w*=1-ss(.05,.4,cv2.GaussianBlur(g,(0,0),3))
                w*=ss(.02,.12,c[...,0]-c[...,1])                                     # only purple yarn
            wa=ss(.03,.16,wa);wb=ss(.03,.16,wb);wa*=1-ss(70,80,ap);wb*=ss(133,141,ap);by=48
        else:
            p=cv2.GaussianBlur(np.minimum(ca[...,0]-ca[...,1]-.12,ca[...,0]-ca[...,2]+.10),(0,0),1.5);wa*=1-ss(-.02,.05,p)*(yy>.45);wa*=1-ss(52,70,ap)
            f=cv2.remap(fm,(qb[...,0]-.5).astype(np.float32),(qb[...,1]-.5).astype(np.float32),cv2.INTER_LINEAR);wb*=1-ss(.02,.2,f);wb*=ss(128,142,ap);wb*=ss(.05,.16,cb[...,2]-cb[...,0])*ss(.36,.42,yy);by=68
        if hat:                                                                       # yarn: carry each rib on up and down, and repeat his own front ribs where the picture shows none
            def hold(d,w):
                ok=w>.6;i=np.arange(TH)[:,None]*np.ones((1,TW),int);lo=np.where(ok.any(0),ok.argmax(0),TH//2);hi=np.where(ok.any(0),TH-1-ok[::-1].argmax(0),TH//2);m6=int(6*PX);j=np.clip(i,lo+m6,np.maximum(hi-m6,lo+m6))
                e=np.take_along_axis(d,j[...,None].repeat(3,2),0);w2=np.take_along_axis(w,j,0);e=np.where((w>.98)[...,None],d,e);return e,w2
            ea,va=hold(da,wa);lo_,hi_=(-46,20) if n=='brim' else (-40,14);src=lo_+np.mod(PHI-lo_,hi_-lo_);dv=(FOLD[n]*ss(60,125,ap)).astype(np.float32);ta,_=at(ea,va,src,dv);t2,_=at(ea,va,src+(hi_-lo_)*np.where(src<lo_+6,1,0),dv);k2=ss(lo_,lo_+6,src)[...,None];ta=ta*k2+t2*(1-k2)
            da=da*wa[...,None]+ta*(1-wa)[...,None];wa=1-ss(118,140,ap)*np.ones_like(wa)
            eb,vb=hold(db,wb);db=eb;wb=np.where(ap>134,np.maximum(wb,(vb>.6)*1.),wb)
        if not hat:                                                                   # low on his back the rainbow hides the fur: the fur above it goes on
            pass
        if hat:                                                                       # yarn: carry each rib on up and down, and repeat his own front ribs where the picture shows none
            def hold(d,w):
                ok=w>.6;i=np.arange(TH)[:,None]*np.ones((1,TW),int);lo=np.where(ok.any(0),ok.argmax(0),TH//2);hi=np.where(ok.any(0),TH-1-ok[::-1].argmax(0),TH//2);m6=int(6*PX);j=np.clip(i,lo+m6,np.maximum(hi-m6,lo+m6))
                e=np.take_along_axis(d,j[...,None].repeat(3,2),0);w2=np.take_along_axis(w,j,0);e=np.where((w>.98)[...,None],d,e);return e,w2
            ea,va=hold(da,wa);lo_,hi_=(-46,20) if n=='brim' else (-40,14);src=lo_+np.mod(PHI-lo_,hi_-lo_);dv=(FOLD[n]*ss(60,125,ap)).astype(np.float32);ta,_=at(ea,va,src,dv);t2,_=at(ea,va,src+(hi_-lo_)*np.where(src<lo_+6,1,0),dv);k2=ss(lo_,lo_+6,src)[...,None];ta=ta*k2+t2*(1-k2)
            da=da*wa[...,None]+ta*(1-wa)[...,None];wa=1-ss(118,140,ap)*np.ones_like(wa)
            eb,vb=hold(db,wb);db=eb;wb=np.where(ap>134,np.maximum(wb,(vb>.6)*1.),wb)
        if not hat:                                                                   # low on his back the rainbow hides the fur: the fur above it goes on
            def rows(d,lo,hi,x):                                                      # rows lo..hi repeated downwards, joined softly
                i=np.arange(TH)/TH;L=hi-lo;k=np.ceil(np.maximum(lo-i,0)/L);j=i+k*L;q=ss(lo,lo+x,j)*(k>0)+(k==0);j2=np.clip(j+L,0,.999);g=lambda v:d[np.clip((v*TH).round().astype(int),0,TH-1)]
                sh=q.reshape((-1,)+(1,)*(d.ndim-1));return g(j)*sh+g(j2)*(1-sh)
        if hat:                                                                       # yarn: carry each rib on up and down, and repeat his own front ribs where the picture shows none
            def hold(d,w):
                ok=w>.6;i=np.arange(TH)[:,None]*np.ones((1,TW),int);lo=np.where(ok.any(0),ok.argmax(0),TH//2);hi=np.where(ok.any(0),TH-1-ok[::-1].argmax(0),TH//2);m6=int(6*PX);j=np.clip(i,lo+m6,np.maximum(hi-m6,lo+m6))
                e=np.take_along_axis(d,j[...,None].repeat(3,2),0);w2=np.take_along_axis(w,j,0);e=np.where((w>.98)[...,None],d,e);return e,w2
            ea,va=hold(da,wa);lo_,hi_=(-46,20) if n=='brim' else (-40,14);src=lo_+np.mod(PHI-lo_,hi_-lo_);dv=(FOLD[n]*ss(60,125,ap)).astype(np.float32);ta,_=at(ea,va,src,dv);t2,_=at(ea,va,src+(hi_-lo_)*np.where(src<lo_+6,1,0),dv);k2=ss(lo_,lo_+6,src)[...,None];ta=ta*k2+t2*(1-k2)
            da=da*wa[...,None]+ta*(1-wa)[...,None];wa=1-ss(118,140,ap)*np.ones_like(wa)
            eb,vb=hold(db,wb);db=eb;wb=np.where(ap>134,np.maximum(wb,(vb>.6)*1.),wb)
        if not hat:                                                                   # low on his back the rainbow hides the fur: the fur above it goes on
            i=np.arange(TH);j=np.where(i<.44*TH,(.88*TH-i),i).astype(int);j=np.where(j>.60*TH,(1.20*TH-j),j).astype(int).clip(0,TH-1);lowk=(1-ss(.40,.46,yy))[...,None];db=db*(1-lowk)+db[j]*lowk;wb=wb*(1-lowk[...,0])+wb[j]*lowk[...,0]
        if hat:
            db=neutral(db,wb,.004)*(1-wb[...,None])+db*wb[...,None]
            full=cv2.GaussianBlur(wb,(0,0),4);r,wr=shift(db,full,by);l,wl=shift(db,full,-by);k=ss(-25,25,PHI);fill=r*k[...,None]+l*(1-k)[...,None];wB=np.maximum(wb,ss(135,150,ap))
        else:                                                                         # his fur: the clean middle of his back, again and again all the way round
            m_=cv2.GaussianBlur((da*wa[...,None]).astype(np.float32),(0,0),45)/np.maximum(cv2.GaussianBlur(wa.astype(np.float32),(0,0),45),1e-3)[...,None];k_=ss(36,60,ap)[...,None];da=(da/np.maximum(m_,.2)**k_).astype(np.float32)
            v=cv2.GaussianBlur(tufts(42,12.5,10,.20,.66,1.14,5,.30),(0,0),1.3);bold=np.dstack([v**1.15,v**1.30,v**.62]).astype(np.float32);v=tufts(27,6.5,7,.22,.80,1.10,9,.30);soft=np.dstack([v**1.1,v**1.2,v**.5]).astype(np.float32);soft/=soft.mean((0,1))*.97
            wb=wb*ss(.475,.54,yy);bold=bold*(1-wb[...,None])+db*wb[...,None]
            # up under the hat his forehead goes on, in the shade
            ok=wa>.6;top=np.where(ok.any(0),TH-1-ok[::-1].argmax(0),0).astype(np.float32);good=top>0;top=np.interp(np.arange(TW),np.arange(TW)[good],top[good]).astype(np.float32);top=cv2.GaussianBlur(top[None],(0,0),5)[0]-1.5*PX
            i=np.arange(TH)[:,None]*np.ones((1,TW));k=(ss(-4*PX,3*PX,i-top)*(1-ss(54,66,ap)))[...,None];shade=(1-.30*ss(0,24*PX,i-top))[...,None];up_=soft
            o=[];da=np.where((ap>37)[...,None],np.maximum(da,.62),da)
            for f in(soft,bold): D=f*(1-wa[...,None])+da*wa[...,None];D=D*(1-k)+up_*shade*k;o.append(D.clip(0,RNG))
            for q,D in zip('AB',o): cv2.imwrite(f'tex/{n}_{q}.png',(np.sqrt(D/RNG)*255+.5).astype(np.uint8))
            out[n]=o[1];cv2.imwrite('fur.jpg',(np.vstack(o)*.4*255).clip(0,255).astype(np.uint8),[1,88]);continue
        D=fill*(1-wB[...,None])+db*wB[...,None];D=D*(1-wa[...,None])+da*wa[...,None]
        out[n]=D.clip(0,RNG);cv2.imwrite(f'tex/{n}.png',(np.sqrt(out[n]/RNG)*255+.5).astype(np.uint8))
    for n in ('arm_l','arm_r'):
        (ca,wa,na,qa,fa),(cb,wb,nb,qb,fb)=raw[n];o=[]
        for c,w,q,M in((ca,wa,na,L['bodyA']),(cb,wb,nb,L['bodyB'])):
            w=w*ss(.10,.2,c[...,2]-c[...,1])*ss(-.02,.1,c[...,2]-c[...,0]);w=cv2.erode(w.astype(np.float32),np.ones((7,7)));d=((c+.02)/(look(M,q)+.02)).clip(.3,2.2);d=(d.mean(-1,keepdims=True).clip(.75,1.3)*np.ones(3)).astype(np.float32);o.append((neutral(d,w,.01)*(1-w[...,None])+d*w[...,None],w))
        (a,wa),(b,wb)=o;D=a*(1-wb[...,None])+b*wb[...,None];E=b*(1-wa[...,None])+a*wa[...,None]
        for k,q in(('A',E),('B',D)): cv2.imwrite(f'tex/{n}_{k}.png',(np.sqrt(q.clip(0,RNG)/RNG)*255+.5).astype(np.uint8))
        out[n]=np.hstack([E,D])
    x=[(raw['body'][i][0]*(raw['body'][i][1][...,None]>.02)) for i in(0,1)]+[(out['body']*.4).clip(0,1),(out['brim']*.4).clip(0,1)]
    cv2.imwrite('body_raw.jpg',(np.vstack(x)*255).astype(np.uint8),[1,88])
    # soles, seen straight on
    for n in('foot_l','foot_r'):
        r=[]
        for p,c,bk,img in(('A',CA,False,A_),('B',CB,True,B_)):
            l=limb(n,p);ax=frame(l['n'],l.get('up',(0,1,0)));s=np.linspace(-1,1,256);u,v=np.meshgrid(s,-s);rr=u*u+v*v;z=np.sqrt((1-rr).clip(0));sc=np.where(rr>1,1/np.sqrt(np.maximum(rr,1e-6)),1)
            X=np.array(l['c'],float)+(u*sc)[...,None]*l['r'][0]*ax[0]+(v*sc)[...,None]*l['r'][1]*ax[1]+z[...,None]*l['r'][2]*ax[2]
            q=project(X,c,bk);t=cv2.remap(img,(q[...,0]*K-.5).astype(np.float32),(q[...,1]*K-.5).astype(np.float32),cv2.INTER_CUBIC).clip(0,1);r.append(t)
            if p=='A': k=ss(-.9,.9,v)[...,None].astype(np.float32);t=np.array([.80,.81,.76],np.float32)*(1-k)+np.array([.77,.775,.86],np.float32)*k;r[-1]=t      # the owner's first picture shows them plain white
            if p=='B': w=1-ss(-.03,.03,cv2.GaussianBlur(t[...,0]-t[...,2],(0,0),2));w=(w*(rr<.72)*ss(.45,.6,t.max(-1))).astype(np.float32);av=np.array([.92,.86,.93],np.float32);t2=pull(t*w[...,None]/np.maximum(w,1e-4)[...,None],w);t=t*w[...,None]+(1-w)[...,None]*np.where(np.minimum(t2[...,1],1)[...,None]>.7,t2,av);t=t.clip(0,1);r[-1]=t
            cv2.imwrite(f'tex/{n}_{p}.png',(t*255+.5).clip(0,255).astype(np.uint8))
        out[n]=np.hstack(r)
    # pompom look: his real pompom pictures, softened, as light on a ball; and where its strands point
    for p,c,bk,img,mm in(('A',CA,False,A_,MA),('B',CB,True,B_,MB)):
        q=project(np.array(POM[p]['c'],float),c,bk);r=POM[p]['r']*F/q[2];s=np.linspace(-1,1,96);u,v=np.meshgrid(s,s)
        m1,m2=((q[0]+u*r)*K-.5).astype(np.float32),((q[1]+v*r)*K-.5).astype(np.float32);t=cv2.remap(img,m1,m2,cv2.INTER_LINEAR);w=cv2.remap(cv2.erode(mm,np.ones((9,9))),m1,m2,cv2.INTER_LINEAR);w=ss(.9,1,w)*(v<.55)
        k=3.5;t=pull(cv2.GaussianBlur(t*w[...,None],(0,0),k)/np.maximum(cv2.GaussianBlur(w,(0,0),k),1e-4)[...,None],(cv2.GaussianBlur(w,(0,0),k)>.05)*w)
        cv2.imwrite(f'tex/pom_{p}.png',(t.clip(0,1)*255+.5).astype(np.uint8))
        s=np.linspace(-1,1,384);u,v=np.meshgrid(s,s);m1,m2=((q[0]+u*r)*K-.5).astype(np.float32),((q[1]+v*r)*K-.5).astype(np.float32);x=cv2.remap(img,m1,m2,cv2.INTER_CUBIC).clip(0,1);w=cv2.remap(cv2.erode(mm,np.ones((7,7))),m1,m2,cv2.INTER_LINEAR);w=ss(.9,1,w)*(v<.5)
        cv2.imwrite(f'tex/pomx_{p}.png',(pull(x*w[...,None]/np.maximum(w,1e-4)[...,None],w.astype(np.float32)).clip(0,1)*255+.5).astype(np.uint8))
    rng=np.random.default_rng(3);n=620;i=np.arange(n)+.5;ph=np.arccos(1-2*i/n);th=np.pi*(1+5**.5)*i;d=np.stack([np.sin(ph)*np.cos(th),np.cos(ph),np.sin(ph)*np.sin(th)],-1)+rng.normal(0,.035,(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True)
    lat=np.linspace(0,np.pi,512);lon=np.linspace(-np.pi,np.pi,1024);la,lo=np.meshgrid(lat,lon,indexing='ij');D3=np.stack([np.sin(la)*np.sin(lo),np.cos(la),np.sin(la)*np.cos(lo)],-1).reshape(-1,3)
    best=np.zeros(len(D3));ix=np.zeros(len(D3),int)
    for a in range(0,len(D3),65536): e=D3[a:a+65536]@d.T;ix[a:a+65536]=e.argmax(1);best[a:a+65536]=e.max(1)
    cell=np.arccos(np.clip(best,-1,1))/np.sqrt(4/n);c=d[ix];off=(D3-c);rnd=rng.random(n)
    cv2.imwrite('tex/strand.png',np.dstack([(off[:,1]/np.sqrt(4/n)*.5+.5).clip(0,1).reshape(512,1024),rnd[ix].reshape(512,1024),(cell/1.3).clip(0,1).reshape(512,1024)]).astype(np.float32)*255)
    f=rng.random((512,512)).astype(np.float32);f=cv2.GaussianBlur(f,(0,0),1.5,borderType=cv2.BORDER_WRAP) if False else np.real(np.fft.ifft2(np.fft.fft2(f)*np.exp(-2*(np.pi**2)*(1.3**2)*(np.fft.fftfreq(512)[:,None]**2*2.2+np.fft.fftfreq(512)[None]**2))))
    r=np.empty(f.size);r[np.argsort(f.reshape(-1))]=np.linspace(0,1,f.size);cv2.imwrite('tex/fur.png',(r.reshape(512,512)*255).astype(np.uint8))
    # shapes
    V=[]
    for n in('body','brim','crown'):
        for p in 'AB': P=PARTS[n](p);V+=[P.astype(np.float32),normals(P).astype(np.float32)]
    np.concatenate([v.reshape(-1) for v in V]).tofile('tex/mesh.f32')
    meta.update(nv=NV,az=AZ,limbs={n:{p:dict(c=limb(n,p)['c'],r=limb(n,p)['r'],n=unit(limb(n,p)['n']).tolist(),up=limb(n,p).get('up',(0,1,0))) for p in 'AB'} for n in NAMES[3:]},pom=POM,CA=CA,CB=CB,F=F,RNG=RNG)
    json.dump(meta,open('tex/meta.json','w'))
    rows=[cv2.resize((out[n]*.4).clip(0,1),(1440,260),interpolation=cv2.INTER_AREA) for n in('body','brim','crown')]
    rows.append(np.hstack([cv2.resize((out[n]*.4).clip(0,1),(720,200),interpolation=cv2.INTER_AREA) for n in('arm_l','arm_r')]))
    rows.append(np.hstack([cv2.resize(out[n],(720,360),interpolation=cv2.INTER_AREA) for n in('foot_l','foot_r')]))
    cv2.imwrite('tex.jpg',(np.vstack(rows)*255).astype(np.uint8),[1,88]);cv2.imwrite('btn.jpg',(np.hstack([tA,tB])*255).astype(np.uint8))
