import sys,os; os.environ["OPENCV_LOG_LEVEL"]="ERROR"; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); import cv2,numpy as np
R=[]
for n in [int(v) for v in sys.argv[2].split(",")]:
    P=cv2.imread(f"c/{n:03d}.png").astype(np.float32); m=cv2.imread(f"{sys.argv[3]}/{n:03d}.png",0).astype(np.float32)[...,None]/255; Q=(P*m+np.array([60,120,60])*(1-m)); b,g,r=P[...,0],P[...,1],P[...,2]; fur=((r-g>95)&(g<128)&(r>150)).astype(np.float32)[...,None]*np.array([255,255,255])
    q=np.vstack([P[470:620,90:390],Q[470:620,90:390],fur[470:620,90:390]]).astype(np.uint8).copy(); cv2.putText(q,str(n),(5,20),0,.6,(255,255,255),2); R.append(q)
c=8; R+=[R[0]*0]*(-len(R)%c); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,88])
