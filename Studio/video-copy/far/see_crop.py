# crop.py out folder x0 y0 x1 y1 cols scale ids...   (video coordinates of the tall working pictures r1/ext)
import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
S='/tmp/claude-0/s/518830892029/scratchpad/r1/'
out,fo=sys.argv[1:3];x0,y0,x1,y1=[int(v) for v in sys.argv[3:7]];n=int(sys.argv[7]);sc=float(sys.argv[8]);ids=[int(v) for v in sys.argv[9:]]
r=[]
for i in ids:
    m=cv2.imread((S if not fo.startswith('/') else '')+fo+f'/{i:03d}.png')
    m=m[int((y0+104)*1.5):int((y1+104)*1.5),int((x0+48)*1.5):int((x1+48)*1.5)]
    m=cv2.resize(m,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC if sc>1 else cv2.INTER_AREA)
    cv2.putText(m,str(i),(6,26),0,.9,(0,0,0),5);cv2.putText(m,str(i),(6,26),0,.9,(255,255,255),2);r.append(m)
while len(r)%n:r.append(np.zeros_like(r[0]))
r=[np.hstack([cv2.copyMakeBorder(v,2,2,2,2,cv2.BORDER_CONSTANT) for v in r[k:k+n]]) for k in range(0,len(r),n)]
o=np.vstack(r);cv2.imwrite(out,o,[1,92]);print(o.shape)
