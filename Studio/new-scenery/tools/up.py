# up.py picture.png out.png : makes a picture of one of the owner's own films 1080x1920 and sharp (small free model, BSD-3), nothing else is changed
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import numpy as np,cv2,onnxruntime as ort
a=cv2.imread(sys.argv[1]);h,w=a.shape[:2];o=ort.SessionOptions();o.intra_op_num_threads=3;o.log_severity_level=3
s=ort.InferenceSession('/home/user/bubblewoof/Studio/video-copy/models/general/model.onnx',o,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name;R=np.zeros((h*4,w*4,3),np.float32);T=256;q=12
for y in range(0,h,T):
    for x in range(0,w,T):
        y0,y1,x0,x1=max(0,y-q),min(h,y+T+q),max(0,x-q),min(w,x+T+q);r=s.run(None,{n:(a[y0:y1,x0:x1,::-1].astype(np.float32)/255).transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[...,::-1];ye,xe=min(h,y+T),min(w,x+T);R[y*4:ye*4,x*4:xe*4]=r[(y-y0)*4:(ye-y0)*4,(x-x0)*4:(xe-x0)*4]*255
k=1920/(h*4);R=cv2.resize(R.clip(0,255),(round(w*4*k),1920),interpolation=cv2.INTER_AREA);b=cv2.resize(a,(R.shape[1],1920),interpolation=cv2.INTER_CUBIC).astype(np.float32);p=R*.75+b*.25;x=(p.shape[1]-1080)//2;p=p[:,x:x+1080];cv2.imwrite(sys.argv[2],p.clip(0,255).astype(np.uint8));print('ready',p.shape)
