# mix2.py: sound of the whole ride (needs: python3 mix2.py OUT.wav). Music = the film's own, repeated once on the beat; the rest is made here note by note.
exec(open("sound.py").read().split('if __name__')[0])
from numpy.fft import rfft,irfft,rfftfreq
KD,KZ,KI,KB,KR,KT,KG,K4,KEND=231,248,255,258,275,288,(307,344,382),382,562; T=(KEND+1)/30; TC,KH=119,127; at=lambda k:k/30
def band(a,lo,hi):
    F=rfft(a,axis=0); f=rfftfreq(len(a),1/SR); g=1/(1+(lo/np.maximum(f,1))**6)/(1+(f/hi)**6); return irfft(F*(g[:,None] if a.ndim==2 else g),len(a),axis=0).astype(np.float32)
# ---- music
a=load("film.wav"); L=3.46; P=6.70; lp=band(a.mean(1),40,2500); w=int(.35*SR); best=max((float(np.dot(lp[int(P*SR)-w//2:][:w],lp[int((P+L)*SR)+d-w//2:][:w])/np.linalg.norm(lp[int((P+L)*SR)+d-w//2:][:w])),d) for d in range(-900,901,3)); j=int((P+L)*SR)+best[1]; i=int(P*SR); x=int(.09*SR); f=np.linspace(0,1,2*x)[:,None]
m=np.concatenate([a[:j-x],a[j-x:j+x]*np.cos(f*np.pi/2)+a[i-x:i+x]*np.sin(f*np.pi/2),a[i+x:]]); print("music",round(len(m)/SR,2),"s, picture",round(T,2),"s; shift",round(best[1]/SR*1000,1),"ms")
n=int(T*SR); M=np.zeros((n,2),np.float32); M[:min(n,len(m))]=m[:n]; M*=.85
t=np.arange(n)/SR; env=lambda pts:np.interp(t,[p[0] for p in pts],[p[1] for p in pts]).astype(np.float32)[:,None]
muf=env([(at(KI)-.03,0),(at(KI)+.02,1),(at(KR)+.05,1),(at(KR)+.42,0)]); low=band(M,30,420); M=M*(1-muf)+low*muf*.95                          # slow motion: the music goes under water for a moment
O=M.copy(); rng=np.random.RandomState(8)
def pan(x,p): return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1).astype(np.float32)*1.2
def noise_(dur,lo,hi,dec,att=.002):
    n=int(dur*SR); x=np.stack([band(rng.normal(0,1,n),lo,hi) for _ in range(2)],1); u=np.arange(n)/SR; return (x/x.std()*(np.minimum(1,u/att)*np.exp(-u/dec))[:,None]).astype(np.float32)
def boom(f0,f1,dur,amp): u=np.arange(int(dur*SR))/SR; f=f1+(f0-f1)*np.exp(-u*9); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u*3.4/dur*1.3)*np.minimum(1,u/.004)*amp; return np.repeat(y[:,None],2,1).astype(np.float32)
def shard(f,amp,dec): u=np.arange(int(min(1.2,dec*6)*SR))/SR; return sum(g*np.sin(2*np.pi*f*r*u+rng.uniform(0,6))*np.exp(-u/(dec*d)) for r,g,d in((1,1,1),(1.71+rng.uniform(-.08,.08),.55,.7),(2.63+rng.uniform(-.1,.1),.32,.45)))*np.minimum(1,u/.0008)*amp
# ---- the blue world comes (as in the first half)
KHs=at(KH); w=rush(2.6,lambda u:260*np.exp(3.0*np.clip(u/.62,0,1)**2.2-1.6*np.clip((u-.62)/.38,0,1)),lambda u:.080*np.clip(u/.62,0,1)**3.2*np.exp(-np.clip((u-.62)/.38,0,1)*3.4)*np.minimum(1,(1-u)/.05)); add(O,w,KHs-2.6*.62)
for q,nn in enumerate((79,83,86,91,95,98)): add(O,bell(nn,.045,.7),KHs-.02+q*.055)
for q,k in enumerate((24,43,62,81,145,164,183,202,KG[0]+12,KG[0]+24,KG[1]+10,KG[1]+22)): add(O,bell((86,91,95,98)[q%4],.055,.45),at(k))
# ---- boost
for q in range(9): add(O,bell((79,83,86,88,91,95,98,100,103)[q],.040,.4),at(KD)+q*.034)
add(O,boom(150,60,.5,.20),at(KD)); w=rush(at(KI)-at(KD)+.15,lambda u:300*np.exp(2.9*u**1.25),lambda u:.10*(.35+.65*u**1.6)*np.minimum(1,(1-u)/.06)*np.minimum(1,u/.05)); add(O,w,at(KD)-.02); add(O,noise_(.5,500,4200,.13)*.055,at(KZ)-.01)      # leap: splash
# ---- hit, cracks, burst, slow motion
for q,(k,amp) in enumerate(((KI,.17),(KI+1,.12),(KI+2,.15))): add(O,noise_(.12,2500,12000,.014)*amp,at(k)); add(O,noise_(.10,600,2600,.012)*amp*.8,at(k)+.004)
add(O,boom(120,42,.85,.42),at(KI)); add(O,boom(95,34,1.1,.40),at(KB)); add(O,noise_(1.1,4200,15000,.16)*.135,at(KB)); add(O,noise_(.6,900,4200,.075)*.13,at(KB))
for q in range(130):
    dt=rng.exponential(.13) if q<95 else rng.uniform(.15,1.15); f=np.exp(rng.uniform(np.log(1900),np.log(8800))); add(O,pan(shard(f,rng.uniform(.010,.034)*(1 if dt<.4 else .8),rng.uniform(.03,.16)),rng.uniform(-.8,.8)),at(KB)+dt)
for q in range(16): nn=(91,95,98,100,103,107,110)[rng.randint(7)]; add(O,pan(shard(440*2**((nn-69)/12),.018,rng.uniform(.18,.34)),rng.uniform(-.7,.7)),at(KB)+.12+q*.045)
# ---- rush through the ring, landing
w=rush(1.35,lambda u:240*np.exp(3.1*np.clip(u/.52,0,1)**1.7-2.0*np.clip((u-.52)/.48,0,1)),lambda u:.17*np.clip(u/.52,0,1)**2.0*np.exp(-np.clip((u-.52)/.48,0,1)*3.2)*np.minimum(1,(1-u)/.05)); add(O,w,at(KT)-1.35*.52)
add(O,noise_(.9,350,3800,.20,.006)*.075,at(KT+2)); add(O,boom(110,50,.45,.20),at(KT+2))
# ---- rings of light
for k,nn in zip(KG,(83,86,91)):
    w=rush(.75,lambda u:500*np.exp(2.0*np.clip(u/.5,0,1)-1.5*np.clip((u-.5)/.5,0,1)),lambda u:.055*np.sin(np.pi*u)**2); add(O,w,at(k)-.375)
    for q in range(3): add(O,bell((nn,nn+7,nn+12)[q],.030,.8),at(k)-.02+q*.03)
O*=env([(0,1),(T-.02,1),(T,0)]); pk=np.abs(O).max(); print("peak",round(float(pk),2)); O=np.where(np.abs(O)>.7,np.sign(O)*(.7+.28*np.tanh((np.abs(O)-.7)/.28)),O); save(sys.argv[1],O)
r=lambda x,s,e:round(float(np.sqrt((x[int(s*SR):int(e*SR)]**2).mean())),3); print("loudness: music",r(M,2,6),"| light arrives",r(O,KHs-.3,KHs+.2),"| boost",r(O,at(KD),at(KI)),"| burst",r(O,at(KB),at(KB)+.3),"| slow",r(O,at(KB)+.3,at(KR)),"| rush",r(O,at(KT)-.4,at(KT)+.2),"| spin",r(O,13,16))
