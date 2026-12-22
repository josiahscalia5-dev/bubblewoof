# side.py : what the scenery would look like left and right of the picture (free fill-in program), for wide screens only
import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
import onnxruntime as ort
A=cv2.imread('menu.png').astype(np.float32)/255;H0,W0=A.shape[:2];MX=260;N=700
o=ort.SessionOptions();o.intra_op_num_threads=2;o.log_severity_level=3
SES=ort.InferenceSession(S+'/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider']);nm=[x.name for x in SES.get_inputs()]
def lama(img,hole):
    n=img.shape[0];a=cv2.resize(img,(512,512),interpolation=cv2.INTER_AREA).clip(0,1);m=(cv2.resize(hole,(512,512),interpolation=cv2.INTER_LINEAR)>.02).astype(np.float32)
    r=SES.run(None,{nm[0]:a[...,::-1].transpose(2,0,1)[None].astype(np.float32),nm[1]:m[None,None]})[0][0].transpose(1,2,0)[...,::-1]
    if r.max()>2: r=r/255.
    return cv2.resize(r.copy(),(n,n),interpolation=cv2.INTER_CUBIC)
# everything that is not scenery
M=np.zeros((H0,W0),np.float32);y,x=np.mgrid[0:H0,0:W0].astype(np.float32)
def disc(cx,cy,r): M[(x-cx)**2+(y-cy)**2<r*r]=1
disc(430,945,418);disc(759,599,56);disc(817,678,34);disc(67,1248,44);disc(809,82,72);disc(777,387,96);disc(89,215,26);disc(122,360,26)
M[20:520,150:760]=1;M[415:612,22:164]=1;M[1420:1700,160:726]=1
P=np.zeros((H0,W0+2*MX,3),np.float32);P[:,MX:MX+W0]=A;K=np.ones((H0,W0+2*MX),np.float32);K[:,MX:MX+W0]=M
out=np.zeros_like(P);w=np.zeros(P.shape[:2],np.float32)
ys=[0,358,716,1074] ; ys=[round(v) for v in np.linspace(0,H0-N,5)]
r=np.minimum(np.arange(N),N-1-np.arange(N)).astype(np.float32);win=np.minimum(1,(r+1)/170)
for side in (0,1):
    x0=0 if side==0 else P.shape[1]-N
    for y0 in ys:
        c=(slice(y0,y0+N),slice(x0,x0+N));q=lama(P[c],K[c]);v=win.copy()
        if y0==0: v[:N//2]=1
        if y0==ys[-1]: v[N//2:]=1
        v=np.tile(v[:,None],(1,N));out[c]+=q*v[...,None];w[c]+=v
out/=np.maximum(w,1e-6)[...,None];np.save('side.npy',out)
v=P.copy();b=w>0;ex=np.ones(P.shape[:2],bool);ex[:,MX:MX+W0]=False;v[ex]=out[ex];cv2.imwrite('side.jpg',(v*255).clip(0,255),[1,92]);u=out.copy();cv2.imwrite('side_plate.jpg',(u*255).clip(0,255),[1,92])
