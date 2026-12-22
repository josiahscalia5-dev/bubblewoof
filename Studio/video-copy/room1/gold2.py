# gold2.py : follows each of the video's own gold buttons from picture to picture (Room 1) -> gold2.npy (button, picture, x, y, half width, half height)
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
SEED={ # button: seeds (picture, x, y) read off the sheets
'A':[(0,88,470),(12,75,483),(18,58,506),(24,31,547)],'B':[(0,147,397),(12,147,404),(24,143,429),(30,134,451),(36,115,485),(42,76,536)],
'C':[(0,175,358),(12,181,360),(24,197,375),(30,206,389),(36,215,403),(42,212,417)],'D':[(0,153,333),(12,168,335),(36,210,361),(42,225,375),(48,235,394),(54,250,420),(60,273,458)],
'E':[(48,225,358),(54,235,370),(60,244,391),(66,248,411)],'F':[(60,250,357),(66,237,375),(72,246,394)],'G':[(72,270,365),(78,257,380),(84,246,402),(90,218,436)],
'H':[(84,284,370),(90,255,387),(96,238,411)],'I':[(90,297,364),(96,268,374),(102,239,395),(108,212,430)],'J':[(102,270,374),(108,245,385),(114,231,417)],'K':[(114,250,379),(120,237,401)]}
IM={}
def pic(f):
    if f not in IM: IM[f]=cv2.GaussianBlur(cv2.imread(f'n/{f:03d}.png'),(0,0),.8).astype(np.float32)/255
    return IM[f]
yy,xx=np.mgrid[0:848,0:480].astype(np.float32)
def refine(f,x,y,r):
    a=pic(f);B,G,R=a[...,0],a[...,1],a[...,2];w=int(r*1.9+6);h=int(r*1.1+6)
    x0,x1,y0,y1=max(0,int(x)-w),min(480,int(x)+w),max(0,int(y)-h),min(848,int(y)+h)
    if x1-x0<8 or y1-y0<6: return None
    m=ss(.30,.46,R[y0:y1,x0:x1]-B[y0:y1,x0:x1])*ss(.18,.30,G[y0:y1,x0:x1]-B[y0:y1,x0:x1])*ss(.45,.6,R[y0:y1,x0:x1])
    k=(m>.5).astype(np.uint8);n,l,s,c=cv2.connectedComponentsWithStats(k,connectivity=8)
    if n<2: return None
    best=None
    for i in range(1,n):
        if s[i,4]<8: continue
        d=np.hypot(c[i][0]+x0-x,(c[i][1]+y0-y)*1.6)-.25*np.sqrt(s[i,4]);best=(d,i) if best is None or d<best[0] else best
    if best is None or best[0]>r*.7+7: return None
    i=best[1];X,Y,Wd,Hg,A=s[i];return X+x0+Wd/2,Y+y0+Hg/2,Wd/2,Hg/2
T=[]
for b,(n,S_) in enumerate(SEED.items()):
    S_=np.array(S_,float);t0,t1=int(S_[0,0]),int(S_[-1,0]);last=None
    for f in range(t0,t1+1):
        x,y=np.interp(f,S_[:,0],S_[:,1]),np.interp(f,S_[:,0],S_[:,2]);r=max(6,(y-285)*.27)
        q=refine(f,x,y,r)
        if q: T.append([b,f,*q])
T=np.array(T);np.save('gold2.npy',T)
np.set_printoptions(suppress=True,precision=1,linewidth=170)
for b,n in enumerate(SEED): q=T[T[:,0]==b];print(n,len(q),'half width / (y-h) for h=250,280:',np.median(q[:,4]/(q[:,3]-250)).round(3),np.median(q[:,4]/(q[:,3]-280)).round(3));print(q[::max(1,len(q)//7),1:].tolist())
