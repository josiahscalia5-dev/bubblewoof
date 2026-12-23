# cutsheet.py DIR OUT.jpg n-n,n-n : all cut-outs of him on green, small
import sys,os; os.environ["OPENCV_LOG_LEVEL"]="ERROR"; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); import cv2,numpy as np
d,out,L=sys.argv[1:4]; R=[]; f=float(sys.argv[4]) if len(sys.argv)>4 else .5; c=int(sys.argv[5]) if len(sys.argv)>5 else 16
for q in L.split(","):
    a,b=[int(v) for v in(q.split("-") if "-" in q else (q,q))]
    for n in range(a,b+1):
        P=cv2.imread(f"c/{n:03d}.png").astype(np.float32); m=cv2.imread(f"{d}/{n:03d}.png",0).astype(np.float32)[...,None]/255; ys=np.flatnonzero((m[...,0]>.5).any(1)); xs=np.flatnonzero((m[...,0]>.5).any(0)); x0=max(0,min(480-280,int((xs[0]+xs[-1])/2-140))); y0=max(0,min(848-190,int(ys[-1]-170))); Q=(P*m+np.array([60,120,60])*(1-m)).astype(np.uint8)[y0:y0+190,x0:x0+280]; Q=cv2.resize(Q,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); cv2.putText(Q,str(n),(3,13),0,.45,(255,255,255),1); R.append(Q)
R+=[R[0]*0]*(-len(R)%c); cv2.imwrite(out,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,88])
