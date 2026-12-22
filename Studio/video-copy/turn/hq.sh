#!/bin/bash
cd "$(dirname "$0")"; (timeout 110 node single.cjs 1.5 '{"n":6}' h1 .12 h2 .24 & timeout 110 node single.cjs 1.5 '{"n":6}' h3 .48 h4 .56 & timeout 110 node single.cjs 1.5 '{"n":6}' h5 .66 h6 .78 & wait)
python3 -I - <<'PY'
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
r=[]
for i in range(1,7):
    a=cv2.imread(f'h{i}.png');x0,y0=int((48+60)*1.5),int((104+270)*1.5);r.append(a[y0:y0+600,x0:x0+540])
cv2.imwrite('hq.jpg',np.vstack([np.hstack(r[:3]),np.hstack(r[3:])]),[1,90])
PY
