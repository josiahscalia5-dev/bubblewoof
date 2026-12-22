# behind.py : what is behind him where nothing else shows it (free fill-in program), pictures given on the command line
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from clean import *
import onnxruntime as ort
SES=None
def lama(img,hole,th=2):
    global SES
    if SES is None:
        o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False
        SES=ort.InferenceSession(S+'/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider'])
    i=[x.name for x in SES.get_inputs()]
    a=cv2.resize(img,(512,512),interpolation=cv2.INTER_CUBIC).clip(0,1);m=(cv2.resize(hole.astype(np.float32),(512,512),interpolation=cv2.INTER_LINEAR)>.3).astype(np.float32)
    r=SES.run(None,{i[0]:a[...,::-1].transpose(2,0,1)[None].astype(np.float32),i[1]:m[None,None]})[0][0].transpose(1,2,0)[...,::-1]
    if r.max()>2: r=r/255.
    return cv2.resize(r.copy(),(img.shape[1],img.shape[0]),interpolation=cv2.INTER_AREA)
BX,BY,BS=40,310,420                                           # the square it looks at
def fill(f,parts=None,grow=9):
    O,A,P,M=parts or clean(f);W=O*(1-M[...,None])+P*M[...,None]
    hole=cv2.dilate((A>.05).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*grow+1,2*grow+1)))
    y0,x0=BY-PY0,BX-PX0;c=slice(y0,y0+BS),slice(x0,x0+BS)
    out=W.copy();out[c]=lama(W[c],hole[c]);return O,A,W,out,hole
if __name__=='__main__':
    import time
    r=[]
    for f in [int(v) for v in sys.argv[2:]]:
        t=time.time();O,A,W,L,h=fill(f);print(f,round(time.time()-t,1),flush=True)
        c=np.hstack([cv2.resize(v[0:400,70:480],None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA) for v in(O,W,L)]);c=(c.clip(0,1)*255).astype(np.uint8).copy();cv2.putText(c,str(f),(6,24),0,.8,(255,255,255),2);r.append(cv2.copyMakeBorder(c,0,4,0,4,cv2.BORDER_CONSTANT))
    while len(r)%2: r.append(r[-1]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]),[1,86])
