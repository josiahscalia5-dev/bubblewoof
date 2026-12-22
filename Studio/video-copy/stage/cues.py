# cues.py folder out.jpg : how loud the game's sounds are beside the films' own sound at the moments they come, and pictures of them (time to the right, pitch upwards)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import numpy as np,cv2,os,json,wave
def load(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;return a.reshape(-1,w.getnchannels()),w.getframerate()
def ear(x,sr):                                   # as loud as the ear (and a phone's small loudspeaker) hears it: A weighting, nothing below 250 Hz
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);f2=f*f+1e-9;A=(12194**2*f2**2)/((f2+20.6**2)*np.sqrt((f2+107.7**2)*(f2+737.9**2))*(f2+12194**2))*1.26*(f**4/(f**4+250.**4));return np.fft.irfft(X*A,len(x))
def level(x,sr,n=.05):
    y=ear(x,sr);k=int(sr*n);return np.array([20*np.log10(np.sqrt((y[i:i+k]**2).mean())+1e-6) for i in range(0,len(y)-k,k)])
d,out=sys.argv[1:3];S=os.path.dirname(os.path.abspath(__file__));rows=[]
films={n:load(f'{S}/aud/{n}.wav') for n in('tunnel','tube')}
for n in ['bubbling','surge','pops','bump','button','splash','jump','clear']:
    a,sr=load(f'{d}/{n}.wav');m=a.mean(1);l=level(m,sr);on=l>l.max()-25
    print(f'{n:9s} peak {np.abs(a).max():.2f}  loudest {l.max():6.1f} dB  middle {np.median(l[on]):6.1f} dB  lasts {on.sum()*.05:.2f} s  left/right {20*np.log10((np.sqrt((a[:,0]**2).mean())+1e-6)/(np.sqrt((a[:,1]**2).mean())+1e-6)):+.1f} dB')
    k=1024;W=np.hanning(k);P=[np.abs(np.fft.rfft(m[i:i+k]*W))[:int(8000*k/sr)] for i in range(0,int(1.6*sr)-k,240)];P=np.array(P).T[::-1];P=np.clip((20*np.log10(P+1e-4)+30)/60,0,1)
    v=cv2.applyColorMap((cv2.resize(P,(480,220))*255).astype(np.uint8),cv2.COLORMAP_MAGMA);cv2.putText(v,n,(8,20),0,.6,(255,255,255),1);rows.append(v)
cv2.imwrite(out,np.vstack([np.hstack(rows[:4]),np.hstack(rows[4:])]),[1,88])
for room,f in(('r1','tunnel'),('r2','tube')):
    a,sr=films[f];m=a.mean(1)
    for e in json.load(open(S+'/../../suds/foes-'+room+'.json')):
        for what,t,n in(('bubbling',e['t']-e['warn'],.9),('surge',e['t']-e['warn']+.9,.6),('pops',e['t'],.5)):
            x=m[int(t*sr):int((t+n)*sr)];print(room,round(e['t'],2),what,'the film there: middle %.1f dB, loudest %.1f dB'%(np.median(level(x,sr)),level(x,sr).max()))
