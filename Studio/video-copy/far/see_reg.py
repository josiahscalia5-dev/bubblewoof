import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
for i in (20,70,100,140):
    a=cv2.imread(S+f'orig1/{i:04d}.png');b=cv2.imread(S+f'full/{i:04d}.png')
    # template: original enlarged to 1080x1908 ; find affine into reference 1080x1920
    A=cv2.GaussianBlur(cv2.cvtColor(cv2.resize(a,(1080,1908),interpolation=cv2.INTER_CUBIC),6).astype(np.float32),(0,0),2);B=cv2.GaussianBlur(cv2.cvtColor(b,6).astype(np.float32),(0,0),2)
    m=np.full(B.shape,255,np.uint8);m[430:700,100:800]=0;m[1700:]=0
    W=np.array([[1,0,0],[0,1920/1908,0]],np.float32);cc,W=cv2.findTransformECC(A,B,W,cv2.MOTION_AFFINE,(3,100,1e-7),m,5);print(i,round(cc,4),np.round(W,4).tolist())
