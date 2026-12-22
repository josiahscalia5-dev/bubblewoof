# see.py out.jpg pictures... : before | after of the whole picture (tall), side by side in two rows
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/gold')
from gold import *
want=[int(v) for v in sys.argv[2:]];R=[]
def tall(o):
    M=cv2.transpose(o[0:864,0:1272]);T=cv2.resize(o[880:984,600:1176],(864,156),interpolation=cv2.INTER_CUBIC);L=cv2.resize(o[880+8:1056,8:584],(864,252),interpolation=cv2.INTER_CUBIC);a=np.vstack([T,M,L]);return cv2.resize(a[:,72:792],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
for f,o in frames(0,max(want)+1):
    if f in want:R.append(np.vstack([tall(o)[40:700],tall(fix(f,o))[40:700]]))
cv2.imwrite(sys.argv[1],np.hstack(R),[1,88])
