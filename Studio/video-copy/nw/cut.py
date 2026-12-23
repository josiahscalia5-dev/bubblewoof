# cut.py OUTDIR picture... : cuts him out of the film pictures with the free model ISNet (from the package @imgly/background-removal-node)
import sys,os; S=sys.argv[1]; S=S if os.path.isdir(S+"/pylib") else S+"/bw"; sys.path.insert(0,S+"/pylib")      # S = workshop folder
import numpy as np,cv2,onnxruntime as ort,time
out=sys.argv[2]; os.makedirs(out,exist_ok=True); nums=[int(v) for v in sys.argv[3].split(",")] if "," in sys.argv[3] or len(sys.argv)<5 else list(range(int(sys.argv[3]),int(sys.argv[4])))
box=[int(v) for v in (sys.argv[5] if len(sys.argv)>5 else "40,350,440,750").split(",")]
o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get("T","4")); s=ort.InferenceSession(S+"/dl/m_isnet/model.onnx",o,providers=["CPUExecutionProvider"]); i=s.get_inputs()[0]
if not out.endswith("q"): print(i.name,i.shape,i.type,[x.shape for x in s.get_outputs()])
for n in nums:
    im=cv2.imread(f"n/{n:03d}.png"); x0,y0,x1,y1=box; c=im[y0:y1,x0:x1]; a=cv2.cvtColor(cv2.resize(c,(1024,1024),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB).astype(np.float32)
    t=time.time(); y=s.run(None,{i.name:((a-128)/256).transpose(2,0,1)[None]})[0].squeeze(); y=cv2.resize(np.clip(y,0,1).astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    m=np.zeros(im.shape[:2],np.uint8); m[y0:y1,x0:x1]=(y*255).round().astype(np.uint8); cv2.imwrite(f"{out}/{n:03d}.png",m)
    if n==nums[0]: print("seconds per picture %.1f"%(time.time()-t))
