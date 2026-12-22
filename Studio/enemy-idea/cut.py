# cut.py : the ideas for the one who tries to stop him, cut out of their painted background
import sys;sys.path.insert(0,'/tmp/claude-0/s/383958245476/scratchpad/bw/pylib')
import cv2,numpy as np,onnxruntime as ort
W='/tmp/claude-0/s/383958245476/scratchpad/';o=ort.SessionOptions();o.intra_op_num_threads=4
s=ort.InferenceSession(W+'bw/dl/m_lite/model.onnx',o);n=s.get_inputs()[0];print(n.name,n.shape,n.type)
R=[]
for f in ('red11','yel11','red13','stain2','sock3','lint2'):
    v=cv2.imread(f'{W}foe/{f}.png');a=cv2.resize(v,(1024,1024),interpolation=cv2.INTER_CUBIC)[:,:,::-1].astype(np.float32)/255
    a=((a-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32 if 'float16' not in n.type else np.float16)
    m=s.run(None,{n.name:a})[-1].squeeze().astype(np.float32)
    if m.min()<-.01 or m.max()>1.01:m=1/(1+np.exp(-m))
    m=cv2.resize(m,(512,512),interpolation=cv2.INTER_AREA);cv2.imwrite(f'{W}idea/{f}.png',np.dstack([v,(m*255).clip(0,255)]).astype(np.uint8))
    R.append((v*m[...,None]+np.array([120,150,60])*(1-m[...,None])).astype(np.uint8))
cv2.imwrite(W+'idea/cut.jpg',np.hstack(R),[1,88])
