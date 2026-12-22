# sound.py out.wav : the sound of the camera turn (72 pictures, the last 10 are already the ride): the whirlpool video's own sound goes on (from 6.375 s), a light whoosh when the camera is at his side, and room 1's own sound comes in
import sys,wave;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam")
from cl import *
R=44100;rd=lambda n:np.fromfile(f'{S}/cam/{n}.f32',np.float32).reshape(-1,2);W,T=rd('whirlpool-full'),rd('room1-rainbow-tunnel')
n=round(72/24*R);t=np.arange(n)/R;D=n/R;a=W[round(153/24*R):][:n];w=np.zeros((n,2),np.float32);w[:len(a)]=a;k=round(22/24*R)          # the room's own sound of its pictures 0..11 lies at the very end; before that it is drawn out backwards from there
r=np.zeros((n,2),np.float32);r[-k:]=T[:k];m=round(1.15*R);b=T[k:k+m];x=round(.12*R);u=np.zeros((n,2),np.float32);u[n-k-m+x:n-k+x]=b*np.minimum(ss(0,.5,np.arange(m)/R),1-ss(m/R-.12,m/R,np.arange(m)/R))[:,None];r[n-k:n-k+x]*=ss(0,.12,np.arange(x)/R)[:,None]
g=np.random.default_rng(3).normal(size=(n,2)).astype(np.float32);q=t/(54/24);bell=np.exp(-((q-.40)/.17)**2);fc=260+1050*bell;y=np.zeros((n,2))
for c in (0,1):
    lo=bp=0.;v=g[:,c];o=y[:,c];f=2*np.sin(np.pi*fc/R)
    for i in range(n): lo+=f[i]*bp;hi=v[i]-lo-.75*bp;bp+=f[i]*hi;o[i]=bp
y*=bell[:,None];p=ss(.1,.75,q);y*=np.stack([np.cos(p*np.pi/2),np.sin(p*np.pi/2)],1)*1.25;y*=.07/np.sqrt((y[n//3:n//2]**2).mean())
o=w*np.cos(np.pi/2*ss(1.0,2.3,t))[:,None]+(r+u)*np.sin(np.pi/2*ss(1.0,2.15,t))[:,None]+y*.7;o*=(.45+.55*ss(0,.06,t))[:,None]
db=lambda z:' '.join(f'{20*np.log10(np.sqrt((z[i:i+4410]**2).mean())+1e-6):.0f}' for i in range(0,len(z)-4409,4410));print('before',db(W[round(153/24*R)-13230:round(153/24*R)]),'| turn',db(o),'| after',db(T[k:k+13230]),'| peak',np.abs(o).max().round(2),'whirl part',db(w))
if __name__=='__main__':
    with wave.open(sys.argv[1],'wb') as f: f.setnchannels(2);f.setsampwidth(2);f.setframerate(R);f.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
