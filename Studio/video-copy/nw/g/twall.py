# twall.py : how the film's wall moves from picture to picture during the camera's way (affine, film px) -> bw/cam/wallmove.npz (fwd_g: picture g -> g+1, back_g: g+1 -> g). Was missing in the workshop, measured again.
import sys; W="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,W+"pylib"); import cv2,numpy as np
cv2.setNumThreads(1); g=lambda n:cv2.cvtColor(cv2.imread(W+f"cam/ext/{n}.png"),cv2.COLOR_BGR2GRAY); A=np.array([[1.5,0,72],[0,1.5,156],[0,0,1.]]); I=np.linalg.inv(A); o={}; sift=cv2.SIFT_create(3000); m=np.zeros((1680,864),np.uint8); m[60:660]=255; D={n:sift.detectAndCompute(g(n),m) for n in range(154,207)}
for n in range(154,206):
    (k1,d1),(k2,d2)=D[n],D[n+1]; mt=[p for p,q in cv2.BFMatcher().knnMatch(d1,d2,k=2) if p.distance<.75*q.distance]; p=np.float32([k1[i.queryIdx].pt for i in mt]); q=np.float32([k2[i.trainIdx].pt for i in mt]); M,i=cv2.estimateAffine2D(p,q,ransacReprojThreshold=3.); F=I@np.vstack([M,[0,0,1]])@A; o[f"fwd_{n}"]=F[:2]; o[f"back_{n}"]=np.linalg.inv(F)[:2]
    if n%4==2: print(n,int(i.sum()),"dx",round(float((np.linalg.inv(F)@[240,330,1])[0]-240),1))
o["fwd_206"]=np.eye(3)[:2]; o["back_206"]=np.eye(3)[:2]; np.savez(W+"cam/wallmove.npz",**o)
