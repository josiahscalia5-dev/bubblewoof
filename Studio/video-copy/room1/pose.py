# pose.py frames... : his tilt, seat and trail for each picture, from the cut-out and the colours
import sys
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
cv2.setNumThreads(1)
X0,Y0=80,380
def matte(f):
    m=cv2.imread(f'matte/{f:03d}.png',0)
    return cv2.resize(m,(320,320),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def pose(f):
    im=cv2.imread(f'n/{f:03d}.png');A=np.zeros((848,480),np.float32);A[Y0:Y0+320,X0:X0+320]=matte(f)
    h=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2HSV);H,Sat,V=h[...,0],h[...,1],h[...,2]
    y,x=np.mgrid[0:848,0:480].astype(np.float32)
    hat=(A>.8)&(H>250)&(H<325)&(Sat>.35);body=(A>.8)&((H>335)|(H<14))&(Sat>.3)
    def c(m): return np.array([x[m].mean(),y[m].mean()]) if m.sum()>50 else np.array([np.nan]*2)
    ch,cb=c(hat),c(body);up=(ch-cb);L=np.hypot(*up);up/=L
    tilt=np.arctan2(up[0],-up[1])            # + = leaning right
    # seat: furthest solid point below the body's middle, along his own down direction
    dn=-up;s=0
    for d in np.arange(20,110,1.):
        p=cb+dn*d;xi,yi=int(round(p[0])),int(round(p[1]))
        if 0<=xi<480 and 0<=yi<848 and A[yi,xi]>.5: s=d
        else: break
    seat=cb+dn*s
    return dict(f=f,tilt=float(np.degrees(tilt)),hat=ch,body=cb,seat=seat,L=float(L))
if __name__=='__main__':
    np.set_printoptions(precision=0,suppress=True)
    for f in [int(v) for v in sys.argv[1:]]:
        p=pose(f);print(p['f'],'tilt',round(p['tilt'],1),'hat',p['hat'],'body',p['body'],'seat',p['seat'],'L',round(p['L']))
