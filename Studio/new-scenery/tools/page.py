# page.py page.json out.jpg : one page for the phone (1290 wide). Rows of pictures with a big number, a title and short lines; "wide" rows show one picture across the page
import sys,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/home/user/bubblewoof/';F=R+'Game/web/art/nunito.ttf'
def font(z,w=800):
    f=ImageFont.truetype(F,z)
    try:f.set_variation_by_axes([w])
    except Exception:pass
    return f
c=json.load(open(sys.argv[1]));W=1290;gap=c.get('gap',26);top,bot=(44,18,64),(20,10,40);gold=(255,212,90);white=(255,255,255);soft=(226,212,244)
def size(r):
    n=len(r['pics']);k=r.get('of',n);w=(W-gap*(k+1))//k;return n,w,int(w*r.get('ratio',16/9))
H=c['top']+sum(r.get('head',0)+size(r)[2]+r['foot'] for r in c['rows'])+c.get('bottom',gap)
im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
for y in range(H):
    t=y/H;d.line((0,y,W,y),fill=tuple(int(a+(b-a)*t) for a,b in zip(top,bot)))
d.text((W/2,c['top']*.40 if c.get('sub') else c['top']/2),c['title'],font=font(c.get('ts',64),900),fill=gold,anchor='mm')
if c.get('sub'):d.text((W/2,c['top']*.77),c['sub'],font=font(c.get('ss',37),700),fill=soft,anchor='mm')
y=c['top']
for r in c['rows']:
    if r.get('head'):
        d.text((W/2,y+(r['head']*.36 if r.get('note') else r['head']/2)),r['headtext'],font=font(r.get('hs',46),880),fill=r.get('hc') and gold or white,anchor='mm')
        if r.get('note'):d.text((W/2,y+r['head']*.74),r['note'],font=font(r.get('ns',33),700),fill=soft,anchor='mm')
        y+=r['head']
    n,w,h=size(r);x0=(W-n*w-(n-1)*gap)//2
    for i,p in enumerate(r['pics']):
        a=Image.open(p['file']).convert('RGB');x=x0+i*(w+gap);k=max(w/a.width,h/a.height);a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS);l,t=int((a.width-w)*p.get('left',.5)),int((a.height-h)*p.get('up',.5));a=a.crop((l,t,l+w,t+h))
        m=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r.get('round',52),fill=255);im.paste(a,(x,y),m.resize((w,h),Image.LANCZOS))
        if p.get('star'):d.rounded_rectangle((x-6,y-6,x+w+5,y+h+5),32,outline=gold,width=9)
        if p.get('n'):
            q=r.get('nr',62);cx,cy=x+q+16,y+q+16;s=Image.new('RGBA',(q*8,q*8),(0,0,0,0));e=ImageDraw.Draw(s);e.ellipse((q*2-q*2+8,8,q*8-9,q*8-9),fill=gold+(255,),outline=(60,24,80,255),width=q//2);e.text((q*4,q*4-q*.12),str(p['n']),font=font(int(q*5.2),950),fill=(60,24,80,255),anchor='mm');s=s.resize((q*2,q*2),Image.LANCZOS);im.paste(s,(int(cx-q),int(cy-q)),s)
        z=p.get('z',r.get('z',40));d.text((x+w/2,y+h+z*.95),p.get('t',''),font=font(z,900),fill=gold if p.get('star') or p.get('n') else white,anchor='mm')
        for k,line in enumerate(p.get('s',[])):d.text((x+w/2,y+h+z*1.95+k*r.get('ls',38)),line,font=font(r.get('sz',29),680),fill=soft,anchor='mm')
    for i in range(n-1 if r.get('arrow') else 0):
        x=x0+i*(w+gap);ax,ay=x+w+gap/2,y+h/2;d.ellipse((ax-30,ay-30,ax+30,ay+30),fill=gold,outline=(60,24,80),width=4);d.polygon([(ax-9,ay-15),(ax-9,ay+15),(ax+16,ay)],fill=(60,24,80))
    y+=h+r['foot']
im.save(sys.argv[2],quality=93);print(im.size)
