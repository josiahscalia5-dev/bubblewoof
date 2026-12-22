# low.py job|look|join : the big gold button when he has just swum over it (pictures 125..139 of the laundry room): the film painter paints the part below the owner's video (y 836..1016)
#   again, so that the button goes on without a kink and the water under it is clean blue. Result -> lowA.npy (pictures, rows y 832..1016, 576 wide), gold.py puts it in
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/gold');sys.path.insert(1,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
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
        r=film.take('lowA');r=list(r)+[r[0]*0];cv2.imwrite('lowout.jpg',np.vstack([np.hstack([cv2.resize(v,None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA) for v in r[k:k+6]]) for k in (0,6,12)]),[1,90])
    if w=='join':                                 # -> lowA.npy : strips y 840..1016 of the pictures 125..139, colour fitted to the video at y 848
        r=film.take('lowA').astype(np.float32);out=[]
        for f,o in frames(UN[0],UN[1]+1):
            s=fix(f,o,False);m=cv2.resize(cv2.transpose(s[0:864,0:1272])[1260:1272].astype(np.float32),(576,8),interpolation=cv2.INTER_AREA);q=r[f-A].copy()
            if 133<=f<=137:                       # a thin line down the middle that does not belong there
                for y in range(124,304):
                    c=264+(1 if f<136 else 0);h=13;q[y,c-h:c+h+1]=np.linspace(q[y,c-h-4:c-h].mean(0),q[y,c+h+1:c+h+5].mean(0),2*h+1)*.8+.2*cv2.GaussianBlur(q[y:y+1,c-h:c+h+1],(0,0),6)[0] if q[y,c-h-4:c-h,2].mean()>150 else q[y,c-h:c+h+1]
            q=np.clip(q+.45*(q-cv2.GaussianBlur(q,(0,0),1.1)),0,255);L=q[128:304];t=np.arange(176,dtype=np.float32)-7.5;B=lambda v,g:cv2.GaussianBlur(v[None],(0,0),g)[0]
            d=m[2:].mean(0)-L[2:8].mean(0);C=B(d,5)[None]*(np.exp(-np.abs(t)/45.)[:,None,None]);e=m[-1]-(L+C)[7];L=L+C+B(e,.8)[None]*np.exp(-np.abs(t)/4.)[:,None,None];L[:8]=m;out.append(L.clip(0,255).astype(np.uint8))
        np.save('lowA.npy',np.stack(out));print(len(out))
