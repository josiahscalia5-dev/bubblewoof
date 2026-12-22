# ear.py fifo out.f32 [pipe bytes] : the pretended loudspeaker itself. It takes the sound in real time, always as late as its pipe is long (65536 bytes = 0.186 s), and writes down what is heard (44100, 2 x float).
import sys,os,time,fcntl
f=os.open(sys.argv[1],os.O_RDONLY);out=open(sys.argv[2],'wb')
try:fcntl.fcntl(f,1031,int(sys.argv[3]) if len(sys.argv)>3 else 65536)
except OSError as e:print(e)
B=44100*8//100;t0=time.monotonic();n=0;have=b''
while True:
    time.sleep(max(0,t0+n*.01-time.monotonic()));n+=1
    d=os.read(f,B)
    if not d:break
    while len(d)<B:
        x=os.read(f,B-len(d))
        if not x:break
        d+=x
    out.write(d);out.flush()
    if time.monotonic()-t0-n*.01>.2:t0=time.monotonic()-n*.01
