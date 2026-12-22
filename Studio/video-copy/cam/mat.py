# mat.py threads first last step : him (lying) cut out of the whirlpool's camera-move pictures, square 480x480 from y=230
import sys,time
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
th,a,b,st=[int(v) for v in sys.argv[1:5]]
o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
s=ort.InferenceSession(f'{S}/dl/m_lite/model.onnx',o,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
m=np.array([.485,.456,.406],np.float32);d=np.array([.229,.224,.225],np.float32)
for f in range(a,b,st):
    t=time.time();im=cv2.imread(f'n/{f}.png')[230:710,:,::-1];X=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    r=s.run(None,{n:((X/255.-m)/d).transpose(2,0,1)[None]})[0][0,0];r=1/(1+np.exp(-r)) if (r.min()<0 or r.max()>1) else r
    cv2.imwrite(f'mat/{f}.png',(r*255+.5).astype(np.uint8));print(f,round(time.time()-t,1),'s',flush=True)
