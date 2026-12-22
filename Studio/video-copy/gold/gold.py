# gold.py look out.jpg pictures... | make out.mp4 : the laundry room's file once more, with
#   1. the three big gold buttons as crisp, warm gold ones (the same button as everywhere), in the same place and size as in the owner's video (giants.npy)
#   2. all gold rings in the same strong, warm gold (the ones without lamps were brownish)
#   3. the brown glassy shapes beside him gone (blobs.py, painted by the film painter)
# It works on the finished file (Game/web/art/tube.mp4), so nothing else of the room changes: he, his trail, the water, the numbers and the sound stay.
import sys,os,subprocess,json;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'bw/pylib');sys.path.insert(0,D+'gold');sys.path.insert(0,D+'vace')
import cv2,numpy as np
cv2.setNumThreads(1);SRC=os.environ.get('SRC',D+'gold/tube.first.mp4');PW,PH=1920,1088;BOX=(77,358,283,315)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def smooth_giants():
    g=np.load(D+'gold/giants.npy');o={}
    for i in (0,1,2):
        q=g[g[:,0]==i];f=q[:,1];last={0:122,1:310,2:336}[i];w=np.ones(len(f))
        # nearness 1/r runs evenly; what is left over is smoothed over a few pictures
        for n in range(3):
            c=np.polyfit(f,1/q[:,4],2,w=w*q[:,4]);e=np.abs(np.polyval(c,f)*q[:,4]-1);w=1/(1+(e/.02)**2)
        def sm(v,f0,s=1.6):
            k=np.exp(-(f-f0)**2/2/s/s)*w;A=np.c_[np.ones(len(f)),f-f0];return np.linalg.lstsq(A*k[:,None]**.5,v*k**.5,rcond=None)[0][0]
        for F in range(int(f[0]),last+1):
            r=1/sm(1/q[:,4],F);o[F]=(i,sm(q[:,2],F,4),sm(q[:,3],F),r)
    return o
GI=smooth_giants();ON={0:(84,88),1:(290,293),2:(317,321)}                                # first pictures: it comes in softly over the video's own small one
COIN=cv2.imread(D+'coin/new.png',-1).astype(np.float32)/255
BL={}
def blob(f):
    import blobs
    for k,(a,z) in blobs.R.items():
        if a<=f<=z and os.path.exists(D+f'vace/jobs/blob_{k}.out.npy'):
            if k not in BL:BL[k]=np.load(D+f'vace/jobs/blob_{k}.out.npy',mmap_mode='r')
            m=blobs.mask(k,f)
            if m.max()==0:return None
            full=np.zeros((848,480,3),np.float32);full[blobs.Y0:blobs.Y1]=BL[k][f-a][...,::-1].astype(np.float32)/255
            return full,cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),3.5)
    return None
def warm(a,keep=None):
    """gold as strong as in the first room: brownish and olive gold becomes warm gold; blue water, pink, purple and white stay"""
    h=cv2.cvtColor(a.astype(np.float32),cv2.COLOR_BGR2HSV);H,S,V=h[...,0],h[...,1],h[...,2]                    # H 0..360
    w=ss(14,24,H)*(1-ss(56,70,H))*ss(.22,.42,S)*ss(.10,.24,V)
    if keep is not None:w=w*(1-keep)
    w=cv2.GaussianBlur(w,(0,0),.8);S2=np.clip(S*(1+.17*w)+.03*w,0,1);lift=w*(1-ss(.52,.74,V))*ss(.12,.30,V);V2=np.clip(V*(1+.27*w*(1-ss(.70,.98,V)))+.17*lift,0,1);S2=np.clip(S2+.13*lift*(1-ss(.62,.85,S)),0,1);H2=H-w*np.clip(H-39,0,30)*.70+w*np.clip(38-H,0,12)*.55
    return cv2.cvtColor(np.dstack([H2,S2,V2]).astype(np.float32),cv2.COLOR_HSV2BGR)
TH={int(q[0]):q[1:4] for q in np.load(D+'gold/thin.npy')};TH[222]=np.array([222.,333.,272.])
def thin(a,x,y,f,free=1.):
    """the one thin grey ring in the bend: gold like the others"""
    if not 207<=f<=222:return a
    cx,cy,r=TH[f];rho=np.hypot(x-cx,y-cy);t=.021*r+1.3;band=np.exp(-((rho-r)/t)**2*.8)
    if band.max()<.02:return a
    q=a[...,2]-.35*a[...,0];kx=a.shape[1]/576.;d=cv2.GaussianBlur(q,(0,0),.8*kx)-cv2.GaussianBlur(q,(0,0),max(2.5,.05*r)*kx);vis=cv2.GaussianBlur(ss(.004,.040,d).astype(np.float32),(0,0),1.2*kx)
    al=np.clip(band*1.25,0,1)*vis*float(ss(206,210,f))*free*(1-ss(.74,.90,a.min(-1)));V=a.max(-1);k=np.clip(.80+1.0*(V-.60),.55,1.12);ang=np.clip(-(y-cy)/r*.6+.5,0,1)
    g=np.dstack([.13+.10*ang,.50+.16*ang,.80+.13*ang]).astype(np.float32)*k[...,None];return a*(1-(al*.92)[...,None])+g*(al*.92)[...,None]
def grid(k,x0,y0,w,h):
    y,x=np.mgrid[0:h,0:w].astype(np.float32);return (x+.5)/k[0]+x0,(y+.5)/k[1]+y0
def lay(a,k,x0,y0,f,him):
    if f not in GI:return a
    i,cx,cy,r=GI[f];r=r*1.035;on=float(ss(ON[i][0]-1,ON[i][1],f));kx,ky=k
    n=max(8,int(np.ceil(2*r*max(k)*1.0)));c=cv2.resize(COIN,(n,n),interpolation=cv2.INTER_AREA);x,y=grid(k,x0,y0,a.shape[1],a.shape[0]);q=1024/1004.
    u=((x-cx)/(r*q)+1)*n/2-.5;v=((y-cy)/(r*q)+1)*n/2-.5;p=cv2.remap(np.dstack([c[...,:3]*c[...,3:],c[...,3]]).astype(np.float32),u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    al=p[...,3]*on;sh=cv2.GaussianBlur(al,(0,0),max(1.,r*.05*kx));free=1-him
    a=a*(1-(.16*np.clip(sh-al,0,1)*free)[...,None]);return a*(1-(al*free)[...,None])+p[...,:3]*(on*free)[...,None]
def himat(o,x,y):
    a=o[662:1080,1288:1693,1];m=cv2.remap(a,((x-BOX[0])/BOX[2]*405-.5).astype(np.float32),((y-BOX[1])/BOX[3]*418-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype(np.float32)/255
    m=np.clip((m-.035)*1.075,0,1);m[(x<BOX[0]+.6)|(x>BOX[0]+BOX[2]-.6)|(y<BOX[1]+.6)|(y>BOX[1]+BOX[3]-.6)]=0;return m
X1,Y1=grid((1.5,1.5),-48,0,864,1272);X2,Y2=grid((520/576.,646/716.),-48,300,520,646)
XT,YT=grid((1,1),-48,-104,576,112)
def put(o,x,y,a,pad=8):
    h,w=a.shape[:2];x0,y0,x1,y1=max(x-pad,0),max(y-pad,0),min(x+w+pad,PW),min(y+h+pad,PH);b=(a.clip(0,1)*255+.5).astype(np.uint8);o[y0:y1,x0:x1]=cv2.copyMakeBorder(b,y-y0,y1-y-h,x-x0,x1-x-w,cv2.BORDER_REPLICATE)[:y1-y0,:x1-x0]
def fix(f,o):
    s=o.copy();M=cv2.transpose(o[0:864,0:1272]).astype(np.float32)/255;C=o[8:654,1288:1808].astype(np.float32)/255;Tp=o[880:992,600:1176].astype(np.float32)/255;L=o[880:1056,8:584].astype(np.float32)/255
    him=himat(o,X1,Y1);b=blob(f)
    if b is not None:
        p,m=b
        for which in (0,1):
            a,x,y,h=(M,X1,Y1,him) if which==0 else (C,X2,Y2,0*X2);q=cv2.remap(p,(x-.5).astype(np.float32),(y-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);w=cv2.remap(m,(x-.5).astype(np.float32),(y-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*(1-h)
            r=a*(1-w[...,None])+q*w[...,None]
            if which==0:M=r
            else:C=r
    M=warm(M,np.maximum(him,0));C=warm(C);Tp=warm(Tp);L=warm(L)
    M=thin(M,X1,Y1,f,1-him);C=thin(C,X2,Y2,f);Tp=thin(Tp,XT,YT,f)
    if f in GI:                                             # what is left of the old brown button in the hidden world: water instead
        i,cx,cy,r=GI[f];g=(C[...,2]-C[...,0]);slide=(np.abs(X2-240)<.50*(Y2-320)+3)&(Y2>326 if i==0 else np.hypot(X2-cx,Y2-cy)<1.45*r);old=((g>-.02)&slide&(Y2<cy+1.5*r)&(Y2>cy-(3.2 if i==0 else 1.5)*r)).astype(np.uint8)
        old=cv2.dilate(old,np.ones((7,7),np.uint8));old[np.hypot(X2-cx,Y2-cy)<.90*r]=1
        if old.any():
            q=(C.clip(0,1)*255).astype(np.uint8);q=cv2.inpaint(q,old,7,cv2.INPAINT_TELEA);w=cv2.GaussianBlur(old.astype(np.float32),(0,0),1.5)[...,None];C=C*(1-w)+q.astype(np.float32)/255*w
    M=lay(M,(1.5,1.5),-48,0,f,him);C=lay(C,(520/576.,646/716.),-48,300,f,0*X2)
    put(s,600,880,Tp);put(s,8,880,L)
    m=(M.clip(0,1)*255+.5).astype(np.uint8);s[0:864,0:1272]=cv2.transpose(m);s[0:864,1272:1280]=s[0:864,1271:1272];s[864:872,0:1280]=s[863:864,0:1280]
    put(s,1288,8,C);return s
def frames(a=0,b=361):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=PW*PH*3)
    for f in range(b):
        d=p.stdout.read(PW*PH*3)
        if len(d)<PW*PH*3:break
        if f>=a:yield f,np.frombuffer(d,np.uint8).reshape(PH,PW,3)
def one(q):return fix(*q)
if __name__=='__main__':
    if sys.argv[1]=='look':
        want=[int(v) for v in sys.argv[3:]];R=[]
        for f,o in frames(0,max(want)+1):
            if f in want:
                s=fix(f,o);up=lambda z:cv2.resize(cv2.transpose(z[0:864,0:1272])[380:1010,72:792],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA);cl=lambda z:cv2.resize(z[8:380,1288:1808],(432,309),interpolation=cv2.INTER_AREA);R.append(np.vstack([cv2.resize(cv2.imread(D+f'bw/r2/n/{f:03d}.png')[253:673],(432,378),interpolation=cv2.INTER_AREA),up(o),up(s),cl(s)]))
        cv2.imwrite(sys.argv[2],np.hstack(R),[1,88])
    if sys.argv[1]=='make':
        from multiprocessing import Pool
        out=sys.argv[2];n=int(os.environ.get('PARTS','3'))
        code=['-c:v','libx264','-preset',os.environ.get('PRESET','slow'),'-crf',os.environ.get('CRF','16'),'-profile:v','high','-level','4.0','-g','48','-bf','2','-maxrate','18M','-bufsize','18M','-c:a','copy','-movflags','+faststart']
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{PW}x{PH}','-r','24','-i','-','-i',SRC,'-map','0:v','-map','1:a','-map_metadata','1','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-r','24']+code+[out],stdin=subprocess.PIPE)
        with Pool(n) as P:
            for i,s in enumerate(P.imap(one,frames(),chunksize=1)):
                p.stdin.write(s.tobytes())
                if i%60==0:print(i,flush=True)
        p.stdin.close();print('done',p.wait(),os.path.getsize(out))
