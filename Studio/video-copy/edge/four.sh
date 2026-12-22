# four.sh y0 y1 x0 x1 columns pictures... : Room 1 steered to 80, 40, -40, -80 (four rows) -> a3.jpg
T=/tmp/claude-0/s/336304574931/scratchpad/bw/bw; cd $T/edge; y0=$1; y1=$2; x0=$3; x1=$4; export COLS=$5; shift 5
(bash zoomlook.sh $T/edge/a1.jpg 80 $y0 $y1 $x0 $x1 "$@" & bash zoomlook.sh $T/edge/a2.jpg 40 $y0 $y1 $x0 $x1 "$@" & wait); (bash zoomlook.sh $T/edge/a4.jpg -40 $y0 $y1 $x0 $x1 "$@" & bash zoomlook.sh $T/edge/a5.jpg -80 $y0 $y1 $x0 $x1 "$@" & wait)
python3 -I -c "
import sys;sys.path.insert(0,'$T/bw/pylib')
import cv2,numpy as np
A=[cv2.imread('$T/edge/'+n) for n in ('a1.jpg','a2.jpg','a4.jpg','a5.jpg')];cv2.imwrite('$T/edge/a3.jpg',np.vstack(A),[1,88])"
