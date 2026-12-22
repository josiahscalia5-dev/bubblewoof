# ringedge.py test out.jpg pictures... | run part parts : the narrow strips left and right of the video while a rainbow ring flies past. The ring, the walls,
# the foam and the water go on there from what the video shows at its edge (LaMa fills them in). Originals in ext_r/.
import sys,shutil
sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r1")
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
RUN=((181,192),(215,224),(234,242),(256,263),(273,279),(289,297))
XL,XR=round(MX*K),round((W+MX)*K)                          # 72 and 792: the video's borders in the tall picture
def src(f):
    b=f'ext_r/{f:03d}.png'
    return cv2.imread(b if os.path.exists(b) else f'ext/{f:03d}.png').astype(np.float32)/255
def edge(f,th=2,grow=3):
    P=src(f);hole=np.zeros((CH,CW),np.float32);hole[:,:XL+grow]=1;hole[:,XR-grow:]=1;O=[]
    for y0 in (0,CH-CW): O.append(lama(P[y0:y0+CW],hole[y0:y0+CW],th))
    y=np.arange(CH)[:,None,None];t=ss(CH-CW+8,CW-8,y).astype(np.float32);A=np.zeros_like(P);A[:CW]+=O[0]*(1-t[:CW]);A[CH-CW:]+=O[1]*t[CH-CW:]
    m=np.zeros((1,CW),np.float32);x=np.arange(CW);m[0]=1-ss(XL-1,XL+4,x)*(1-ss(XR-5,XR,x));m=m[...,None]
    return P,P*(1-m)+A.clip(0,1)*m
if __name__=='__main__':
    if sys.argv[1]=='test':
        import time
        r=[]
        for f in [int(v) for v in sys.argv[3:]]:
            t=time.time();a,b=edge(f,4);print(f,round(time.time()-t,1),flush=True);c=[]
            for q in (a,b): c+=[q[250:1500,:200],q[250:1500,CW-200:]]
            c=np.hstack([np.pad(v,((2,2),(2,2),(0,0))) for v in c]);c=(cv2.resize(c,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA).clip(0,1)*255).astype(np.uint8).copy();cv2.putText(c,str(f),(6,24),0,.8,(255,255,255),2);r.append(c)
        cv2.imwrite(sys.argv[2],np.hstack(r),[1,88])
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]);os.makedirs('ext_r',exist_ok=True)
        for f in [f for a,b in RUN for f in range(a,b+1)][i::n]:
            if not os.path.exists(f'ext_r/{f:03d}.png'): shutil.copyfile(f'ext/{f:03d}.png',f'ext_r/{f:03d}.png')
            save(f'ext/{f:03d}.png',edge(f)[1])
        print('part',i,'done',flush=True)
