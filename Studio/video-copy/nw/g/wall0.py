# wall0.py : the golden swirl's wall without coins and the whole round swirl, as the approved ride draws them (small sheet) -> g/wall.npz ; the colours of the blue water -> same file
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); sys.argv=["x"]
import os; os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); sys.path.insert(0,os.getcwd())
exec(open("ride2.py").read()); blue(pic(100))
np.savez_compressed("g/wall.npz",wall=WALL.round().clip(0,255).astype(np.uint8),swirl=SWIRL.astype(np.float32),blue=blue.t); print(KD,KZ,KI,KB,KR,KT,KL,KP,KG,K4,KEND)
