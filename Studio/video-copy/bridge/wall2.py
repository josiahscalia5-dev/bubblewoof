# wall2.py 180|168 [seed] : the invented part of the wall above the video in the camera turn (pieces of cam/topwall.py), painted anew with the free painter (sd/), so that the knitting goes on without a visible row -> cam/wall/180.npz, 168.npz (old ones: cam/wall_old)
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bridge');os.chdir('/tmp/claude-0/s/518830892029/scratchpad/cam');A0=sys.argv[:];sys.argv=['x','no']
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/cam');sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/sd')
exec(open('topwall.py').read().split("if __name__=='__main__' and sys.argv[1]=='pieces'")[0])
from ask import *
from wide import sharp
B='/tmp/claude-0/s/518830892029/scratchpad/bridge/'
def load(k,d='wall'):z=np.load(f'{S}/cam/{d}/{k}.npz');return z['o'].astype(np.float32)/65535,z['w'].astype(np.float32)/255
PR='wall of thick chunky knitted wool, vertical braids of cable knit in purple and pink, golden arch with round glowing light bulbs, soft warm light, 3d animated movie, highly detailed'
NG='text, watermark, frame, border, horizontal line, window, person, animal, flowers'
def paint(o,m,seed,name):
    """o 1350x600 (K=1.5), m where to paint (1): painted at K=1 with the painter, then as sharp as the rest"""
    q=cv2.resize(o,(900,400),interpolation=cv2.INTER_AREA)[:,:896];k=(cv2.resize(m,(900,400),interpolation=cv2.INTER_AREA)[:,:896]>.02).astype(np.uint8)*255
    q8=(q*255+.5).clip(0,255).astype(np.uint8);r=ask(cv2,name,q8,k,PR,seed=seed,neg=NG,cfg=1.6,steps=8);r=np.hstack([r,r[:,-4:]]);r=cv2.resize(sharp(r),(1350,600),interpolation=cv2.INTER_AREA)
    kk=cv2.erode(m,np.ones((9,9)));a=lp(kk,2.5);ring=((cv2.dilate(m,np.ones((61,61)))>0)&(m==0)).astype(np.float32);d=masked(o-r,ring,18.);see=lp(ring,18.);d=d*ss(.004,.05,see)[...,None]
    return o*(1-a[...,None])+(r+d).clip(0,1)*a[...,None]
if __name__=='__main__':
    k=int(A0[1]);seed=int(A0[2]) if len(A0)>2 else 1;o,w=load(k,'wall_old')
    if k==180:
        m=((cy<3)).astype(np.float32);N=paint(o,m,seed,f'w180_{seed}');W2=np.ones_like(w)
    else:
        o4,w4=load(154,'wall_old');o8,w8=load(180);X,Y=put(move(168,154),cx,cy);a4=(lin(w4,(X-X0)*K-.5,(Y-Y0)*K-.5)>.98)&(X>-40)&(X<532);p4=tex(o4,X,Y,X0,Y0)
        X,Y=put(move(168,180),cx,cy);a8=(X>-150);p8=tex(o8,X,Y,X0,Y0);o=o.copy();up=cy<3
        o[a4&up]=p4[a4&up];o[a8&up]=p8[a8&up];m=(up&~a8&~(a4&(cv2.erode(a4.astype(np.uint8),np.ones((9,9)))>0))).astype(np.float32);N=paint(o,m,seed,f'w168_{seed}');W2=np.ones_like(w)
    np.savez_compressed(f'wall/{k}.npz',o=(N.clip(0,1)*65535+.5).astype(np.uint16),w=(W2*255).astype(np.uint8));cv2.imwrite(B+f'w{k}_{seed}.jpg',(N*255).astype(np.uint8),[1,90]);print(k,seed,'painted',round(float(m.mean()),3))
