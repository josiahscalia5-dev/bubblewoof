# wall2.py : the knitted wall above the video in the camera turn (pieces 154, 168, 180, 190 of cam/topwall.py): the row where the invented knitting meets the film's own is healed (LaMa closes a narrow strip along it),
#  so that no line is seen at y = 0 -> cam/wall/*.npz (the old ones stay in cam/wall_old). Then: cam/topwall.py all, cam/comp.py, bridge/wide.py, bridge/swing.py
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open');os.chdir('/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam');A0=sys.argv[:];sys.argv=['x','no']
from plate import *
sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam')
exec(open('topwall.py').read().split("if __name__=='__main__' and sys.argv[1]=='pieces'")[0])
B='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/bridge/'
def load(k):z=np.load(f'{S}/cam/wall_old/{k}.npz');return z['o'].astype(np.float32)/65535,z['w'].astype(np.float32)/255
def heal(se,o,m):
    """closes the places m (narrow) of o in windows of 512x512 with a good overlap"""
    q=(o*255+.5).clip(0,255).astype(np.uint8);out=o.copy();done=np.zeros(m.shape,np.float32)
    for x in range(0,WW-511,WW-512>>2 or 1):
        a=np.s_[:512,x:x+512];k=(m[a]>.02).astype(np.uint8)
        if not k.any():continue
        p=q[a].copy();p[k>0]=0;r=lama(se,p,k).astype(np.float32)/255;c=(np.minimum(np.arange(512)+1,512-np.arange(512))/256.).clip(0,1)[None]
        if x==0:c[:,:256]=1
        if x+512>=WW-1:c[:,256:]=1
        w=c*k;t=done[a]+w;out[a]=np.where((k>0)[...,None],(out[a]*done[a][...,None]*(k>0)[...,None]+r*w[...,None])/np.maximum(t,1e-6)[...,None],out[a]);done[a]=t
    e=lp((m>.02).astype(np.float32),1.2)[...,None]*0+(m>.02)[...,None];s=lp(cv2.erode((m>.02).astype(np.float32),np.ones((3,3))),1.)[...,None];return o*(1-s)+out*s
if __name__=='__main__':
    se=sess(4);R=[]
    for k in ([int(v) for v in A0[1:]] or (154,168,180,190)):
        o,w=load(k);n=np.sin(cx*.31)*2+np.sin(cx*.083+1)*3;band=(cy>-15+n)&(cy<4+n*.4);col=o.max(-1)-o.min(-1)
        hot=cv2.dilate(((o.max(-1)>.86)).astype(np.uint8),np.ones((9,9)))>0                                # lamps, stars, comets keep their place
        if k>154:                                                                                          # the edge itself: where pictures of the film show the wall and where they do not
            _,wr=real(k);v=(wr>.5).astype(np.uint8);r_=np.ones((21,9));g_=(cv2.dilate(v,r_)>0)&(cv2.dilate(1-v,r_)>0)&(cy>-150)&(cy<30);band|=g_
        m=band&~hot
        line=(k==180)&(cy<12)&(np.abs(cx-(EDGE(cy)+79))<5)&~(cv2.morphologyEx((o.max(-1)>.93).astype(np.uint8),cv2.MORPH_OPEN,np.ones((13,13)))>0)      # a thin gap in the old piece, beside the arch
        if k==154:m&=(cx>40)&(cx<540)
        m=((m&(w>.3))|line).astype(np.float32);N=heal(se,o,m);z=np.load(f'{S}/cam/wall_old/{k}.npz');W2=z['w'].copy();W2[(cy<12)&(np.abs(cx-(EDGE(cy)+79))<5)&(k==180)]=255;np.savez_compressed(f'{S}/cam/wall/{k}.npz',o=(N.clip(0,1)*65535+.5).astype(np.uint16),w=W2);v=np.vstack([o[80:400],N[80:400]]);R.append(v);print(k,flush=True)
        cv2.imwrite(B+f'w{k}.jpg',(v*255).astype(np.uint8),[1,92])
