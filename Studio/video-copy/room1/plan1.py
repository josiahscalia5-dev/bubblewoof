# plan1.py : everything that happens in Room 1 -> plan.json
#  giants: the video's own line of floating gold buttons: [picture, worth, x, y, half width]; the video lets each of them burst there.
#  rings:  the six rainbow rings: picture, or [picture, how big the game's own splash is] where the video itself has only a small one.
#  buttons: small spinning gold buttons: [seconds, x at him, height, [first picture, [x*4, y*4, nearness*1000, lean*1000, radius*10, ...]]].
#           They ride on the river exactly like the video's own ones (flow.py), appear behind the crest of the water and come towards him.
import sys,json
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from calm import *
R,L_=106,-108
ROW=[(R,(40,45,50)),(L_,(66,71,76)),('H',(87,91)),(R,(101,106,111)),('H',(123,127)),(L_,(143,147.,152)),(R,(161,165,170)),
     (L_,(205,209)),(R,(226,230)),(L_,(246,250)),(R,(266,270)),(L_,(282,286)),('H',(302,306))]
def rimat(f,X): return float(rim(f)[0,int(np.clip(X-PX0,0,PW_-1))])
def way(n,x,high):
    n=int(n);rs=SEAT[n][1]-HZ;o=[];sz=rs/362.;h=(250 if high else 36)*sz
    for m in range(-3,60):                                                   # m pictures before it reaches him
        f=n-m
        if f<0 or f>=N: continue
        X,Y=(flow.back(n,240.+x,SEAT[n][1],m) if m>=0 else flow.fore(n,240.+x,SEAT[n][1],-m));X,Y=float(X),float(Y);k=(Y-HZ)/rs
        if m>0 and (k<.10 or (not high and Y<rimat(f,X)+7)): break
        o.append((f,[round(X*4),round((Y-h*k)*4),round(k*1000),0,round(32*sz*k*10)]))
    o.sort();return [o[0][0],sum((v for _,v in o),[])]
if __name__=='__main__':
    G=[];FIT=np.load('btnfit.npy')
    for k,t in ARR.items():
        if k=='A': continue
        q=FIT[FIT[:,0]==ord(k)-65];u,v=q[-2],q[-1];t=44 if k=='B' else t;e=lambda i:float(v[i]+(v[i]-u[i])*(t-v[1]))                      # exactly where the button lies and how big it is when it bursts (btnfit.py)
        G.append([t,5,round(e(2),1),round(e(3),1),0 if k=='B' else round(e(4),1)])                                                        # B bursts beside him in the video itself, also when he steers: the game adds nothing (size 0)
    B=[]
    for x,ns in ROW:
        for n in ns: hi=x=='H';w=way(n,0 if hi else x,hi);B.append([round(int(n)/24+1/48,4),0 if hi else x,250 if hi else 0,w])
    lead=max(b[0]*24-b[3][0] for b in B)/24
    p=dict(limit=14,next=318,far=round(lead+.05,2),wake=[-172,-140],mirror=2.06,giants=G,rings=[186.5,[219.5,.8],[237.5,.8],[260,.8],[276.3,.8],[292.5,.8]],buttons=B)
    # flash: where the first big button (left of him) lies over his wave with its reflection and then with its burst: [x, y, radius, how strong] per picture. The game takes the foam there from his other side, mirrored
    q=FIT[FIT[:,0]==1];F0=36;Z=[]
    for f in range(F0,56):
        if f<44:
            v=q[q[:,1]==f][0];Z.append([round(float(v[2])),round(float(v[3]+.6*v[4])),round(float(1.75*v[4])),round(float(np.interp(f,(F0-1,F0+3),(0,1))),2)])
        else:
            t=f-44;R=float(np.interp(t,(0,1,2,4,8,14),(105,110,120,135,165,190)));Z.append([round(62-2.2*t),round(556+4.6*t),round(1.30*R),round(float(np.interp(f,(51,56),(1,0))),2)])
    p['flash']=dict([('from',F0),('at',Z)])
    # solid: while a rainbow ring comes up behind him his wave covers it, as in the video: [grows from, to, goes from, to]
    p['solid']=[[t-13,t-10,t-1,t+1.5] for t in (186.5,219.5,237.5,260,276.3,292.5)]
    json.dump(p,open('plan.json','w'),separators=(',',':'));print(len(G),'big',len(B),'small',os.path.getsize('plan.json'),'bytes, seen up to',round(lead,2),'s before');print(G);print([(b[0],b[1],b[3][0],len(b[3][1])//5) for b in B])
