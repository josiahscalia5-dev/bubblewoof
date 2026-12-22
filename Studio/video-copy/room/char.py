import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
from PIL import Image,ImageDraw,ImageFont
F=lambda s:ImageFont.truetype('/home/user/bubblewoof/Game/web/art/nunito.ttf',s)
C='stage/ch/'
def game(n,cx,cy,q):                       # a square of the screen, in screen pixels of 960 x 2080
    a=cv2.imread(C+n+'.png');x,y=int(cx-q/2),int(cy-q/2);a=cv2.copyMakeBorder(a,0,0,200,200,cv2.BORDER_CONSTANT,value=(46,18,40));x+=200;return a[max(y,0):y+q,max(x,0):x+q]
def vid(img,cx,cy,q):
    x,y=cx-q/2,cy-q/2;a=cv2.imread(img);return cv2.getRectSubPix(a,(int(q),int(q)),(cx,cy))
T=300
def cell(a): return cv2.resize(a,(T,T),interpolation=cv2.INTER_AREA if a.shape[0]>T else cv2.INTER_LANCZOS4)
# whirlpool: the movie fills the phone (848 px high = 2080), so the scale is 2080/846
k=2080/846.;w=[('Your whirlpool video',vid(S+'/wp/f/152.png',240,470,400)),('The game',game('w152',480,470*k,int(400*k)))]
def turn(n): return game(n,480,{'t00':470*k,'t06':1130,'t10':1120,'t14':1130,'t18':1150,'t22':1160,'t26':1180,'t30':1190,'t35':1200,'t41':1180}[n],{'t00':984,'t06':980,'t10':930,'t14':860,'t18':800,'t22':760,'t26':740,'t30':740,'t35':720,'t41':700}[n])
row1=w+[('Camera starts',turn('t10')),('goes round him',turn('t14')),('his side',turn('t18')),('',turn('t26')),('behind him',turn('t35'))]
kk=960/480.;top=.3725*(1040-848)
r=lambda n,x=240,y=490:game(n,x*kk,(y+top)*kk,int(290*kk))
row2=[('Your laundry video',vid(S+'/r2/n/072.png',240,490,290)),('The game',r('r_rest')),('I swipe left',r('r_left',215)),('I swipe right',r('r_right',265)),('I jump',r('r_jump',240,440)),('Your video, a turn',vid(S+'/r2/n/192.png',240,490,290)),('The game',r('r_lean'))]
W=7*T+8*12;im=Image.new('RGB',(W,2*(T+56)+66),(40,18,46));d=ImageDraw.Draw(im);d.text((12,8),'Your pink character: your video next to the game',font=F(30),fill=(255,214,130))
for j,row in enumerate((row1,row2)):
    y=56+j*(T+56)
    for i,(n,a) in enumerate(row):
        x=12+i*(T+12);im.paste(Image.fromarray(cell(a)[...,::-1]),(x,y+34));d.text((x+T/2,y+17),n,font=F(20),fill=(255,214,130) if n.startswith('Your') else (255,245,224),anchor='mm')
im.save(sys.argv[1],quality=92)
