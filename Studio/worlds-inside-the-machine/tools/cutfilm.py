# cutfilm.py out.mp4 : both test pieces one after the other, soft change-over, name of the world at the start, sound of the owner's own films. Also prints how steady the walls are
import sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/248242175845/scratchpad/';P=S+'paint/mach/';W,H=720,1272;A,B=list(range(166,311)),list(range(40,189));X=10
f=ImageFont.truetype('/home/user/bubblewoof/Game/web/art/nunito.ttf',46)
try:f.set_variation_by_axes([900])
except Exception:pass
def label(t):
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);w=d.textlength(t,font=f);x,y=(W-w)/2,58
    for o in range(6,0,-1):d.text((x,y+2),t,font=f,fill=(30,8,50,40),stroke_width=o*2,stroke_fill=(30,8,50,40))
    d.text((x,y),t,font=f,fill=(255,255,255,255));q=np.array(im).astype(np.float32);return q[...,2::-1],q[...,3:]/255
L=[label('World 1: Wash'),label('World 2: Rinse')]
def pic(w,i):
    n=(A,B)[w][i];p=cv2.resize(cv2.imread(P+f'f{w+1}/{n:03d}.jpg'),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);p=p+.35*(p-cv2.GaussianBlur(p,(0,0),1.6));a=np.clip(min((i-3)/8,(58-i)/10),0,1)
    if a>0:c,k=L[w];p=p*(1-k*a)+c*k*a
    return p.clip(0,255)
out=sys.argv[1];n=len(A)+len(B)-X;t1=len(A)/24;x=X/24
c=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-ss',str(A[0]/24),'-t',str(t1),'-i',S+'ref/room1-rainbow-tunnel.mp4','-ss',str(B[0]/24),'-t',str(len(B)/24),'-i',S+'ref/room2-laundry-tube.mp4','-filter_complex',f'[1:a][2:a]acrossfade=d={x}:c1=tri:c2=tri,afade=t=in:d=0.2,afade=t=out:st={n/24-.5}:d=0.5[a]','-map','0:v','-map','[a]','-c:v','libx264','-crf','18','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',out]
q=subprocess.Popen(c,stdin=subprocess.PIPE)
for i in range(n):
    if i<len(A)-X:p=pic(0,i)
    elif i<len(A):k=(i-(len(A)-X)+1)/(X+1);p=pic(0,i)*(1-k)+pic(1,i-(len(A)-X))*k
    else:p=pic(1,i-(len(A)-X))
    q.stdin.write(p.astype(np.uint8).tobytes())
q.stdin.close();q.wait();print('film',out,n,'pictures')
