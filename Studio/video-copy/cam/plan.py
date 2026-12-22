# plan.py : the way of the camera round him -> figplan.json (for fig.cjs) and way.npy (g, angle, camera share). The angle follows the real sideways movement of the video's wall.
import sys,json;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam")
from cl import *
M=np.load('wallmove.npz');G=np.arange(153,208);dx=np.array([0]+[(M[f'back_{g}']@np.array([240,330,1.]))[0]-240 for g in range(154,207)]+[0.]);c=np.cumsum(dx)
th=180*c/1490;i=list(G).index(196);a,s=th[i],th[i]-th[i-1];n=203-196                                                     # from 196 on it comes softly to rest, straight behind him at 203
for k,g in enumerate(G):
    if g>196: t=min((g-196)/n,1);th[k]=a*(2*t**3-3*t*t+1)+s*n*(t**3-2*t*t+t)+180*(3*t*t-2*t**3)
CA=(700.,282.,330.);C1=(963.,551.,283.)
def state(g):
    a=np.interp(g,G,th);e=a/180;q=ss(165,199,g);return [-a,CA[0]*(C1[0]/CA[0])**q,CA[1]*(C1[1]/CA[1])**q,CA[2]+(C1[2]-CA[2])*q,e,e*e*(3-2*e)]
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 8;L={str(g):[[round(float(v),4) for v in state(g+((i+.5)/n-.5)*.5)] for i in range(n)] for g in range(154,208)}
    L['end']=[[-180,*C1,1,1]]*n;json.dump(dict(view=[0,250,480,480],px=[720,720],list=L),open('figplan.json','w'));np.save('way.npy',np.stack([G,th]));print(dict(zip(G[::4].tolist(),th[::4].round(1).tolist())))
