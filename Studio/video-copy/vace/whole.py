# whole.py out.jpg pictures... : the tall picture as it will be (strip above + owner's sharpened film + strip below), 480x1120 film pixels
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
R=[];h=float(os.environ.get('H','800'))
for n in map(int,sys.argv[2:]):
    a=cv2.imread(D+f'bw/open/up/{n:04d}.png');t=cv2.imread(D+f'vace/strip/top/{n:04d}.png');l=cv2.imread(D+f'vace/strip/low/{n:04d}.png');s=lambda p,k:np.full((k,720,3),90,np.uint8) if p is None else cv2.resize(p,(720,k),interpolation=cv2.INTER_CUBIC)
    b=np.vstack([s(t,156),a,s(l,252)]);b=cv2.resize(b,None,fx=h/1680,fy=h/1680,interpolation=cv2.INTER_AREA);cv2.putText(b,str(n),(6,24),0,.8,(255,255,255),2);R.append(b)
cv2.imwrite(sys.argv[1],np.hstack(R),[1,90])
