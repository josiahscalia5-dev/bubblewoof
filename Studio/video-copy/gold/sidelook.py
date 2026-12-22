# sidelook.py out.jpg pictures... : laundry room, the edges between the video and the strips beside it: before (upper row) and after (lower row), left and right edge of every picture, with the strips above and below
import sys;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'gold');sys.path.insert(0,D+'bw/pylib')
import cv2,numpy as np,gold
from multiprocessing import Pool
def tall(s):                                     # 1 pixel for a film pixel, x -48..528, y -104..1016
    M=cv2.resize(cv2.transpose(s[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA);return np.vstack([s[880:984,600:1176],M,s[888:1056,8:584]])
def one(q):
    f,o=q;A,B=tall(o),tall(gold.fix(f,o));R=[]
    for t in (A,B):
        t=np.hstack([t[:,0:112],np.full((t.shape[0],4,3),255,np.uint8),t[:,464:576]]);R.append(t)
    cv2.putText(R[0],str(f),(4,22),0,.7,(255,255,255),2);return np.vstack([cv2.copyMakeBorder(t,0,6,0,10,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in R])
if __name__=='__main__':
    want=[int(v) for v in sys.argv[2:]];jobs=[(f,o.copy()) for f,o in gold.frames(0,max(want)+1) if f in want]
    with Pool(4) as P:R=P.map(one,jobs,chunksize=1)
    cv2.imwrite(sys.argv[1],np.hstack(R),[1,90]);print(np.hstack(R).shape)
