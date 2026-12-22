# ringlook.sh x pictures(10)... : ring moments steered to x above, the untouched video below -> a3.jpg (first five) b3.jpg (last five)
T=/tmp/claude-0/s/336304574931/scratchpad/bw/bw; cd $T/edge; x=$1; shift
(COLS=10 bash zoomlook.sh $T/edge/a1.jpg $x 480 860 0 1000 "$@" & COLS=10 bash zoomlook.sh $T/edge/a2.jpg 0 480 860 0 1000 "$@" & wait)
python3 -I -c "
import sys;sys.path.insert(0,'$T/bw/pylib')
import cv2,numpy as np
a=cv2.imread('$T/edge/a1.jpg');b=cv2.imread('$T/edge/a2.jpg');w=a.shape[1]//2
R=[a[:,:w],b[:,:w],a[:,w:],b[:,w:]]
cv2.imwrite('$T/edge/a3.jpg',cv2.resize(np.vstack(R[:2]),None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA),[1,90]);cv2.imwrite('$T/edge/b3.jpg',cv2.resize(np.vstack(R[2:]),None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA),[1,90])"
