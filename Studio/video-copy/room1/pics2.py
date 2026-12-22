# pics2.py part parts [pictures...] : the packed pictures (pics/NNN.png, stage/sj/) after unpack2.py: every place of the strips and of the hidden world that was not touched since keeps exactly the pixels of the film file (un/),
#   so nothing gets softer by being made smaller and bigger again. Touched = ext/ differs from ext_film/, cw/ differs from cw_film/ (the state right after unpack2.py)
import sys
sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r1")
from pack import *
cv2.setNumThreads(1);a,b=int(sys.argv[1]),int(sys.argv[2]);FIRST=12;only=[int(v) for v in sys.argv[3:]] or range(FIRST,331);os.makedirs('pics',exist_ok=True);os.makedirs('stage/sj',exist_ok=True)
def touched(p,q,size,rows=None):
    """0..1 in the packed size: where two pictures differ, a little wider"""
    p,q=cv2.imread(p).astype(np.int16),cv2.imread(q).astype(np.int16)
    if rows:p,q=p[rows],q[rows]
    d=(np.abs(p-q).max(-1)>0).astype(np.uint8)
    if not d.any():return np.zeros((size[1],size[0]),np.float32),0
    d=cv2.resize(cv2.dilate(d,np.ones((5,5),np.uint8)).astype(np.float32),size,interpolation=cv2.INTER_AREA);return np.clip(d*2,0,1),float((d>0).mean())
def one(f):
    o=picture(f);u=cv2.imread(f'un/{f:03d}.png');n=f'{f:03d}';k=K;say=[]
    for name,p,q,rows in (('low',f'ext/{n}.png',f'ext_film/{n}.png',np.s_[round((840+MT)*k):round((1016+MT)*k)]),('top',f'ext/{n}.png',f'ext_film/{n}.png',np.s_[0:round(112*k)]),('clean',f'cw/{n}.png',f'cw_film/{n}.png',None),('mask',f'cw/{n}_m.png',f'cw_film/{n}_m.png',None),('slide',f'cw/{n}_m.png',f'cw_film/{n}_m.png',None)):
        x,y,w,h=R[name];t,s=touched(p,q,(w,h),rows);say.append(f'{name} {s*100:.0f}%');new=o[y:y+h,x:x+w].astype(np.float32);old=u[y:y+h,x:x+w].astype(np.float32);t=t[...,None];put(o,name,(new*t+old*(1-t)+.5).astype(np.uint8))
    return number(o,f),say
if __name__=='__main__':
    for f in only:
        if f%b!=a:continue
        p,say=one(f);cv2.imwrite(f'pics/{f:03d}.png',p,[cv2.IMWRITE_PNG_COMPRESSION,1])
        if f>=FIRST:cv2.imwrite(f'stage/sj/{f-FIRST:03d}.jpg',number(p,f-FIRST),[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111])
        if f%20==0:print(f,', '.join(say),flush=True)
