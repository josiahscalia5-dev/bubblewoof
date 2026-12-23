import sys,time; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np; exec(open(S+"wan/speed.py").read().split("def one")[0].split("cv2.setNumThreads(1)")[1]); cv2.setNumThreads(4)
D=np.load(S+"wan/match.npy"); print("ride 46..50 against A1:",D[46:51,0].round(1),"  ride 94..98:",D[94:99,0].round(1))
def fit(a,b):      # zoom and shift between two pictures' walls
    g=[cv2.cvtColor(q,cv2.COLOR_BGR2GRAY) for q in(a,b)]; f=cv2.DISOpticalFlow_create(2).calc(*g,None); F=f[30:330:6,15:465:6].reshape(-1,2); return np.median(np.hypot(F[:,0],F[:,1]))
B=pic("tB",65); print("B end against ride:",{k:round(float(fit(B,ride(k))),2) for k in range(143,153)}); A=pic("tA",1); print("A start against ride:",{k:round(float(fit(A,ride(k))),2) for k in range(45,52)})
cv2.imwrite(S+"wan/seam2.jpg",np.hstack([ride(48),A,B,ride(146)]),[1,92])
import onnxruntime as ort; so=ort.SessionOptions(); so.intra_op_num_threads=4
for n in("m_general","m_lite"):
    G=ort.InferenceSession(S+f"bw/dl/{n}/model.onnx",so,providers=["CPUExecutionProvider"]); i=G.get_inputs()[0]; c=B[300:620,80:400]; t=time.time(); y=G.run(None,{i.name:(c[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None].copy()})[0]; dt=time.time()-t; print(n,i.shape,"->",y.shape,"%.2f s for 320x320, whole picture about %.1f s"%(dt,dt*480*832/320/320))
