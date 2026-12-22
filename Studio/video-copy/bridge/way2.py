# way2.py : the new way of the camera, 72 pictures n = 154..225 (3.0 s). Until 183 as before; from 184 it swings softly to rest at 215. -> figplan2.json (he, for cam/fig.cjs)
import sys,os,json;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam');sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/bridge')
os.chdir('/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam')
import numpy as np
N0,N9=184,215;S0=568.;V0=42.8;B_=V0*(N9-N0)/S0-1                                                      # s = S0*(1-t)^(B_+1): begins with the film's own speed V0
def s(n):
    """how far Room 1 still is to the right (film px), n>=184"""
    t=np.clip((n-N0)/(N9-N0),0,1);return S0*(1-t)**(B_+1)
Q_=(N9-N0)/15.
def old(n):
    """picture n of the new way -> picture number of the old way, for him (he turns with the camera): slope 1 at 184, 199 reached at 215"""
    if n<=N0:return float(n)
    if n>=N9:return 199.+(n-N9)
    t=(n-N0)/(N9-N0);return 184+15*(1-(1-t)**Q_)
if __name__=='__main__':
    from plan import state,C1
    k=8;L={str(n):[[round(float(v),4) for v in state(old(n+((i+.5)/k-.5)*.5))] for i in range(k)] for n in range(185,215)};json.dump(dict(view=[0,250,480,480],px=[720,720],list=L),open('/tmp/claude-0/s/336304574931/scratchpad/bw/bw/bridge/figplan2.json','w'))
    print('b',round(B_,3),[(n,round(float(s(n)),1),round(old(n),1)) for n in range(184,217,3)])
