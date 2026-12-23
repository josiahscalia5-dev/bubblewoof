# srov.py : like r1/sr.py, same model (Real-ESRGAN general, free), run with OpenVINO, which is much faster on processors with AMX. python3 -I would hide the path, so the folders are given here.
#   python3 g/srov.py OUT WIDTH THREADS SRC PRECISION(bf16|f32) f1 f2 ... | FROM-TO
import sys,time,os; S='/tmp/claude-0/s/518830892029/scratchpad/'; sys.path.insert(0,S+'pl_ov'); sys.path.insert(1,S+'bw/pylib'); os.environ["OPENVINO_TELEMETRY_OPT_OUT"]="1"
import cv2,numpy as np,openvino as ov
out,W,th,src,pr=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]; L=[]
for v in sys.argv[6:]:
    if "-" in v: a,b=v.split("-"); L+=list(range(int(a),int(b)))
    else: L.append(int(v))
c=ov.Core(); m=c.read_model(S+'bw/dl/m_general/model.onnx'); im=cv2.imread(f'{src}/{L[0]:03d}.png'); h,w=im.shape[:2]; m.reshape([1,3,h,w]); n=c.compile_model(m,"CPU",{"INFERENCE_PRECISION_HINT":pr,"INFERENCE_NUM_THREADS":th,"PERFORMANCE_HINT":"LATENCY"}); r=n.create_infer_request(); o=n.output(0); H=round(W*h/w); t0=time.time(); done=0
for f in L:
    if os.path.exists(f'{out}/{f:03d}.png') and os.environ.get("AGAIN")!="1": continue
    im=cv2.imread(f'{src}/{f:03d}.png'); x=(im[...,::-1].astype(np.float32)/255.).transpose(2,0,1)[None]; y=r.infer([np.ascontiguousarray(x)])[o][0].transpose(1,2,0); y=cv2.resize(np.clip(y,0,1),(W,H),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{out}/{f:03d}.png',(y[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1]); done+=1
print(done,'pictures',round((time.time()-t0)/max(done,1),2),'s each',flush=True)
