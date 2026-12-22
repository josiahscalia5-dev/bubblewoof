# topwool.py start : the strip above the video in room 1's first picture gets real knitted wall from picture 156 of the same video (instead of a blurry fill and a completed button on the ceiling)
#                    -> start1.png;  topwool.py run : tall2.py carries it through pictures 0..47 -> ext_w/, topwool.py put : its strip goes into ext/ (originals in ext_c/)
import sys,subprocess
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
import tall
from tall import *
rd=lambda n:cv2.imread(n).astype(np.float32)/255
def seg(ax,ay,bx,by):
    t=np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1);return np.hypot(x-ax-t*(bx-ax),y-ay-t*(by-ay))
def paint(P,m,x0=-8,y0=-104,n=384):
    r=np.s_[round((y0+MT)*K):round((y0+MT+n)*K),round((x0+MX)*K):round((x0+MX+n)*K)];L=lama(P[r],m[r]);L=L+(L-cv2.GaussianBlur(L,(0,0),1.3))*.5;w=np.maximum(cv2.GaussianBlur(m[r],(0,0),2.),0)[...,None];o=P.copy();o[r]=o[r]*(1-w)+L*w;return o.clip(0,1)
def start():
    P=rd('ext/000.png');Q=rd('ext/156.png');z=1.0;th=-.06;X,Y=x-190,y;s=samp(Q,232+(X*np.cos(th)-Y*np.sin(th))/z,94+(X*np.sin(th)+Y*np.cos(th))/z,K,-MX,-MT);s=s+(s-cv2.GaussianBlur(s,(0,0),1.5))*.35
    tip=np.minimum(seg(156,-7,148,12),seg(156,-7,165,12));keep=1-ss(7,17,tip);edge=x-(322-.42*y)                      # the right seam follows the braids
    ref=((x>362)&(x<470)&(y>-100)&(y<40))|((x>42)&(x<115)&(y>4)&(y<60));own=(y<-4)&(x>42)&(x<330)                      # the colours of the wool in this picture
    u,v=P[ref],s[own];s=((s-v.mean(0))*(u.std(0)/v.std(0)).clip(.8,1.45)+u.mean(0)).clip(0,1);glow=np.exp(-np.hypot(x-215,(y-20)*1.3)/75)[...,None];s=1-(1-s)*(1-glow*np.array([.02,.12,.30],np.float32))      # and the star's warm light
    w=(1-ss(-5,-3,y))*ss(38,42,x)*(1-ss(-4,0,edge))*(1-keep);O=P*(1-w[...,None])+s*w[...,None]
    m=((y>-13)&(y<1.5)&(x>36)&(edge<8)&(tip>12))|((np.abs(edge)<10)&(y<1.5))|((x>196)&(x<272)&(y>-13)&(y<9))|((x>36)&(x<47)&(y<1.5));O=paint(O,m.astype(np.float32),x0=8);save('start1.png',O)
    v=np.s_[0:round((104+120)*1.5)];t=np.vstack([P[v],O[v]]);cv2.imwrite('/tmp/claude-0/s/336304574931/scratchpad/bw/bw/t.jpg',(cv2.resize(t,None,fx=1.7,fy=1.7,interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8),[1,92])
LAST=48
def run():
    """the same way of carrying along as tall2.py; the sliver of the button at the upper border of pictures 0..9 becomes wool first"""
    src=open('tall2.py').read().split("if __name__=='__main__':")[0];g=globals();exec(src,g);c0=g['canvas0']
    def cv(t):
        E=c0(t)
        if t>9: return E
        P=cv.last if cv.last is not None else E;ins=IN[...,None];V=np.where(ins,E,P);m=((x>192)&(x<284)&(y>-6)&(y<9.5)).astype(np.float32);V=paint(V,m,x0=8);return np.where(ins,V,0).astype(np.float32)
    cv.last=rd('start1.png');g['canvas0']=cv;os.makedirs('ext_w',exist_ok=True)
    P=cv.last;k=(ss(0,3.,DO)*IN)[...,None];P=cv(0)*k+P*(1-k);st=g['unbadge'](P);save('ext_w/000.png',P)
    for t in range(1,LAST):
        cv.last=st;P,st=g['step2'](t,st,cv(t));st=g['unbadge'](st);save(f'ext_w/{t:03d}.png',P);print(t,flush=True)
def put():
    os.makedirs('ext_c',exist_ok=True)
    for t in range(LAST):
        n=f'ext/{t:03d}.png';b=f'ext_c/{t:03d}.png'
        if not os.path.exists(b): os.link(n,b)
        A,N=rd(b),rd(f'ext_w/{t:03d}.png');w=1-ss(-1,2,y)
        if t<=9: w=np.maximum(w,ss(186,194,x)*(1-ss(282,290,x))*(1-ss(9,12,y)))
        v=(w*(1-ss(LAST-6,LAST,t)))[...,None];save(f'ext/{t:03d}.png',A*(1-v)+N*v)
if __name__=='__main__':
    {'start':start,'run':run,'put':put}[sys.argv[1]]()
