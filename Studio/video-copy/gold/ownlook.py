# ownlook.py out.jpg pictures... : laundry room, the owner's own video (upper row) beside the film of the game (lower row, with the strips round it), same size: are the colours the same?
import sys;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'gold');sys.path.insert(0,D+'bw/pylib')
import cv2,numpy as np,os
SN=os.environ.get('SN','r2/stage/sn_new');W=int(os.environ.get('W','300'));R=[]
for f in [int(v) for v in sys.argv[2:]]:
    a=cv2.imread(D+f'bw/r2/n/{f:03d}.png');h,w=a.shape[:2];s=cv2.imread(D+f'{SN}/{f:03d}.jpg');M=cv2.resize(cv2.transpose(s[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA);t=np.vstack([s[880:984,600:1176],M,s[888:1056,8:584]])
    A=np.full((t.shape[0],576,3),255,np.uint8);b=cv2.resize(a,(480,round(480*h/w)),interpolation=cv2.INTER_AREA)[:848];A[104:104+b.shape[0],48:528]=b;cv2.putText(A,str(f),(60,60),0,1.4,(0,0,0),4)
    R.append(cv2.resize(np.vstack([A[90:960],t[:1000]]),(W,round(W*1870/576)),interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.hstack([cv2.copyMakeBorder(r,0,0,0,6,cv2.BORDER_CONSTANT,value=(255,255,255)) for r in R]),[1,91])
