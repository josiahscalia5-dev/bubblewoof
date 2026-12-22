import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np,runpy,json,os
args=sys.argv[:];os.environ['SN']='r2/stage/sn_gold';sys.argv=['ringtop.py','none'];g=runpy.run_path('/tmp/claude-0/s/518830892029/scratchpad/gold/ringtop.py');sys.argv=args
def new(t):
    if t in g['WIPE']:return g['make'](None,t,0,0)
    R=[r for r in json.load(open(g['G_']+'ringtop.json')) if r['ts']<t][-1];tc=g['clean_after'](R);h=g['flowk'](tc,min(tc+1,360));return g['make'](R,t,tc,h)
D='/tmp/claude-0/s/518830892029/scratchpad/r2/stage/';L=[]
own='/tmp/claude-0/s/518830892029/scratchpad/r2/n/%03d.png'
for f in map(int,sys.argv[2:]):
    q=[]
    for s in ('sn_gold','sn'):
        if s=='sn':q.append((new(f)[60:460,0:460].clip(0,1)*255).astype(np.uint8).copy());continue
        o=cv2.imread(D+s+f'/{f:03d}.jpg');a=np.vstack([cv2.resize(o[880:984,600:1176],(864,156),interpolation=cv2.INTER_CUBIC),cv2.transpose(o[0:864,0:1272])])[60:460,0:460].copy();q.append(a)
    n=cv2.imread(own%f);h,w=n.shape[:2];k=w/480;n=cv2.resize(n[:int((460-156)/1.5*k)+1,:int((460-72)/1.5*k)+1],(388,304));e=np.zeros((400,460,3),np.uint8);e[96:400,72:460]=n;q.append(e)
    a=np.vstack(q);cv2.putText(a,str(f),(5,28),0,.9,(255,255,255),2);L.append(a)
cv2.imwrite(sys.argv[1],np.hstack(L),[1,90])
