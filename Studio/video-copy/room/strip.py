# strip.py out start... : twelve pictures in a row of the place where he was, without him
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
rows=[]
for s in map(int,sys.argv[2:]):
    r=[]
    for f in range(s,min(361,s+12)):
        c=cv2.imread(f'cw/{f:03d}.png')[60:440,150:430];c=cv2.resize(c,(192,260),interpolation=cv2.INTER_AREA);cv2.putText(c,str(f),(3,13),0,.42,(255,255,255),1);r.append(c)
    rows.append(np.hstack(r+[np.zeros_like(r[0])]*(12-len(r))))
cv2.imwrite(sys.argv[1],np.vstack(rows),[1,88])
