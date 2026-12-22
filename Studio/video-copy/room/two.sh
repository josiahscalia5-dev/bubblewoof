# two.sh out a b c d ... : previews, two programs at a time
cd /tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2
o=$1; shift; a=(); b=(); i=0
for f in "$@"; do if [ $((i/2%2)) = 0 ]; then a+=($f); else b+=($f); fi; i=$((i+1)); done
python3 -I look2.py k1.jpg ${a[@]} & python3 -I look2.py k2.jpg ${b[@]} & wait
python3 -I -c "
import sys
sys.path.insert(0,'/tmp/claude-0/s/058206007938/scratchpad/bw/bw/pylib')
import cv2,numpy as np
cv2.imwrite('$o',np.vstack([cv2.imread(f'k{i}.jpg') for i in(1,2)]),[1,86])"
