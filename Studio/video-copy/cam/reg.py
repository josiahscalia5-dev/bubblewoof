# reg.py : where a place of picture 154 is in the earlier picture 116 (and 115, 114), which shows the wall 130 px higher up: homography from picture details, then checked by eye
import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cam")
from cl import *
rd=lambda g:cv2.imread(f'{S}/t2/w/{g:04d}.png')
def pts(a,b,ma,mb):
    s=cv2.SIFT_create(6000,contrastThreshold=.01);ka,da=s.detectAndCompute(a,ma);kb,db=s.detectAndCompute(b,mb);m=cv2.BFMatcher().knnMatch(da,db,k=2)
    g=[p for p,q in m if p.distance<.8*q.distance];return np.float32([ka[p.queryIdx].pt for p in g]),np.float32([kb[p.trainIdx].pt for p in g])
def mask(y1,hat):
    m=np.zeros((848,480),np.uint8);m[:y1]=255;m[15:60,10:60]=0
    if hat: x0,x1,y0=hat;m[y0:,x0:x1]=0
    return m
A=rd(154);o={}
for g,hat in ((117,(180,300,190)),(116,(190,300,170)),(115,(195,295,160)),(114,(195,295,160))):
    B=rd(g);p,q=pts(cv2.cvtColor(A,6),cv2.cvtColor(B,6),mask(330,(150,330,270)),mask(330,hat));H,i=cv2.findHomography(p,q,cv2.RANSAC,3.,maxIters=20000,confidence=.9999);i=i.ravel()>0
    e=np.linalg.norm(cv2.perspectiveTransform(p[i][None],H)[0]-q[i],axis=1);print(g,len(p),'matches',i.sum(),'fit, middle error',np.median(e).round(2),'x',p[i][:,0].min().round(),p[i][:,0].max().round(),'y',p[i][:,1].min().round(),p[i][:,1].max().round())
    for pt in ((-48,-104),(240,-104),(528,-104),(-48,0),(240,0),(528,0)): print('   ',pt,'->',cv2.perspectiveTransform(np.float32([[pt]]),H)[0,0].round(1))
    o[str(g)]=H
np.savez('reg.npz',**o)
yy,xx=np.mgrid[0:660,0:864].astype(np.float32);X=(xx+.5)/K-48;Y=(yy+.5)/K-104;r=[]
for g in (117,116,115):
    P=cv2.perspectiveTransform(np.dstack([X,Y]).reshape(1,-1,2),o[str(g)])[0].reshape(660,864,2);C=cv2.remap(rd(g),P[...,0],P[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    V=C.copy();V[156:,72:792]=cv2.resize(A,(720,1272),interpolation=cv2.INTER_CUBIC)[:504];r+=[tag(C,g),tag(V,f'{g}+154')]
sheet('/tmp/claude-0/s/058206007938/scratchpad/bw/bw/reg.jpg',r,2)
