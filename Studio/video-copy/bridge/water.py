# water.py : takes the upper part of the painted gap (try 1) and paints the water: gap below row 560, and the leftovers of his splash left and right in Room 1's clean water -> wide.png
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam');sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/sd')
from cl import *
from ask import *
def mix(o,p,m,q=5):
    a=cv2.GaussianBlur(cv2.erode(m,np.ones((2*q+1,2*q+1)),borderValue=255).astype(np.float32)/255,(0,0),q/2.5)[...,None];return (o*(1-a)+p*a+.5).astype(np.uint8)
if __name__=='__main__':
    seeds=[int(v) for v in sys.argv[1:]] or [1]
    o=cv2.imread('canvas.png');p=cv2.imread('try_1.png') if os.path.exists('try_1.png') else cv2.imread(S+'/../sd/jobs/gap1.out.png');o[:,408:572]=p[:,176:340];x0=232
    PR='calm turquoise and deep blue water surface with soft ripples and small light reflections, 3d animated movie, highly detailed';NG='foam, bubbles, ball, splash, snow, animal, person, text, border'
    m=np.zeros(o.shape[:2],np.uint8);m[575:,404:580]=255;m[745:,560:706]=255;m[590:640,560:642]=255
    mr=np.zeros(o.shape[:2],np.uint8);mr[770:,1016:]=255
    J=[(s,put(cv2,f'wl{s}',o[544:1120,x0:x0+512],m[544:1120,x0:x0+512],PR,seed=s,neg=NG,cfg=1.8),put(cv2,f'wr{s}',o[608:1120,632:1144],mr[608:1120,632:1144],PR,seed=s,neg=NG,cfg=1.8)) for s in seeds];R=[]
    for s,a,b in J:
        q=o.copy();A=get(cv2,a);B=get(cv2,b);q[544:1120,x0:x0+512]=mix(q[544:1120,x0:x0+512],A,m[544:1120,x0:x0+512]);q[608:1120,632:1144]=mix(q[608:1120,632:1144],B,mr[608:1120,632:1144]);cv2.imwrite(f'wide_{s}.png',q);R.append(q)
    cv2.imwrite('g2.jpg',np.hstack(R),[1,90])
