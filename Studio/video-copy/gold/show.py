# show.py out.jpg pictures... : before / now, for the owner
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/gold')
from gold import *
want=[int(v) for v in sys.argv[2:]];R={}
def tall(o):
    M=cv2.transpose(o[0:864,0:1272]);T=cv2.resize(o[880:984,600:1176],(864,156),interpolation=cv2.INTER_CUBIC);L=cv2.resize(o[880+8:1056,8:584],(864,252),interpolation=cv2.INTER_CUBIC);return cv2.resize(np.vstack([T,M,L])[156:156+900,72:792],(480,600),interpolation=cv2.INTER_AREA)
for f,o in frames(0,max(want)+1):
    if f in want:R[f]=(tall(o),tall(fix(f,o)))
def bar(t,w):
    b=np.full((56,w,3),30,np.uint8);cv2.putText(b,t,(w//2-cv2.getTextSize(t,2,1.1,2)[0][0]//2,40),2,1.1,(255,255,255),2,cv2.LINE_AA);return b
w=480*len(want);cv2.imwrite(sys.argv[1],np.vstack([bar('BEFORE',w),np.hstack([R[f][0] for f in want]),bar('NOW',w),np.hstack([R[f][1] for f in want])]),[1,92])
