# up.py part parts [first last] : the pictures of the opening (1-228 girl, 229-398 whirlpool.mp4) sharpened like the rooms (Real-ESRGAN general v3), 720 wide -> up/NNNN.png
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open')
from cam import *
import onnxruntime as ort,time
if __name__=='__main__':
    p,q=int(sys.argv[1]),int(sys.argv[2]);a,b=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (1,398)
    o=ort.SessionOptions();o.intra_op_num_threads=1;o.inter_op_num_threads=1;o.log_severity_level=3;s=ort.InferenceSession(f'{S}/dl/m_general/model.onnx',o,providers=['CPUExecutionProvider']);i=s.get_inputs()[0];os.makedirs(S+'/open/up',exist_ok=True)
    if p==0:print(i.shape,flush=True)
    for n in range(a+p,b+1,q):
        f=f'{S}/open/up/{n:04d}.png'
        if os.path.exists(f):continue
        t=time.time();x=P(n)[...,::-1].astype(np.float32)/255;x=cv2.copyMakeBorder(x,16,16,16,16,cv2.BORDER_REFLECT_101)
        if isinstance(i.shape[2],int):
            Z=i.shape[2];Q=20;h,w=x.shape[:2];ys=[0]
            while ys[-1]+Z<h:ys.append(min(ys[-1]+Z-2*Q,h-Z))
            xs=[0]
            while xs[-1]+Z<w:xs.append(min(xs[-1]+Z-2*Q,w-Z))
            O=np.zeros((h*4,w*4,3),np.float32);N=np.zeros((h*4,w*4,1),np.float32);r=np.minimum(np.arange(Z*4)+1,(np.arange(Z*4)+1)[::-1]).clip(0,Q*4)/(Q*4);wm=(r[:,None]*r[None])[...,None]+1e-4
            for y in ys:
                for z in xs:
                    v=s.run(None,{i.name:x[y:y+Z,z:z+Z].transpose(2,0,1)[None]})[0][0].transpose(1,2,0);O[y*4:(y+Z)*4,z*4:(z+Z)*4]+=v*wm;N[y*4:(y+Z)*4,z*4:(z+Z)*4]+=wm
            r=O/N
        else:r=s.run(None,{i.name:x.transpose(2,0,1)[None]})[0][0].transpose(1,2,0)
        r=cv2.resize(np.clip(r[64:-64,64:-64],0,1),(720,1272),interpolation=cv2.INTER_AREA);cv2.imwrite(f+'.tmp.png',(r[...,::-1]*255+.5).astype(np.uint8));os.replace(f+'.tmp.png',f)
        print(n,round(time.time()-t,1),'s',flush=True)
