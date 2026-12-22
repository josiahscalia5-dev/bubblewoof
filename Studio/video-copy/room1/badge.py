# badge.py : where the small "AI" sign stands in the video (it stands still while everything moves) -> badge.npy (0..1, 480 x 848)
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
a=[]
for f in range(0,331,3):
    g=raw(f)[:120,:120].mean(-1);a.append(g-lp(g,5))
a=np.median(np.stack(a),0);m=np.zeros((H,W),np.float32);m[:120,:120]=np.abs(a);np.save('badge.npy',m)
v=np.abs(a);print('strongest',v.max().round(3),'at',np.unravel_index(v.argmax(),v.shape));ys,xs=np.nonzero(v>.02);print(xs.min(),xs.max(),ys.min(),ys.max(),len(xs))
cv2.imwrite(sys.argv[1],cv2.resize((v/v.max()*255).astype(np.uint8),None,fx=6,fy=6,interpolation=cv2.INTER_CUBIC))
