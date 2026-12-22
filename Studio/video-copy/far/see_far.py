# far.py out.jpg first last step : the distance (video x 0..300, y 90..300) original above, reference below
import sys
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
out,a,b,s=sys.argv[1],*map(int,sys.argv[2:5]);x0,y0,x1,y1=map(int,sys.argv[5:9]) if len(sys.argv)>5 else (0,120,330,300)
n=int(sys.argv[9]) if len(sys.argv)>9 else 5
z=2020//n/(x1-x0);w,h=int((x1-x0)*z)-4,int((y1-y0)*z)
ids=list(range(a,b+1,s));rows=(len(ids)+n-1)//n
sh=Image.new('RGB',(n*(w+4),rows*(2*h+10)))
for k,i in enumerate(ids):
    c,r=k%n,k//n
    A=Image.open(S+f'orig1/{i:04d}.png').convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),Image.LANCZOS)
    B=Image.open(S+f'full/{i:04d}.png').convert('RGB');fx,fy=B.width/480,B.height/848
    B=B.crop((int(x0*fx),int(y0*fy),int(x1*fx),int(y1*fy))).resize((w,h),Image.LANCZOS)
    ImageDraw.Draw(A).text((4,2),str(i),fill='white')
    sh.paste(A,(c*(w+4),r*(2*h+10)));sh.paste(B,(c*(w+4),r*(2*h+10)+h+2))
sh.save(out,quality=90);print(sh.size)
