# sound.py: sound for the ride: the film's own music, plus rush of the ring of light, coin bells, crash. Notes are taken from the music's own key.
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib")
import numpy as np,wave
SR=44100
def load(p): w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels()).astype(np.float32)/32768; return a
def save(p,a):
    a=np.tanh(a*1.0) if np.abs(a).max()>.98 else a; w=wave.open(p,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes()); w.close()
def chroma(a):
    m=a.mean(1); n=16384; c=np.zeros(12); f=np.fft.rfftfreq(n,1/SR); ok=(f>130)&(f<2000); p=np.round(12*np.log2(f[ok]/440)+69).astype(int)%12
    for i in range(0,len(m)-n,n//2): s=np.abs(np.fft.rfft(m[i:i+n]*np.hanning(n)))[ok]; c+=np.bincount(p,weights=s**1.2,minlength=12)/(s.sum()+1e-9)
    return c/c.max()
rng=np.random.RandomState(3)
_bands=[]
def bands():
    if _bands: return _bands
    n=SR*8; N=np.fft.rfft(rng.normal(0,1,n)); f=np.fft.rfftfreq(n,1/SR)
    for c in np.geomspace(140,11000,18): b=np.fft.irfft(N*np.exp(-(np.log(np.maximum(f,1)/c)/.20)**2),n); _bands.append((c,(b/b.std()).astype(np.float32)))
    return _bands
def rush(dur,fc,amp,width=.55):
    """rushing noise: fc(u) = its height, amp(u) = its loudness, u from 0 to 1"""
    n=int(dur*SR); u=np.arange(n)/n; o=np.zeros((n,2),np.float32); F=np.log(np.maximum(fc(u),50))
    for i,(c,b) in enumerate(bands()): g=np.exp(-((np.log(c)-F)/width)**2)*amp(u); s=rng.randint(0,len(b)-n-1); o[:,0]+=b[s:s+n]*g; o[:,1]+=b[(s+4000)%(len(b)-n):][:n]*g
    return o
def bell(note,amp=.06,dur=.5):
    f=440*2**((note-69)/12); t=np.arange(int(dur*SR))/SR; s=sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*d) for m,a,d in((1,1,7),(2.005,.45,10),(3.01,.22,15))); s*=np.minimum(1,t/.004); return np.repeat((s*amp)[:,None],2,1).astype(np.float32)
def add(a,x,t):
    i=int(t*SR); j=max(0,-i); i=max(0,i); n=min(len(x)-j,len(a)-i)
    if n>0: a[i:i+n]+=x[j:j+n]
if __name__=="__main__":
    a=load("film.wav"); c=chroma(a[:SR*13]); print(len(a)/SR,"seconds; notes in the music:",[("C C# D D# E F F# G G# A A# B".split()[i],round(float(c[i]),2)) for i in np.argsort(-c)])
