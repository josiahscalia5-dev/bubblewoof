# wall.py move          : how the wall and the foam bank behind him move between pictures (band y 200..470, he is left out) -> wallmove.npz
# wall.py fill part parts: the wall behind him as it really is, from the pictures in which he does not cover it -> fil2/NNN.png (what no picture shows stays as in fil/)
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam")
from cl import *
src=open(S+'/cam/fill.py').read().split("if __name__=='__main__':")[0].replace('import onnxruntime as ort','');exec(src)
Y0,Y1=190,468;T0=np.load(S+'/cam/topmove.npz')
def gr(g): return cv2.GaussianBlur(cv2.cvtColor(cv2.imread(f'{S}/cam/n/{g}.png'),cv2.COLOR_BGR2GRAY),(0,0),1.5).astype(np.float32)
def free(g): return ((1-cv2.dilate(hole(g).astype(np.uint8),np.ones((9,9))))*255).astype(np.uint8)
def move():
    G={g:gr(g) for g in range(153,208)};F={g:free(max(g,154) if g<=206 else 206) for g in G};o={};np.set_printoptions(suppress=True,precision=1,linewidth=200)
    for g in range(154,207):
        r=[]
        for way,n in (('back',g-1),('fwd',g+1)):
            w0=T0[f'{way}_{g}'];w=np.array([[1,0,w0[0]@(240,60,1)-240],[0,1,w0[1]@(240,60,1)-60]],np.float32);c=0;T=G[g][Y0:Y1];I=G[n][Y0:Y1];a,b=F[g][Y0:Y1].copy(),F[n][Y0:Y1].copy()
            for mode in (cv2.MOTION_TRANSLATION,cv2.MOTION_AFFINE):
                try: c,w=cv2.findTransformECCWithMask(T,I,a,b,w,mode,(3,100,1e-5),5)
                except cv2.error as e: print(g,way,mode,str(e)[-60:])
            w=w.astype(np.float64);w[0,2]-=w[0,1]*Y0;w[1,2]+=Y0-w[1,1]*Y0          # for whole-picture places
            o[f'{way}_{g}']=w;P=lambda x,y:w@np.array([x,y,1.])-(x,y);r+=[round(float(c),3),P(0,330),P(240,330),P(479,330),P(240,460)]
        if g%4==2 or min(r[0],r[5])<.93: print(g,'back',*r[:5],'| fwd',*r[5:])
    np.savez('wallmove.npz',**o)
def fill(pt,ps):
    M=np.load('wallmove.npz');os.makedirs('fil2',exist_ok=True);yy,xx=np.mgrid[0:848,0:480].astype(np.float32);h3=lambda m:np.vstack([m,[0,0,1]])
    C={}
    def pic(g):
        if g not in C: C[g]=(nat(g),lp(cv2.dilate(hole(g).astype(np.uint8),np.ones((7,7))).astype(np.float32),2.))
        return C[g]
    for g in range(154,207):
        if g%ps!=pt: continue
        a,h=pic(g);f=cv2.imread(f'fil/{g}.png').astype(np.float32)/255;acc=np.zeros_like(a);wt=np.zeros((848,480),np.float32)
        for way,d in (('back',-1),('fwd',1)):
            m=np.eye(3)
            for n in range(1,10):
                q=g+(n-1)*d
                if f'{way}_{q}' not in M or not 154<=q+d<=206: break
                m=h3(M[f'{way}_{q}'])@m;X=(m[0,0]*xx+m[0,1]*yy+m[0,2]).astype(np.float32);Y=(m[1,0]*xx+m[1,1]*yy+m[1,2]).astype(np.float32);b,k=pic(q+d)
                ok=ss(3,12,np.minimum(X,479-X))*(1-ss(.02,.3,cv2.remap(k,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=1)));v=ok/(n**3)
                acc+=cv2.remap(b,X,Y,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)*v[...,None];wt+=v
        real=acc/np.maximum(wt,1e-6)[...,None];y1=np.interp(g,(154,166,176,184,206),(452,455,448,440,440));w=ss(0,.004,wt)*(1-ss(y1-22,y1+4,yy))*ss(.0,.5,h);w=np.where(h>0,w,0)
        d=lp(f-real,14.)*0;o=f*(1-w[...,None])+(real+d)*w[...,None];cv2.imwrite(f'fil2/{g}.png',(o.clip(0,1)*255+.5).astype(np.uint8))
if __name__=='__main__':
    move() if sys.argv[1]=='move' else fill(int(sys.argv[2]),int(sys.argv[3]))
