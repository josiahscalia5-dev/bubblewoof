# zoomref.py out.jpg n x0 y0 x1 y1 pictures... : reference only, big
import sys
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
out=sys.argv[1];n,x0,y0,x1,y1=map(int,sys.argv[2:7]);ids=[int(v) for v in sys.argv[7:]]
w=2000//n-4;h=int(w*(y1-y0)/(x1-x0));rows=(len(ids)+n-1)//n;sh=Image.new('RGB',(n*(w+4),rows*(h+4)))
for k,i in enumerate(ids):
    B=Image.open(S+f'full/{i:04d}.png').convert('RGB');fx,fy=B.width/480,B.height/848
    B=B.crop((int(x0*fx),int(y0*fy),int(x1*fx),int(y1*fy))).resize((w,h),Image.LANCZOS);ImageDraw.Draw(B).text((4,2),str(i),fill='white');sh.paste(B,((k%n)*(w+4),(k//n)*(h+4)))
sh.save(out,quality=92);print(sh.size)
