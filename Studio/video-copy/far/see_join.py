import sys
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
ids=[296,300,303,306,309,312,315,318,320,322,324,326,328,330,332,334,336,338,340,342,344,346,348,350,351,352,353,354,356,358]
n=10;w,h=200,356;sh=Image.new('RGB',(n*(w+3),3*(h+3)))
for k,i in enumerate(ids):
    im=Image.open(S+f'join/{i:04d}.jpg').resize((w,h),Image.LANCZOS);ImageDraw.Draw(im).text((4,2),f'{i}  {i/24:.2f}s',fill='white');sh.paste(im,((k%n)*(w+3),(k//n)*(h+3)))
sh.save(S+'join.jpg',quality=90);print(sh.size)
