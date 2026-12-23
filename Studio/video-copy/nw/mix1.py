exec(open("sound.py").read().split('if __name__')[0])
T=206/30; a=load("film.wav")[:int(T*SR)].copy()*.80
KH=127/30; w=rush(2.6,lambda u:260*np.exp(3.0*np.clip(u/.62,0,1)**2.2-1.6*np.clip((u-.62)/.38,0,1)),lambda u:.085*np.clip(u/.62,0,1)**3.2*np.exp(-np.clip((u-.62)/.38,0,1)*3.4)*np.minimum(1,(1-u)/.05)); add(a,w,KH-2.6*.62)
for i,n in enumerate((79,83,86,91,95,98)): add(a,bell(n,.045,.7),KH-.02+i*.055)
for i,k in enumerate((24,43,62,81,145,164,183,202)): add(a,bell((86,91,95,98)[i%4],.055,.45),k/30)
a[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]; print("peak",np.abs(a).max()); save("mix1.wav",a)
