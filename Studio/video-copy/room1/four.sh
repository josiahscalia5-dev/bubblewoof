# four.sh out frames... : previews (clean / steered left / steered right), four programs at a time
cd /tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1
o=$1; shift; n=$#; q=$(( (n+3)/4 )); i=0
while [ $# -gt 0 ]; do a=(); for ((j=0;j<q&&$#>0;j++)); do a+=($1); shift; done; python3 -I look2.py k_$i.jpg ${a[@]} & i=$((i+1)); done; wait
python3 -I -c "
import sys
sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
v=[cv2.imread(f'k_{i}.jpg') for i in range($i)];w=max(a.shape[1] for a in v);cv2.imwrite('$o',np.vstack([cv2.copyMakeBorder(a,0,0,0,w-a.shape[1],cv2.BORDER_CONSTANT) for a in v]),[1,86])"
