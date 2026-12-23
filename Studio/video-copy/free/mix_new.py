# mix_new.py OUT.wav : sound of the ride with the new part: the film's own music (now repeated twice on the beat), rainbow circles, blue ring, splash; everything from World 2 on sounds as approved, DK pictures later
import os,sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; os.chdir(S+"bw/nw"); sys.path.insert(0,S+"bw/pylib"); t=open("mix2.py").read(); DK=99
def sub(a,b):
    global t; assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,b)
sub("T=(KEND+1)/30","T=(KEND+1+DK)/30"); sub("TC,KH=119,127","TC,KH=119,117"); sub("at=lambda k:k/30","at=lambda k:(k+DK)/30")
sub("m=np.concatenate([a[:j-x],a[j-x:j+x]*np.cos(f*np.pi/2)+a[i-x:i+x]*np.sin(f*np.pi/2),a[i+x:]])","J=a[j-x:j+x]*np.cos(f*np.pi/2)+a[i-x:i+x]*np.sin(f*np.pi/2); m=np.concatenate([a[:j-x],J,a[i+x:j-x],J,a[i+x:]])")
a=t.index("for q,k in enumerate((24,43,62"); b=t.index("\n",a); t=t[:a]+t[b+1:]      # no coin bells: the game rings them itself
new='''
for K,nn in ((143-DK,83),(176-DK,88)):      # he shoots through a rainbow circle
    w=rush(.95,lambda u:420*np.exp(2.3*np.clip(u/.55,0,1)-1.6*np.clip((u-.55)/.45,0,1)),lambda u:.085*np.sin(np.pi*u)**2); add(O,w,at(K)-.95*.55)
    for q in range(5): add(O,bell((nn,nn+3,nn+7,nn+12,nn+15)[q],.034,.8),at(K)-.10+q*.045)
add(O,noise_(1.2,350,4600,.27,.012)*.105,at(221-DK)-.03); add(O,boom(118,44,.75,.30),at(221-DK)-.02)      # big splash into World 2
'''
a=t.index("# ---- boost"); t=t[:a]+new+t[a:]; exec(t)
