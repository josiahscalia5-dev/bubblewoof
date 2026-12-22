# glide.py : pictures 1..45 of the girl's film: the camera glides slowly towards her (creep.py). One painted picture below (still11, picture 41) and one above (sd/t/top.png), moved along with exactly that glide.
#   -> strip/low/0001..0045.png, strip/top/0001..0040.png, sheet glide.jpg
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
import onnxruntime as ort
C=np.load('creep.npy')
def par(side):                                    # smooth movement: every number a cubic curve over the pictures 1..48, exactly nothing at 41
    q=C[(C[:,1]==side)&(C[:,0]<=48)];n=(q[:,0]-41)/40;B=np.stack([n,n**2,n**3],1);I=np.array([1,0,0,0,1,0.]);k=np.linalg.lstsq(B,q[:,2:]-I,rcond=None)[0];r=B@k+I-q[:,2:];p=np.array([[0,0,1],[480,0,1],[0,168 if side==0 else -104,1]]);print('side',side,'left over in the numbers',np.abs(r).max(0).round(4))
    return lambda f:(np.array([(f-41)/40,((f-41)/40)**2,((f-41)/40)**3])@k+I).reshape(2,3)
def lama(img,hole):                               # 512 x 512 bgr, hole 0..255
    o=ort.SessionOptions();o.intra_op_num_threads=2;o.log_severity_level=3;s=ort.InferenceSession(D+'bw/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider']);n=[i.name for i in s.get_inputs()]
    x=(img[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None];m=(hole>0).astype(np.float32)[None,None];r=s.run(None,{n[0]:x*(1-m),n[1]:m})[0][0].transpose(1,2,0)[...,::-1];r=r if r.max()>2 else r*255;return r.clip(0,255)
if __name__=='__main__':
    o=take('still11',5).astype(np.float32);p=o[8];v=small(41).astype(np.float32);d=v[-72:]-p[:72];w=np.linspace(0,1,72)[:,None,None];e=(d*w).sum(0)/w.sum();e=cv2.GaussianBlur(e[None],(0,0),40)[0];S=p[-168:]+e[None]*np.linspace(1,.35,168)[:,None,None]
    print('colour step taken out',np.abs(e).max().round(1))
    # bigger floor: x -16..496, y 848..1064 of picture 41
    E=np.zeros((512,512,3),np.float32);h=np.full((512,512),255,np.uint8);y0=848-296                       # window y 552..1064
    E[:296,16:496]=v[y0:848];E[296:296+168,16:496]=S.clip(0,255);h[:296+168,16:496]=0;h[:296,:16]=0;h[:296,496:]=0;E[:296,:16]=E[:296,16:17];E[:296,496:]=E[:296,495:496]
    r=lama(E,h);m=cv2.GaussianBlur((h>0).astype(np.float32),(0,0),1.2)[...,None];m=np.maximum(m,(h>0)[...,None]);E=E*(1-m)+r*m;cv2.imwrite('strip/still_low_big.png',E.clip(0,255).astype(np.uint8));cv2.imwrite('strip/still_low.png',S.clip(0,255).astype(np.uint8))
    if os.path.exists('strip/still_low_rug.png'):E=cv2.imread('strip/still_low_rug.png').astype(np.float32)       # rug.py: with the knitted tip at the left
    lo,hi=par(0),par(1);Tp=cv2.imread(D+'sd/t/top.png')[:104].astype(np.float32);R=[];os.makedirs('strip/low',exist_ok=True)
    for n in range(1,46):
        A=lo(n);B=np.vstack([A,[0,0,1]]);G=np.array([[1,0,16],[0,1,-y0],[0,0,1.]])@B@np.array([[1,0,0],[0,1,848],[0,0,1.]])        # strip point -> picture n -> picture 41 -> window
        a=cv2.warpPerspective(E.astype(np.float32),G,(480,168),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101).clip(0,255);cv2.imwrite(f'strip/low/{n:04d}.png',a.round().astype(np.uint8))
        if n<=40:
            G=np.array([[1,0,0],[0,1,104],[0,0,1.]])@np.vstack([hi(n),[0,0,1]])@np.array([[1,0,0],[0,1,-104],[0,0,1.]]);U=np.vstack([Tp,small(41)[:60]]);b=cv2.warpPerspective(U.astype(np.float32),G,(480,104),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).clip(0,255);cv2.imwrite(f'strip/top/{n:04d}.png',b.round().astype(np.uint8))
        else:b=cv2.imread(f'strip/top/{n:04d}.png')
        if n in (1,8,16,24,32,41,45):R.append(np.vstack([b.round().astype(np.uint8),small(n)[:100],small(n)[600:],a.round().astype(np.uint8)]))
    cv2.imwrite('glide.jpg',np.hstack(R),[1,90])
