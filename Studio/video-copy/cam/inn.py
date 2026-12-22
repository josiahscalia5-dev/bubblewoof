# inn.py part parts : the camera-move pictures without him, sharp, 720x1272 -> inn/NNN.png (needs fil/, mat/, up/)
import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cam")
from cl import *
src=open(S+'/cam/fill.py').read().split("if __name__=='__main__':")[0];exec(src)
def inner(g):
    a=big(g)
    if g>206: return a
    h=hole(g).astype(np.float32);h=cv2.resize(np.maximum(lp(cv2.dilate(h,np.ones((5,5))),2.),h),(720,1272),interpolation=cv2.INTER_LINEAR)[...,None];f=cv2.imread(f'{S}/cam/fil2/{g}.png').astype(np.float32)/255
    f=cv2.resize(f,(720,1272),interpolation=cv2.INTER_CUBIC);f=(f+(f-lp(f,1.6))*.5).clip(0,1);return a*(1-h)+f*h
if __name__=='__main__':
    os.makedirs('inn',exist_ok=True)
    for g in range(150,220):
        if g%int(sys.argv[2])==int(sys.argv[1]): cv2.imwrite(f"inn/{g}.png",((inner(g) if g>=154 else cv2.resize(nat(g),(720,1272),interpolation=cv2.INTER_CUBIC)).clip(0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2])
