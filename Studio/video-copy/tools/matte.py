# matte.py outdir threads srcdir scale x0,y0,x1,y1 f1 f2 ...   (crop box in native px; src may be upscaled by "scale")
import sys,time
import os
S=os.environ['BW_WORK']
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
out,th,src,sc=sys.argv[1],int(sys.argv[2]),sys.argv[3],float(sys.argv[4])
x0,y0,x1,y1=[int(v) for v in sys.argv[5].split(',')]
o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3
s=ort.InferenceSession(f'{S}/dl/m_matte/model.onnx',o,providers=['CPUExecutionProvider'])
n=s.get_inputs()[0].name
m=np.array([.485,.456,.406],np.float32);d=np.array([.229,.224,.225],np.float32)
for f in sys.argv[6:]:
    f=int(f);t=time.time()
    im=cv2.imread(f'{src}/{f:03d}.png')
    c=im[round(y0*sc):round(y1*sc),round(x0*sc):round(x1*sc),::-1]
    x=cv2.resize(c,(1024,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255.
    r=s.run(None,{n:((x-m)/d).transpose(2,0,1)[None]})[0][0,0]
    a=1/(1+np.exp(-r))
    cv2.imwrite(f'{out}/{f:03d}.png',(a*255+.5).astype(np.uint8))
    print('matte',f,round(time.time()-t,1),'s',a.mean(),flush=True)
