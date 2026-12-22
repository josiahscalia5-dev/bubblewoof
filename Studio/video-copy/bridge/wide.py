# wide.py [seed] : the wide picture in full sharpness (K=1.5, 1716x1680): film's place cam/ext/184 | painted piece try_SEED.png (sharpened like the rooms) | Room 1's first picture without him -> wide15.png; calm15.png = Room 1's calm water
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam')
from cl import *
import onnxruntime as ort
CUT,GAP=408,160;C1,G1=int(CUT*K),int(GAP*K)
def sharp(im):
    o=ort.SessionOptions();o.intra_op_num_threads=3;o.log_severity_level=3;s=ort.InferenceSession(f'{S}/dl/m_general/model.onnx',o,providers=['CPUExecutionProvider']);x=cv2.copyMakeBorder(im,16,16,16,16,cv2.BORDER_REFLECT_101)[...,::-1].astype(np.float32)/255
    r=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[64:-64,64:-64,::-1];return r.clip(0,1)
def drops_out(W):
    """two squashed drops that stand still on the water beside his hat"""
    sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open');from plate import sess,lama
    x,y=600,680;q=(W[y:y+512,x:x+512]*255+.5).astype(np.uint8);k=np.zeros((512,512),np.uint8);k[900-y:968-y,805-x:1010-x]=1;p=q.copy();p[k>0]=0;r=lama(sess(4),p,k).astype(np.float32)/255;a=lp(k.astype(np.float32),2.)[...,None];a=np.maximum(a,k[...,None]*1.)
    W=W.copy();cv2.imwrite('dr.jpg',np.hstack([q,(r*255).astype(np.uint8)]),[1,92]);W[y:y+512,x:x+512]=W[y:y+512,x:x+512]*(1-a)+r*a;return W
if __name__=='__main__':
    seed=sys.argv[1] if len(sys.argv)>1 else '1';f=lambda p:cv2.imread(p).astype(np.float32)/255
    L=f(S+'/cam/ext/184.png');E=f(S+'/r1/ext/000.png');c=f('calm0.png');c15=cv2.resize(c,(864,1680),interpolation=cv2.INTER_CUBIC).clip(0,1);c15=(c15+.35*(c15-lp(c15,1.6))).clip(0,1);cv2.imwrite('calm15.png',(c15*255+.5).astype(np.uint8))
    yy,xx=np.mgrid[0:1680,0:864].astype(np.float32)/K;him=ss(0,14,np.minimum(np.minimum(xx-188,388-xx),yy-498))                                 # where he sits: from the calm picture
    low=ss(618,650,yy);w=np.maximum(him,low)[...,None];R=E*(1-w)+c15*w
    p=cv2.imread(f'try_{seed}.png') if os.path.exists(f'try_{seed}.png') else cv2.imread(f'{S}/../sd/jobs/gap{seed}.out.png');q=sharp(p);q=cv2.resize(q,(768,1680),interpolation=cv2.INTER_AREA);x0=int((CUT+GAP//2-256)*K)      # window starts at column x0 of the wide picture
    W=np.zeros((1680,C1+G1+864,3),np.float32);W[:,:C1]=L[:,:C1];W[:,C1+G1:]=R
    # the painted piece takes the light of both neighbours at its borders (difference spread softly over the gap)
    a=C1-x0;b=a+G1;dl=lp((L[:,C1-30:C1]-q[:,a-30:a]).mean(1,keepdims=True),14);dr=lp((R[:,:30]-q[:,b:b+30]).mean(1,keepdims=True),14);t=np.linspace(0,1,G1)[None,:,None].astype(np.float32)
    g=q[:,a:b]+dl*(1-t)+dr*t;W[:,C1:C1+G1]=g
    e=12;u=np.linspace(0,1,2*e)[None,:,None].astype(np.float32);u=u*u*(3-2*u);gl=q[:,a-e:a+e]+dl;W[:,C1-e:C1]=L[:,C1-e:C1]*(1-u[:,:e])+gl[:,:e]*u[:,:e];W[:,C1:C1+e]=L[:,C1:C1+e]*(1-u[:,e:])*0+W[:,C1:C1+e]
    gr=q[:,b-e:b+e]+dr;i=C1+G1;W[:,i:i+e]=gr[:,e:]*(1-u[:,e:])+R[:,:e]*u[:,e:]
    W=drops_out(W.clip(0,1));cv2.imwrite('wide15.png',(W*255+.5).astype(np.uint8));cv2.imwrite('w.jpg',cv2.resize((W[150:1000]*255).astype(np.uint8),None,fx=.9,fy=.9,interpolation=cv2.INTER_AREA),[1,90]);print(W.shape)
