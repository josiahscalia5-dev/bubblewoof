import sys,runpy,json,os
out=sys.argv[1];W=[int(v) for v in sys.argv[2:]];os.environ['SN']='r2/stage/sn_gold';sys.argv=['ringtop.py','none']
g=runpy.run_path('/tmp/claude-0/s/518830892029/scratchpad/gold/ringtop.py');np,cv2=g['np'],g['cv2'];L=[]
for t in W:
    R=[r for r in json.load(open(g['G_']+'ringtop.json')) if r['ts']<=t][-1];v=(g['pic'](t)[:700].clip(0,1)*255).astype(np.uint8).copy();s,a,u,w=g['place'](R,t);r=R['rb']*s
    for q,c in ((.87,(255,255,0)),(1.12,(0,255,0)),(1.3,(0,0,255))):cv2.circle(v,(round((u+48)*1.5),round((w+104)*1.5)),round(q*r*1.5),c,1,cv2.LINE_AA)
    cv2.rectangle(v,(72,156),(791,699),(255,255,255),1);cv2.putText(v,str(t),(5,30),0,1,(255,255,255),2);L.append(cv2.resize(v,None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA))
cv2.imwrite(out,np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)]),[1,90])
