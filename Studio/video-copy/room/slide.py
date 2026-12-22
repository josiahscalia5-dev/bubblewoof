# slide.py : where the water of the slide is, in every picture (also hidden behind him)
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
import clean as C
from clean import *
SC=4
def auto(f,A=None):
    O=patch(f);A=him(f) if A is None else A;I=cv2.GaussianBlur(O,(0,0),2.5);B,Gc,R=I[...,0],I[...,1],I[...,2]
    w=ss(.36,.46,Gc)*ss(-.12,.02,B-R+.06)
    T,_,_=trail_core(f);w=np.maximum(w,T)
    hid=cv2.dilate((A>.05).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
    v=(1-hid)*np.ones_like(w)
    f1=pull(w[...,None].repeat(3,2),v,aspect=1.6)[...,0]
    s=cv2.GaussianBlur(f1,(0,0),3.5);b=(s>.5).astype(np.uint8)
    b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))
    n,l,st,_=cv2.connectedComponentsWithStats(b,connectivity=4)
    if n>1:
        core=(T>.8);ids=np.bincount(l[core],minlength=n) if core.any() else np.bincount(l[500:],minlength=n);ids[0]=0;b=(l==ids.argmax()).astype(np.uint8)
    # everything enclosed belongs to it
    p=np.pad(b,1);ff=cv2.floodFill(p.copy(),None,(0,0),2)[1][1:-1,1:-1];b=(ff!=2) if p[0,0]==0 else b>0
    return cv2.GaussianBlur(b.astype(np.float32),(0,0),4)
if __name__=='__main__':
    r=[]
    for f in [int(v) for v in sys.argv[2:]]:
        O=patch(f);s=auto(f);e,_=cv2.findContours((s>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        a=(O*255).astype(np.uint8).copy();cv2.drawContours(a,e,-1,(0,255,0),2);cv2.putText(a,str(f),(60,40),0,1,(0,255,255),2)
        r.append(cv2.resize(a[:560],None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
    while len(r)%7: r.append(r[-1]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+7]) for i in range(0,len(r),7)]),[1,84])
