# still.py folder first last : the packed pictures as stills for the test stage, without going through a video file
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from rl import *
o,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);os.makedirs(o,exist_ok=True)
for f in range(a,b): cv2.imwrite(f'{o}/{f:03d}.jpg',cv2.imread(f'pics/{f:03d}.png'),[1,96])
