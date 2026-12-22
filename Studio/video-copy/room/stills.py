# stills.py folder frames... : packed pictures for looking at the game before the video is packed
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from pack import *
os.makedirs(sys.argv[1],exist_ok=True)
for f in [int(v) for v in sys.argv[2:]]: cv2.imwrite(f'{sys.argv[1]}/{f:03d}.jpg',picture(f),[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111])
