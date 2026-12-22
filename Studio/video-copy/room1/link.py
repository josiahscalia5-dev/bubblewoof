# link.py : joins the found gold buttons of all pictures to tracks (one per button)
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from rl import *
G=np.load('gold.npy');T=[]
def inwater(f,x,y): return y>338 and (x>20)
for f in range(0,146):
    D=[r for r in G if r[0]==f and inwater(f,r[1],r[2]) and r[3]>=16 and r[3]<130 and r[4]<82 and r[3]/r[4]>1.15 and 0<r[5]]
    D=[r for r in D if not(r[3]<=62 and r[4]>.62*r[3] and r[2]<372)]           # several in one: leave out
    used=set()
    for tr in sorted(T,key=lambda q:-q[-1][2]):
        l=tr[-1]
        if f-l[0]>4: continue
        n=f-l[0];vx,vy=(0,1.)
        if len(tr)>3: p=tr[-4];vx,vy=(l[1]-p[1])/(l[0]-p[0]),(l[2]-p[2])/(l[0]-p[0])
        b=None
        for i,r in enumerate(D):
            if i in used: continue
            e=np.hypot(r[1]-l[1]-vx*n,(r[2]-l[2]-vy*n)*1.6)
            if e<7+.05*(l[2]-300) and (b is None or e<b[0]): b=(e,i)
        if b: used.add(b[1]);tr.append(D[b[1]])
    for i,r in enumerate(D):
        if i not in used: T.append([r])
T=[np.array(t) for t in T if len(t)>=8]
np.set_printoptions(suppress=True,precision=0,linewidth=200)
for i,t in enumerate(T):
    print(i,'pictures',int(t[0,0]),'-',int(t[-1,0]),'n',len(t),' '.join(f'{int(r[0])}:({int(r[1])},{int(r[2])},{int(r[3])}x{int(r[4])}{"*" if r[6] else ""})' for r in t[::4]))
np.save('tracks.npy',np.array(T,dtype=object),allow_pickle=True)
