# pose2.py a b out : his pose from colours only, and how trustworthy the raw cut-out is
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1))
yb,xb=np.mgrid[0:320,0:320].astype(np.float32);xb+=HX+.5;yb+=HY+.5
def colours(f):
    im=raw(f)[HY:HY+320,HX:HX+320];B,Gc,R=im[...,0],im[...,1],im[...,2];mg=np.minimum(R,B)-Gc
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);H=h[...,0]
    himc=(mg>.05)|((R-Gc>.17)&(B>Gc-.08))
    return im,mg,H,h[...,1],h[...,2],himc
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);o=[]
    for f in range(a,b):
        if not os.path.exists(f'matte/{f:03d}.png'): break
        im,mg,H,S,V,c=colours(f);m=cv2.resize(matte(f),(320,320),interpolation=cv2.INTER_AREA)
        B,Gc,R=im[...,0],im[...,1],im[...,2]
        hat=(m>.4)&c&(H>250)&(H<332)&(V<.8)&(S>.35);pink=(m>.4)&(R-Gc>.2)&((H>332)|(H<20))&(S>.25)
        L=lambda q:(np.median(xb[q]),np.median(yb[q])) if q.sum()>200 else (np.nan,np.nan)
        area=(m>.5).sum();blue=((m>.5)&(R<Gc-.03)).sum();gold=((m>.5)&(B<Gc-.12)&(R>Gc)).sum()
        o.append([f,*L(hat),*L(pink),area,blue,gold,hat.sum(),pink.sum()])
    np.save(sys.argv[3],np.array(o))
