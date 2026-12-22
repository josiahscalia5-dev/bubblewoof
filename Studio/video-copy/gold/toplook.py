# toplook.py out.jpg pictures... : laundry room, the upper part with the strips round the video: with the ring strips of ringtop.py (upper row) and without them (lower row). COLS=9 W=280 Y=300
import sys,os;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'gold');sys.path.insert(0,D+'bw/pylib')
import cv2,numpy as np,gold
from multiprocessing import Pool
RT=gold.RT;W=int(os.environ.get('W','280'));Y=int(os.environ.get('Y','300'));COLS=int(os.environ.get('COLS','9'))
def one(q):
    f,o=q;R=[]
    for z in (RT,{}):
        gold.RT=z;s=gold.fix(f,o);M=cv2.resize(cv2.transpose(s[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA);t=np.vstack([s[880:984,600:1176],M])[:104+Y];t=cv2.resize(t,(W,round(W*t.shape[0]/576)),interpolation=cv2.INTER_AREA);cv2.putText(t,str(f)+('' if z is RT else ' old'),(5,20),0,.6,(255,255,255),2);R.append(t)
    return cv2.copyMakeBorder(np.vstack(R),0,8,0,5,cv2.BORDER_CONSTANT,value=(255,255,255))
if __name__=='__main__':
    want=[int(v) for v in sys.argv[2:]];J=[(f,o.copy()) for f,o in gold.frames(0,max(want)+1) if f in want]
    with Pool(4) as P:R=P.map(one,J,chunksize=1)
    while len(R)%COLS:R.append(np.full_like(R[0],255))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+COLS]) for i in range(0,len(R),COLS)]),[1,90])
