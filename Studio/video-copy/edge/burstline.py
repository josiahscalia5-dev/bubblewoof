# burstline.py part parts : Room 1, pictures 43..66: the golden burst of the first big button (left of him) belongs to the water, not to his wave.
#   world.py had put the whole burst into the wave's mask, so it jumped sideways with him when he steered. Now the mask there is only the wave itself (its usual line); above that line the owner's picture stands still,
#   and below it the hidden world gets the other half of the burst: the glowing button from the video's own button (44), the cloud and the sparkles (45..52) mirrored at the line of the wave.
#   Works on edge/cw_before/ (the state slide.py starts from), keeps the older state in edge/cw_before2/. Afterwards: slide.py, pics.py for these pictures.
import sys,os;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib");sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1");os.chdir("/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from world import *
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/edge/cw_before/';D2='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/edge/cw_before2/';os.makedirs(D2,exist_ok=True)
def line(e):
    """the wave's line as a straight one: signed distance of every pixel (below = +), and the place mirrored at it"""
    xs=np.arange(-48,150);s,k=np.polyfit(xs,e[0,(xs-PX0).astype(int)],1);d=(yy-(s*xx+k))/np.hypot(s,1);n=np.array([-s,1.])/np.hypot(s,1);return d,(xx-2*d*n[0]-PX0-.5).astype(np.float32),(yy-2*d*n[1]-PY0-.5).astype(np.float32)
def burst(f,F,W,e,A):
    """light of the burst below the wave's line: premultiplied colour and how solid it is"""
    t=f-44;cx,cy=62-2.2*t,556+4.6*t;R=float(np.interp(t,(1,2,4,8,14),(100,112,135,165,190)));near=1-ss(.80,1.02,np.hypot((xx-cx)/R,(yy-cy)/R))
    a=np.clip((F[...,2]-W[...,2]-.05)/(1-W[...,2]-.05),0,1);warm=ss(-.02,.16,F[...,2]-F[...,0]);a=a*np.maximum(warm,ss(.75,.95,F.min(-1)))*near*(1-np.clip(cv2.dilate(A.astype(np.float32),E(9))*20,0,1))
    P=(F-W*(1-a[...,None])).clip(0,1)*(a>0)[...,None];d,X,Y=line(e);q=lambda v:cv2.remap(v.astype(np.float32),X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    near=near*(1-ss(70,112,d));return q(P)*near[...,None],q(a)*near
def glow(W):
    """the glowing button of picture 44, whole: the video's own button full of light"""
    global SPR
    a,m,ray=btnfit.sprite();x,y,r=63.5,551.,83.;c,q=btnfit.lay(a,m,x,y,r,xx,yy);u=np.hypot((xx-x)/(r*.86),(yy-(y-.07*r))/(r*.60));g=(.90-.45*ss(.55,1.05,u))[...,None];L=np.array([.66,.97,1.],np.float32)*(1-ss(.0,.9,u))[...,None]+np.array([.25,.90,1.],np.float32)*ss(.0,.9,u)[...,None]
    lit=c*(1-g)+L*g;lit=(lit*1.12).clip(0,1);h=cv2.GaussianBlur(q,(0,0),7)*.55*(1-q);return lit*q[...,None]+np.array([.30,.80,1.],np.float32)*h[...,None],np.maximum(q,q+h)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for f in range(43,67):
        if f%b!=a:continue
        for t in ('','_m'):
            if not os.path.exists(D2+f'{f:03d}{t}.png'):cv2.imwrite(D2+f'{f:03d}{t}.png',cv2.imread(D+f'{f:03d}{t}.png'),[cv2.IMWRITE_PNG_COMPRESSION,1])
        W=cv2.imread(D2+f'{f:03d}.png').astype(np.float32)/255;M=cv2.imread(D2+f'{f:03d}_m.png')
        A=him(f);Ag=cv2.GaussianBlur(cv2.dilate((A>.05).astype(np.float32),E(7)),(0,0),2.5);e=edge(f)-np.interp(f,(0,14,30),(12,15,20));Wk=ss(-8,9,yy-e)*wk(f);M1=np.maximum(np.maximum(Ag,Wk),rainbow(f))
        m=np.minimum(M[...,0].astype(np.float32)/255,M1);F=cv2.resize(cv2.imread(f'ext/{f:03d}.png'),(576,1120),interpolation=cv2.INTER_AREA)[404:1120].astype(np.float32)/255;C=W
        if 44<=f<=52:
            e2=np.asarray(e)*np.ones_like(xx) if np.ndim(e)<2 or np.shape(e)[0]==1 else e
            if f==44:                                                     # below the line the drawn one takes over the light of the real half
                P,al=glow(W);d,X,Y=line(e2);G=(F-(W*(1-al[...,None])+P))*(al>.5)[...,None];G=cv2.GaussianBlur(G,(0,0),2.);G=cv2.remap(G.astype(np.float32),X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);P=P+G*(al*np.exp(-np.maximum(d,0)/30))[...,None]
            else:
                P,al=burst(f,F,W,e2,A);k=float(np.interp(f,(48,51),(1,0)));P=P*k;al=al*k
            C=W*(1-al[...,None])+P
        keep=(1-ss(0.,.9 if 44<=f<=52 else .02,m))[...,None];C=C*(1-keep)+F*keep
        M[...,0]=(m*255+.5).astype(np.uint8);cv2.imwrite(D+f'{f:03d}.png',(C.clip(0,1)*255+.5).astype(np.uint8));cv2.imwrite(D+f'{f:03d}_m.png',M)
