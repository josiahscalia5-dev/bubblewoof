# big1.py out.jpg columns pictures... : upper part of the tall picture as it is, large
import sys,runpy
out=sys.argv[1];C=int(sys.argv[2]);W=[int(v) for v in sys.argv[3:]];sys.argv=['ringtop.py','none']
g=runpy.run_path('/tmp/claude-0/s/518830892029/scratchpad/gold/ringtop.py');np,cv2=g['np'],g['cv2'];L=[]
for t in W:
    v=(cv2.resize(g['pic'](t)[:560],None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA).clip(0,1)*255).astype(np.uint8);cv2.putText(v,str(t),(5,24),0,.8,(255,255,255),2);L.append(v)
while len(L)%C:L.append(L[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(L[i:i+C]) for i in range(0,len(L),C)]),[1,90])
