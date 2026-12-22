# mat4.py model threads outdir f f f f ...   four pictures of him per run (2x2), box around him in native px
import sys,time
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
X0,Y0,X1,Y1=80,380,400,700              # 320 x 320 native px around him, always
kind,th,out=sys.argv[1],int(sys.argv[2]),sys.argv[3];fs=[int(v) for v in sys.argv[4:]]
o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
s=ort.InferenceSession(f'{S}/dl/{kind}/model.onnx',o,providers=['CPUExecutionProvider'])
n=s.get_inputs()[0].name
m=np.array([.485,.456,.406],np.float32);d=np.array([.229,.224,.225],np.float32)
for i in range(0,len(fs),4):
    g=fs[i:i+4];t=time.time();X=np.zeros((1024,1024,3),np.float32)
    for j in range(4):
        f=g[min(j,len(g)-1)]
        im=cv2.imread(f'pnt/{f:03d}.png')[Y0:Y1,X0:X1,::-1]
        a=cv2.resize(im,(512,512),interpolation=cv2.INTER_CUBIC)
        X[(j//2)*512:(j//2)*512+512,(j%2)*512:(j%2)*512+512]=a
    r=s.run(None,{n:((X/255.-m)/d).transpose(2,0,1)[None]})[0][0,0]
    a=1/(1+np.exp(-r)) if (r.min()<0 or r.max()>1) else r
    for j,f in enumerate(g):
        cv2.imwrite(f'{out}/{f:03d}.png',(a[(j//2)*512:(j//2)*512+512,(j%2)*512:(j%2)*512+512]*255+.5).astype(np.uint8))
    print(g,round(time.time()-t,1),'s',flush=True)
