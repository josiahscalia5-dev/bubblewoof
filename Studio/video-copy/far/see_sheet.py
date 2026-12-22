import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
out=sys.argv[1];pat=sys.argv[2];w=int(sys.argv[3]);n=int(sys.argv[4]);ids=[int(v) for v in sys.argv[5:]]
r=[]
for i in ids:
    m=cv2.imread(pat%i);m=cv2.resize(m,(w,int(m.shape[0]*w/m.shape[1])),interpolation=cv2.INTER_AREA);cv2.putText(m,str(i),(6,24),0,.8,(0,0,0),4);cv2.putText(m,str(i),(6,24),0,.8,(255,255,255),2);r.append(cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT))
while len(r)%n:r.append(np.zeros_like(r[0]))
o=np.vstack([np.hstack(r[k:k+n]) for k in range(0,len(r),n)]);cv2.imwrite(out,o,[1,90]);print(o.shape)
