# tnear.py : the film's own flowing rainbow water (without him) for the turn's pictures 185..205 -> tt/near/NNN.png (576x1120), tt/uin/NNN.png (to be sharpened)
import sys,os; sys.argv=["x"]; os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); exec(open("g/big.py").read().split('\nif __name__=="__main__"')[0])
os.makedirs("tt/near",exist_ok=True); cv2.setNumThreads(1); u8=lambda v:np.clip(v,0,255).round().astype(np.uint8)
def one(n): c=nearB(1,28.75-1.25*(205-n))[1]; cv2.imwrite(f"tt/near/{n}.png",u8(c)); cv2.imwrite(f"tt/uin/{n}.png",u8(c)[104:952]); return n
from multiprocessing import Pool
with Pool(3) as p: print(p.map(one,range(184,206)))
