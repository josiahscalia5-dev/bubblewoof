# join.py [workers] : the blue part of the opening. The owner's new film (Studio/originals/washer-to-new-world.mp4, 121 pictures) begins with the last picture of the girl's film
# and ends with picture 109 of the old whirlpool film; from there the old film goes on (110-153, he lands in the water). One file: whirlpool.mp4.
# The camera glides backward at the end of the new film and pushes forward in the old one: around that place the time runs slower for a moment (he floats at the top, then falls).
import sys,os,subprocess
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw';sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
NEW,OLD=S+'/open/new',S+'/t2/w';W,H=480,848
def pic(j):return cv2.imread(f'{NEW}/{j:04d}.png' if j<=121 else f'{OLD}/{j-12:04d}.png')        # place in the row: 1-121 the new film, 122 = picture 110 of the old one ... 165 = 153
def plan():
    # which place of the row every picture of the file shows
    v0=.2;o=[float(j) for j in range(2,119)]                       # 2..118 as they are
    def ease(a,b,n,slow_at_end):
        t=np.arange(1,n+1)/n;d=b-a;v1=1.;q=(v1*t+(v0-v1)*t*t/2)*n if slow_at_end else (v0*t+(v1-v0)*t*t/2)*n;return [a+float(x)*d/((v0+v1)/2*n) for x in q]
    o+=ease(118,121,5,True);o+=ease(121,127,10,False);o+=[float(j) for j in range(128,166)];return o
def glob(a,b):
    g=[cv2.cvtColor(v,cv2.COLOR_BGR2GRAY) for v in (a,b)];m=np.full(g[0].shape,255,np.uint8);m[150:500,120:370]=0;m[:70,:70]=0;m[795:,300:]=0
    p=cv2.goodFeaturesToTrack(g[0],900,.004,7,mask=m);q,s,_=cv2.calcOpticalFlowPyrLK(g[0],g[1],p,None,winSize=(25,25),maxLevel=4);k=s.ravel()>0
    M,i=cv2.estimateAffinePartial2D(p[k],q[k],ransacReprojThreshold=2.5);return M
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def flow(a,b,M):
    # where every place of a is in b
    x=M[0,0]*xx+M[0,1]*yy+M[0,2];y=M[1,0]*xx+M[1,1]*yy+M[1,2];w=cv2.remap(b,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);f=d.calc(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),cv2.cvtColor(w,cv2.COLOR_BGR2GRAY),None);f=cv2.GaussianBlur(f,(0,0),1.5)
    X,Y=xx+f[...,0],yy+f[...,1];return np.dstack([M[0,0]*X+M[0,1]*Y+M[0,2]-xx,M[1,0]*X+M[1,1]*Y+M[1,2]-yy]).astype(np.float32)
SIGN=None
def signs():
    # the still signs (AI, KlingAI): the thin bright lines that stand in the same place in every picture
    global SIGN
    if SIGN is None:
        q=[]
        for n in list(range(1,122,6))+list(range(126,166,4)):
            g=cv2.cvtColor(pic(n),cv2.COLOR_BGR2GRAY).astype(np.float32);q.append(g-cv2.GaussianBlur(g,(0,0),4))
        m=np.median(np.stack(q),0);k=np.zeros((H,W),np.uint8);k[20:52,18:52]=m[20:52,18:52]>1.6;k[812:842,312:474]=m[812:842,312:474]>2.5;SIGN=cv2.dilate(k,np.ones((3,3),np.uint8))
    return SIGN
def bare(a):return cv2.inpaint(a,signs(),3,cv2.INPAINT_TELEA)
def between(a,b,t):
    M=glob(a,b);N=cv2.invertAffineTransform(M);f,g=flow(a,b,M),flow(b,a,N)
    def true(f,g):                      # does the way there and back end where it began? Not where something is hidden in one of the two
        q=cv2.remap(g,xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);e=np.hypot(*np.moveaxis(f+q,2,0));return np.exp(-(cv2.GaussianBlur(e,(0,0),1.2)/1.6)**2).astype(np.float32)
    def part(im,fl,s,c):
        # the picture im moved by s of its way: look back from the new place (four rounds find the flow there)
        u=fl*s
        for _ in range(6):u=cv2.remap(fl,xx-u[...,0],yy-u[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*s
        x,y=xx-u[...,0],yy-u[...,1];ok=((x>=0)&(x<=W-1)&(y>=0)&(y<=H-1)).astype(np.float32)
        return cv2.remap(im,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32),cv2.GaussianBlur(ok,(0,0),2)*ok*(cv2.remap(c,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)+.004)
    A,ka=part(a,f,t,true(f,g));B,kb=part(b,g,1-t,true(g,f));wa,wb=(1-t)*ka+1e-5,t*kb+1e-5
    # where the two do not agree take the better picture, not a mixture
    d=np.abs(cv2.GaussianBlur(A,(0,0),1.5)-cv2.GaussianBlur(B,(0,0),1.5)).max(2);p=1+np.clip(d/18,0,4);wa,wb=cv2.GaussianBlur((wa/(wa+wb))**p,(0,0),.8),cv2.GaussianBlur((wb/(wa+wb))**p,(0,0),.8)
    return np.clip((A*wa[...,None]+B*wb[...,None])/(wa+wb)[...,None]+.5,0,255).astype(np.uint8)
def layers(j,t):
    # from picture 109 of the old film on he moves otherwise than the wall behind him: both are moved by themselves (plate.py: the wall without him; whirl/cut.py: he cut out)
    n=[j-12,j-11];P=[cv2.imread(f'{S}/open/plate/{i:04d}.png') for i in n];o=between(P[0],P[1],t).astype(np.float32);C=[bare(pic(j)),bare(pic(j+1))];m=[]
    for i in n:
        k=cv2.imread(f'{S}/whirl/mat/{i:04d}.png',0);q,l,st,_=cv2.connectedComponentsWithStats((k>60).astype(np.uint8));k=(l==1+int(np.argmax(st[1:,4]))).astype(np.uint8)
        k=cv2.morphologyEx(k,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)));m.append(cv2.GaussianBlur(cv2.dilate(k,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(np.float32),(0,0),1.6))
    g=[cv2.cvtColor(v,cv2.COLOR_BGR2GRAY) for v in C];pt=cv2.goodFeaturesToTrack(g[0],400,.004,5,mask=(m[0]>.95).astype(np.uint8)*255);q,s,_=cv2.calcOpticalFlowPyrLK(g[0],g[1],pt,None,winSize=(25,25),maxLevel=3);k=s.ravel()>0
    M,_=cv2.estimateAffinePartial2D(pt[k],q[k],ransacReprojThreshold=2.);N=cv2.invertAffineTransform(M);F=[np.clip(C[i]*m[i][...,None]+128*(1-m[i][...,None]),0,255).astype(np.uint8) for i in (0,1)]
    Q=np.zeros((H,W,3),np.float32);A=np.zeros((H,W),np.float32)
    for i,fl,s,w in ((0,flow(F[0],F[1],M),t,1-t),(1,flow(F[1],F[0],N),1-t,t)):
        u=fl*s
        for _ in range(6):u=cv2.remap(fl,xx-u[...,0],yy-u[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*s
        x,y=xx-u[...,0],yy-u[...,1];Q+=w*cv2.remap(C[i].astype(np.float32)*m[i][...,None],x,y,cv2.INTER_CUBIC);A+=w*cv2.remap(m[i],x,y,cv2.INTER_CUBIC)
    A=np.clip(A,0,1)[...,None];return np.clip(o*(1-A)+Q+.5,0,255).astype(np.uint8)
def one(q):
    i,s=q;j=int(np.floor(s+1e-6));t=s-j
    if t<.004:o=pic(j)
    elif t>.996:o=pic(j+1)
    else:
        a,b=pic(j),pic(j+1);A,B=bare(a),bare(b);o=(layers(j,t) if j>=121 else between(A,B,t)).astype(np.float32);k=cv2.GaussianBlur(cv2.dilate(signs(),np.ones((3,3),np.uint8)).astype(np.float32),(0,0),.8)[...,None]
        o=np.clip(o+((a.astype(np.float32)-A)*(1-t)+(b.astype(np.float32)-B)*t)*k+.5,0,255).astype(np.uint8)       # the signs stand still
    cv2.imwrite(f'{S}/open/film/{i:04d}.png',o);return i
if __name__=='__main__':
    p=plan();os.makedirs(S+'/open/film',exist_ok=True)
    for f in os.listdir(S+'/open/film'):os.remove(S+'/open/film/'+f)
    print(len(p),'pictures',[round(v,2) for v in p[113:135]])
    with ProcessPoolExecutor(4) as ex:list(ex.map(one,list(enumerate(p,1))))
