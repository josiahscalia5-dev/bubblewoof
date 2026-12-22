# up.py in.png out.png [threads] : 1080 x 1920, sharpened with the small free model that is in the project (Real-ESRGAN general, BSD-3)
import sys,time,numpy as np,cv2,onnxruntime as ort
src,out=sys.argv[1:3];n=int(sys.argv[3]) if len(sys.argv)>3 else 2;cv2.setNumThreads(n);t=time.time();a=cv2.imread(src);h,w=a.shape[:2];o=ort.SessionOptions();o.intra_op_num_threads=n;o.log_severity_level=3
s=ort.InferenceSession('/home/user/bubblewoof/Studio/video-copy/models/general/model.onnx',o,providers=['CPUExecutionProvider']);name=s.get_inputs()[0].name;R=np.zeros((h*4,w*4,3),np.float32);T=256;q=16
for y in range(0,h,T):
    for x in range(0,w,T):
        y0,y1,x0,x1=max(0,y-q),min(h,y+T+q),max(0,x-q),min(w,x+T+q);v=a[y0:y1,x0:x1,::-1].astype(np.float32)/255;r=s.run(None,{name:v.transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[...,::-1]
        ye,xe=min(h,y+T),min(w,x+T);R[y*4:ye*4,x*4:xe*4]=r[(y-y0)*4:(ye-y0)*4,(x-x0)*4:(xe-x0)*4]*255
R=R.clip(0,255);z=cv2.resize(R,(1080,1920),interpolation=cv2.INTER_AREA);b=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC).astype(np.float32);cv2.imwrite(out,(z*.8+b*.2).clip(0,255).astype(np.uint8));print('up',out,'%.0f s'%(time.time()-t))
