# ways.py : the way of every small gold button in the picture where the slide bends, drops or rises. Reads plan.json, writes plan.json (4th entry).
# A way is [first picture, [x*4, y*4, nearness*1000, lean*1000, radius*10, ...]], five numbers per video picture, until just after it has reached him.
import sys,json
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
from geo import G,gs
seat=np.load('seat.npy');lean=np.load('lean.npy');LINE_=303.
# where the slide ahead disappears from sight in each picture (x, y)
T=np.array([(0,240,320),(150,240,325),(160,240,350),(166,226,376),(171,168,380),(176,122,382),(181,114,385),(186,150,392),(190,232,395),(194,318,395),(198,364,395),(204,366,405),(208,350,414),(212,318,415),
 (216,250,420),(221,240,432),(226,239,440),(231,239,446),(236,239,425),(241,239,422),(246,239,398),(251,239,346),(256,239,334),(262,239,322),(270,238,320),(400,238,320)],float)
FX,FY=[gs(np.interp(np.arange(361),T[:,0],T[:,i]),1.2) for i in(1,2)]
turn=lambda f:float(ss(162,170,f)*(1-ss(214,221,f)))
def path(f,k):                                               # his line on the slide in picture f, k = nearness (1 = at him)
    f=min(max(f,0.),360.);i=int(f);u=f-i;j=min(i+1,360);mix=lambda a:a[i]*(1-u)+a[j]*u
    S=mix(seat);ph=float(mix(lean));Fp=np.array([mix(FX),mix(FY)]);ax=mix(G.axis);b=turn(f)
    kt=(Fp[1]-320.)/LINE_*b;v=(k-kt)/(1-kt)
    if v>=1: p=S+ax/np.hypot(*ax)*(v-1)*(1-kt)*LINE_ if b>0 else Fp+(S-Fp)*k;q=Fp+(S-Fp)*k;return p*b+q*(1-b) if b>0 else q,ph
    L=.55*np.hypot(*(S-Fp));C=S-ax/np.hypot(*ax)*L           # leaves him in the direction he is going
    v=max(v,0.);B=Fp*(1-v)**2+2*C*v*(1-v)+S*v*v;q=Fp+(S-Fp)*k
    return B*b+q*(1-b),ph*(.35+.65*v)
P4=np.load('pose4.npy');SIZE=gs(np.sqrt(P4[:,6]/np.median(P4[:120,6])),3).clip(.72,1.1)      # how big he is in each picture
def way(t,x,high):
    fb=t*24;last=int(np.ceil(fb+3));fs=list(range(int(fb)-39,last+1));K_=[]
    for f in fs: n=fb-f;K_.append(1/max(1/LINE_+n*5.6e-4,1/900.)/LINE_)
    hid=[i for i,f in enumerate(fs) if K_[i]<((np.interp(f,np.arange(361),FY))-320)/LINE_*turn(f)+.03];first=hid[-1]+1 if hid else 0;o=[]
    for f,k in list(zip(fs,K_))[first:]:
        P,ph=path(f,k);c,s=np.cos(ph),np.sin(ph);h=high or 34;r=31*k*float(np.interp(f,np.arange(361),SIZE))
        o+=[round(float(P[0]+x*k*c+h*k*s)*4),round(float(P[1]+x*k*s-h*k*c)*4),round(k*1000),round(float(ph)*1000),round(r*10)]
    return [fs[first],o]
if __name__=='__main__':
    p=json.load(open('plan.json'))
    for b in p['buttons']:
        t=b[0];del b[3:]
        if 5.6<t<12.2: b.append(way(*b))
    json.dump(p,open('plan.json','w'),separators=(',',':'));print(len(p['buttons']),'buttons, plan.json',os.path.getsize('plan.json'),'bytes')
