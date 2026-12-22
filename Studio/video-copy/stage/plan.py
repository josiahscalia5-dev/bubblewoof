# plan.py : the finger plan for the recording (plan-play.json), made from the buttons that are in the two room files: one swipe for each row of buttons
import json,os
def info(p):
    d=open(p,'rb').read();a=d.index(b'BWROOM{')+6;b=d.index(b'}BWROOM',a)+1;return json.loads(d[a:b])
A='/home/user/bubblewoof/Game/web/art/';a,b=info(A+'tunnel.mp4'),info(A+'tube.mp4');o=a['next']/24
L=sorted([(q[0]+s,q[1],q[2]) for r,s in ((a,0),(b,o)) for q in r['buttons']])
rows=[]
for t,x,h in L:
    if rows and rows[-1]['x']==x and bool(rows[-1]['h'])==bool(h) and t-rows[-1]['b']<.45: rows[-1]['b']=t
    else: rows.append(dict(a=t,b=t,x=x,h=h))
P=[];at=0;free=.45                                  # where he is steered to, and when the finger is free again
for i,r in enumerate(rows):
    nxt=rows[i+1] if i+1<len(rows) else None
    if r['h']:
        t=r['a']-.265
        if abs(at)>40:                              # first a little towards the middle, then up
            s=max(free,t-.30);P.append(dict(t=round(s,2),to=8 if at>0 else -8,n=.15));at=8 if at>0 else -8;free=s+.17
        t=max(t,free);P.append(dict(t=round(t,2),up=1,x=[.40,.60,.52][i%3]));free=t+.17
    else:
        to=(64 if r['x']>0 else -64)+(i*7%5-2);s=max(free,r['a']-(.46 if abs(at-to)>90 else .40));P.append(dict(t=round(s,2),to=to,n=.19));at=to;free=s+.21
json.dump(P,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'plan-play.json'),'w'),separators=(',',':'));print(len(rows),'rows',len(P),'swipes',len(L),'small buttons');print(P[:8])
