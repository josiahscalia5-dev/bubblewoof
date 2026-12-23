# tway.py : the camera's way round him for the NEW first world (turn.mp4, pictures n = 154..215, 62 pictures = 2.6 s). Until 184 the film's own movement, then it swings softly to rest at 206; the last 10 (206..215) are the ride's own first pictures.
import sys,json,os; W="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,W+"cam"); sys.path.insert(0,W+"../bw/pylib")
import numpy as np
N0,N9,N1=184,206,216; S0=408.; V0=43.2; P_=V0*(N9-N0)/S0                                 # s = S0*(1-t)^P_ : begins with the film's own speed
BACK={181:136.4,182:88.3,183:43.2}                                                        # the film's own movement before 184 (measured, tt/wall.npz)
def s(n):
    """how far the new world still is to the right (film px)"""
    if n<=N0: return S0+BACK.get(int(n),0.) if n<N0 else S0
    t=np.clip((n-N0)/(N9-N0),0,1); return float(S0*(1-t)**P_)
Q_=(N9-N0)/15.
def old(n):
    """picture n -> picture number of the first way, for him (he turns with the camera): slope 1 at 184, from behind (199) at 206"""
    if n<=N0: return float(n)
    if n>=N9: return 199.+(n-N9)
    t=(n-N0)/(N9-N0); return 184+15*(1-(1-t)**Q_)
if __name__=="__main__":
    os.chdir(W+"cam"); from plan import state
    k=8; L={str(n):[[round(float(v),4) for v in state(old(n+((i+.5)/k-.5)*.5))] for i in range(k)] for n in range(185,207)}; json.dump(dict(view=[0,250,480,480],px=[720,720],list=L),open(W+"../nw/tt/figplan.json","w"))
    print("p",round(P_,3),[(n,round(s(n)),round(old(n),1)) for n in range(181,208,2)])
