# warmlook.py out.jpg pictures... : the owner's own video | what warm() makes of it | how much it changes: gold becomes warmer, the rainbow stays as it is
import sys;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'gold');sys.path.insert(0,D+'bw/pylib')
import cv2,numpy as np,gold
from multiprocessing import Pool
def one(q):
    f,o=q;M=cv2.transpose(o[0:864,0:1272]).astype(np.float32)/255;him=gold.himat(o,gold.X1,gold.Y1);w=gold.warm(M,np.maximum(him,gold.wings(f,gold.X1,gold.Y1)),gold.bow(M));d=np.abs(w-M).max(-1,keepdims=True).repeat(3,2)*4;t=[cv2.resize(v[:,72:792].clip(0,1),(250,442),interpolation=cv2.INTER_AREA) for v in (M,w,d)];t=(np.vstack(t)*255).astype(np.uint8);cv2.putText(t,'%d  %.2f'%(f,gold.bow(M)),(6,24),0,.8,(255,255,255),2);return t
if __name__=='__main__':
    want=[int(v) for v in sys.argv[2:]];J=[(f,o.copy()) for f,o in gold.frames(0,max(want)+1) if f in want]
    with Pool(4) as P:cv2.imwrite(sys.argv[1],np.hstack(P.map(one,J,chunksize=1)),[1,90])
