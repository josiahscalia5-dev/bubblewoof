# serve.py [threads] : stays in memory and paints what is asked for in jobs/NAME.json {"img":path,"mask":path,"out":path,"prompt":..,"seed":1,"steps":8,"cfg":1.5,"strength":1.0}; the answer is the file out (and jobs/NAME.done). Ask with ask() in ask.py
import sys,json,glob;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/sd')
from fill import *
os.makedirs(D+'/jobs',exist_ok=True);f=Fill(int(sys.argv[1]) if len(sys.argv)>1 else 4);print('ready',flush=True)
while 1:
    j=sorted(glob.glob(D+'/jobs/*.json'),key=os.path.getmtime)
    if not j:time.sleep(.2);continue
    p=j[0]
    try:
        q=json.load(open(p));t=time.time();r=f(cv2.imread(q['img']),cv2.imread(q['mask'],0),q['prompt'],seed=q.get('seed',1),steps=q.get('steps',8),cfg=q.get('cfg',1.5),strength=q.get('strength',1.0),**({'neg':q['neg']} if 'neg' in q else {}));cv2.imwrite(q['out']+'.tmp.png',r);os.replace(q['out']+'.tmp.png',q['out']);print(os.path.basename(p),r.shape,round(time.time()-t,1),'s',flush=True)
    except Exception as e:print('FAILED',p,repr(e),flush=True)
    os.path.exists(p) and os.replace(p,p[:-5]+'.done')
