# the game's own pictures around the start: camera turn's last pictures, then the ride (tunnel.mp4), distance only
import sys
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/518830892029/scratchpad/'
def tun(i):
    im=Image.open(S+f'r1/stage/sn/{i:03d}.jpg').convert('RGB').crop((0,0,1272,864)).transpose(Image.TRANSPOSE)   # 864x1272: x -48..528, y 0..848
    return im
def turn(i):return Image.open(S+f'cut/mv/turn/{i:04d}.jpg').convert('RGB').crop((0,156,864,156+1272))
box=(0,90,576,330)   # video px (+48 in x)
def cut(im):
    k=1.5;return im.crop(tuple(int(v*k) for v in box)).resize((500,208),Image.LANCZOS)
L=[('turn',n) for n in (40,46,52,56,60,62,64,66,68,70,72)]+[('ride',n) for n in (0,4,8,12,16,20,24,26,28,29,30,31,32,33,34,36,38,40,42,46)]
n=4;rows=(len(L)+n-1)//n;sh=Image.new('RGB',(n*504,rows*212))
for k,(w,i) in enumerate(L):
    im=cut(tun(i) if w=='ride' else turn(i));ImageDraw.Draw(im).text((4,2),f'{w} {i}',fill='white');sh.paste(im,((k%n)*504,(k//n)*212))
sh.save('/tmp/claude-0/s/518830892029/scratchpad/ref/gamefar.jpg',quality=88);print(sh.size)
