# one-time rebuild of Game/web/room.js for the new worlds (23 Dec)
p="/home/user/bubblewoof/Game/web/room.js"; t=open(p).read()
def fix(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:120]); t=t.replace(a,b)
def cut(a,b,new,keep=False):
    """everything from a up to b (b stays) becomes new"""
    global t
    assert t.count(a)==1,(t.count(a),a[:90]); i=t.index(a); j=t.index(b,i+len(a)); t=t[:i]+new+t[j:]
# ---- head
cut("// A room made from one of the owner's videos.","((B)=>{","""// The ride through the owner's worlds.
//
// One room = one video file (art/ride.mp4 holds the three new worlds). The file holds the
// picture itself and, beside it, him cut out and the water without him, so the layers can
// never drift apart. Its numbers (where he sits, where everything comes from, the coins)
// travel inside the file too. Nothing in this program knows which video it is playing: put
// in another file and it plays. Several rooms can follow each other without a gap: see Journey.
""")
fix("const SMALL=1,GIANT=10;             // what a gold button is worth","const SMALL=1,GIANT=10;             // what a coin is worth, and the shower of coins in the film")
fix("const W=480,H=848;                  // the owner's video, in its own pixels","const W=480,H=848;                  // the picture as approved, in its own pixels")
# ---- the ride
fix("this.t=0;this.limit=f.limit;","this.t=0;this.limit=f.limit;")
fix("""     // giants: the video's own big buttons, [picture, worth, x, y, half width]. With a place they are a line on the water.
     // Half width 0: the video shows its burst by itself, also when he steers.
""","""     // giants: coins that belong to the film itself, [picture, worth, x, y, half width]. Half width 0: the film shows how he takes them.
""")
fix("""way:way||null,far:r.info.far||1.65,taken:false,gone:false}));
""","""way,far:r.info.far||2.6,taken:false,gone:false}));
     // hold: [first picture, by then he is in the middle, free again]: here the film shows what he does (the smash, the door).
     this.holds=f.list('hold',(q,r)=>{const [t,by,until]=q.map(n=>r.from+n/r.info.fps);return {t,by,until}});
     this.magic=f.list('magic',(n,r)=>({t:r.from+n/r.info.fps,taken:false}));      // the ring of light sweeps over him
""")
fix("""   steer(d){""","""   get free(){                      // 1: the player steers him, 0: the film holds him in the middle
     const t=this.t,h=this.holds.find(h=>t>=h.t&&t<h.until);
     return h?1-smooth(h.t,h.by,t):1;
   }
   steer(d){""")
fix("if(this.status!=='riding'||this.t>this.end-.1)return;","if(this.status!=='riding'||this.t>this.end-.1||this.free<1)return;")
fix("""     this.x+=clamp((this.target-this.x)*ease,-dt*470,dt*470);
""","""     this.x+=clamp((this.target-this.x)*ease,-dt*470,dt*470);
     const free=this.free*REACH;
     if(free<REACH){this.target=clamp(this.target,-free,free);this.x=clamp(this.x,-free,free)}
""")
fix("while(a.length>2&&a[1].t<this.real-.75)a.shift();","while(a.length>2&&a[1].t<this.real-1.3)a.shift();")
fix("""     // The rings splash in the video itself. Where he steers, water flies too.
""","""     for(const m of this.magic)if(!m.taken&&t>=m.t){m.taken=true;this.fx.push({type:'magic',at:this.real,x:this.x,seed:7})}
     // The rings splash in the video itself. Where he steers, water flies too.
""")
fix("""         const p=b.way?along(b,(b.t-b.room.from)*b.room.info.fps):null;
         this.fx.push({type:'gold',at:this.real,x:b.x,high:b.high,at_:p&&[p.x,p.y],seed:this.score});
""","""         const p=along(b,(b.t-b.room.from)*b.room.info.fps);
         this.fx.push({type:'gold',at:this.real,x:b.x,high:b.high,at_:[p.x,p.y,p.r],turn:spin(b,this.t),seed:this.score});
""")
# ---- shaders
fix("""uniform sampler2D V;uniform highp sampler2D D;uniform vec4 uView;uniform vec4 uBox;uniform float uFrame;uniform vec3 uCam;
const vec2 FAR=vec2(240.,320.);const float LINE=303.;
""","""uniform sampler2D V;uniform highp sampler2D D;uniform vec4 uView;uniform vec4 uBox;uniform float uFrame;uniform vec3 uCam;uniform float uSeat;
""")
fix("for(int i=0;i<10;i++){","for(int i=0;i<11;i++){"); fix("if(b>.5){odd^=1;if(i<9)n+=1<<i;}","if(b>.5){odd^=1;if(i<10)n+=1<<i;}")
fix("vec3 film(vec2 p){                             // the owner's video, with what lies just above and below it","vec3 film(vec2 p){                             // the picture as approved, with what lies just above and below it")
cut("float changed(vec2 p){","float slide(vec2 p){","float changed(vec2 p){return tile(p,vec2(1704.,662.))*smoothstep(300.,306.,p.y);}   // what is he and his wave\n")
cut("float gold(vec3 c){return c.r-c.b;}","vec3 world(vec2 p){","")
fix("""out vec2 p;flat out vec4 a,b,e;flat out float near;uniform vec3 uFlow;
""","""out vec2 p;flat out vec4 a,b;flat out float near;uniform vec3 uFlow;
""")
fix("int f=code();a=texelFetch(D,ivec2(f,0),0);b=texelFetch(D,ivec2(f,1),0);e=texelFetch(D,ivec2(f,2),0);\n  near","int f=code();a=texelFetch(D,ivec2(f,0),0);b=texelFetch(D,ivec2(f,1),0);\n  near")
fix("in vec2 p;flat in vec4 a,b,e;flat in float near;out vec4 color;\nuniform vec2 uPast[14],uWake;uniform float uRest,uStep,uTilt,uMirror,uFade;","in vec2 p;flat in vec4 a,b;flat in float near;out vec4 color;\nuniform vec2 uPast[14],uWake;uniform float uRest,uStep,uTilt;")
fix("vec3 o=film(s),k=mix(o,under(s,o,0.),m),q=(o+.02)/(k+.02),dif=abs(o-k);","vec3 o=film(s),k=mix(o,clean(s),m),q=(o+.02)/(k+.02),dif=abs(o-k);")
fix("  // On a gold button and on light his foam lies on top. Added to the gold it would turn orange.\n","  // On gold water and on light his foam lies on top. Added to the gold it would turn orange.\n")
cut("  vec2 u=FAR+(p-FAR)/uCam.z,w=FAR+(u-FAR)/near;","  if(uRest>.999)","""  vec2 FAR=b.zw;float LINE=uSeat-FAR.y;            // where everything comes from in this picture, and how far below it he sits
  vec2 u=FAR+(p-FAR)/uCam.z,w=FAR+(u-FAR)/near;
  w.x+=uCam.x*min(max(u.y-FAR.y,.9*length(u-FAR))/LINE,1.75);
""")
fix("nobody steers: the owner's video, untouched","nobody steers: the picture as approved, untouched")
fix("u.x+=uCam.x*clamp((u.y-320.)/LINE,1.,1.75);","u.x+=uCam.x*clamp((u.y-FAR.y)/LINE,1.,1.75);")
cut("    float far=max(s.x-524.,-44.-s.x);","    float m=his(s),on=","""    // Beyond the edge of the picture the trail goes on along its own lines.
    float l=1.;
    if(s.x>524.)l=(524.-ap.x)/max(s.x-ap.x,1.);else if(s.x<-44.)l=(-44.-ap.x)/min(s.x-ap.x,-1.);
    if(s.y>1010.)l=min(l,(1010.-ap.y)/max(s.y-ap.y,1.));
    s=ap+(s-ap)*l;
""")
cut("    float m=his(s),on=","  if(uRest>0.)c=mix(c,film(w),uRest);","""    float m=changed(s),on=smoothstep(uWake.x,uWake.y,dot(s-seat,ax))*h.y*(1.-smoothstep(.004,.03,him(s)));
    if(m*on>.004){
      float gild=max(smoothstep(.12,.34,c.r-c.b),smoothstep(.45,.75,c.r));
      vec4 lay=foam(s,m,gild);
      vec2 r=u-seat-side*h.x;
      float close=1.-smoothstep(.9,1.25,length(vec2(dot(r,side)/140.,(dot(r,vec2(-side.y,side.x))+18.)/66.)));
      on*=max(slide(w),close);
      c=c*(1.-lay.a*on)+lay.rgb*on;
    }
  }
""")
fix("  r=FAR+(r-FAR)*uCam.z;\n","  r=b.zw+(r-b.zw)*uCam.z;\n")
cut("  if(m<.996){\n    float n=changed(p);","  vec3 q=(o+.02)/(w+.02);\n  // Right under him","  if(m<.996)w=mix(o,clean(p),changed(p));\n")
# ---- the sheet of small pictures
cut(" // Small pictures cut from the same video: gold button, foam, sparks."," for(let i=0;i<6;i++)BIT['crown'+i]",""" // Small pictures: the star coin while it turns (14 pictures), the sparkle, foam, sparks.
 const TURNS=14;
 const BIT={ // x,y,w,h in art/bits.webp
   glow:[512,0,128,128],shade:[768,0,256,128],drop:[640,64,64,64],lit:[1024,0,256,192],star:[1280,0,128,128],spark:[1416,136,112,112]};
 [[0,0],[128,0],[256,0],[384,0],[0,128],[128,128],[256,128],[384,128],[512,128],[640,128],[768,128],[896,128],[1280,128],[1408,0]].forEach(([x,y],i)=>{BIT['turn'+i]=[x+8,y+8,112,112]});
""")
# ---- the numbers of a room on the graphics chip
cut("       const data=this.texture(gl.NEAREST),n=f.info.frames,a=new Float32Array(n*12)","       return {film:f,video,data,got:false};","""       const data=this.texture(gl.NEAREST),n=f.info.frames,a=new Float32Array(n*8),p=f.info.pose;
       for(let i=0;i<n;i++){
         a.set([p.x[i]/10,p.y[i]/10,p.lean[i]/1000,p.w[i]*1e-6],i*4);
         a.set([p.ax[i]/1000,p.ay[i]/1000,p.ex[i]/10,p.ey[i]/10],(n+i)*4);
       }
       gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,n,2,0,gl.RGBA,gl.FLOAT,a);
""")
fix("return {x:at(p.x)/10,y:at(p.y)/10,lean:at(p.lean)/1000,ax:at(p.ax)/1000,ay:at(p.ay)/1000,run:p.w?at(p.w)*1e-6:RUN};","const ex=at(p.ex)/10,ey=at(p.ey)/10;\n     return {x:at(p.x)/10,y:at(p.y)/10,lean:at(p.lean)/1000,ax:at(p.ax)/1000,ay:at(p.ay)/1000,run:at(p.w)*1e-6,ex,ey,line:film.info.seat-ey};")
cut("   coin(x,y,r,turn,light,a,lean=0){","   // A film nobody sees yet","""   coin(x,y,r,turn,a){this.quad('turn'+(turn|0),x,y,r,r,0,1,1,1,a)}
""")
fix("const q=g.ago(i*r.step/24);","const q=g.ago(i*r.step/r.film.info.fps);")
fix("""gl.bindFramebuffer(gl.FRAMEBUFFER,sheet);this.quad('glow',0,0,9,9,0,1,1,1,1,1);this.quad('coin',0,0,9,9);this.flush(all.view);""","""gl.bindFramebuffer(gl.FRAMEBUFFER,sheet);this.quad('glow',0,0,9,9,0,1,1,1,1,1);this.quad('turn0',0,0,9,9);this.flush(all.view);""")
fix("gl.uniform3f(u.uCam,cam,0,zoom);gl.uniform1f(u.uRest,rest);","gl.uniform3f(u.uCam,cam,0,zoom);gl.uniform1f(u.uSeat,film.info.seat);gl.uniform1f(u.uRest,rest);")
fix("gl.uniform1f(this.world.u.uTilt,g.tilt);gl.uniform1f(this.world.u.uMirror,film.info.mirror||0);gl.uniform3fv(this.world.u.uFlow,flow);\n     const fade=film.info.fade;gl.uniform1f(this.world.u.uFade,fade?1-smooth(fade[0],fade[1],(g.t-film.from)*film.info.fps):0);\n","gl.uniform1f(this.world.u.uTilt,g.tilt);gl.uniform3fv(this.world.u.uFlow,flow);\n")
# ---- coins and what flies
cut("   place(b,t,cam){","   each(g,cam,front,fn){","""   place(b,t,cam){                   // a coin on its way along the river, as the file says
     const p=along(b,(t-b.room.from)*b.room.info.fps);
     if(p){p.x-=cam*min(p.k,1.75);if(b.high)p.y-=ABOVE*max(0,p.k-1)}
     return p;
   }
""")
cut("     this.each(g,cam,false,(q,b,i)=>{","     // In the air: a soft shade","     this.each(g,cam,false,(q,b)=>this.coin(q.x,q.y,q.r,spin(b,g.t),q.a));\n")
fix("o.lean,.0,.13,.27,smooth(1,30,g.jump)","o.lean,.07,.05,.20,smooth(1,30,g.jump)")
fix("if(e.type==='gold')this.burst(g,e,t,cam,false);","if(e.type==='gold')this.burst(g,e,t,cam,o,false);")
fix("this.drops(e,t,x,o.y+e.x*sy,kind,power,false);","this.drops(e,t,x,o.y+e.x*sy,kind,power,o,false);")
fix("   drop(x,y,vx,vy,t,size,a){","   drop(x,y,vx,vy,t,size,a,o){")
fix("const at=t=>{const k=1/max(.16,1-LINE_*6e-4*24*t*.36);return [FAR_X+(x+vx*t-FAR_X)*k,FAR_Y+(y+vy*t+430*t*t-FAR_Y)*k,k]};","const at=t=>{const k=1/max(.16,1-1.57*t);return [o.ex+(x+vx*t-o.ex)*k,o.ey+(y+vy*t+430*t*t-o.ey)*k,k]};")
fix("   drops(e,t,x,y,kind,power,front){","   drops(e,t,x,y,kind,power,o,front){")
fix("(1-smooth(.20,.40+.2*h,t))*smooth(0,.03,t)*.85*power);","(1-smooth(.20,.40+.2*h,t))*smooth(0,.03,t)*.85*power,o);")
cut("     this.each(g,cam,true,(q,b,i)=>{","     const now=g.real;","     this.each(g,cam,true,(q,b)=>this.coin(q.x,q.y,q.r,spin(b,g.t),1));      // solid until it has left the picture\n")
fix("SPLASH[e.type],e.type==='ring'?e.power:1,true);","SPLASH[e.type],e.type==='ring'?e.power:1,o,true);")
fix("(1-smooth(.16,.40+.2*h,t))*.75);","(1-smooth(.16,.40+.2*h,t))*.75,o);")
fix("}else if(e.type==='gold')this.burst(g,e,t,cam,true);","}else if(e.type==='gold')this.burst(g,e,t,cam,o,true);\n       else if(e.type==='magic')this.shower(e,t,x0,o.y);")
fix("""   // A taken button lights up and bursts into golden sparkles. Both are cut from the video, the light in the button and the sparkle,
   // and as in the video it happens behind him; only a few sparkles fly in front of him.
   burst(g,e,t,cam,front){""","""   // The ring of blue light sweeps over him: white, blue, gold and violet sparkles fly off, as approved.
   shower(e,t,x,y){
     const n=t*30;
     for(let i=0;i<95;i++){
       const r=j=>B.hash(i*61+j*7+e.seed*331),late=r(0)*4,life=12+18*r(1),a=n-late,u=a/life;
       if(a<0||u>=1)continue;
       const an=TAU*r(2),v=2.5+9.5*r(3),s=r(4),big=(s<.25?13:s<.55?19:s<.80?27:s<.95?39:55)*(1-.35*u)*.56,[R,G,L]=GLITTER[r(5)*4|0];
       const px=x+cos(an)*(40+60*r(6))+cos(an)*v*a,py=y-120+sin(an)*(50+70*r(7))+(sin(an)*v-2.2)*a+.14*a*a;
       this.quad('spark',px,py,big,big,0,R,G,L,min(1,a/2+.35)*(1-u)**.8*(.72+.28*sin(a*1.9+6*r(8))),1);
     }
   }
   // A taken coin lights up and bursts into golden sparkles behind him; only a few sparkles fly in front of him.
   burst(g,e,t,cam,o,front){""")
fix("const [bx,by]=e.at_?[e.at_[0]-cam,e.at_[1]]:[FAR_X-2+e.x-cam,FAR_Y+LINE_-(e.high||34)],r=e.big?e.at_[2]:31,flat=e.big?.74:1,n=e.big?72:26,k=1+1.6*t;","const bx=e.at_[0]-cam,by=e.at_[1],r=e.big?e.at_[2]:e.at_[2]*.62,flat=e.big?.74:1,n=e.big?72:26,k=1+1.6*t;")
fix("else{this.quad('coin',bx,by,r*k,r*k,0,1.25,1.25,1.25,lit);this.quad('glow',bx,by,r*1.7*k,r*1.7*k,0,1,.96,.66,lit)}","else{this.coin(bx,by,e.at_[2]*k,e.turn,lit);this.quad('glow',bx,by,r*1.7*k,r*1.7*k,0,1,.96,.66,lit)}")
fix("const px=FAR_X+(bx+cos(an)*d-FAR_X)*go,py=FAR_Y+(by+sin(an)*d*flat-FAR_Y)*go;","const px=o.ex+(bx+cos(an)*d-o.ex)*go,py=o.ey+(by+sin(an)*d*flat-o.ey)*go;")
cut(" // STEP: pictures between two of his last places."," // ---- score, clock, pause and the two hints"," "+"""// GLITTER: the four colours of the shower of sparkles. STEP: pictures between two of his last places when the water runs as fast as RUN.
 // ABOVE: how a coin in the air rises over the camera when he has passed under it. TOUCH: so near he takes it (then a coin never slides through him untaken). AWAY: seconds until a missed coin has surely left the picture. BURST: how long the sparkles of a taken one can be seen.
 const GLITTER=[[.47,.88,1],[.98,1,1],[1,.84,.47],[1,.67,.92]],ABOVE=430,AWAY=.9,TOUCH=84,BURST=.76,STEP=.32,RUN=6.0e-4,floor_=Math.floor;
 const spin=(b,t)=>(t*16.5+b.t*6.3)%TURNS;       // how far a coin has turned
 // A coin's way stands in the file: its first picture, then x*4, y*4, nearness*1000, lean*1000, half its size*10 per picture.
 function along(b,f){
   const [first,w]=b.way,n=w.length/5,q=f-.5-first;
   if(q<0)return null;
   if(q>n-1.001){                  // past the last picture in the file: straight on, past the camera
     const e=n*5-5,k1=w[e-3]/1000,k2=w[e+2]/1000,k=1/max(.12,1/k2-(1/k1-1/k2)*(q-n+1)),on=(j,m)=>(w[e+j]+(w[e+j]-w[e+j-5])*(k-k2)/(k2-k1))/m;
     return {x:on(0,4),y:on(1,4),k,r:on(4,10),a:1};
   }
   const i=(q|0)*5,k=q%1,at=(j,m)=>mix(w[i+j],w[i+j+5],k)/m;
   return {x:at(0,4),y:at(1,4),k:at(2,1000),r:at(4,10),a:smooth(0,14,q)};
 }

""")
open(p,"w").write(t); import re
for w in("FAR_X","FAR_Y","LINE_","his(","gold(","under(","uMirror","uFade","'coin'","'rim'","b.way?","24"): print(w,[l.strip()[:110] for l in t.split("\n") if w in l][:6])
