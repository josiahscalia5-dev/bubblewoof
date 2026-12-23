# crop.py : the middle part of the main pictures (x -48..528, y 0..848) for sharpening -> uin/NNN.png
import sys,os; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw")
import cv2; os.makedirs("uin",exist_ok=True); os.makedirs("up",exist_ok=True)
for k in range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 1): cv2.imwrite(f"uin/{k:03d}.png",cv2.imread(f"L/{k:03d}.png")[104:952],[cv2.IMWRITE_PNG_COMPRESSION,1])
