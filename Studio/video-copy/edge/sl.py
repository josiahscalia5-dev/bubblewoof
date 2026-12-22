import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np,subprocess
W='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1/';V='/home/user/bubblewoof/Studio/originals/room1-rainbow-tunnel.mp4'
e=cv2.imread(W+'ext/030.png');print('ext',e.shape);c=cv2.imread(W+'cw/030.png');print('cw',c.shape)
p=subprocess.run(['ffmpeg','-v','error','-i',V,'-frames:v','60','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout;i=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',V],stdout=subprocess.PIPE).stdout.decode().strip().split(',');w,h=int(i[0]),int(i[1]);print(w,h,len(p)/(w*h*3))
F=np.frombuffer(p,np.uint8).reshape(-1,h,w,3);k=480/w
R=[]
for f in [int(v) for v in sys.argv[2:]]:                  # f = picture of the ride (0 = video picture 12)
    a=cv2.resize(F[f+12],(480,round(h*k)),interpolation=cv2.INTER_AREA)[330:640,0:260];q=cv2.resize(cv2.imread(W+f'ext/{f+12:03d}.png'),(576,1120),interpolation=cv2.INTER_AREA)[434:744,48:308];g=cv2.imread(W+f'cw/{f+12:03d}.png');g=cv2.resize(g,(576,round(g.shape[0]*576/g.shape[1])),interpolation=cv2.INTER_AREA)
    R.append((a,q,g,f))
print(R[0][2].shape);H=[]
for a,q,g,f in R:
    y=max(0,330-300) if g.shape[0]<900 else 434;g=g[y:y+310,48:308];a=a.copy();cv2.putText(a,str(f),(6,24),0,.8,(255,255,255),2);H.append(np.vstack([a,q,g]))
cv2.imwrite(sys.argv[1],np.hstack(H),[1,90])
