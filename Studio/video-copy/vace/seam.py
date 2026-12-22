import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
R=[]
for n in map(int,sys.argv[2:]):
    a=cv2.imread(D+f'bw/open/up/{n:04d}.png');t=cv2.imread(D+f'vace/strip/top/{n:04d}.png');b=np.vstack([cv2.resize(t,(720,156),interpolation=cv2.INTER_CUBIC),a])[0:330,:];R.append(b)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[:3]),np.hstack(R[3:6])]),[1,92])
