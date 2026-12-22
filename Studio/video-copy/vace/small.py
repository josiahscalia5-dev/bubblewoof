# small.py wool|star|band : three small repairs of the painted strips, by hand. Works on strip/low, strip/top; the strips as they were stay in strip/low_old, strip/top_old
#   wool: pictures 219..225 below: a white fleck on the purple wool -> the wool of the clean neighbour picture, moved along with it
#   star: pictures 339..355 above: a smudged pink light -> the neon star of the film itself (picture 336) in the same place of the wall, moving along with the wall
#   band: pictures 297..301 above: the light of the golden ring ended at a straight line -> it goes on softly
import sys,os;S='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,S+'pylib');sys.path.insert(0,S+'r2')
import cv2,numpy as np
D=S+'vace/strip/';G=lambda a,s:cv2.GaussianBlur(a,(0,0),s);B='/tmp/claude-0/s/518830892029/scratchpad/bl/'
def film(n):return cv2.resize(cv2.imread(S+f'open/up/{n:04d}.png'),(480,848),interpolation=cv2.INTER_AREA)
def old(side,n):
    p,q=D+f'{side}/{n:04d}.png',D+f'{side}_old/{n:04d}.png'
    if not os.path.exists(q):os.makedirs(D+side+'_old',exist_ok=True);cv2.imwrite(q,cv2.imread(p))
    return cv2.imread(q)
def put(side,n,a):
    cv2.imwrite(D+f'{side}/{n:04d}.png',np.clip(a+.5,0,255).astype(np.uint8));u=S+f'tall/up/{side}/{n:04d}.png'
    if os.path.exists(u):os.remove(u)            # the sharpened one is made again
def align(a,b,M,mask=None,mode=cv2.MOTION_AFFINE):
    """M: from a picture b back to a (x_a = M x_b)"""
    f=lambda v:G(cv2.cvtColor(v.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),1.2)
    try:c,M=cv2.findTransformECC(f(b),f(a),M.astype(np.float32),mode,(3,120,1e-5),mask,5);return M,c
    except cv2.error as e:return M,0.
SES=None
def lama(img,hole,th=2):
    """fills the hole (free program LaMa), any size"""
    global SES
    import onnxruntime as ort
    if SES is None:o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;SES=ort.InferenceSession(S+'dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider'])
    i=[x.name for x in SES.get_inputs()];a=cv2.resize(img.astype(np.float32)/255,(512,512),interpolation=cv2.INTER_CUBIC).clip(0,1);m=(cv2.resize(hole.astype(np.float32),(512,512))>.3).astype(np.float32);r=SES.run(None,{i[0]:a[...,::-1].transpose(2,0,1)[None].astype(np.float32),i[1]:m[None,None]})[0][0].transpose(1,2,0)[...,::-1]
    r=r*255 if r.max()<=2 else r;return cv2.resize(r.copy(),(img.shape[1],img.shape[0]),interpolation=cv2.INTER_AREA)
what=sys.argv[1]
if what=='wool':
    C={219:(208,64),220:(235,80),221:(255,95),222:(282,112),223:(296,134),224:(311,148),225:(344,164)}       # middle of the fleck
    M=np.eye(2,3,dtype=np.float32)
    T={218:np.eye(2,3,dtype=np.float32)}
    for n in range(219,227):
        m=np.zeros((168,480),np.uint8);m[8:150,20:330]=1
        for k in (n-1,n):
            if k in C:cv2.ellipse(m,C[k],(44,26),0,0,360,0,-1)
        T[n],c=align(old('low',n-1),old('low',n),np.eye(2,3,dtype=np.float32),m);print(n,'moves',np.round(T[n][:,2],1),'fit %.3f'%c)
    def chain(a,b):              # x_a = M x_b, a < b
        M=np.eye(3)
        for k in range(a+1,b+1):M=M@np.vstack([T[k],[0,0,1]])
        return M
    for n,(x,y) in C.items():
        a=old('low',n).astype(np.float32);src=218;M=chain(218,n);w=cv2.warpAffine(old('low',src).astype(np.float32),M[:2],(480,168),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        k=np.zeros((168,480),np.float32);cv2.ellipse(k,(x,y),(42,24),8,0,360,1,-1);ring=np.clip(cv2.dilate(k,np.ones((13,13)))-k,0,1);d=((a-w)*ring[...,None]).sum((0,1))/ring.sum();k=G(k,4)[...,None];put('low',n,a*(1-k)+(w+d)*k)
if what=='band':
    put('top',301,old('top',301).astype(np.float32))
    # where the straight line is: the row with the largest step over the whole width; then the light goes on above it, softly less
    L0={297:50,298:65,299:78,300:91}
    for n in L0:
        a=old('top',n).astype(np.float32);q=np.vstack([a,film(n)[:24].astype(np.float32)]);h=q.shape[0];best=max(range(L0[n]-4,min(L0[n]+5,h-6)),key=lambda y:np.abs(np.median(q[y:y+3]-q[y-3:y],(0))).mean()-.5*np.abs(np.median(q[y+3:y+6]-q[y:y+3],0)).mean()-.5*np.abs(np.median(q[y-3:y]-q[y-6:y-3],0)).mean());y=best
        d=np.median(q[y+1:y+7],0)-np.median(q[y-7:y-1],0);d=cv2.GaussianBlur(np.pad(d,((40,40),(0,0)),mode='edge')[None],(0,0),16)[0][40:-40];t=(y-np.arange(104)).astype(np.float32);k=np.where(t>0,np.exp(-np.maximum(t,0)/34.),0)[:,None,None];o=a+d[None]*k
        # the first rows over the line: the small rest of the step, column by column
        e=(np.median(q[y+1:y+4],0)-np.median((q[:104]+d[None]*k)[max(0,y-4):min(104,y-1)],0)) if y<104 else 0*d;e=cv2.GaussianBlur(e[None],(0,0),3)[0];o=o+e[None]*np.where(t>0,np.exp(-np.maximum(t,0)/7.),0)[:,None,None]*.8;print(n,'line at row',y,'step %.1f'%np.abs(d).mean())
        for k in range(-2,3):w=(k+3)/6;o[y+k]=o[y-3]*(1-w)+o[y+3]*w          # the thin line itself
        put('top',n,o)
if what=='star':
    REF=347;SM={339:(23,-22),340:(62,4),341:(59,8),342:(65,25),343:(63,35),344:(69,57),345:(77,65),346:(81,83),347:(84,91),348:(87,98),349:(89,106),350:(90,112),351:(90,100),352:(85,89),353:(80,60),354:(74,33),355:(68,-10)}
    full=lambda n:np.vstack([old('top',n),film(n)[:200]])                    # strip and the upper part of the film: 304 rows
    # the way of the wall: from picture to picture
    T={}
    for n in range(340,356):
        m=np.zeros((304,480),np.uint8);m[6:298,6:474]=1
        for k in (n-1,n):x,y=SM[k];cv2.ellipse(m,(x,max(y,-60)),(60,60),0,0,360,0,-1)
        m[128:162,12:58]=0;dy=SM[n][1]-SM[n-1][1];T[n],c=align(full(n-1),full(n),np.float32([[1,0,0],[0,1,-dy*.6]]),m,cv2.MOTION_AFFINE);print(n,'moves',np.round(T[n][:,2],1),'scale %.3f'%T[n][0,0],'fit %.3f'%c)
    np.save(D+'star_T.npy',np.array([T[n] for n in range(340,356)]))
    H3=lambda M:np.vstack([M,[0,0,1]])
    def way(n):                  # x_REF = M x_n
        M=np.eye(3)
        for k in range(REF+1,n+1):M=M@H3(T[k])
        for k in range(REF,n,-1):M=M@np.linalg.inv(H3(T[k]))
        return M
    # the neon star of the film, picture 356, taken off the purple wool
    f=film(356);cx,cy,r=77,65,40;c=f[cy-r:cy+r,cx-r:cx+r].astype(np.float32);h=np.zeros((848,480),np.float32);cv2.circle(h,(cx,cy),33,1,-1);bgr=lama(f[0:300,0:300],h[0:300,0:300])[cy-r:cy+r,cx-r:cx+r];e=np.clip(c-bgr,-20,255);w=np.clip(1-(np.hypot(*(np.mgrid[0:2*r,0:2*r]-r))-26)/12,0,1)[...,None];e=e*w
    # the wall without the smudge
    a=full(REF);x,y=SM[REF];h=np.zeros((304,480),np.float32);cv2.ellipse(h,(x-2,y+2),(46,38),0,0,360,1,-1);cv2.ellipse(h,(x-30,y+12),(30,22),0,0,360,1,-1);h[104:]=0;q=lama(a[0:300,0:300],h[0:300,0:300]);P=a.astype(np.float32);P[0:300,0:300]=q;P[104:]=a[104:];h[:]=0;h[120:158,14:56]=1;P[0:300,0:300]=lama(np.clip(P,0,255).astype(np.uint8)[0:300,0:300],h[0:300,0:300])*h[0:300,0:300,None]+P[0:300,0:300]*(1-h[0:300,0:300,None])      # and without the film's little sign
    z=1.18;sx,sy=x+2,y-38;E=cv2.warpAffine(e.astype(np.float32),np.float32([[z,0,sx-r*z],[0,z,sy-r*z]]),(480,304),flags=cv2.INTER_CUBIC);A=np.clip(G(E.max(-1),.5)/105.,0,1)[...,None]
    core=np.clip(E+np.array([150,70,165.])*A,0,255);P=P*(1-A)+np.maximum(core,P*.6)*A;gl=G(A[...,0],13)[...,None]*np.array([205,60,235.])*.55+G(A[...,0],5)[...,None]*np.array([205,60,235.])*.30;P=255-(255-P)*(1-np.clip(gl/255,0,1)*(1-A*.7))
    K=np.zeros((304,480),np.float32);cv2.ellipse(K,(x-4,y-14),(72,62),0,0,360,1,-1);K=G(K,9)*np.clip((136-np.arange(304))/14,0,1)[:,None]
    cv2.imwrite(B+'star.jpg',cv2.resize(np.hstack([a[:200,:240],np.clip(P,0,255).astype(np.uint8)[:200,:240],(K[:200,:240,None]*255).repeat(3,2).astype(np.uint8)]),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
    for n in range(339,356):
        M=way(n)[:2];g=lambda v:cv2.warpAffine(v.astype(np.float32),M.astype(np.float32),(480,304),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);p,k=g(P),np.clip(g(K),0,1);o=full(n).astype(np.float32);ring=(k>.02)*(k<.35);ring[104:]=0;d=(np.median((o-p)[ring],0) if ring.sum()>60 else np.zeros(3));k=k[...,None];r_=o*(1-k)+(p+d)*k;put('top',n,r_[:104]);print(n,'colour',np.round(d,1))
