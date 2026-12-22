# secs.py folder out-prefix : video still | game | game while steering, for every second
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
from PIL import Image,ImageDraw,ImageFont
d,out=sys.argv[1:3];F=lambda s:ImageFont.truetype('/home/user/bubblewoof/Game/web/art/nunito.ttf',s)
W,H=300,650
def tile(s):
    f=min(360,s*24);v=cv2.imread(f'n/{f:03d}.png');v=cv2.resize(v,(W,530),interpolation=cv2.INTER_AREA);c=np.full((H,W,3),(46,18,40),np.uint8);t=round(.3725*(650-530));c[t:t+530]=v
    g=[cv2.resize(cv2.imread(f'{d}/{s:02d}{k}.png'),(W,H),interpolation=cv2.INTER_AREA) for k in 'ab']
    return np.hstack([c,np.zeros((H,4,3),np.uint8),g[0],np.zeros((H,4,3),np.uint8),g[1]])
for part in range(4):
    row=[tile(s) for s in range(part*4,part*4+4)]
    h=Image.new('RGB',(2*(W*3+8)+3*14,2*(H+58)+14),(40,18,46));dr=ImageDraw.Draw(h)
    for i,t in enumerate(row):
        x=14+(i%2)*(W*3+8+14);y=(i//2)*(H+58);h.paste(Image.fromarray(t[...,::-1]),(x,y+54));s=part*4+i
        dr.text((x,y+3),f'Second {s}',font=F(20),fill=(255,214,130))
        for j,n in enumerate(['Your video','The game','The game, steering']): dr.text((x+j*(W+4)+W/2,y+40),n,font=F(17),fill=(255,245,224),anchor='mm')
    h.save(f'{out}{part+1}.jpg',quality=90)
