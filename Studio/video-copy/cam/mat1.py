# mat1.py threads pictures... : him (lying) cut out, one picture per run (for the ones where four per run failed); a square round him, saved like mat4.py's
import sys,time
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
th=int(sys.argv[1]);o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
s=ort.InferenceSession(f'{S}/dl/m_lite/model.onnx',o,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
m=np.array([.485,.456,.406],np.float32);d=np.array([.229,.224,.225],np.float32)
for f in [int(v) for v in sys.argv[2:]]:
    x0,y0,q=(0,230,480) if f<188 else (80,330,340);t=time.time();a=cv2.imread(f'n/{f}.png')[y0:y0+q,x0:x0+q,::-1];X=cv2.resize(a,(1024,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    r=s.run(None,{n:((X/255.-m)/d).transpose(2,0,1)[None]})[0][0,0];r=1/(1+np.exp(-r)) if (r.min()<0 or r.max()>1) else r
    o_=np.zeros((480,480),np.float32);r=cv2.resize(r,(q,q),interpolation=cv2.INTER_AREA);o_[y0-230:y0-230+q,x0:x0+q]=r;cv2.imwrite(f'mat/{f}.png',(cv2.resize(o_,(512,512),interpolation=cv2.INTER_LINEAR)*255+.5).astype(np.uint8));print(f,round(time.time()-t,1),'s',flush=True)
