import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/far')
from base import *
C=np.load(S+'/far/color.npy')
out=sys.argv[1];sc=float(sys.argv[2]);n=int(sys.argv[3]);r=[]
for a in sys.argv[4:]:
    i,x0,y0,x1,y1=[int(v) for v in a.split(',')]
    p=[]
    for m,l in((ext(i),'film'),(ref(i)@C[:,:3].T+C[:,3],'ref')):
        m=m[int((y0-Y0)*K):int((y1-Y0)*K),int((x0-X0)*K):int((x1-X0)*K)];m=np.clip(cv2.resize(m,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC),0,255).astype(np.uint8)
        cv2.putText(m,f'{l} {i}',(6,22),0,.7,(0,0,0),4);cv2.putText(m,f'{l} {i}',(6,22),0,.7,(255,255,255),2);p.append(m)
    r.append(cv2.copyMakeBorder(np.vstack(p),2,2,2,2,cv2.BORDER_CONSTANT))
h=max(v.shape[0] for v in r);w=max(v.shape[1] for v in r);r=[cv2.copyMakeBorder(v,0,h-v.shape[0],0,w-v.shape[1],cv2.BORDER_CONSTANT) for v in r]
while len(r)%n:r.append(r[0]*0)
o=np.vstack([np.hstack(r[k:k+n]) for k in range(0,len(r),n)]);show(out,o);print(o.shape)
