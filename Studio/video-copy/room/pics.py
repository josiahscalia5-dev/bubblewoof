# pics.py part parts [frames...] : the packed pictures as files, so two encoders can use them (and small copies for the frame-by-frame player)
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from pack import *
cv2.setNumThreads(1);a,b=int(sys.argv[1]),int(sys.argv[2])
only=[int(v) for v in sys.argv[3:]] or range(361)
for f in only:
    if f%b==a:
        p=picture(f);cv2.imwrite(f'pics/{f:03d}.png',p,[cv2.IMWRITE_PNG_COMPRESSION,1])
        cv2.imwrite(f'stage/sj/{f:03d}.jpg',p,[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111])
