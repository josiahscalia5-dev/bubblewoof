# hills.py in.png out.png : World 1 in front of the door: smooth round foam hills left and right instead of the pasted pieces (light on top, soft blue shade below, tiny sparkles on the edge), everything else stays
from base import *
CX,CY=.5,.372
def hills(p,seed=3):
    R=np.hypot(x-CX,(y-CY)*H/W);r=np.random.default_rng(seed);src=p.copy();n=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),1.6);n/=n.std();big=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),26);big/=big.std()
    L=[(.00,.3985,.20,.018),(.21,.4170,.13,.034),(.055,.4420,.20,.036),(.235,.4830,.12,.050),(.02,.5080,.19,.046)]
    Rr=[(1.0,.3975,.20,.017),(.80,.4210,.12,.034),(.955,.4400,.19,.036),(.79,.4900,.12,.050),(.97,.5020,.19,.044)]
    lo=np.where(x<.5,.566+.02*np.sin(x*19),.560+.02*np.sin(x*17+1));ok=ss(.399,.404,R)*ss(lo+.012,lo-.022,y)*np.maximum(ss(.345,.29,x),ss(.655,.71,x))                 # only the far foam; the near hills stay as they are painted
    edgewater=np.clip((src[...,1]-src[...,2]-6)/18,0,1);ok=ok*(1-cv2.GaussianBlur(edgewater,(0,0),3))
    for j,(cx,ty,hw,dr) in enumerate(L+Rr):
        d=(x-cx)/hw;e=ty+dr*d*d+.0011*big;w=ss(2.1,1.7,np.abs(d));up=ss(e-.0011,e+.0011,y);sh=(np.exp(-np.clip(e-y,0,1)/.009)*(1-up)*.17*w*ok)[...,None]*(src.min(2)[...,None]>105);p=p*(1-sh*np.array([.55,.8,1.],np.float32))
        t=np.clip((y-e)/.085,0,1)**.8;rim=np.exp(-((y-e)/.0045)**2);c=np.array((232,246,254),np.float32)*(1-t[...,None])+np.array((236,224,218),np.float32)*t[...,None];c=c+rim[...,None]*np.array((8,4,0),np.float32)+n[...,None]*1.7+big[...,None]*1.6
        m=(up*w*ok)[...,None];p=p*(1-m)+c*m
    for _ in range(150):                                              # sparkles on the foam
        a_,b_=r.uniform(0,.30),r.uniform(.42,.56);a_=a_ if r.random()<.5 else 1-a_;cx,cy=a_*W,b_*H;i,j=int(min(cy,H-1)),int(min(cx,W-1))
        if ok[i,j]<.9:continue
        q=r.uniform(1.2,2.6);x0,x1,y0,y1=max(0,int(cx-12)),min(W,int(cx+13)),max(0,int(cy-12)),min(H,int(cy+13));G=np.exp(-((X[y0:y1,x0:x1]-cx)**2+(Y[y0:y1,x0:x1]-cy)**2)/q**2)[...,None];p[y0:y1,x0:x1]=p[y0:y1,x0:x1]+(255-p[y0:y1,x0:x1])*G*.9
    return p
if __name__=='__main__':
    p=him(hills(cv2.imread(sys.argv[1]).astype(np.float32)));cv2.imwrite(sys.argv[2],p.clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/hills.jpg',cv2.resize(p.clip(0,255).astype(np.uint8),(720,1280),interpolation=cv2.INTER_AREA),[1,93]);print('hills ready')
