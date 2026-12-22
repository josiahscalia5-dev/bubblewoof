# foam.py : the white landing splash from the owner's video (pictures 134-137), lifted off the water as see-through pictures
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
X0,Y0,WW,HH=70,540,340,212.5                                   # what each little picture covers, in video pixels
k=320/WW;y,x=np.mgrid[0:200,0:320].astype(np.float32);x=(x+.5)/k+X0;y=(y+.5)/k+Y0
def pull(img,w,n=6):
    I=img*w[...,None];A=w.copy();st=[(I,A)]
    for _ in range(n): I=cv2.pyrDown(I);A=cv2.pyrDown(A);st.append((I,A))
    I,A=st[-1];o=I/(A[...,None]+1e-4)
    for I,A in st[-2::-1]:
        o=cv2.pyrUp(o,dstsize=(I.shape[1],I.shape[0]));a=np.minimum(A*3,1)[...,None];o=o*(1-a)+I/(A[...,None]+1e-4)*a
    return o
out=[]
for f in(134,135,136):
    O=samp(frame(f),x,y,K);p=f'matte_r/{f:03d}.png' if os.path.exists(f'matte_r/{f:03d}.png') else f'matte/{f:03d}.png'
    A=samp(cv2.imread(p,0).astype(np.float32)/255,x,y,512/320.,HX,HY,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT)
    hid=cv2.dilate((A>.04).astype(np.float32),np.ones((9,9)));u=np.abs(x-240)/(y-320)
    core=(1-ss(52,72,np.abs(x-240)))*ss(612,622,y)*(1-ss(690,720,y) if f<136 else 1.)
    side=ss(.43,.50,u)                                          # beside the slide: leave the laundry and lights out
    hue=O[...,2]-O[...,0]                                       # rainbow colours are not foam
    sat=O.max(-1)-O.min(-1)
    a=((O[...,2]-.34)/(.86-.34)).clip(0,1)**1.15                # red light: water has little, foam has a lot
    a=a*(1-ss(.02,.16,hue))*(1-side)
    core=(1-ss(66,84,np.abs(x-240)))*ss(590,606,y)*(1-ss(690,730,y));w=((1-hid)*(1-core)).astype(np.float32)
    a=pull(a[...,None].astype(np.float32),w)[...,None] if 0 else pull(np.dstack([a]*3).astype(np.float32),w)[...,0]
    # right under him: the foam from both sides, moved in, instead of a flat patch
    sh=lambda v,dx,dy=0.:cv2.remap(v,((x+dx-X0)*k-.5).astype(np.float32),((y+dy-Y0)*k-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=ss(-46,46,x-240);fill=sh(a*(1-hid*.0),-92.,6.)*(1-m)+sh(a,92.,6.)*m;a=a*(1-core)+core*np.maximum(fill,a*.35)
    d=cv2.distanceTransform((hid>.5).astype(np.uint8),cv2.DIST_L2,5)/k;a=a*np.exp(-(d/15)**2)            # behind him only a rim of foam
    a=cv2.GaussianBlur(a,(0,0),.6)
    # fade out towards the picture's edge
    e=np.minimum(np.minimum(x-X0,X0+WW-x)/26,np.minimum((y-Y0)/34,(Y0+HH-y)/40)).clip(0,1);a=a*e*e*(3-2*e)
    c=pull(np.maximum(O,O.max(-1,keepdims=True)*.90),(w*(a>.25)).astype(np.float32)).clip(0,1)
    c=np.maximum(c,.82);out.append(np.dstack([c,a.clip(0,1)]))
np.save('foam.npy',np.array(out,np.float32))
