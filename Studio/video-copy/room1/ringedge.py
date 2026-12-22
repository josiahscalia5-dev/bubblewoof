# ringedge.py test out.jpg pictures... | run part parts : the narrow strips left and right of the video while a rainbow ring flies past (seen when he steers).
# The ring goes on there along its own measured circle with the colours the video has at its edge; behind it walls, foam and water go on (LaMa). Originals in ext_r/.
import sys,shutil
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
import onnxruntime as ort
SES=None
def lama(img,hole,th=2):
    global SES
    if SES is None:
        o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False
        SES=ort.InferenceSession(S+'/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider'])
    i=[x.name for x in SES.get_inputs()];a=cv2.resize(img,(512,512),interpolation=cv2.INTER_AREA).clip(0,1);m=(cv2.resize(hole.astype(np.float32),(512,512),interpolation=cv2.INTER_LINEAR)>.3).astype(np.float32)
    r=SES.run(None,{i[0]:a[...,::-1].transpose(2,0,1)[None].astype(np.float32),i[1]:m[None,None]})[0][0].transpose(1,2,0)[...,::-1]
    if r.max()>2: r=r/255.
    return cv2.resize(r.copy(),(img.shape[1],img.shape[0]),interpolation=cv2.INTER_CUBIC)
from tall import canvas0
from tall2 import unbadge
RC=[tuple(r) for r in np.load('ringc.npy')]+[(0,189,229.4,396.1,656.),(0,190,229.4,396.1,810.)]
FILL={**{f:1. for a,b in ((185,190),(218,222),(236,239),(259,262),(275,277),(291,294)) for f in range(a,b+1)},**{f:.5 for f in (191,223,240,263,278,295)}}
XL,XR=round(MX*K),round((W+MX)*K)                          # 72 and 792: the video's borders in the tall picture
x,y=grid();EPS=1.5
def rings(f): return [(cx,cy,r) for k,p,cx,cy,r in RC if p==f and 95<r<1500 and r*1.36>238]
JOB=sorted({f for k,p,cx,cy,r in RC for f in [int(p)] if 95<r<1500 and r*1.36>238}|set(FILL))
def src(f):
    b=f'ext_r/{f:03d}.png'
    P=cv2.imread(b if os.path.exists(b) else f'ext/{f:03d}.png').astype(np.float32)/255
    V=P.copy();r=np.s_[round(MT*K):round((848+MT)*K)];E=canvas0(f)                       # the video itself right up to its border
    for q in (np.s_[XL-4:XL+9],np.s_[XR-9:XR+4]): V[r][:,q]=E[r][:,q]
    return P,V
def spin(V,cx,cy,side,q):
    """what the ring would show beside the video (columns q): the same circle, mirrored at the video's border; stars and lamps that shine through it fade out"""
    dx=(x[:,q]-cx)*side;dy=y[:,q]-cy;d=(W-EPS-cx) if side>0 else cx-EPS;rho=np.maximum(np.hypot(dx,dy),d+.01);t=np.arctan2(dy,dx);t0=np.arccos(np.clip(d/rho,0,1));t=np.clip(t,-t0,t0);o=[]
    def at(a): return samp(V,cx+side*rho*np.cos(a),cy+rho*np.sin(a),K,-MX,-MT)
    for way,far in ((-1,.42),(1,.16)):                      # from the upper crossing, from the lower one (there his foam is near)
        e=t0+t if way<0 else t0-t;b=np.mod(e,2*far);b=np.where(b>far,2*far-b,b)
        near=at(way*(t0+b));calm=np.median(np.stack([at(way*(t0+(b*.5+far*g))) for g in (.02,.12,.24,.36,.48)]),0).astype(np.float32);k=ss(.02,.13,e)[...,None];o.append(near*(1-k)+calm*k)
    w=ss(.15,.85,t/np.maximum(t0,1e-3))[...,None];return o[0]*(1-w)+o[1]*w
# Where the ring is not, the strips from before (made of the neighbouring pictures) show the real lamps and stars: they stay (from row, to row, in video pixels)
KEEP={**{f:(-200,150) for f in (189,190,191,221)},**{f:(-200,400) for f in (222,223,277,278,294,295)},**{f:(165,400) for f in (239,240)},**{f:(-200,330) for f in (262,263)},293:(135,395)}
def stay(f,band):
    a,b=KEEP.get(f,(0,0));return (ss(a-14,a+14,y)*(1-ss(b-14,b+14,y))*(1-band))[...,None] if b>a else 0.
def mask():
    X=np.arange(CW);return (1-ss(XL-1,XL+4,X)*(1-ss(XR-5,XR,X)))[None,:,None].astype(np.float32)
def ringband(f):
    band=np.zeros((CH,CW),np.float32)
    for cx,cy,r in rings(f): u=np.hypot(x-cx,y-cy)/r;band=np.maximum(band,ss(.645,.705,u)*(1-ss(1.225,1.285,u)))
    return band
def edge(f,th=2):
    P,V=src(f);U=unbadge(V);A=P.copy()
    band=ringband(f);col=V.copy()
    for cx,cy,r in rings(f):
        for side,q in ((-1,np.s_[:XL+4]),(1,np.s_[XR-4:])): col[:,q]=spin(U,cx,cy,side,q)
    if f in FILL:
        hole=np.zeros((CH,CW),np.float32);hole[:,:XL]=1;hole[:,XR:]=1;hole=np.maximum(hole,(band>.03)*(np.abs(x-240)>105));O=[]
        for y0 in (0,CH-CW): O.append(lama(U[y0:y0+CW],hole[y0:y0+CW],th))
        t=ss(CH-CW+8,CW-8,np.arange(CH)[:,None,None]).astype(np.float32);L=np.zeros_like(P);L[:CW]+=O[0]*(1-t[:CW]);L[CH-CW:]+=O[1]*t[CH-CW:]
        k=FILL[f];A=A*(1-k)+L.clip(0,1)*k
    k=stay(f,band);A=A*(1-k)+P*k
    A=A*(1-band[...,None])+col*band[...,None];m=mask();return P,(V*(1-m)+A*m).clip(0,1)
if __name__=='__main__':
    if sys.argv[1]=='test':
        import time
        r=[]
        for f in [int(v) for v in sys.argv[3:]]:
            t=time.time();a,b=edge(f,4);print(f,round(time.time()-t,1),flush=True);c=[]
            for q in (a,b): c+=[q[150:1560,:190],q[150:1560,CW-190:]]
            c=np.hstack([np.pad(v,((2,2),(2,2),(0,0))) for v in c]);c=(cv2.resize(c,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA).clip(0,1)*255).astype(np.uint8).copy();cv2.putText(c,str(f),(6,24),0,.8,(255,255,255),2);r.append(c)
        n=5
        while len(r)%n: r.append(r[-1]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,88])
    elif sys.argv[1]=='stay':                                                       # only put the lamps and stars back into strips that are there already
        for f in KEEP:
            q=cv2.imread(f'ext/{f:03d}.png').astype(np.float32)/255;k=stay(f,ringband(f))*mask();save(f'ext/{f:03d}.png',q*(1-k)+cv2.imread(f'ext_r/{f:03d}.png').astype(np.float32)/255*k)
    elif sys.argv[1]=='clean':                                                      # the same strips in the world without him, after all tall pictures are done
        os.makedirs('cw_e',exist_ok=True)
        for f in JOB:
            b=f'cw_e/{f:03d}.png'
            if not os.path.exists(b): shutil.copyfile(f'cw/{f:03d}.png',b)
            C=cv2.imread(b).astype(np.float32);M=cv2.imread(f'cw/{f:03d}_m.png')[...,0:1].astype(np.float32)/255;d=cv2.imread(f'ext/{f:03d}.png').astype(np.float32)-cv2.imread(f'ext_r/{f:03d}.png').astype(np.float32)
            d=cv2.resize(d[round((300+MT)*K):],(C.shape[1],C.shape[0]),interpolation=cv2.INTER_AREA);save(f'cw/{f:03d}.png',(C+d*(1-M))/255)
        print(len(JOB),'clean pictures done')
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]);os.makedirs('ext_r',exist_ok=True)
        for f in JOB[i::n]:
            if not os.path.exists(f'ext_r/{f:03d}.png'): shutil.copyfile(f'ext/{f:03d}.png',f'ext_r/{f:03d}.png')
            save(f'ext/{f:03d}.png',edge(f)[1])
        print('part',i,'done',flush=True)
