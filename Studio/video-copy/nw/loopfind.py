# loopfind.py: where can the film's music repeat without anyone noticing? (extra seconds wanted: argv[1])
exec(open("sound.py").read().split('if __name__')[0])
want=float(sys.argv[1]); a=load("film.wav"); m=a.mean(1); hop=441; n=2048; w=np.hanning(n); F=np.array([np.abs(np.fft.rfft(m[i:i+n]*w)) for i in range(0,len(m)-n,hop)]); f=np.fft.rfftfreq(n,1/SR); ed=np.geomspace(60,9000,49); B=np.array([F[:,(f>=ed[i])&(f<ed[i+1])].sum(1) if ((f>=ed[i])&(f<ed[i+1])).any() else np.zeros(len(F)) for i in range(48)]).T; B=np.log(B+1e-2); B-=B.mean(0); 
flux=np.maximum(np.diff(B,axis=0),0).sum(1); ac=[(float(np.dot(flux[:-l]-flux.mean(),flux[l:]-flux.mean())/np.dot(flux-flux.mean(),flux-flux.mean())),l*hop/SR) for l in range(15,220)]; print("beat:",[(round(b,3),round(c,2)) for c,b in sorted(ac,reverse=True)[:8]])
r=[]; k=60                                                          # compare .6 s around both places
for L in range(int((want-.45)*SR/hop),int((want+.45)*SR/hop)):
    d=((B[:-L]-B[L:])**2).mean(1); c=np.convolve(d,np.ones(k)/k,"same")
    for i in range(int(1.5*SR/hop),min(len(c)-k,int(12.6*SR/hop)-L)): r.append((float(c[i]),i*hop/SR,L*hop/SR))
r.sort(); base=float(((B[:-37]-B[37:])**2).mean()); print("typical difference",round(base,2)); o=[]
for x in r:
    if all(abs(x[1]-y[1])>.15 or abs(x[2]-y[2])>.05 for y in o): o.append(x)
    if len(o)>=8: break
print([(round(c,2),"at %.2f"%t,"extra %.2f"%L) for c,t,L in o])
e=[round(float(np.sqrt((m[int(i*SR/2):int((i+1)*SR/2)]**2).mean())),3) for i in range(30)]; print("loudness every half second",e)
