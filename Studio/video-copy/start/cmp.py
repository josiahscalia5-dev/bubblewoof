import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
m=cv2.imread('menu.png');g=cv2.imread('a-360x720.png');print(g.shape)
r=cv2.resize(m,(360,720),interpolation=cv2.INTER_AREA).astype(np.float32);d=np.abs(g.astype(np.float32)-r);print('360x720 against the picture: mean difference',d.mean().round(2),'of 255 =',(d.mean()/2.55).round(2),'%')
b=np.abs(cv2.GaussianBlur(g.astype(np.float32),(0,0),1.)-cv2.GaussianBlur(r,(0,0),1.));print('without the finest grain',(b.mean()/2.55).round(2),'% , largest',b.max().round(1))
