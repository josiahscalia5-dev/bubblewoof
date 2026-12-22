# pair.py out x0 y0 x1 y1 cols scale ids...   own film (ext) above, approved video below
import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
R='/tmp/claude-0/s/518830892029/scratchpad/'
out=sys.argv[1];x0,y0,x1,y1=[int(v) for v in sys.argv[2:6]];n=int(sys.argv[6]);sc=float(sys.argv[7]);ids=[int(v) for v in sys.argv[8:]]
r=[]
for i in ids:
    a=cv2.imread(R+f'bw/r1/ext/{i:03d}.png')[int((y0+104)*1.5):int((y1+104)*1.5),int((x0+48)*1.5):int((x1+48)*1.5)]
    m=cv2.imread(R+f'ref/full/{i:04d}.png');M=np.float32([[1.5,0,2.25*x0],[0,1.5,2.25*y0+6]])
    b=cv2.warpAffine(m,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP)
    p=[]
    for m,l in((a,f'film {i}'),(b,f'ref {i}')):
        m=cv2.resize(m,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC if sc>1 else cv2.INTER_AREA)
        cv2.putText(m,l,(6,22),0,.7,(0,0,0),4);cv2.putText(m,l,(6,22),0,.7,(255,255,255),2);p.append(cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT))
    r.append(cv2.copyMakeBorder(np.vstack(p),2,2,2,2,cv2.BORDER_CONSTANT))
while len(r)%n:r.append(np.zeros_like(r[0]))
o=np.vstack([np.hstack(r[k:k+n]) for k in range(0,len(r),n)]);cv2.imwrite(out,o,[1,92]);print(o.shape)
