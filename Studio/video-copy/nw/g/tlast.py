# tlast.py : the ride at the moments the last 10 pictures of the camera turn need (24 pictures a second: ride picture 0, 1.25, 2.5 ... 11.25) -> tt/last/i.png, ic.png (without him), ia.png (his cover); tt/uin/i.png and 1i.png = what is to be sharpened
import sys,os; sys.argv=["x"]; os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); exec(open("g/big.py").read().split('\nif __name__=="__main__"')[0])
os.makedirs("tt/last",exist_ok=True); os.makedirs("tt/uin",exist_ok=True); cv2.setNumThreads(1); ready(); u8=lambda v:np.clip(v,0,255).round().astype(np.uint8)
def one(i):
    m,c,a=layers(1.25*i); cv2.imwrite(f"tt/last/{i}.png",u8(m)); cv2.imwrite(f"tt/last/{i}c.png",u8(c)); cv2.imwrite(f"tt/last/{i}a.png",u8(a)); cv2.imwrite(f"tt/uin/{i:03d}.png",u8(m)[104:952]); cv2.imwrite(f"tt/uin/{100+i:03d}.png",u8(c)[104:952]); return i
from multiprocessing import Pool
with Pool(3) as p: print(p.map(one,range(10)))
A,B=cv2.imread("tt/last/0.png").astype(int),cv2.imread("L/000.png").astype(int); print("same as the ride's first picture:",np.abs(A-B).max()); A,B=cv2.imread("tt/last/4.png").astype(int),cv2.imread("L/005.png").astype(int); print("same as the ride's picture 5:",np.abs(A-B).max())
