# prep.py step : free tools on the last sitting picture (1 sharpen, 2 cut him out, 3 empty tunnel)
import sys,time
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
def sess(kind,th=4):
    o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
    return ort.InferenceSession(f'{S}/dl/{kind}/model.onnx',o,providers=['CPUExecutionProvider'])
im=cv2.imread('in/152.png');step=sys.argv[1];t=time.time()
if step=='2':
    s=sess('m_matte');n=s.get_inputs()[0].name;m=np.array([.485,.456,.406],np.float32);d=np.array([.229,.224,.225],np.float32)
    x0,y0,q=36,262,410;a=cv2.resize(im[y0:y0+q,x0:x0+q,::-1],(1024,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    r=s.run(None,{n:((a/255.-m)/d).transpose(2,0,1)[None]})[0][0,0];r=1/(1+np.exp(-r)) if (r.min()<0 or r.max()>1) else r
    cv2.imwrite('S_matte.png',(r*255+.5).astype(np.uint8));print('matte',r.shape,round(time.time()-t,1))
if step=='3':
    s=sess('m_lama');print([(i.name,i.shape) for i in s.get_inputs()])
    mt=cv2.resize(cv2.imread('S_matte.png',0),(410,410),interpolation=cv2.INTER_AREA);h=np.zeros((848,480),np.uint8);h[262:672,36:446]=(mt>10)*255
    h=cv2.dilate(h,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)));h[14:56,14:62]=255;h[804:842,314:466]=255
    # the glow and ripples round his seat belong to him too
    cv2.ellipse(h,(240,632),(150,62),0,0,360,255,-1)
    o=im.astype(np.float32)
    def fill(o,x0,y0,q):
        a=cv2.resize(o[y0:y0+q,x0:x0+q,::-1],(512,512),interpolation=cv2.INTER_AREA if q>512 else cv2.INTER_CUBIC).clip(0,255)/255;k=cv2.resize(h[y0:y0+q,x0:x0+q],(512,512),interpolation=cv2.INTER_NEAREST)>0
        names=[i.name for i in s.get_inputs()];r=s.run(None,{names[0]:a.transpose(2,0,1)[None].astype(np.float32),names[1]:k[None,None].astype(np.float32)})[0][0].transpose(1,2,0)
        if r.max()<2: r=r*255
        r=cv2.resize(r,(q,q),interpolation=cv2.INTER_CUBIC)[...,::-1];g=cv2.GaussianBlur((h[y0:y0+q,x0:x0+q]>0).astype(np.float32),(0,0),1.2)[...,None]
        o=o.copy();o[y0:y0+q,x0:x0+q]=o[y0:y0+q,x0:x0+q]*(1-g)+r*g;return o
    o=fill(o,0,230,480);h2=h.copy();h[:]=0;h[14:56,14:62]=255;o=fill(o,0,0,240);h[:]=0;h[804:842,314:466]=255;o=fill(o,240,608,240)
    cv2.imwrite('in/153.png',o.clip(0,255).astype(np.uint8));cv2.imwrite('S_hole.png',h2);print('clean',round(time.time()-t,1))
