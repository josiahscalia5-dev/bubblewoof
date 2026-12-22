import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
a=cv2.imread('/home/user/bubblewoof/Game/web/art/cover.webp');print(a.shape);cv2.imwrite('cover.png',a);cv2.imwrite('left.jpg',a[:,:627],[1,95])
