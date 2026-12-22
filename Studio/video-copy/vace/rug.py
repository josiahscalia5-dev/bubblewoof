# rug.py job|look|set seed : the cream rug at the lower left of the first pictures goes on below the owner's video (pictures 1..24 show its edge). Painted in picture 1 (window x 0..256, y 776..1016), then put into the
#   big floor picture (strip/still_low_big.png), so that it glides along like the floor
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/vace')
from glide import *
HOLE=[(0,846),(54,846),(68,856),(66,872),(48,888),(24,896),(0,898)]                        # small on purpose: with more room the painter put a second basket there
def win(n):
    a=np.vstack([small(n),cv2.imread(f'strip/low/{n:04d}.png')])[776:1016,:256];m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.array([(x,y-776) for x,y in HOLE],np.int32)],255);m[:848-776]=0;return a,m
if __name__=='__main__':
    if sys.argv[1]=='job':
        for s in map(int,sys.argv[2:]):
            q=[win(n) for n in range(1,10)];name=f'rug{s}';job(name,[a for a,_ in q],[m for _,m in q],'bottom',seed=s);os.utime(J+name+'.job',(1000+s,1000+s))
    if sys.argv[1]=='look':
        R=[]
        for s in map(int,sys.argv[2:]):
            o=take(f'rug{s}',5);R.append(np.vstack([cv2.resize(o[k],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC) for k in (0,8)]))
        cv2.imwrite('rug.jpg',np.hstack(R),[1,92])
