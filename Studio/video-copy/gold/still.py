# still.py : what stands still in the flowing water at the lower edge (faint flat lines) -> still.npy (864 wide, rows y 780..930 at K=1.5), still.jpg
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/';A=[]
for f in range(0,361):
    if 24<=f<=40:continue
    o=cv2.imread(D+f'bw/r2/stage/sn/{f:03d}.jpg');M=cv2.transpose(o[0:864,0:1272]);L=cv2.resize(o[888:1056,8:584],(864,252),interpolation=cv2.INTER_CUBIC);A.append(np.vstack([M[750*3//2:],L])[:285].astype(np.float32))
A=np.array(A);print(A.shape);m=np.median(A,0)                                       # rows y 750..940
def hp(v):return cv2.GaussianBlur(v,(0,0),sigmaX=30,sigmaY=.8)-cv2.GaussianBlur(v,(0,0),sigmaX=30,sigmaY=16)
B=np.median(np.array([hp(a) for a in A]),0);print('strength',np.abs(B).max(),[ (int(750+i/1.5),B[i,600].round(1).tolist()) for i in range(60,220,8)])
np.save('still.npy',B.astype(np.float32));cv2.imwrite('still.jpg',np.vstack([m,np.clip(128+B*12,0,255),A[100],np.clip(A[100]-B,0,255)]),[1,92])
