from PIL import Image,ImageDraw,ImageFont
import os
S=os.environ['BW_WORK']+'/';R=S+'room2/';OUT=S+'show/room2/'
FONT=''+os.environ['BW_REPO']+'/Game/web/art/nunito.ttf'
def font(n): return ImageFont.truetype(FONT,n)
CREAM=(255,239,203);SOFT=(214,184,214)
def back(w,h):
    a=Image.new('RGB',(1,h))
    for y in range(h):
        t=y/h;a.putpixel((0,y),tuple(round(p+(q-p)*t) for p,q in zip((58,22,74),(26,10,38))))
    return a.resize((w,h))
def rounded(im,r):
    m=Image.new('L',(im.width*2,im.height*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,im.width*2-1,im.height*2-1),r*2,fill=255)
    return m.resize(im.size,Image.LANCZOS)
def mid(d,x,y,t,f,c): d.text((x,y),t,font=f,fill=c,anchor='mm')
def pair(no,title,frame,name,sec):
    W=60*3+1080*2;top=270;H=top+2340+60;b=back(W,H);d=ImageDraw.Draw(b)
    v=Image.open(f'{R}n/{frame:03d}.png').convert('RGB').resize((1080,1908),Image.BICUBIC)
    g=Image.open(f'{R}out/{name}.png').convert('RGB')
    mid(d,W/2,64,f'{no}. {title}',font(66),CREAM)
    mid(d,60+540,176,f'YOUR VIDEO at {sec} s',font(54),SOFT)
    mid(d,120+1080+540,176,'THE GAME at phone size',font(54),(255,210,117))
    b.paste(v,(60,top+162),rounded(v,30));b.paste(g,(1200,top),rounded(g,46))
    p=f'{OUT}{no}-{name}-video-next-to-game.jpg';b.save(p,quality=92,subsampling=0);print(p,b.size)
pair(1,'Golden doorway',22,'door','0.92')
pair(2,'Laundry tube',59,'tube','2.46')
pair(3,'Big rainbow ring',149,'ring','6.21')
# ---- every screen of the app
NEW=((38,176,112),'NEW, needs your OK');NOW=((120,92,140),'in the app now');NEXT=((214,132,30),'your video, not built yet')
sc=S+'screens/'
def cover(p):
    im=Image.open(p).convert('RGB');k=max(480/im.width,1040/im.height);im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    x=(im.width-480)//2;y=(im.height-1040)//2;return im.crop((x,y,x+480,y+1040))
cells=[('Start screen',sc+'s_title.png',NOW),('Opening: loading the washer',sc+'s_clip_4.3.png',NOW),('Opening: the whirlpool',sc+'s_clip_13.4.png',NOW),
 ('Room 1: rainbow tunnel',S+'room1/up/024.png',NEXT),('Golden doorway',R+'out/door.png',NEW),('Room 2: laundry tube',R+'out/tube.png',NEW),
 ('Room 2: rainbow ring',R+'out/ring.png',NEW),('Pause',sc+'s_pause.png',NOW),('Time’s up',sc+'s_late.png',NOW),
 ('Ending: safe in the basket',sc+'s_home_1.3.png',NOW),('Ending: she picks it up',sc+'s_home_2.2.png',NOW),('Home safe and score',sc+'s_home_4.2.png',NOW)]
G=54;CWD=480;CHT=1040;LAB=170;TOP=170
W=G*4+CWD*3;H=TOP+4*(CHT+LAB)+20;b=back(W,H);d=ImageDraw.Draw(b)
mid(d,W/2,86,'Every screen in your app',font(76),CREAM)
for i,(t,p,(col,tag)) in enumerate(cells):
    x=G+(i%3)*(CWD+G);y=TOP+(i//3)*(CHT+LAB);im=cover(p);b.paste(im,(x,y),rounded(im,34))
    f=font(35)
    s=f'{i+1}. {t}'
    n=35
    while font(n).getlength(s)>CWD+30: n-=1
    mid(d,x+CWD/2,y+CHT+40,s,font(n),CREAM)
    w=font(29).getlength(tag)+44;d.rounded_rectangle((x+CWD/2-w/2,y+CHT+72,x+CWD/2+w/2,y+CHT+118),23,fill=col);mid(d,x+CWD/2,y+CHT+94,tag,font(29),(255,255,255))
p=OUT+'all-app-screens.jpg';b.save(p,quality=91);print(p,b.size)
