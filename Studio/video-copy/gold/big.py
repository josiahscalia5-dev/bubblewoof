# big.py out.jpg pictures... : upper part of the tall picture, before | after, large
import sys,runpy
sys.argv=['ringtop.py','none']+sys.argv[1:]
import json
g=runpy.run_path('/tmp/claude-0/s/518830892029/scratchpad/gold/ringtop.py')
np,cv2=g['np'],g['cv2'];L=[]
for t in map(int,sys.argv[3:]):
    O=g['pic'](t)
    if t in g['WIPE']:N=g['make'](None,t,0,0)
    else:R=[r for r in json.load(open(g['G_']+'ringtop.json')) if r['ts']<t][-1];tc=g['clean_after'](R);h=g['flowk'](tc,min(tc+1,360));N=g['make'](R,t,tc,h) if t<tc else O
    v=np.hstack([cv2.resize(z[:620],None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA) for z in (O,N)]);v=(v.clip(0,1)*255).astype(np.uint8);cv2.putText(v,str(t),(5,24),0,.8,(255,255,255),2);L.append(v)
while len(L)%2:L.append(L[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[i:i+2]) for i in range(0,len(L),2)]),[1,90])
