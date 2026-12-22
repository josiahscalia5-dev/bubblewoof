# fill.py part parts pictures... : the camera-move pictures without him (his place, his mirror image in the water, the two small signs), free tool LaMa, 480x848
import time
from cl import *
import onnxruntime as ort
def sess():
    o=ort.SessionOptions();o.intra_op_num_threads=1;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
    return ort.InferenceSession(f'{S}/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider'])
def lama(s,im,h):
    """512x512 picture (0..1, bgr), hole mask -> filled"""
    n=[i.name for i in s.get_inputs()];r=s.run(None,{n[0]:im[...,::-1].transpose(2,0,1)[None].astype(np.float32),n[1]:(h>.5)[None,None].astype(np.float32)})[0][0].transpose(1,2,0)
    if r.max()>2: r=r/255
    return r[...,::-1].clip(0,1)
def body(g):
    """only him: the cut-out without the pieces of wall and water it caught"""
    m=him(g);a=nat(g);b,gr,r=a[...,0],a[...,1],a[...,2]
    pink=(r>b+.04)&(r>gr+.12);purp=(b>gr+.16)&(r>gr+.05);gold=(r>.55)&(gr>.35)&(b<.35);c=lp((pink|purp|gold).astype(np.float32),2.5)>.35
    q=((m>.35)&c).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((7,7),np.uint8)))
    if n>1: k=1+st[1:,4].argmax();q=((cv2.dilate((l==k).astype(np.uint8),np.ones((15,15)))>0)&(m>.35)).astype(np.uint8)
    top=TOP.get(g)
    if top: q[:top]=0
    return q
EXTRA={167:((391,492,50,38),),168:((93,556,72,46),(433,510,54,42)),169:((470,534,42,40),),170:((444,547,62,36),),180:((98,594,78,52),(404,576,45,30)),181:((95,590,92,54),),182:((140,590,130,60),),
       189:((149,616,50,38),),191:((226,656,55,42),),192:((251,656,50,40),),193:((338,501,40,34),),197:((155,512,50,38),),205:((204,621,50,38),)}
TOP={170:284,171:284,172:286,173:288,174:290}
def hole(g):
    e=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    h=cv2.dilate(body(g),e(17))
    if g<=164: cv2.ellipse(h,(round(np.interp(g,(154,163),(240,250))),638),(150,40),0,0,360,1,-1)            # feet and glow under him
    if 158<=g<=177:                                        # his mirror image below his face
        T=(158,160,163,166,169,172,175,177);x,y,q=[int(np.interp(g,T,v)) for v in((360,372,390,390,378,385,360,345),(650,665,715,735,725,715,685,670),(60,85,125,110,90,80,55,40))]
        cv2.ellipse(h,(x,y),(45,q),0,0,360,1,-1)
    for x,y,a,b in EXTRA.get(g,()): cv2.ellipse(h,(x,y),(a,b),0,0,360,1,-1)      # arms and feet the cut-out did not catch
    h[804:842,312:468]=1;h[12:58,2:64]=1
    return h
if __name__=='__main__':
    pt,ps=int(sys.argv[1]),int(sys.argv[2]);s=sess();os.makedirs('fil',exist_ok=True)
    for i,g in enumerate([int(v) for v in sys.argv[3:]]):
        if i%ps!=pt: continue
        t=time.time();a=nat(g);h=hole(g).astype(np.float32);o=a.copy()
        def go(P,k):                                                                    # P: 512 rows of 480, k: holes
            r=lama(s,cv2.copyMakeBorder(P,0,0,16,16,cv2.BORDER_REFLECT),cv2.copyMakeBorder(k,0,0,16,16,cv2.BORDER_CONSTANT,value=0))[:,16:496];q=np.maximum(lp(k,1.),k)[...,None];return P*(1-q)+r*q
        k=h[230:742].copy();o[230:742]=go(o[230:742],k)                                 # his place
        P=np.vstack([o[:256],o[592:]]);k=np.vstack([h[:256],h[592:]]);k[60:256]=0;k[256:256+150]=0;Q=go(P,k);o[:64]=Q[:64];o[742:]=Q[256+150:]          # the two signs
        cv2.imwrite(f'fil/{g}.png',(o*255+.5).astype(np.uint8));print(g,round(time.time()-t,1),'s',flush=True)
