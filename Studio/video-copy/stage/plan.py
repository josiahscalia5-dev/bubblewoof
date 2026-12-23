# plan.py [ride.mp4] : the finger plan for the recording (plan-play.json), made from the coins in the ride's own file. A row of coins = one swipe that goes on along the row; coins up high = back to the middle, then a flick up.
import json,os,sys
F=sys.argv[1] if len(sys.argv)>1 else '/home/user/bubblewoof/Game/web/art/ride.mp4'; d=open(F,'rb').read(1<<20); a=d.index(b'BWROOM{')+6; b=d.index(b'}BWROOM',a)+1; I=json.loads(d[a:b]); fps=I['fps']
L=sorted((q[0],q[1],q[2]) for q in I['buttons']); hold=[(h[0]/fps,h[1]/fps,h[2]/fps) for h in I['hold']]; rows=[]
for t,x,h in L:
    if rows and t-rows[-1]['p'][-1][0]<.3 and bool(rows[-1]['h'])==bool(h): rows[-1]['p'].append((t,x))
    else: rows.append(dict(h=bool(h),p=[(t,x)]))
P=[]; at=0.; free=.35; near=lambda x:max(-74,min(74,x*.80))                    # where he is steered to, when the finger is free again; a coin is taken a little beside its middle too
for i,r in enumerate(rows):
    p=r['p']; t0=p[0][0]
    if r['h']:
        m=sum(q[0] for q in p)/len(p); go=m-.30-.075                            # he is highest .3 s after the flick, the flick takes a moment
        if abs(at)>10: s=max(free,go-.36); P.append(dict(t=round(s,2),path=[[round(s+.24,2),0]])); at=0.; free=s+.26
        P.append(dict(t=round(max(go,free),2),up=1,x=[.42,.58,.50][i%3])); free=max(go,free)+.2; continue
    s=max(free,t0-(.50 if abs(at-near(p[0][1]))>80 else .40)); path=[[round(t0-.05,2),round(near(p[0][1]),1)]]+[[round(t-.05,2),round(near(x),1)] for t,x in p[1:]]
    path=[q for q in path if not any(h[0]<q[0]<h[2] for h in hold)]; P.append(dict(t=round(s,2),path=path)); at=path[-1][1]; free=path[-1][0]+.06
json.dump(P,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'plan-play.json'),'w'),separators=(',',':')); print(len(rows),'rows',len(P),'swipes',len(L),'coins'); print(json.dumps(P)[:900])
