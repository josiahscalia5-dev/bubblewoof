# low.py job|look|join : the big gold button when he has just swum over it (pictures 125..139 of the laundry room): the film painter paints the part below the owner's video (y 836..1016)
#   again, so that the button goes on without a kink and the water under it is clean blue. Result -> lowA.npy (pictures, rows y 832..1016, 576 wide), gold.py puts it in
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/gold');sys.path.insert(1,'/tmp/claude-0/s/518830892029/scratchpad/vace')
import film
from gold import *
A,B=124,140;Y0,Y1=712,1016;UN=(125,139)
def tall(o):
    M=cv2.transpose(o[0:864,0:1272]);T=cv2.resize(o[880:984,600:1176],(864,156),interpolation=cv2.INTER_CUBIC);L=cv2.resize(o[880+8:1056,8:584],(864,252),interpolation=cv2.INTER_CUBIC);return np.vstack([T,M,L])
if __name__=='__main__':
    w=sys.argv[1]
    if w=='job':
        V=[];M=[]
        for f,o in frames(A,B+1):
            a=cv2.resize(tall(fix(f,o)),(576,1120),interpolation=cv2.INTER_AREA)[Y0+104:Y1+104];m=np.zeros(a.shape[:2],np.uint8)
            if UN[0]<=f<=UN[1]:m[836-Y0:]=255
            V.append(a);M.append(m)
        cv2.imwrite('lowin.jpg',np.hstack([cv2.resize(v,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for v in V[::2]]));film.job('lowA',V,M,'world',seed=int(os.environ.get('SEED','2')));p=film.J+'lowA.job';t=os.path.getmtime(p)-3600;os.utime(p,(t,t));print(len(V),V[0].shape)
    if w=='look':
        r=film.take('lowA');cv2.imwrite('lowout.jpg',np.vstack([np.hstack([cv2.resize(v,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA) for v in r[k:k+6]]) for k in (0,6)]),[1,90])
