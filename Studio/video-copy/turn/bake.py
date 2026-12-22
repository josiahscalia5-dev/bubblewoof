# bake.py : his fur, face, hat, button and paws, taken from the owner's two pictures and laid out flat (angle round him x height)
from model import *
K=2.25;TW,TH=1440,768
A_=cv2.imread('up/152.png').astype(np.float32)/255;B_=cv2.imread(S+'/r2/up/000.png').astype(np.float32)/255
def full(m,x0,y0,q):
    o=np.zeros((1908,1080),np.float32);n=round(q*K);a,b=round(y0*K),round(x0*K);r=cv2.resize(m,(n,n),interpolation=cv2.INTER_AREA);o[a:a+n,b:b+n]=r[:1908-a,:1080-b];return o
MA=full(cv2.imread('S_matte.png',0).astype(np.float32)/255,36,262,410);MB=full(cv2.imread(S+'/r2/mat/000.png',0).astype(np.float32)/255,80,350,320)
np.savez('mattes.npz',A=MA,B=MB)
NAMES=['body','brim','crown','arm_l','arm_r','foot_l','foot_r']
mesh=lambda n,p:PARTS[n](p) if n in PARTS else limbmesh(n,p)
def zbuf(pose,c,back,only=None):
    z=np.full((848,480),1e9,np.float32);Q=[]
    for n in NAMES:
        if only and n not in only: continue
        q=project(mesh(n,pose),c,back);a=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],2).reshape(-1,4,3);Q.append(a)
    if not only or 'pom' in only:
        q=project(np.array(POM[pose]['c'],float),c,back);t=np.linspace(0,2*np.pi,5)[:-1];r=POM[pose]['r']*F/q[2]
        for i in range(12):                                     # the pompom, as slices of a ball
            for j in range(24):
                pass
    Q=np.concatenate(Q);o=np.argsort(-Q[:,:,2].mean(1))
    for i in o: cv2.fillConvexPoly(z,np.round(Q[i,:,:2]*16).astype(np.int32),float(Q[i,:,2].mean()),cv2.LINE_8,4)
    return z
def normals(P):
    a=np.gradient(P,axis=1);b=np.gradient(P,axis=0);n=np.cross(a,b);l=np.linalg.norm(n,axis=-1,keepdims=True);n=n/np.maximum(l,1e-6)
    c=P.reshape(-1,3).mean(0);s=np.sign(((P-c)*n).sum(-1).mean());return n*s
def flat(P,w=TW,h=TH): return np.dstack([cv2.resize(P[...,i].astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR) for i in range(P.shape[-1])])
def take(n,pose,c,back,img,matte,z):
    P=mesh(n,pose);N=flat(normals(P));X=flat(P);q=project(X,c,back)
    m1,m2=(q[...,0]*K-.5).astype(np.float32),(q[...,1]*K-.5).astype(np.float32)
    col=cv2.remap(img,m1,m2,cv2.INTER_CUBIC);al=cv2.remap(cv2.erode(matte,np.ones((5,5))),m1,m2,cv2.INTER_LINEAR);d=cv2.remap(z,(q[...,0]-.5).astype(np.float32),(q[...,1]-.5).astype(np.float32),cv2.INTER_NEAREST)
    cam=np.array([0,c['h'],-c['d'] if back else c['d']]);V=cam-X;V/=np.linalg.norm(V,axis=-1,keepdims=True);f=(V*N).sum(-1)
    seen=(np.abs(q[...,2]-d)<9)|(q[...,2]<d);w=ss(.97,1.,al)*ss(.10,.42,f)*seen
    s=-1 if back else 1;return col.clip(0,1),w.astype(np.float32),np.dstack([N[...,0]*s,N[...,1]]),q,f
G=48
def fitlook(cols,ns,ws,s0=.16):
    """the light on him: colour by where the surface faces, seen from the camera"""
    acc=np.zeros((G,G,3),np.float64);den=np.zeros((G,G),np.float64)
    for col,n,w in zip(cols,ns,ws):
        i=((n[...,0]*.5+.5)*G).astype(int).clip(0,G-1);j=((n[...,1]*-.5+.5)*G).astype(int).clip(0,G-1);l=np.log(col+.02)
        for k in range(3): np.add.at(acc[...,k],(j,i),l[...,k]*w)
        np.add.at(den,(j,i),w)
    o=None
    for s in (G*.5,G*.25,G*s0/2*1.6,G*s0/2):
        d=cv2.GaussianBlur(den,(0,0),s)+1e-9;a=cv2.GaussianBlur(acc,(0,0),s)/d[...,None];r=(d/(d+den.max()*2e-4))[...,None];o=a if o is None else o+(a-o)*r
    return np.exp(o).astype(np.float32)-.02
def look(M,n): return cv2.remap(M,((n[...,0]*.5+.5)*G-.5).astype(np.float32),((n[...,1]*-.5+.5)*G-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
if __name__=='__main__':
    zA,zB=zbuf('A',CA,False),zbuf('B',CB,True);o={};angle=np.degrees(np.linspace(-np.pi,np.pi,TW))[None]*np.ones((TH,1));raw={}
    for n in NAMES:
        raw[n]=(take(n,'A',CA,False,A_,MA,zA),take(n,'B',CB,True,B_,MB,zB))
    q=raw['body'][0][3];face=(((q[...,0]-240)/104)**2+((q[...,1]-497)/62)**2<1)*1.
    def furry(c): return ss(.06,.16,c[...,2]-c[...,0])*ss(.06,.16,c[...,2]-c[...,1])
    def feetmask(q):
        m=np.zeros((848,480),np.float32)
        for sx in(-1,1): cv2.ellipse(m,(int(240+sx*75),607),(38,42),sx*-22,0,360,1.,-1)
        return cv2.remap(cv2.GaussianBlur(m,(0,0),2),(q[...,0]-.5).astype(np.float32),(q[...,1]-.5).astype(np.float32),cv2.INTER_LINEAR)
    P=['body','arm_l','arm_r'];LA=fitlook([raw[n][0][0] for n in P],[raw[n][0][2] for n in P],[raw[n][0][1]*furry(raw[n][0][0])*((1-face) if n=='body' else 1) for n in P])
    LB=fitlook([raw[n][1][0] for n in P],[raw[n][1][2] for n in P],[raw[n][1][1]*furry(raw[n][1][0])*((1-ss(.02,.2,feetmask(raw[n][1][3])))*ss(.38,.44,np.arange(TH)[:,None]/TH) if n=='body' else 1) for n in P])
    # away from the lamp the light on him keeps his own pink
    yy_,xx_=np.mgrid[0:G,0:G];hue=LA[G//2-6:G//2+6,G//2-8:G//2+4].mean((0,1));lum=lambda c:(c*np.array([.11,.59,.30])).sum(-1,keepdims=True);side=ss(.45,.75,xx_/G)*(1-ss(.45,.62,yy_/G));low=ss(.50,.80,yy_/G);pk=np.maximum(low*.75,.35*(1-side))[...,None];LA=(LA*(1-pk)+hue*(lum(LA)/lum(hue))**.8*pk).astype(np.float32)
    def nogold(c): return 1-ss(.05,.2,c[...,1]-c[...,0])
    HA=fitlook([raw[n][0][0] for n in('brim','crown')],[raw[n][0][2] for n in('brim','crown')],[raw[n][0][1]*nogold(raw[n][0][0]) for n in('brim','crown')]);HB=fitlook([raw[n][1][0] for n in('brim','crown')],[raw[n][1][2] for n in('brim','crown')],[raw[n][1][1]*nogold(raw[n][1][0]) for n in('brim','crown')])
    for k,M in dict(bodyA=LA,bodyB=LB,hatA=HA,hatB=HB).items(): cv2.imwrite(f'tex/look_{k}.png',(cv2.resize(M,(64,64),interpolation=cv2.INTER_CUBIC).clip(0,1)*255+.5).astype(np.uint8))
    vis=[]
    for n in ('body','brim','crown'):
        (ca,wa,na,_,_),(cb,wb,nb,_,_)=raw[n];MA_,MB_=(LA,LB) if n=='body' else (HA,HB)
        da=(ca+.02)/(look(MA_,na)+.02);db=(cb+.02)/(look(MB_,nb)+.02);np.savez_compressed(f'tex/{n}_raw.npz',da=da.astype(np.float16),db=db.astype(np.float16),wa=wa.astype(np.float16),wb=wb.astype(np.float16))
        vis+=[ca*wa[...,None],cb*wb[...,None],(da*.4*wa[...,None]).clip(0,1),(db*.4*wb[...,None]).clip(0,1)]
    cv2.imwrite('bake.jpg',(np.vstack([cv2.resize(v,(960,200),interpolation=cv2.INTER_AREA) for v in vis])*255).astype(np.uint8),[1,88])
