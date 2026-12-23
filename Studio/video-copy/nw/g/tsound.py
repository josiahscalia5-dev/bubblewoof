# tsound.py out.wav : the sound of the new camera turn (62 pictures, the last 10 are already the ride): the whirlpool video's own sound goes on (from 6.375 s), a light whoosh when the camera is at his side, golden glitter as the doorway goes past, and the ride's own sound comes in
import sys,wave; SC="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,SC+"bw/cam"); out=sys.argv[1]; from cl import *
R=44100; W=np.fromfile(SC+"bw/cam/whirlpool-full.f32",np.float32).reshape(-1,2)
import subprocess; T=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",SC+"nw/ride.wav","-f","f32le","-ac","2","-ar",str(R),"-"],capture_output=True).stdout,np.float32).reshape(-1,2)
N=62; n=round(N/24*R); t=np.arange(n)/R; a=W[round(153/24*R):][:n]; w=np.zeros((n,2),np.float32); w[:len(a)]=a; k=round(10/24*R)                      # the ride's own beginning lies at the very end; before that its water is drawn out backwards from there
r=np.zeros((n,2),np.float32); r[-k:]=T[:k]; m=round(1.15*R); b=T[k:k+m]; x=round(.12*R); u=np.zeros((n,2),np.float32); u[n-k-m+x:n-k+x]=b*np.minimum(ss(0,.5,np.arange(m)/R),1-ss(m/R-.12,m/R,np.arange(m)/R))[:,None]; r[n-k:n-k+x]*=ss(0,.12,np.arange(x)/R)[:,None]
g=np.random.default_rng(3).normal(size=(n,2)).astype(np.float32); q=t/(52/24); bell=np.exp(-((q-.50)/.17)**2); fc=260+1050*bell; y=np.zeros((n,2))
for c in (0,1):
    lo=bp=0.; v=g[:,c]; o=y[:,c]; f=2*np.sin(np.pi*fc/R)
    for i in range(n): lo+=f[i]*bp; hi=v[i]-lo-.75*bp; bp+=f[i]*hi; o[i]=bp
y*=bell[:,None]; p=ss(.2,.85,q); y*=np.stack([np.cos(p*np.pi/2),np.sin(p*np.pi/2)],1)*1.25; y*=.07/np.sqrt((y[n//3:n//2]**2).mean())
z=np.zeros((n,2)); h=np.random.default_rng(5)                         # glitter: small bells, a rising run while the golden doorway goes past (pictures 184..200), soft
for i in range(15):
    t0=(30+i*1.25+h.uniform(-.3,.3))/24; f=1318.5*2**([0,2,4,7,9][i%5]/12+(i//5)*.5); d=t-t0; e=np.where(d>0,np.exp(-d/.16)*np.minimum(1,d/.003),0); s=(np.sin(2*np.pi*f*d)+.35*np.sin(2*np.pi*2.76*f*d)*np.exp(-np.maximum(d,0)/.05))*e; pan=.75-.55*i/14; z+=np.stack([s*np.cos(pan*np.pi/2),s*np.sin(pan*np.pi/2)],1)*.022*np.sin(np.pi*(i+1.5)/17)
o=w*np.cos(np.pi/2*ss(.85,2.0,t))[:,None]+(r+u)*np.sin(np.pi/2*ss(.85,1.85,t))[:,None]+y*.7+z; o*=(.45+.55*ss(0,.06,t))[:,None]
db=lambda z:" ".join(f"{20*np.log10(np.sqrt((z[i:i+4410]**2).mean())+1e-6):.0f}" for i in range(0,len(z)-4409,4410)); print("before",db(W[round(153/24*R)-13230:round(153/24*R)]),"| turn",db(o),"| after",db(T[k:k+13230]),"| peak",np.abs(o).max().round(2)); d=np.abs(o[-k+x:]-T[x:k]).max(); print("the last 10 pictures sound as the ride, largest difference",round(float(d),4))
with wave.open(out,"wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((np.clip(o,-1,1)*32767).astype("<i2").tobytes())
