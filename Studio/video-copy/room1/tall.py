# tall.py first last out [start] : every picture on the taller and wider canvas (x -48..528, y -104..1016) for Room 1.
# What leaves the video at its border stays in place in the world: each canvas takes its surroundings from the one before,
# moved by the measured motion and then fitted to the video at the seam (place and colour), so arches, lamps and foam run on without a step.
import sys,time
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
import flow
x,y=grid();IN=(x>.6)&(x<W-.6)&(y>.6)&(y<H-2.6)
DO=cv2.distanceTransform(IN.astype(np.uint8),cv2.DIST_L2,5)/K                    # inside: how far from the video's border
DI=cv2.distanceTransform((~IN).astype(np.uint8),cv2.DIST_L2,5)/K
RIM=np.array([(0,441,419),(48,429,419),(90,441,449),(144,441,426),(168,460,467),(204,468,470),(240,482,484),(300,500,500),(331,500,500)],float)
def water(t):
    l,r=[float(np.interp(t,RIM[:,0],RIM[:,i])) for i in(1,2)];e=l+(r-l)*np.clip(x/W,0,1);return ss(e-14,e+22,y)
Q=2
sm=lambda a:cv2.resize(a.astype(np.float32),(CW//Q,CH//Q),interpolation=cv2.INTER_AREA)
bg=lambda a:cv2.resize(a.astype(np.float32),(CW,CH),interpolation=cv2.INTER_CUBIC)
LUM=np.array([.114,.587,.299],np.float32)
def fillflow(d,w,sig=(18.,60.)):
    """spread what is known along the border to the places outside"""
    o=None
    for s in sig[::-1]:
        n=lp(w,s)+1e-6;v=np.dstack([lp(d[...,i]*w,s) for i in(0,1)])/n[...,None]
        k=(n/(n+.01))[...,None];o=v if o is None else o+(v-o)*k
    return o
def step(t,prev,E):
    ww=water(t)
    def src(X,Y):
        ax,ay=flow.wall(t,X,Y);bx,by=flow.back(t,X,Y);return ax*(1-ww)+bx*ww,ay*(1-ww)+by*ww
    sx,sy=src(x,y);A=samp(prev,sx,sy,K,-MX,-MT)
    # how the carried picture still has to move so that it meets the video at the border
    a8=sm(A@LUM);e8=sm(np.where(IN[...,None],E,A)@LUM);q=lambda v:(v*255).clip(0,255).astype(np.uint8)
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(1);d=D.calc(q(e8),q(a8),None)
    Y,X=np.mgrid[0:CH//Q,0:CW//Q].astype(np.float32);m=cv2.remap(a8,X+d[...,0],Y+d[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    do=sm(DO);tex=lp(np.abs(e8-lp(e8,3)),4);fit=np.exp(-(lp(np.abs(m-e8),2)/.05)**2)*(1-ss(30,64,do))*(do>2)*(np.hypot(d[...,0],d[...,1])<16)*ss(.004,.02,tex)
    f=fillflow(d,fit.astype(np.float32));lim=14.;f=f.clip(-lim,lim)
    dx,dy=bg(f[...,0])*Q/K,bg(f[...,1])*Q/K;sx,sy=src(x+dx,y+dy);A=cv2.remap(prev,((sx+MX)*K-.5).astype(np.float32),((sy+MT)*K-.5).astype(np.float32),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    # and its light and colour
    near=(1-ss(0,26,DO))*(DO>1.5)*IN;G=sm((E-A)*near[...,None]);N=sm(near);off=None
    for s in(70,24,9):
        n=lp(N,s)+1e-5;o=lp(G,s)/n[...,None];k=(n/(n+.02))[...,None];off=o if off is None else off+(o-off)*k
    A=A+bg(off).clip(-.2,.2)*np.exp(-DI/70.)[...,None]
    k=(ss(0,4.5,DO)*IN)[...,None];return (E*k+A*(1-k)).clip(0,1)
SES=None
def lama(img,hole):
    global SES
    import onnxruntime as ort
    if SES is None:
        o=ort.SessionOptions();o.intra_op_num_threads=2;o.log_severity_level=3;o.enable_cpu_mem_arena=False;SES=ort.InferenceSession(S+'/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider'])
    i=[v.name for v in SES.get_inputs()];a=cv2.resize(img,(512,512),interpolation=cv2.INTER_AREA).clip(0,1);m=(cv2.resize(hole.astype(np.float32),(512,512),interpolation=cv2.INTER_LINEAR)>.2).astype(np.float32)
    r=SES.run(None,{i[0]:a[...,::-1].transpose(2,0,1)[None].astype(np.float32),i[1]:m[None,None]})[0][0].transpose(1,2,0)[...,::-1]
    return cv2.resize((r/255. if r.max()>2 else r).copy(),(img.shape[1],img.shape[0]),interpolation=cv2.INTER_CUBIC)
def first(E):
    """the surroundings of the first picture: nothing left the video yet, so the free fill-in program continues it"""
    o=np.where(IN[...,None],E,0).astype(np.float32);todo=~IN
    for y0 in(-104,440):                                                       # upper and lower square
        r=slice(round((y0+MT)*K),round((y0+MT)*K)+CW);L=lama(o[r],todo[r]);o[r]=np.where(todo[r][...,None],L,o[r]);todo[r]=False
    k=(ss(0,3.,DO)*IN)[...,None];return (E*k+o*(1-k)).clip(0,1)
def canvas0(t):
    E=np.zeros((CH,CW,3),np.float32);return samp(frame(t),x,y,K)
if __name__=='__main__':
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];s=int(sys.argv[4]) if len(sys.argv)>4 else a
    os.makedirs(out,exist_ok=True);P=None;t0=time.time()
    if s==0 and os.path.exists('start0.png'): P=cv2.imread('start0.png').astype(np.float32)/255;k=(ss(0,3.,DO)*IN)[...,None];P=canvas0(0)*k+P*(1-k)
    for t in range(s,b):
        while not(os.path.exists(f'up/{t:03d}.png') and os.path.exists(f'matte/{t:03d}.png')): time.sleep(3)
        E=canvas0(t)
        if P is None: P=first(E)
        elif t>s: P=step(t,P,E)
        if t>=a: save(f'{out}/{t:03d}.png',P)
    print('done',a,b,round(time.time()-t0),'s',flush=True)
