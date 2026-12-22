# topmove.py : how the wall at the upper border moves from picture to picture, exactly (picture alignment, affine) -> topmove.npz: b_g: place of picture g -> place in g-1, f_g: -> g+1
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam")
from cl import *
E=np.load('border.npz');BH=100
def gr(g):
    a=cv2.GaussianBlur(cv2.cvtColor(cv2.imread(f'n/{g}.png'),cv2.COLOR_BGR2GRAY),(0,0),1.2).astype(np.float32);return a
def mk(g):
    m=(1-cv2.dilate((him(g)>.15).astype(np.uint8),np.ones((21,21))))*255;m[10:60,:68]=0;return m.astype(np.uint8)
def al(g,n,way):
    T=gr(g)[:BH];I=gr(n)[:420];k=mk(n)[:420];k[:2]=0;d=np.median(E[f'{way}_top_{g}'][60:420],0)
    best=None
    for mode,w0 in ((cv2.MOTION_TRANSLATION,None),(cv2.MOTION_AFFINE,None)):
        w=np.array([[1,0,d[0]],[0,1,d[1]]],np.float32) if best is None else best[1].copy()
        try: c,w=cv2.findTransformECC(T,I,w,mode,(3,80,1e-5),k,5)
        except cv2.error as e: print(g,way,'no',mode,str(e)[-80:]);continue
        best=(c,w)
    return best
if __name__=='__main__':
    o={};np.set_printoptions(suppress=True,precision=3,linewidth=200)
    for g in range(154,207):
        r=[]
        for way,n in (('back',g-1),('fwd',g+1)):
            c,w=al(g,n,way);o[f'{way}_{g}']=w;P=lambda x,y:w@np.array([x,y,1.])-(x,y);r.append((round(float(c),3),P(0,0).round(1),P(240,0).round(1),P(479,0).round(1),P(240,-104).round(1)))
        if g%4==2 or min(q[0] for q in r)<.9: print(g,'back',*r[0],'| fwd',*r[1])
    np.savez('topmove.npz',**o)
