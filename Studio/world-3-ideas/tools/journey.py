# journey.py page.json out.jpg : one page for the phone. Rows of pictures with a number, a title and one or two lines; a row can also be round cut-outs ("round": [x, y, r] in parts of the picture's width)
import sys,json
from PIL import Image,ImageDraw,ImageFont
R='/home/user/bubblewoof/';F=R+'Game/web/art/nunito.ttf'
def font(z,w=800):
    f=ImageFont.truetype(F,z)
    try:f.set_variation_by_axes([w])
    except Exception:pass
    return f
c=json.load(open(sys.argv[1]));W=1290;gap=24;top,bot=(44,18,64),(20,10,40);gold=(255,212,90);white=(255,255,255);soft=(224,208,242)
def size(r):
    n=len(r['pics']);c4=r.get('of',n);w=(W-gap*(c4+1))//c4;h=w if r.get('round') else int(w*r.get('ratio',16/9));return n,w,h
H=c['top']+sum(r.get('head',0)+size(r)[2]+r['foot'] for r in c['rows'])+c.get('bottom',gap)
im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
for y in range(H):
    t=y/H;d.line((0,y,W,y),fill=tuple(int(a+(b-a)*t) for a,b in zip(top,bot)))
d.text((W/2,c['top']*.40 if c.get('sub') else c['top']/2),c['title'],font=font(c.get('ts',60),900),fill=gold,anchor='mm')
if c.get('sub'):d.text((W/2,c['top']*.76),c['sub'],font=font(35,700),fill=soft,anchor='mm')
y=c['top']
for r in c['rows']:
    if r.get('head'):
        d.text((W/2,y+(33 if r.get('note') else r['head']/2)-2),r['headtext'],font=font(r.get('hs',42),850),fill=white,anchor='mm')
        if r.get('note'):d.text((W/2,y+80),r['note'],font=font(31,700),fill=gold,anchor='mm')
        y+=r['head']
    n,w,h=size(r);x0=(W-n*w-(n-1)*gap)//2
    for i,p in enumerate(r['pics']):
        a=Image.open(p['file']).convert('RGB');x=x0+i*(w+gap);m=Image.new('L',(w*2,h*2),0);q=ImageDraw.Draw(m)
        if r.get('round'):
            cx,cy,rr=[v*a.width for v in p['round']];a=a.crop((int(cx-rr),int(cy-rr),int(cx+rr),int(cy+rr))).resize((w,h),Image.LANCZOS);q.ellipse((0,0,w*2-1,h*2-1),fill=255)
        else:
            k=max(w/a.width,h/a.height);a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS);l,t=(a.width-w)//2,int((a.height-h)*p.get('up',.5));a=a.crop((l,t,l+w,t+h));q.rounded_rectangle((0,0,w*2-1,h*2-1),44,fill=255)
        im.paste(a,(x,y),m.resize((w,h),Image.LANCZOS))
        if r.get('round'):d.ellipse((x-3,y-3,x+w+2,y+h+2),outline=gold,width=6)
        if p.get('star'):d.rounded_rectangle((x-6,y-6,x+w+5,y+h+5),28,outline=gold,width=9)
        d.text((x+w/2,y+h+36),p['t'],font=font(p.get('z',36),900),fill=gold if p.get('star') else white,anchor='mm')
        for k,l in enumerate(p.get('s',[])):d.text((x+w/2,y+h+76+k*35),l,font=font(27,680),fill=soft,anchor='mm')
    for i in range(n-1 if r.get('arrow') else 0):
        x=x0+i*(w+gap);ax,ay=x+w+gap/2,y+h/2;d.ellipse((ax-27,ay-27,ax+27,ay+27),fill=gold,outline=(60,24,80),width=4);d.polygon([(ax-8,ay-13),(ax-8,ay+13),(ax+14,ay)],fill=(60,24,80))
    y+=h+r['foot']
im.save(sys.argv[2],quality=93);print(im.size)
