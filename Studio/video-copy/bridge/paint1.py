# paint1.py seeds... : paints the gap (window of 512 columns round it), several tries -> try_SEED.png
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/sd')
from fill import *
W='/tmp/claude-0/s/518830892029/scratchpad/bridge/';o=cv2.imread(W+'canvas.png');m=cv2.imread(W+'canvas_m.png',0);x0=408+80-256;q=o[:,x0:x0+512].copy();k=m[:,x0:x0+512].copy()
PR='inside a tunnel of purple and pink knitted wool, glass tube with pink bubbles and golden base, pink foam clouds along a golden pool edge, turquoise water, warm lights, 3d animated movie, highly detailed'
f=Fill(int(sys.argv[1]))
for s in sys.argv[2:]:
    t=time.time();r=f(q,k,PR,seed=int(s),steps=8,cfg=1.5);cv2.imwrite(W+f'try_{s}.png',r);print(s,round(time.time()-t),'s',flush=True)
