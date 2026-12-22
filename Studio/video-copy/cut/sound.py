import sys;sys.path.insert(0,'/tmp/claude-0/s/058206007938/scratchpad/bw/bw/pylib')
import numpy as np,wave
R=44100;T='/tmp/claude-0/s/058206007938/scratchpad/bw/bw/turn/'
rd=lambda n:np.fromfile(T+n+'.f32',np.float32).reshape(-1,2)
whirl,tube=rd('whirl'),rd('tube');ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def out(n,a):
    a=(np.clip(a,-1,1)*32767).astype('<i2')
    with wave.open(n,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes(a.tobytes())
n=round(153/24*R);a=whirl[:n].copy();t=np.arange(n)/R;L=n/R
a*=(1-.55*ss(L-.05,L,t))[:,None];out('whirl.wav',a)
n=round(42/24*R);t=np.arange(n)/R;D=n/R
w=whirl[int(1.02*R):int(1.02*R)+n];r=tube[int(2.05*R):int(2.05*R)+n]
g=np.random.default_rng(3).normal(size=(n,2)).astype(np.float32);q=t/D;bell=np.exp(-((q-.50)/.20)**2)          # fastest when the camera is at his side
fc=260+1150*bell;y=np.zeros((n,2));
for c in (0,1):
    lo=bp=0.
    x=g[:,c];o=y[:,c];f=2*np.sin(np.pi*fc/R)
    for i in range(n):
        lo+=f[i]*bp;hi=x[i]-lo-.75*bp;bp+=f[i]*hi;o[i]=bp
y*=bell[:,None];pan=ss(.15,.85,q);y*=np.stack([np.cos(pan*np.pi/2),np.sin(pan*np.pi/2)],1)*1.25;y*=.10/np.sqrt((y[n//2-4000:n//2+4000]**2).mean())
a=w*(.45+.55*ss(0,.06,t))[:,None]*np.cos(np.pi/2*ss(.25,1.45,t))[:,None]+r*np.sin(np.pi/2*ss(.55,1.65,t))[:,None]+y*.75
a*=(1-.4*ss(D-.05,D,t))[:,None];out('turn.wav',a)
k=4410
for m,b in(('turn',a),('whoosh',y*.75)): print(m,' '.join(f'{20*np.log10(np.sqrt((b[i:i+k]**2).mean())+1e-6):.0f}' for i in range(0,n-k+1,k)),'peak',np.abs(b).max().round(2))
