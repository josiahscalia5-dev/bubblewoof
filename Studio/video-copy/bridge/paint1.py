# paint1.py name seeds... : asks for the gap (window of 512 columns round it), several tries -> try_SEED.png
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam');sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/sd')
from cl import *
from ask import *
o=cv2.imread('canvas.png');m=cv2.imread('canvas_m.png',0);x0=408+80-256;q=o[:,x0:x0+512].copy();k=m[:,x0:x0+512].copy()
PR='inside a tunnel of purple and pink knitted wool, glass tube with pink bubbles and golden base, pink foam clouds along a golden pool edge, turquoise water, warm lights, 3d animated movie, highly detailed'
O=[(s,put(cv2,f'gap{s}',q,k,PR,seed=int(s))) for s in sys.argv[1:]]
for s,p in O:r=get(cv2,p,100);cv2.imwrite(f'try_{s}.png',r);print(s,flush=True)
