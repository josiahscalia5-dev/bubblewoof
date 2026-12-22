# sr.py model(general|anime) outdir width threads srcdir f1 f2 ...
import sys,time
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
kind,out,W,th,src=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3
s=ort.InferenceSession(f'{S}/dl/m_{kind}/model.onnx',o,providers=['CPUExecutionProvider'])
i=s.get_inputs()[0]
def run(x): return s.run(None,{i.name:x})[0]
def up4(rgb):
    x=rgb.astype(np.float32)/255.
    h,w=x.shape[:2]
    fixed=isinstance(i.shape[2],int)
    if not fixed:
        return run(x.transpose(2,0,1)[None])[0].transpose(1,2,0)
    T=i.shape[2];P=24
    ys=[0]
    while ys[-1]+T<h: ys.append(min(ys[-1]+T-2*P,h-T))
    xs=[0]
    while xs[-1]+T<w: xs.append(min(xs[-1]+T-2*P,w-T))
    px=np.pad(x,((0,max(0,T-h)),(0,max(0,T-w)),(0,0)),mode='reflect')
    O=np.zeros((px.shape[0]*4,px.shape[1]*4,3),np.float32);N=np.zeros(O.shape[:2]+(1,),np.float32)
    ramp=np.minimum(np.arange(T*4)+1,(np.arange(T*4)+1)[::-1]).clip(0,P*4)/(P*4)
    wm=(ramp[:,None]*ramp[None])[...,None]+1e-4
    for y in ys:
        for xx in xs:
            r=run(px[y:y+T,xx:xx+T].transpose(2,0,1)[None])[0].transpose(1,2,0)
            O[y*4:(y+T)*4,xx*4:(xx+T)*4]+=r*wm;N[y*4:(y+T)*4,xx*4:(xx+T)*4]+=wm
    return (O/N)[:h*4,:w*4]
for f in sys.argv[6:]:
    f=int(f);t=time.time()
    im=cv2.imread(f'{src}/{f:03d}.png')[...,::-1]
    r=up4(im);H=round(W*im.shape[0]/im.shape[1])
    r=cv2.resize(np.clip(r,0,1),(W,H),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{out}/{f:03d}.png',(r[...,::-1]*255+.5).astype(np.uint8))
    print(kind,f,r.shape,round(time.time()-t,2),'s',flush=True)
