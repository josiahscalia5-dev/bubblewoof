# wall2.py : the invented part of the wall above the video in the camera turn (pieces 168 and 180 of cam/topwall.py), painted anew with the free painter (sd/) in windows of 512x512, so that the knitting goes on without a visible row
#  -> cam/wall/180.npz, 168.npz (old ones: cam/wall_old). Then: cam/topwall.py all ... , cam/comp.py, bridge/wide.py, bridge/swing.py
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bridge');os.chdir('/tmp/claude-0/s/518830892029/scratchpad/cam');A0=sys.argv[:];sys.argv=['x','no']
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/cam');sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/sd')
exec(open('topwall.py').read().split("if __name__=='__main__' and sys.argv[1]=='pieces'")[0].replace('Y0,Y1=-200,700,-160,240','Y0,Y1=-200,700,-104,408'))
from ask import ask
from wide import sharp
B='/tmp/claude-0/s/518830892029/scratchpad/bridge/'
def load(k,d='wall_old'):
    """a piece of the old kind (y -160..240) on the taller canvas (y -104..408)"""
    z=np.load(f'{S}/cam/{d}/{k}.npz');o=z['o'].astype(np.float32)/65535;w=z['w'].astype(np.float32)/255;j=round(56*K);O=np.zeros((HH,WW,3),np.float32);V=np.zeros((HH,WW),np.float32);n=600-j;O[:n]=o[j:];V[:n]=w[j:];return O,V
PR='cozy tunnel wall of thick chunky knitted wool with vertical braids in purple and pink, golden arch with glowing round light bulbs, 3d animated movie, highly detailed, soft depth of field'
def paint(o,m,seed,name,starts=(144,0,388)):
    """o (K=1.5), m where to paint (1): three windows of 512x512 at K=1, one after the other; then as sharp as the rest"""
    q=cv2.resize(o,(900,512),interpolation=cv2.INTER_AREA);k=(cv2.resize(m,(900,512),interpolation=cv2.INTER_AREA)>.02).astype(np.uint8);q=(q*255+.5).clip(0,255).astype(np.uint8)
    for i,x in enumerate(starts):
        c=k[:,x:x+512];
        if not c.any():continue
        r=ask(cv2,f'{name}_{i}',q[:,x:x+512],c*255,PR,seed=seed+i,cfg=1.5,steps=8);a=lp(cv2.erode(c,np.ones((5,5))).astype(np.float32),1.2)[...,None];a=np.maximum(a,cv2.erode(c,np.ones((9,9)))[...,None]);q[:,x:x+512]=(q[:,x:x+512]*(1-a)+r*a+.5).astype(np.uint8);k[:,x:x+512]=0 if i else k[:,x:x+512]*0
    r=cv2.resize(sharp(q),(WW,HH),interpolation=cv2.INTER_AREA);kk=cv2.erode(m,np.ones((7,7)));a=lp(kk,2.);ring=((cv2.dilate(m,np.ones((41,41)))>0)&(m==0)).astype(np.float32);d=masked(o-r,ring,14.);d=d*ss(.004,.05,lp(ring,14.))[...,None]
    return o*(1-a[...,None])+(r+d).clip(0,1)*a[...,None]
def store(k,N):
    z=np.load(f'{S}/cam/wall_old/{k}.npz');o=z['o'].copy();w=z['w'].copy();j=round(56*K);n=600-j;o[j:]=(N[:n].clip(0,1)*65535+.5).astype(np.uint16);w[j:]=255;o[:j]=o[j:j+1];np.savez_compressed(f'{S}/cam/wall/{k}.npz',o=o,w=w)
if __name__=='__main__':
    seed=int(A0[1]) if len(A0)>1 else 1;up=cy<3;R=[]
    o,w=load(180);r,v=real(180);t=(cy>150)[...,None];o=np.where(t,r,o);m=up.astype(np.float32);N8=paint(o,m,seed,'w180');store(180,N8);R.append(N8);print(180,flush=True)
    o,w=load(168);r,v=real(168);o=np.where((cy>150)[...,None],r,o);o4,w4=load(154);X,Y=put(move(168,154),cx,cy);a4=(lin(w4,(X-X0)*K-.5,(Y-Y0)*K-.5)>.98)&(X>-40)&(X<532)&up;o[a4]=tex(o4,X,Y,X0,Y0)[a4]
    X,Y=put(move(168,180),cx,cy);a8=(X>-150)&up;o[a8]=tex(N8,X,Y,X0,Y0)[a8];m=(up&~a8&~(cv2.erode((a4|~up).astype(np.uint8),np.ones((9,9)))>0)).astype(np.float32);N=paint(o,m,seed,'w168',(300,0,388));store(168,N);R.append(N);print(168)
    cv2.imwrite(B+'w12.jpg',(np.vstack([x[:420] for x in R])*255).astype(np.uint8),[1,90])
