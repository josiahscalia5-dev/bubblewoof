import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
S='/tmp/claude-0/s/518830892029/scratchpad/r1/'
out=sys.argv[1];ids=[int(v) for v in sys.argv[2:]]
rows=[]
for i in ids:
    m=cv2.imread(S+f'up/{i:03d}.png');m=m[int(40*2.25):int(330*2.25)];cv2.putText(m,str(i),(8,30),0,1,(255,255,255),2);rows.append(m)
n=2;rows=[np.hstack(rows[k:k+n]) for k in range(0,len(rows),n)];w=max(r.shape[1] for r in rows);rows=[cv2.copyMakeBorder(r,0,6,0,w-r.shape[1],0) for r in rows];o=np.vstack(rows);o=cv2.resize(o,None,fx=2000/o.shape[1],fy=2000/o.shape[1],interpolation=cv2.INTER_AREA);cv2.imwrite(out,o,[1,90]);print(o.shape)
