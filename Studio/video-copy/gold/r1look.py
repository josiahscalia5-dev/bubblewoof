import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1/'
def ext(f):return cv2.imread(D+f'ext/{f:03d}.png')
a=ext(48);print('ext',a.shape)
R=[ext(f)[round((104+300)*1.5):round((104+760)*1.5),0:round(260*1.5)] for f in range(42,55,2)];cv2.imwrite(sys.argv[1],np.hstack(R),[1,90])
R=[cv2.resize(ext(f)[:, -round(200*1.5):],None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA) for f in range(94,116,2)];cv2.imwrite(sys.argv[2],np.hstack(R),[1,90])
