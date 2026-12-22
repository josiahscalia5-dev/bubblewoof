# sheet.py : one phone-friendly overview: worlds 1 and 2 as they are, then the ideas for world 3
import sys,json
from PIL import Image,ImageDraw,ImageFont
R='/home/user/bubblewoof/';S='/tmp/claude-0/s/248242175845/scratchpad/';F=R+'Game/web/art/nunito.ttf'
def font(z,w=800):
    f=ImageFont.truetype(F,z)
    try:f.set_variation_by_axes([w])
    except Exception:pass
    return f
c=json.load(open(sys.argv[1]));W=1290;bg=(38,16,56);gap=24;rows=c['rows'];H=c.get('top',0)
for r in rows:H+=r.get('head',0)+int(((W-gap*(len(r['pics'])+1))/len(r['pics']))*16/9)+r['foot']
im=Image.new('RGB',(W,H+gap),bg);d=ImageDraw.Draw(im);y=0
if c.get('title'):d.text((W/2,c['top']/2+4),c['title'],font=font(58,900),fill=(255,214,92),anchor='mm')
y=c.get('top',0)
for r in rows:
    if r.get('head'):d.text((W/2,y+r['head']/2),r['headtext'],font=font(42,800),fill=(255,255,255),anchor='mm');y+=r['head']
    n=len(r['pics']);w=(W-gap*(n+1))//n;h=int(w*16/9)
    for i,p in enumerate(r['pics']):
        a=Image.open(p['file']).convert('RGB').resize((w,h),Image.LANCZOS);m=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),44,fill=255);x=gap+i*(w+gap);im.paste(a,(x,y),m.resize((w,h),Image.LANCZOS))
        if p.get('star'):d.rounded_rectangle((x-5,y-5,x+w+4,y+h+4),26,outline=(255,200,60),width=8)
        d.text((x+w/2,y+h+34),p['t'],font=font(37,900),fill=(255,214,92) if p.get('star') else (255,255,255),anchor='mm')
        for k,l in enumerate(p.get('s',[])):d.text((x+w/2,y+h+74+k*34),l,font=font(27,650),fill=(222,205,240),anchor='mm')
    y+=h+r['foot']
im.save(sys.argv[2],quality=93);print(im.size)
