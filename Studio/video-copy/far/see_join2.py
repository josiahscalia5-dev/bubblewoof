# rows: reference n | Room 2's film n-317 | Room 1's film n
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
import sys
ids=[int(v) for v in sys.argv[2:]]
w,h=190,336;sh=Image.new('RGB',(len(ids)*(w+3),3*(h+3)))
for k,i in enumerate(ids):
    for r,p in enumerate((f'join/{i:04d}.jpg',f'orig2/{i-317:04d}.png' if i>=317 else None,f'orig1/{i:04d}.png' if i<361 else None)):
        if p is None:continue
        im=Image.open(S+p).convert('RGB').resize((w,h),Image.LANCZOS);ImageDraw.Draw(im).text((4,2),f'{("new","room2","room1")[r]} {i if r!=1 else i-317}',fill='white');sh.paste(im,(k*(w+3),r*(h+3)))
sh.save(sys.argv[1],quality=90);print(sh.size)
