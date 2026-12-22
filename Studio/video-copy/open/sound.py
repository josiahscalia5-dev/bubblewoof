# sound.py out.wav : the sound of the joined film: the new film's own sound, from the place where he begins to fall the old film's sound (its splash stays with its picture)
import numpy as np,subprocess,sys
R='/home/user/bubblewoof/Studio/originals/';F=48000
def rd(p):
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-vn','-ac','2','-ar',str(F),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2)
a,b=rd(R+'washer-to-new-world.mp4'),rd(R+'whirlpool-full.mp4');N=int(170/24*F);x=np.arange(N)/F
def at(s,t):
    i=np.round(t*F).astype(int);k=(i>=0)&(i<len(s));o=np.zeros((len(t),2),np.float32);o[k]=s[i[k]];return o
p=np.clip((x-4.70)/.28,0,1);o=at(a,x+1/24)*np.cos(p*np.pi/2)[:,None]+at(b,x-(131/24-114/24))*np.sin(p*np.pi/2)[:,None]
e=int(.012*F);o[-e:]*=np.linspace(1,0,e)[:,None]
import wave
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(F);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes());w.close()
s=F//4;print('every .25 s, dB:',*[f'{20*np.log10(np.sqrt((o[i:i+s]**2).mean())+1e-6):.0f}' for i in range(0,N-s//2,s)])
