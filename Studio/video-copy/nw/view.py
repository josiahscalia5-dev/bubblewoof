# view.py out.jpg cols scale picture... : pictures of the film side by side, with their numbers
import sys
from PIL import Image,ImageDraw,ImageFont
out,cols,k=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); nums=sys.argv[4:]
f=ImageFont.truetype("DejaVuSans-Bold.ttf",18); W,H=round(480*k),round(848*k); rows=-(-len(nums)//cols)
s=Image.new("RGB",(cols*(W+6),rows*(H+26)),(20,20,24)); d=ImageDraw.Draw(s)
for i,n in enumerate(nums):
    folder,num=(n.split(":")+[None])[:2] if ":" in n else ("n",n)
    x,y=(i%cols)*(W+6),(i//cols)*(H+26); s.paste(Image.open(f"{folder}/{int(num):03d}.png").convert("RGB").resize((W,H),Image.LANCZOS),(x,y+24)); d.text((x+4,y+2),f"{folder} {num}  0:{int(num)/24:05.2f}",fill=(255,230,120),font=f)
s.save(out,quality=88)
