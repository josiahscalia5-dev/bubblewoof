# mat4.py threads pictures... : him (lying) cut out of the whirlpool's camera-move pictures, four per run, square 480x480 from y=230, saved 512x512
import sys,time
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
th=int(sys.argv[1]);fs=[int(v) for v in sys.argv[2:]]
o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
s=ort.InferenceSession(f'{S}/dl/m_lite/model.onnx',o,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
m=np.array([.485,.456,.406],np.float32);d=np.array([.229,.224,.225],np.float32)
for i in range(0,len(fs),4):
    g=fs[i:i+4];t=time.time();X=np.zeros((1024,1024,3),np.float32)
    for j in range(4):
        f=g[min(j,len(g)-1)];X[(j//2)*512:(j//2)*512+512,(j%2)*512:(j%2)*512+512]=cv2.resize(cv2.imread(f'n/{f}.png')[230:710,:,::-1],(512,512),interpolation=cv2.INTER_CUBIC)
    r=s.run(None,{n:((X/255.-m)/d).transpose(2,0,1)[None]})[0][0,0];r=1/(1+np.exp(-r)) if (r.min()<0 or r.max()>1) else r
    for j,f in enumerate(g): cv2.imwrite(f'mat/{f}.png',(r[(j//2)*512:(j//2)*512+512,(j%2)*512:(j%2)*512+512]*255+.5).astype(np.uint8))
    print(g,round(time.time()-t,1),'s',flush=True)
