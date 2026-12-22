import sys,time
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
def sess(kind,th=4):
    o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
    return ort.InferenceSession(f'{S}/dl/{kind}/model.onnx',o,providers=['CPUExecutionProvider'])
im=cv2.imread('cover.png')[:,:627];t=time.time()
x0,y0,q=0,392,627
s=sess('m_matte');n=s.get_inputs()[0].name;m=np.array([.485,.456,.406],np.float32);d=np.array([.229,.224,.225],np.float32)
a=cv2.resize(im[y0:y0+q,x0:x0+q,::-1],(1024,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32)
r=s.run(None,{n:((a/255.-m)/d).transpose(2,0,1)[None]})[0][0,0];r=1/(1+np.exp(-r)) if (r.min()<0 or r.max()>1) else r
r=cv2.resize(r,(q,q),interpolation=cv2.INTER_AREA);o=np.zeros(im.shape[:2],np.float32);o[y0:y0+q,x0:x0+q]=r;cv2.imwrite('old_matte.png',(o*255+.5).astype(np.uint8));print(round(time.time()-t,1))
cv2.imwrite('m.jpg',np.hstack([im,(im*(1-o[...,None])).astype(np.uint8),np.repeat((o*255).astype(np.uint8)[...,None],3,2)])[380:1060],[1,88])
