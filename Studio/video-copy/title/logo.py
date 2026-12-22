# logo.py : the knitted name, cut out of the title picture, twice as sharp (free tools: BiRefNet, Real-ESRGAN)
import sys,time
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
t=time.time();o=ort.SessionOptions();o.intra_op_num_threads=4;o.log_severity_level=3;o.enable_cpu_mem_arena=False
a=cv2.imread('cover.png')[:440,:627];cv2.imwrite('lg/000.png',a)
mn=np.array([.485,.456,.406],np.float32);sd=np.array([.229,.224,.225],np.float32)
for kind in ('lite','matte'):
    s=ort.InferenceSession(f'{S}/dl/m_{kind}/model.onnx',o,providers=['CPUExecutionProvider']);i=s.get_inputs()[0];n=i.shape[2] if isinstance(i.shape[2],int) else 1024
    q=np.zeros((627,627,3),np.uint8);q[:]=a[2,2];q[90:530]=a;x=cv2.resize(q[...,::-1],(n,n),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    r=s.run(None,{i.name:((x-mn)/sd).transpose(2,0,1)[None].astype(np.float32)})[-1].squeeze();r=1/(1+np.exp(-r)) if r.min()<-.01 or r.max()>1.01 else r
    m=cv2.resize(r,(1254,1254),interpolation=cv2.INTER_CUBIC)[180:1060];cv2.imwrite(f'lg/m_{kind}.png',(m*255).clip(0,255).astype(np.uint8));print(kind,n,round(time.time()-t,1))
