# rest.py up|down first last threads : what is still empty in world/ (never seen in the film): carried along from the picture before by the rule of motion,
# and only what is new at the border is made (LaMa). One picture after the other. -> rest/NNNN_up.png, _down.png (halves), joined by rest.py join first last -> sheet/
import sys,os
from tall import *
CUT=372-Y0                              # up: rows before, down: rows after
def sess(th):
    import onnxruntime as ort
    o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
    return ort.InferenceSession(f'{S}/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider'])
def lama(s,im,h):
    n=[i.name for i in s.get_inputs()];r=s.run(None,{n[0]:(im[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None],n[1]:(h>0)[None,None].astype(np.float32)})[0][0].transpose(1,2,0)
    if r.max()<=2:r=r*255
    return r[...,::-1].clip(0,255)
def carry(O,n):
    # the finished picture n-1, moved to picture n
    x,y=back(n,GX,GY);u,v=up(x)-X0,up(y)-Y0;ok=(u>1)&(u<TW-2)&(v>1)&(v<TH_-2)
    P=cv2.remap(O,u,v,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);b=cv2.GaussianBlur(P,(0,0),1.1);return np.clip(P+(P-b)*.22,0,255),ok
def lay(F,E,P,k,g=14.):
    # put P where F is empty (and k says it is there), with an even light and a soft edge
    ring=(E==0)&k&(cv2.dilate(E,np.ones((49,49),np.uint8))>0)
    if ring.sum()>300:P=P+np.clip(spread(np.where(ring[...,None],F-P,0),ring),-50,50)
    m=(E>0)&k;a=np.where(E>0,0,1-soft((E==0).astype(np.uint8),g))*k;a=np.where(E>0,m.astype(np.float32),a*(cv2.dilate(m.astype(np.uint8),np.ones((31,31),np.uint8))>0))[...,None]
    return F*(1-a)+P*a,np.where(m,0,E).astype(np.uint8)
if __name__=='__main__':
    side=sys.argv[1];os.makedirs('rest',exist_ok=True);os.makedirs('sheet',exist_ok=True)
    if side=='join':
        for n in range(int(sys.argv[2]),int(sys.argv[3])):
            o=np.vstack([cv2.imread(f'rest/{n:04d}_up.png')[:CUT],cv2.imread(f'rest/{n:04d}_down.png')[CUT:]]);cv2.imwrite(f'sheet/{n:04d}.png',o)
        sys.exit()
    a,b=int(sys.argv[2]),int(sys.argv[3]);s=sess(int(sys.argv[4]));O=None
    if os.path.exists(f'rest/{a-1:04d}_{side}.png'):O=cv2.imread(f'rest/{a-1:04d}_{side}.png')
    for n in range(a,b):
        F=cv2.imread(f'world/{n:04d}.png').astype(np.float32);E=(cv2.imread(f'world/{n:04d}_e.png',0)>0).astype(np.uint8)
        if side=='up':E[CUT:]=0
        else:E[:CUT]=0
        e0=int(E.sum())
        if E.any():
            E=cv2.dilate(E,np.ones((5,5),np.uint8))
            if O is not None and (n-1) in CO:P,k=carry(O,n);F,E=lay(F,E,P,k)
            e1=int(E.sum())
            if e1>40:
                y0=0 if side=='up' else TH_-512
                t=np.clip(F[y0:y0+512],0,255);h=E[y0:y0+512];t=cv2.copyMakeBorder(t.astype(np.uint8),0,0,16,16,cv2.BORDER_REFLECT_101);h=cv2.copyMakeBorder(h,0,0,16,16,cv2.BORDER_REFLECT_101)
                h=cv2.dilate(h,np.ones((7,7),np.uint8));r=lama(s,t,h)[:,16:-16];P=F.copy();P[y0:y0+512]=r;k=np.zeros(E.shape,bool);k[y0:y0+512]=True
                m=cv2.GaussianBlur(cv2.dilate(E,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.5);m=np.maximum(m,E)[...,None]*k[...,None];F=F*(1-m)+P*m;E[y0:y0+512]=0
            if E.any():F=cv2.inpaint(np.clip(F,0,255).astype(np.uint8),E,4,cv2.INPAINT_TELEA).astype(np.float32)
        else:e1=0
        O=np.clip(F+.5,0,255).astype(np.uint8);cv2.imwrite(f'rest/{n:04d}_{side}.png',O);print(n,side,'empty',e0,'made new',e1,flush=True)
