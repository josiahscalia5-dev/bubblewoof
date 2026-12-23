# info.py : the numbers of the ride's room file -> g/info.json (needs g/river.py, g/box.json). What each number means stands in Studio/video-copy/NOTES.md, section 12.
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/river.py").read().split('\nif __name__=="__main__"')[0])
import json
N=KEND+1; FREE=lambda k:k<KD or k>=KP; ls=lambda a,n=0:[round(float(v),n) if n else int(round(float(v))) for v in a]
# how far the film runs in one picture of the spin (the river's own speed there)
def dn(k): a,b=film4(k)[0][0],film4(min(k+1,KEND))[0][0]; return b-a if 0<=b-a<3 else 1.
def _far():
    o=[0.]
    for k in range(0,N+80):
        if k<KD: s=X(k+1)-X(k)
        elif k<K4: s=Dp(k+1)-Dp(k)
        elif k<KEND: s=np.hypot(*flowat(film4(k)[0][0]))*dn(k)/(340*560.)
        else: s=0
        o.append(o[-1]+s)
    return np.array(o)
FAR=_far(); RUN=np.diff(FAR); g_=np.exp(-(np.arange(-6,7)/3.)**2/2); g_/=g_.sum(); RUN=np.convolve(np.pad(RUN,6,mode="edge"),g_,mode="valid")[:N]
E=np.array([eye(k) for k in range(N)]); LINE=SEAT[1]-E[:,1]
bob=np.array([(_pathA(k)[1] if k<KD else _pathB(k)[1]) if FREE(k) else 0. for k in range(N)])
def axis(k):
    d=np.array([SEAT[0]-E[k][0],LINE[k]]); d/=np.hypot(*d)
    if k>=K4-14: f=-np.array(flowat(film4(max(k,KG[1]))[0][0])); f=f/max(np.hypot(*f),1e-3); s=float(smooth((k-K4+14)/14))*float(1-smooth((k-KEND+70)/40)); d=d+(f-d)*s; d/=np.hypot(*d)
    return d
A=np.array([axis(k) for k in range(N)]); A=np.stack([np.convolve(np.pad(A[:,i],6,mode="edge"),g_,mode="valid") for i in(0,1)],1); A/=np.hypot(A[:,0],A[:,1])[:,None]
# ---------- the coins: (first picture, how many, pictures between them, x at the start, x at the end, height). The approved ones stand at 24 43 62 81 | 145 164 183 202 | 319 331 354 366: the lines run through these moments
UP=192
ROWS=[(24,5,6,10,-104,0),(62,5,6,-70,108,0),(99,3,4,0,0,UP),(140,6,6,104,-104,0),(183,3,4,0,0,UP),
      (318,5,6,0,106,0),(354,4,6,-60,-108,0),(389,3,4,0,0,UP),(404,5,6,-100,60,0),(446,5,6,104,-60,0),(489,3,4,0,0,UP),(508,5,5,-90,0,0)]
def coins():
    o=[]
    for k0,n,d,x0,x1,h in ROWS:
        for i in range(n):
            u=i/max(n-1,1); x=x0+(x1-x0)*(u*u*(3-2*u)); hh=h-(26 if h and i!=n//2 else 0); kc=k0+i*d; o.append([round(kc/30+.0001,3),round(x),hh,way(kc,x,hh)])
    return sorted(o,key=lambda c:c[0])
if __name__=="__main__":
    box=json.load(open("g/box.json"))["box"] if os.path.exists("g/box.json") else [110,380,260,280]; c=coins()
    info=dict(v=3,frames=N,fps=30,limit=23,far=2.6,box=box,seat=int(SEAT[1]),pose=dict(x=[2380]*N,y=ls((SEAT[1]+bob)*10),lean=[0]*N,ax=ls(A[:,0]*1000),ay=ls(A[:,1]*1000),ex=ls(E[:,0]*10),ey=ls(E[:,1]*10),w=ls(np.maximum(RUN*560/LINE,6e-5)*1e6)),
              wake=[-168,-136],hold=[[202,220,KP],[522,550,N+99]],magic=[KH],giants=[[KD+5,10,238,470,0]],rings=[],marks=1,splash=[[0,1.1,.98,.96],[KH,1,1,1],[KB+10,1.23,.95,.89]],buttons=c)      # splash: from this picture on the water he throws up has this colour (measured on the film's own foam)
    json.dump(info,open("g/info.json","w"),separators=(",",":")); print(len(c),"coins, file",os.path.getsize("g/info.json")//1024,"KB"); print("run",{k:round(RUN[k]*560/LINE[k]*1e6) for k in range(0,N,40)}); print("axis",{k:A[k].round(2).tolist() for k in range(0,N,40)}); print("first pictures",[(round(b[0]*30),b[1],b[2],b[3][0],len(b[3][1])//5) for b in c][::6])
