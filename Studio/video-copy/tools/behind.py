# the same picture with only him taken out (trail, foam and splash stay) -> lay/b<frame>.png
import sys
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lama import *
f=int(sys.argv[1]);g=float(sys.argv[2])
E=cv2.imread(f'ext/{f:03d}.png').astype(np.float32)/255
A=matte(f);b=box(55,335,425,705)
E[b]=lama(E[b],grow(A>.03,g)[b],1);save(f'lay/b{f:03d}.png',E)
