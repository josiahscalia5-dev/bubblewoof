# topstep.py out.npy : laundry room, how hard the edge between the video and the strip above it (always seen) and the strips beside it (seen when he steers) is: with the ring strips (ringtop.py) and without them
import sys;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'gold');sys.path.insert(0,D+'bw/pylib')
import cv2,numpy as np,gold
from multiprocessing import Pool
RT=gold.RT
def meas(s):
    M=cv2.resize(cv2.transpose(s[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA).astype(np.float32);T=s[880:984,600:1176].astype(np.float32);A=np.vstack([T,M]);G=lambda v:cv2.GaussianBlur(v[None],(0,0),7)[0]
    top=G(A[104+5:104+11].mean(0)-A[104-11:104-5].mean(0))[48:528];nat=G(A[104+11:104+17].mean(0)-A[104+5:104+11].mean(0))[48:528];up=G(A[104-11:104-5].mean(0)-A[104-17:104-11].mean(0))[48:528]
    r=[];q=lambda v:np.percentile(np.abs(v).max(-1),90);r.append(q(top)-max(q(nat),q(up)))
    for a,b,c in ((slice(54,60),slice(36,42),slice(60,66)),(slice(516,522),slice(534,540),slice(510,516))):e=G(M[:700,a].mean(1)-M[:700,b].mean(1));n=G(M[:700,a].mean(1)-M[:700,c].mean(1));r.append(q(e)-q(n))
    return r
def one(q):
    f,o=q;r=[f]
    for z in (RT,{}):
        if z is RT or f't{f}' in RT:gold.RT=z;v=meas(gold.fix(f,o))
        r+=v
    return r
if __name__=='__main__':
    with Pool(4) as P:R=np.array(P.map(one,((f,o.copy()) for f,o in gold.frames()),chunksize=4))
    np.save(sys.argv[1],R);w=[int(r[0]) for r in R if f't{int(r[0])}' in RT]
    print('picture: top/left/right with the ring strips | without them')
    for f in w:
        r=R[f];print(f,' '.join('%4.0f'%v for v in r[1:4]),'|',' '.join('%4.0f'%v for v in r[4:7]),'  <-- worse' if r[1]>r[4]+8 else '')
    print('others with a hard top edge:',[(int(r[0]),int(r[1])) for r in R if r[1]>25 and int(r[0]) not in w])
