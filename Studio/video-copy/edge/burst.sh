# burst.sh : the game's own burst beside the video's own burst -> a3.jpg
T=/tmp/claude-0/s/336304574931/scratchpad/bw/bw; cd $T/edge
(COLS=9 bash zoomlook.sh $T/edge/a1.jpg 80 440 820 0 700 48 49 50 51 52 54 56 58 60 & COLS=9 bash zoomlook.sh $T/edge/a2.jpg 0 440 820 0 700 32 33 34 35 36 38 40 42 44 & COLS=9 bash zoomlook.sh $T/edge/a4.jpg -30 440 820 200 900 48 49 50 51 52 54 56 58 60 & wait); python3 -I -c "
import sys;sys.path.insert(0,'$T/bw/pylib')
import cv2,numpy as np
A=[cv2.imread('$T/edge/'+n) for n in ('a1.jpg','a2.jpg','a4.jpg')];cv2.imwrite('$T/edge/a3.jpg',np.vstack(A),[1,90])"
