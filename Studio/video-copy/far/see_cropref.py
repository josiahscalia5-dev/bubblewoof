# cropref.py out x0 y0 x1 y1 cols scale ids...   the approved video, in the film's own coordinates (480x848), at 1.5 like r1/ext
import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
out=sys.argv[1];x0,y0,x1,y1=[int(v) for v in sys.argv[2:6]];n=int(sys.argv[6]);sc=float(sys.argv[7]);ids=[int(v) for v in sys.argv[8:]]
r=[]
for i in ids:
    m=cv2.imread(S+f'full/{i:04d}.png')
    M=np.float32([[2.25/1.5,0,2.25*x0],[0,2.25/1.5,2.25*y0+6]])
    m=cv2.warpAffine(m,M,(int((x1-x0)*1.5),int((y1-y0)*1.5)),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT)
    m=cv2.resize(m,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC if sc>1 else cv2.INTER_AREA)
    cv2.putText(m,'ref '+str(i),(6,26),0,.9,(0,0,0),5);cv2.putText(m,'ref '+str(i),(6,26),0,.9,(255,255,255),2);r.append(m)
while len(r)%n:r.append(np.zeros_like(r[0]))
r=[np.hstack([cv2.copyMakeBorder(v,2,2,2,2,cv2.BORDER_CONSTANT) for v in r[k:k+n]]) for k in range(0,len(r),n)]
o=np.vstack(r);cv2.imwrite(out,o,[1,92]);print(o.shape)
