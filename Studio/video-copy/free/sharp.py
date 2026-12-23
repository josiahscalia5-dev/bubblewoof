# sharp.py PART PARTS THREADS : new pictures 480x832 -> 720x1248, same free sharpener as for the ride (Real-ESRGAN general, OpenVINO)
import sys,os,time; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pl_ov"); sys.path.insert(1,S+"bw/pylib"); os.environ["OPENVINO_TELEMETRY_OPT_OUT"]="1"
import cv2,numpy as np,openvino as ov
q,n,th=map(int,sys.argv[1:4]); os.makedirs(S+"wan/n30s",exist_ok=True); L=sorted(os.listdir(S+"wan/n30"))[q::n]; L=L[:int(sys.argv[4])] if len(sys.argv)>4 else L
c=ov.Core(); m=c.read_model(S+"bw/dl/m_general/model.onnx"); m.reshape([1,3,832,480]); r=c.compile_model(m,"CPU",{"INFERENCE_PRECISION_HINT":"bf16","INFERENCE_NUM_THREADS":th,"PERFORMANCE_HINT":"LATENCY"}); o=r.output(0); t=time.time()
for f in L:
    im=cv2.imread(S+"wan/n30/"+f); y=r([np.ascontiguousarray((im[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None])])[o][0].transpose(1,2,0)[...,::-1]
    y=np.clip(cv2.resize(y,(720,1248),interpolation=cv2.INTER_AREA),0,1)*255; b=cv2.resize(im,(720,1248),interpolation=cv2.INTER_CUBIC).astype(np.float32); y+=cv2.GaussianBlur(b,(0,0),10)-cv2.GaussianBlur(y,(0,0),10)      # keep the film's own colours
    cv2.imwrite(S+"wan/n30s/"+f,(y*.85+b*.15).clip(0,255).round().astype(np.uint8))
print("part",q,len(L),"pictures %.2f s each"%((time.time()-t)/len(L)))
