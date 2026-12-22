# ways.py : where Suds comes along the water. foes.json: for each room a list of encounters (see NOTES.md, chapter Suds).
#  He is a wave that swims ahead with the stream; the toy catches up with him. near(tau) = how near he is tau seconds before they meet (1 = beside the toy).
#  lane(room,m,k): the middle of the water in picture m where things have nearness k: x, y of the water line, lean
import sys,json,os
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import numpy as np
W='/tmp/claude-0/s/518830892029/scratchpad/'
def near(tau,a,A):
    """tau seconds before he is beside the toy: far away he keeps his distance, at the end the toy rushes up to him"""
    return 1/(1+A*(1-np.exp(-tau*a/A))) if tau>=0 else 1/max(1+a*.5*tau,.12)
_c={}
def room1():
    if 'flow' not in _c:
        sys.path.insert(0,W+'r1');d=os.getcwd();os.chdir(W+'r1')
        import flow
        os.chdir(d)
        _c['flow']=flow;_c['seat']=np.load(W+'r1/seat.npy')
    return _c['flow'],_c['seat']
def lane1(m,k,low=6.):
    """Room 1. First half: the river as it was measured (flow.py). Second half: straight on to the real horizon (the rainbow rings show where it is)"""
    flow,S=room1();N=flow.N;m0=int(np.floor(m));u=m-m0;o=[]
    for f in(m0,min(m0+1,N-1)):
        sy=float(S[f][1])+low
        if k>=1:X,Y=240.,flow.HZ+(sy-flow.HZ)*k
        else:
            P=[]
            for n in range(f,min(f+80,N)):
                x,y=flow.back(n,240.,float(S[n][1]),n-f);q=float((y-flow.HZ)/(S[n][1]-flow.HZ));P.append((q,float(x)))
                if q<k*.8:break
            P=np.array(P)[::-1];X=float(np.interp(k,P[:,0],P[:,1]));Y=flow.HZ+(sy-flow.HZ)*k
        s=np.clip((f-150)/40.,0,1);s=s*s*(3-2*s);H=338.;X2=240-2.*(1-k);Y2=H+(sy+14-H)*k           # second half
        o.append((X*(1-s)+X2*s,Y*(1-s)+Y2*s))
    (a,b),(c,d)=o;return a*(1-u)+c*u,b*(1-u)+d*u,0.
def lane2(m,k,low=6.):
    if 'ways2' not in _c:
        for q in('flow','rl','geo','calm'):sys.modules.pop(q,None)
        sys.path.insert(0,W+'r2');d=os.getcwd();os.chdir(W+'r2')
        import ways_btn as w2
        os.chdir(d);_c['ways2']=w2
    w2=_c['ways2'];P,ph=w2.path(m,k);return float(P[0]-low*k*np.sin(ph)),float(P[1]+low*k*np.cos(ph)),float(ph)

# ---- the encounters ---------------------------------------------------------------------------------------------
# T: video picture in which he is beside the toy. side: where he comes from on the first ride (1 right, -1 left); later rides choose.
# tip: how far his nose reaches (film pixels from the middle of the water, on his own side; smaller = he blocks more). warn: seconds from the first bubbles until they meet.
# a, A: how he comes nearer (near). bank: how far the edge of the water is from the middle, left and right (or one number for some pictures). rim: how high the golden rim stands there (0: there is none, he hangs over the edge). fade: so far behind the edge his tail is lost in the foam. trail: golden buttons through the gap: [seconds before (-) or after they meet, how far from the middle]
#   Buttons with a minus lie on his own side: long before (they lead towards him) or after him. instead: the room's own buttons between these seconds make room for the trail.
PLAN=dict(
 r1=[dict(T=135,side=1,tip=34,warn=2.85,a=1.8,A=2.9,bank=[[(68,690),(75,640),(82,630),(89,600),(97,575),(104,570),(111,560),(118,515),(125,495),(135,490)],[(68,525),(75,545),(82,525),(89,508),(97,492),(104,470),(111,520),(118,505),(125,510),(135,520)]],rim=45,fade=[60,170],instead=(3.6,5.95),trail=[(-34/24,-106),(-29/24,-106),(-1,-106),(-.74,28),(-.435,60),(-.255,102),(-.085,112),(.085,112),(.275,102),(12/24,108),(17/24,108)]),
     dict(T=267,side=-1,tip=26,warn=2.60,a=2.0,A=2.7,bank=[415,415],rim=78,fade=[90,230],instead=(9.2,11.0),trail=[(-29/24,-106),(-25/24,-106),(-.55,36),(-.36,76),(-.17,106),(0.,114),(4/24,110)])],
 r2=[dict(T=92.4,side=1,tip=18,warn=2.50,a=2.2,A=2.5,bank=[160,160],rim=0,fade=[40,330],instead=(3.4,4.6),trail=[(-.55,40),(-.36,80),(-.18,110),(0.,120),(.19,114),(.39,106),(.59,106)]),
     dict(T=331,side=-1,tip=10,warn=2.40,a=2.3,A=2.4,bank=[160,160],rim=0,fade=[40,330],instead=(12.3,13.8),trail=[(-1.46,-106),(-1.26,-106),(-.52,40),(-.34,82),(-.17,112),(0.,124)])])
W0=820                                                                       # how wide he is beside the toy (film pixels)
def hoops(room,T,a,A,first,last):
    """rings and big buttons that are nearer than he is: they stand in front of him. [file picture, x, y, inner radius, outer radius]"""
    o=[]
    if room=='r1':
        C=np.load(W+'r1/ringc.npy')
        for i in sorted(set(C[:,0])):
            q=C[C[:,0]==i]
            for _,f,x,y,R in q:
                if not(first<=f-12<=last) or R>330:continue
                if R/262.>near((T-f)/24,a,A) and f<T:o.append([int(f)-12,round(float(x)),round(float(y)),round(float(R)*.72),round(float(R)*1.24)])
    else:
        r=np.array([(274,240,340,60,86),(277,240,338,75,103),(279,240,333,85,121),(281,240,330,95,143),(284,240,325,126,195),(287,240,322,180,275)],float)
        for f in range(275,288):o.append([f]+[round(float(np.interp(f,r[:,0],r[:,i]))) for i in(1,2,3,4)])
        G=np.load(W+'gold/giants.npy')
        for g in range(3):
            q=G[G[:,0]==g];hit=q[-1,1]
            for _,f,x,y,R in q:
                if first<=f<=last and f<T and R/92.>near((T-f)/24,a,A):o.append([int(f),round(float(x)),round(float(y)),0,round(float(R)*1.02)])
        o=[h for h in o if first<=h[0]<=last]
    return sorted(o)
def foes(room):
    off=12 if room=='r1' else 0;lane=lane1 if room=='r1' else lane2;L=[]
    if room=='r1':
        sys.path.insert(0,W+'r1');d=os.getcwd();os.chdir(W+'r1')
        import plan1;plan1.SEAT=np.load('seat.npy')
        os.chdir(d);btn=lambda n,x:plan1.way(n,x,False)
    for e in PLAN[room]:
        T=e['T'];first=int(np.floor(T-24*(e['warn']+.15)));last=int(np.ceil(T+3));o=[]
        for f in range(first,last+1):
            k=near((T-f)/24,e['a'],e['A']);x,y,ph=lane(f,min(k,1.6));o+=[round(x*4),round(y*4),round(k*1000),round(ph*1000)]+[round(float(np.interp(f,[q[0] for q in b],[q[1] for q in b]))) if isinstance(b,list) else b for b in e['bank']]
        t=(T+.5-off)/24;tr=[]
        for dt,x in e['trail']:
            b=[round(t+dt,4),x]
            if room=='r1':
                n=int(round(T+dt*24))
                for s in(-1,1):
                    w=btn(n,s*x);w=[w[0]-off,w[1]];cut=max(0,-w[0]);w=[w[0]+cut,w[1][cut*5:]];b.append(w)
                b[0]=round((n+.5-off)/24,4)
            tr.append(b)
        L.append(dict(t=round(t,4),side=e['side'],tip=e['tip'],warn=e['warn'],a=e['a'],wide=W0,rim=e['rim'],fade=e['fade'],way=[first-off,o],hoops=hoops(room,T,e['a'],e['A'],first-off,last-off),trail=tr,instead=e['instead']))
    return L
if __name__=='__main__':
    out={}
    for room in sys.argv[1:] or ['r1','r2']:
        import subprocess
        if len(sys.argv)<2:subprocess.run([sys.executable,'-I',__file__,room],check=True);continue
        q=foes(room);json.dump(q,open(f'{W}suds/foes-{room}.json','w'),separators=(',',':'))
        for e in q:print(room,'t',e['t'],'side',e['side'],'pictures',e['way'][0],len(e['way'][1])//6,'k',e['way'][1][2::6][::12],'hoops',len(e['hoops']),[h[0] for h in e['hoops']],'trail',[(b[0],b[1]) for b in e['trail']])
        print(room,os.path.getsize(f'{W}suds/foes-{room}.json'),'bytes')
