# finish.py painted.png out.png [k] : 1080x1920, sharpened with the small free model (Real-ESRGAN general, BSD-3), then his exact pixels and his rainbow of the World 3 start picture on top, in exactly that place
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import numpy as np,cv2,onnxruntime as ort,time
S='/tmp/claude-0/s/518830892029/scratchpad/';t=time.time();a=cv2.imread(sys.argv[1]);h,w=a.shape[:2];o=ort.SessionOptions();o.intra_op_num_threads=3;o.log_severity_level=3
s=ort.InferenceSession('/home/user/bubblewoof/Studio/video-copy/models/general/model.onnx',o,providers=['CPUExecutionProvider']);name=s.get_inputs()[0].name;R=np.zeros((h*4,w*4,3),np.float32);T=256;q=12
for y in range(0,h,T):
    for x in range(0,w,T):
        y0,y1,x0,x1=max(0,y-q),min(h,y+T+q),max(0,x-q),min(w,x+T+q);r=s.run(None,{name:(a[y0:y1,x0:x1,::-1].astype(np.float32)/255).transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[...,::-1];ye,xe=min(h,y+T),min(w,x+T);R[y*4:ye*4,x*4:xe*4]=r[(y-y0)*4:(ye-y0)*4,(x-x0)*4:(xe-x0)*4]*255
p=cv2.resize(R.clip(0,255),(1080,1920),interpolation=cv2.INTER_AREA)*.8+cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC).astype(np.float32)*.2
H,W=1920,1080;Y,X=np.mgrid[0:H,0:W].astype(np.float32);y=Y/H;x=X/W;ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));b=cv2.imread(S+'ref/world-3-start-picture.png').astype(np.float32);hi=cv2.imread(S+'paint/refs/him.png',-1).astype(np.float32);k=hi[...,3:]/255
q=(y-.727)/(1-.727);l,r=.402+(.325-.402)*q,.603+(.680-.603)*q;bow=(ss(l-.012,l+.022,x)*ss(r+.012,r-.022,x)*ss(.712,.730,y))[...,None];cv2.imwrite(S+'look/plain.png',p.clip(0,255).astype(np.uint8));p=p*(1-bow)+b*bow;p=p*(1-k)+hi[...,:3]*k;cv2.imwrite(sys.argv[2],p.clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/'+sys.argv[2].split('/')[-1].replace('.png','.jpg'),cv2.resize(p.clip(0,255).astype(np.uint8),(720,1280),interpolation=cv2.INTER_AREA),[1,93]);print('finished',sys.argv[2],'%.0f s'%(time.time()-t))
