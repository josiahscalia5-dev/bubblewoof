# him.py OUT A009 B048 ... : cuts him out of raw pictures (A = tA, B = tB, 1-based) with the free model BiRefNet lite, run by OpenVINO. Writes OUT/A009.png = his cover (0..255), same size as the picture. Finished ones are skipped
import sys,os,time; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pl_ov"); sys.path.insert(1,S+"bw/pylib"); os.environ["OPENVINO_TELEMETRY_OPT_OUT"]="1"
import cv2,numpy as np,openvino as ov
O=S+"wan/"+sys.argv[1]+"/"; os.makedirs(O,exist_ok=True); J=[j for j in sys.argv[2:] if not os.path.exists(O+j+".png")]; t=time.time()
c=ov.Core(); m=c.read_model(S+"bw/dl/m_lite/model.onnx"); m.reshape([1,3,1024,1024]); r=c.compile_model(m,"CPU",{"INFERENCE_PRECISION_HINT":"bf16","INFERENCE_NUM_THREADS":4,"PERFORMANCE_HINT":"LATENCY"}); print("model ready %.0f s"%(time.time()-t),flush=True)
SRC=os.environ.get("SRC",S+"wan/t%s/%03d.png"); x0,y0,s=[int(v) for v in os.environ.get("BOX","40,330,400").split(",")]
for j in J:
    a=cv2.imread(SRC%(j[0],int(j[1:]))); q=cv2.resize(a[y0:y0+s,x0:x0+s],(1024,1024),interpolation=cv2.INTER_CUBIC)
    x=((q[...,::-1].astype(np.float32)/255-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32); y=np.asarray(r([x])[r.outputs[-1]],np.float32).squeeze()
    if y.min()<-.01 or y.max()>1.01: y=1/(1+np.exp(-y))
    k=np.zeros(a.shape[:2],np.float32); h=min(s,a.shape[0]-y0); w=min(s,a.shape[1]-x0); k[y0:y0+h,x0:x0+w]=cv2.resize(y,(s,s),interpolation=cv2.INTER_AREA)[:h,:w]; cv2.imwrite(O+j+".png",(k*255).clip(0,255).round().astype(np.uint8))
ok=sum(os.path.exists(O+j+".png") for j in sys.argv[2:]); print(f"{ok} of {len(sys.argv)-2} cut-outs are there, %.0f s for {len(J)} new"%(time.time()-t))
