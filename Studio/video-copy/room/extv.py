import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
r=[]
for f in sys.argv[2:]:
    a=cv2.imread(f'ext/{int(f):03d}.png');h,w=a.shape[:2]
    for (px,py) in((0,0),(480,0),(0,848),(480,848)):
        X,Y=round((px+MX)*K),round((py+MT)*K);cv2.line(a,(X-9,Y),(X+9,Y),(255,255,255),2);cv2.line(a,(X,Y-9),(X,Y+9),(255,255,255),2)
    r.append(cv2.resize(a,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA));r.append(np.zeros((r[-1].shape[0],4,3),np.uint8))
cv2.imwrite(sys.argv[1],np.hstack(r[:-1]),[1,88])
