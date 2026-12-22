'use strict';
// SUDS: a wave of magic soap foam that is alive.
//
// He hides in the foam beside the water. The foam bubbles, two glowing eyes and a
// sly little smile look out, he slides in from the left or the right and blocks
// that side. Steer round him and he bursts into bubbles behind you.
//
// Where he may come, how far he reaches and which golden buttons lead round him
// stands in the room files ("foes", made by Studio/video-copy/suds/ways.py).
// How he behaves stands in TUNE. All of it follows the ride's own clock, so there
// is nothing to tidy up: a pause stops him, a new ride starts him afresh.
((B)=>{
 const {clamp,mix,smooth}=B,{min,max,abs,sin,cos,exp,floor}=Math;
 const TUNE={
   bubbling:.55,                     // seconds the foam only bubbles, before he looks out
   look:.35,                         // then he looks out, eyes first,
   slide:.50,                        // then he slides in. After that he does not move sideways any more
   least:2.2,                        // so many seconds of warning there always are, whatever else is set
   body:70,                          // half the width of the toy that counts (he looks wider: brushing past is fine)
   inset:16,over:30,                 // so far into the foam, from the side and from above, nothing happens yet
   depth:.04,                        // only this long, in seconds, they are really beside each other
   room:24,                          // so much further than needed he can always steer away
   apart:3,                          // seconds between two of his attacks, at least
   slow:.6,slowFor:.5,back:.3,       // bumped into him: the ride slows down to this, so long, and picks up again
   harder:8,sooner:.1,rides:3,       // from the second ride on he reaches a little further and comes a little sooner, a bit more each time
   gone:.62};                        // seconds his foam needs to burst
 // How high his solid foam stands, every 20 pixels from his nose on. Loose bubbles do not count.
 const HIGH=[106,119,130,146,162,167,166,154,138,138,136,151,153,142,169,185,183];
 const NOSE=33/1536,FOOT=.89;        // where in his picture his nose and the water line are
 const foam=d=>d<0?0:HIGH.reduce((h,v,i)=>i*20<=d?max(h,v):h,0);

 // ---- when and where he comes -------------------------------------------
 // On the first ride he comes as it stands in the file: first from the right, then in turn.
 // Later it is chosen here, before the ride starts, and never changes while he is there.
 function foes(g,film,dice=Math.random){
   const more=min(g.met||0,TUNE.rides)/TUNE.rides,list=[];let last=0,row=0;
   for(const e of film.list('foes',(e,r)=>({...e,t:r.from+e.t,start:e.t,room:r}))){
     let side=g.met?dice()<.5?-1:1:e.side;
     if(side===last&&row>1)side=-side;
     row=side===last?row+1:1;last=side;
     e.side=side;e.warn=max(TUNE.least,e.warn-TUNE.sooner*more);
     // There is always room to pass: what he may not take from the player he does not take.
     e.tip=max(e.tip-TUNE.harder*more,TUNE.body-TUNE.inset-B.REACH+TUNE.room);
     if(e.t-e.warn<1.5||list.length&&e.t-list[list.length-1].t<TUNE.apart)continue;
     Object.assign(e,{hit:false,burst:-1,told:0});
     for(const [t,x,left,right] of e.trail)      // golden buttons through the gap, on the side he does not take
       g.buttons.push({t:e.room.from+t,x:-side*x,high:0,room:e.room,way:(side>0?left:right)||null,far:e.room.info.far||1.65,taken:false,gone:false,trail:e});
     list.push(e);
   }
   g.buttons.sort((a,b)=>a.t-b.t);
   return list;
 }
 // How fast the ride goes: a bump holds him up for a moment.
 function pace(g){
   const s=g.real-g.struck;
   return s<TUNE.slowFor?TUNE.slow:s<TUNE.slowFor+TUNE.back?(1+TUNE.slow)/2:1;
 }
 function meet(g,old,t){
   for(const e of g.foes){
     if(t<e.t-e.warn||e.burst>=0)continue;
     const s=t-(e.t-e.warn),tell=[['bubbling',0],['surge',TUNE.bubbling+TUNE.look]];
     while(e.told<tell.length&&s>=tell[e.told][1]){if(t<e.t-.3)g.emit(tell[e.told][0],e.side);e.told++}
     if(abs(t-e.t)<=TUNE.depth&&!e.hit){
       const deep=e.side*g.x+TUNE.body-(e.tip+TUNE.inset);          // so far the toy is in his foam
       if(deep>0&&g.jump<foam(deep)-TUNE.over){
         e.hit=true;e.burst=g.struck=g.real;g.bump=e.side;g.emit('bump',e.side);
       }
     }
     if(e.burst<0&&t>e.t+TUNE.depth){e.burst=g.real;g.emit('pops',e.side)}
   }
 }
 // The toy is shaken when he bumps into the foam.
 const shake=g=>{const s=g.real-g.struck;return s<.9?-g.bump*.13*exp(-s*5.5)*sin(s*23+.5):0};
 const there=(e,g)=>g.t>e.t-e.warn&&(e.burst<0||g.real-e.burst<TUNE.gone+.5);
 const active=g=>g.foes.some(e=>there(e,g))||g.real-g.struck<1;

 // How far his nose is from the middle, s seconds after the first bubbles: hidden, then he looks out, then he slides in.
 function nose(e,edge,s){
   const hide=e.rim?edge+e.fade[1]+10:edge+110,peek=e.rim?edge-172:edge+45,a=TUNE.bubbling,b=a+TUNE.look;
   return mix(mix(hide,peek,smooth(a-.25,b-.02,s)),e.tip,smooth(0,1,(s-b)/TUNE.slide));
 }
 // Everything about him at this moment.
 function now(e,g){
   const [first,w]=e.way,m=6,n=w.length/m,q=(g.t-e.room.from)*e.room.info.fps-.5-first,s=g.t-(e.t-e.warn);
   if(q<0||s<0)return null;
   const i=min(q|0,n-2),f=min(q-i,1),at=(j,by)=>mix(w[i*m+j],w[i*m+m+j],f)/by,o={x:at(0,4),y:at(1,4),k:at(2,1000),lean:at(3,1000),edge:at(e.side>0?5:4,1),s};
   if(q>n-1){                        // beyond the last picture in the file: on past the camera
     const a=w.length-m,k1=w[a+2-m]/1000,k2=w[a+2]/1000,k=1/max(.12,1/k2-(1/k1-1/k2)*(q-n+1)),on=j=>(w[a+j]+(w[a+j]-w[a+j-m])*(k-k2)/(k2-k1))/4;
     Object.assign(o,{x:on(0),y:on(1),k});
   }
   const a=TUNE.bubbling,b=a+TUNE.look;
   o.tip=nose(e,o.edge,s);
   o.rise=mix(.35,1,smooth(a-.25,b+.2,s));
   o.rush=smooth(b,b+.12,s)*(1-smooth(b+TUNE.slide*.7,b+TUNE.slide+.25,s));           // how fast he slides, for the splashes
   o.eyes=smooth(a+.10,a+.26,s);o.grin=smooth(a+.30,a+.62,s);
   o.glow=smooth(a-.12,a+.12,s)*mix(1.2,.55,smooth(b,b+.9,s));
   const blink=(s-b-1.05)%1.9;o.blink=blink>0&&blink<.15?sin(blink/.15*Math.PI):0;
   o.pop=e.burst<0?0:clamp((g.real-e.burst)/TUNE.gone);o.since=e.burst<0?-1:g.real-e.burst;
   return o;
 }

 // ---- drawing -----------------------------------------------------------
 const FOAM_V=`#version 300 es
precision highp float;
uniform vec4 uView,uAt,uBox;uniform vec3 uSide;out vec2 q,p;
void main(){
  q=vec2(mix(uBox.x,uBox.z,float(gl_VertexID&1)),mix(uBox.y,uBox.w,float(gl_VertexID>>1)));   // from his nose, and up from the water
  vec2 r=vec2(uSide.x*(uSide.y+q.x),-q.y)*uAt.z;
  float c=cos(uAt.w),s=sin(uAt.w);
  p=uAt.xy+vec2(c*r.x-s*r.y,s*r.x+c*r.y);
  vec2 e=vec2(240.,320.),v=(e+(p-e)*uSide.z-uView.xy)/uView.zw;
  gl_Position=vec4(v.x*2.-1.,1.-v.y*2.,0.,1.);
}`;
 const FOAM_F=`#version 300 es
precision highp float;
in vec2 q,p;out vec4 color;
uniform sampler2D S;uniform float uTime,uWide;uniform vec4 uFace,uMove,uHoop;uniform vec3 uEdge,uAir;uniform vec4 uTint;uniform vec2 uFade;     // uEdge: where the bank begins, how high its rim is, and how far the camera has gone along
const vec2 NOSE=vec2(${NOSE.toFixed(5)},${FOOT.toFixed(3)});
vec4 body(vec2 u){return u.y<0.||u.y>.97?vec4(0.):texture(S,vec2(u.x,u.y*.5));}
float sq(float x){return x*x;}                                   // never pow(x,2.): many phones cannot do that with a negative x
float hash(vec2 v){vec3 a=fract(vec3(v.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
vec2 roll(vec2 u,float t){                       // waves that run through the foam towards his nose
  float up=clamp((NOSE.y-u.y)*1.5,0.,1.);
  return up*vec2(.0060*sin(u.y*9.-t*2.3+u.x*13.)+.0036*sin(t*3.1+u.x*27.),
                 .024*sin(u.x*20.+t*3.3)+.013*sin(u.x*41.+t*4.7+1.)+.006*sin(u.x*83.-t*6.1));
}
void main(){
  float t=uTime,H=uWide/3.,low=max(-q.y,0.);
  // The bank: its golden rim and the foam behind it stand in front of his tail, which is lost in that foam.
  float e=q.x-uEdge.x,bumps=sin(q.x*.083+.7)*9.+sin(q.x*.191)*5.;
  float cover=max(e<8.?uEdge.y*smoothstep(-95.,8.,e+sin(q.x*.14+t*1.3)*7.):uEdge.y-.6*(e-8.),smoothstep(10.,70.,e)*(uEdge.y+72.-.42*(e-68.)+bumps));   // he pours over the rim
  float bank=1.-smoothstep(uFade.x,uFade.y,e+sin(q.y*.10+t*.8)*9.+bumps);
  if(uEdge.y>0.)bank*=mix(1.,smoothstep(-5.,5.,q.y-cover),smoothstep(-100.,-80.,e));
  if(uEdge.y<=0.)bank*=smoothstep(.42,.72,uMove.x);               // nothing of him shows before he looks out
  if(bank<.003)discard;
  float keep=1.,rim=0.;
  if(uMove.y>0.){                                                 // he bursts: round holes that grow like popping bubbles, from the nose on
    for(int n=0;n<2;n++){
      float size=n==0?64.:34.;vec2 g=q/size+float(n)*17.3,c=floor(g),f=g-c;ivec2 d=ivec2(f.x<.5?-1:0,f.y<.5?-1:0);
      for(int i=0;i<2;i++)for(int j=0;j<2;j++){                   // only the four nearest ones can reach here
        vec2 b=c+vec2(d+ivec2(i,j));float h1=hash(b),h2=hash(b+71.7),h3=hash(b+13.1);
        float r=smoothstep(0.,.34,uMove.y-.50*h3-.12*clamp(q.x/420.,0.,1.))*(n==0?1.05:.8);
        float l=length(g-b-.5-.42*(vec2(h1,h2)-.5));
        keep*=smoothstep(r-.05,r+.02,l+.001);if(r>0.&&r<.99)rim=max(rim,exp(-sq((l-r)/.07)));
      }
    }
    keep*=1.-smoothstep(.26,.62,uMove.y);
    if(keep<.004)discard;
  }
  float hang=uEdge.y>0.?0.:.5*max(e+26.,0.)*max(e+26.,0.)/(max(e+26.,0.)+60.),qy=q.y+hang;low=max(-qy,0.);   // no rim: he has climbed over the edge, his tail hangs down behind it
  vec2 u=vec2(q.x/uWide,-qy/(H*uMove.w))+NOSE;
  u.y-=(1.-uMove.x)*.55*step(0.,qy);                             // still half under water
  vec2 mid=vec2(.137,.655),d=(u-mid)/vec2(.115,.24);
  float face=1.-smoothstep(.62,1.25,length(d));                   // his face moves as one piece
  vec2 w=mix(roll(u,t),roll(mid,t),face),a=u+w;
  vec4 s=vec4(0.);
  if(qy>-14.){
    s=body(a);
    // The foam inside turns over slowly: two copies of it, each fades in while the other one jumps back.
    float up=clamp((NOSE.y-a.y)*1.5,0.,1.),f1=fract(t*.30),f2=fract(f1+.5),k=abs(2.*f1-1.);
    vec2 go=vec2(-.016*(up-.30),.011*sin(a.x*25.+1.)*up)*(1.-face);
    vec4 c1=body(a+go*(2.*f1-1.)),c2=body(a+go*(2.*f2-1.));
    vec4 c=c1*(1.-k)+c2*k;vec3 o=c.rgb/max(c.a,.02);
    o=mix(o,s.rgb/max(s.a,.02),1.-smoothstep(.35,.75,c.a));
    // Rainbow light that wanders over the pearls.
    float lum=dot(o,vec3(.3,.59,.11));
    vec3 bow=.5+.5*cos(6.2832*(vec3(0.,.33,.67)+a.x*2.6-a.y*1.7+lum*.9-t*.21));
    o=o*(1.+.10*(bow-.5))+bow*.055*smoothstep(.74,.98,lum);
    o+=pow(max(0.,sin(a.x*190.+t*2.)*sin(a.y*150.-t*1.6)),14.)*.30*smoothstep(.72,.9,lum);
    // His face: eyes that open, a smile that grows from its middle.
    vec2 z=(a-vec2(.050645,.455801))/vec2(.182320,.367403);       // his face's place in the picture, 0..1
    float line=.68,open=uFace.x*(1.-.94*uFace.w),ink=0.;
    if(z.x>0.&&z.x<1.&&z.y>0.&&z.y<1.){
      vec4 e=vec4(0.);
      if(z.y<line&&uFace.x>.01){float y=.50+(z.y-.50)/max(open,.08);if(y>0.&&y<line)e=texture(S,vec2(8.+z.x*280.,524.+y*188.)/vec2(1536.,1024.))*smoothstep(.0,.25,uFace.x);}
      else if(z.y>=line)e=texture(S,vec2(8.+z.x*280.,524.+z.y*188.)/vec2(1536.,1024.))*(1.-smoothstep(uFace.z*.24-.03,uFace.z*.24+.01,abs(z.x-.488)));
      o=o*(1.-e.a)+e.rgb;ink=e.a*(1.-smoothstep(.25,.75,dot(e.rgb,vec3(.4,.4,.2))/max(e.a,.01)));
    }
    vec2 e1=(a-vec2(.0990,.6445))*vec2(3.,1.),e2=(a-vec2(.1719,.6348))*vec2(3.,1.);
    float g=exp(-dot(e1,e1)*420.)+exp(-dot(e2,e2)*420.),h=exp(-dot(e1,e1)*60.)+exp(-dot(e2,e2)*60.);
    float beat=.86+.14*sin(t*7.);
    o+=uFace.y*beat*(vec3(1.,.30,.62)*g*mix(.62,.30,ink)+vec3(.55,.10,.80)*g*ink*.35);                                  // the light in his eyes
    o=mix(o,o*vec3(.98,.70,1.)+vec3(.10,.0,.10),clamp(uFace.y*beat*h*.42*(1.-ink),0.,.6));                              // and what falls from it on the foam around
    o=mix(o,uAir,uTint.w);o*=uTint.rgb;
    o*=mix(.80,1.,smoothstep(-4.,26.,qy));                       // a little darker where he sits in the water
    s=vec4(o,1.)*s.a*mix(smoothstep(-5.,-1.,qy+3.*sin(q.x*.12+t*5.)),1.,smoothstep(.9,1.,uMove.x));
  }
  float solid=s.a;
  if(qy<2.){                                                      // on the water: his mirror image, the rings he makes, white foam at his foot
    vec2 m=vec2(u.x+.0045*sin(low*.34+t*5.)+.002*sin(q.x*.21-t*7.),NOSE.y-low*1.5/H-(1.-uMove.x)*.55);
    vec4 r=body(m+roll(m,t));
    float away=exp(-low/34.);
    vec4 water=vec4(r.rgb*uTint.rgb*vec3(.74,.86,1.),r.a)*.42*away;
    float x=max(-q.x-4.,0.)+max(q.x-uWide*.9,0.),l=length(vec2(x,low*2.6));
    float ring=smoothstep(.35,1.,sin(l*.155-t*7.5+.8*sin(q.x*.045)))*exp(-l/(30.+40.*uMove.z))*(.10+.45*uMove.z)*(.6+.4*sin(q.x*.13+t*2.));
    water=water*(1.-ring*.8)+vec4(.86,.96,1.,1.)*ring*.8;
    float lace=exp(-sq((low-3.)/5.5))*(.55+.45*sin(q.x*.19+t*3.)*sin(q.x*.071-t*2.))*smoothstep(-14.,4.,q.x);
    water=water*(1.-lace*.45)+vec4(.95,.96,1.,1.)*lace*.45;
    if(uEdge.y<=0.)water*=1.-smoothstep(-30.,20.,e);             // no water beyond the edge
    s+=water*(1.-s.a)*(1.-smoothstep(-1.,2.,qy));
  }
  s.rgb+=rim*s.a*.22;s*=keep;
  s*=bank;
  if(uHoop.w>0.){float l=length(p+vec2(uEdge.z*min(max(p.y-320.,.9*length(p-vec2(240.,320.)))/303.,1.75),0.)-uHoop.xy);s*=1.-(uHoop.z>0.?.62:1.)*smoothstep(uHoop.z-5.,uHoop.z+5.,l)*(1.-smoothstep(uHoop.w-12.,uHoop.w+4.,l));}   // what is nearer stands in front of him: a ring of light (he shines through), or a big button
  color=s;
}`;

 // Pieces of him in art/suds.webp: x,y,w,h
 const PIECES={};
 for(let i=0;i<4;i++){PIECES['bub'+i]=[304+136*i,524,128,128];PIECES['puff'+i]=[848+136*i,524,128,128]}
 PIECES.pop=[1392,524,128,128];
 // The light of the two rooms: first tunnel, then washing machine. Tint, and what lies in the air between.
 const LIGHT=[{tint:[1.02,.965,.985],air:[.80,.62,.86]},{tint:[.93,.985,1.03],air:[.52,.76,.92]}];

 class SudsPaint{
   constructor(paint,image){
     const gl=paint.gl;this.paint=paint;
     this.wave=paint.program(FOAM_V,FOAM_F);
     this.sheet=paint.texture(gl.LINEAR);
     gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
     gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);
     gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
     gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
   }
   // Is he to be seen in this room now? His place on the glass, with the camera.
   find(g,film,cam){
     for(const e of g.foes||[])if(e.room===film&&there(e,g)){
       const o=now(e,g);if(!o||o.k>=6)continue;
       o.x-=cam*min(o.k,1.75);o.e=e;o.cam=cam;return o;
     }
     return null;
   }
   // One piece of him or his foam: a from the middle of the water to his side, b up from the water, both as beside the toy.
   put(o,name,a,b,r,turn,v,light=1){
     const c=cos(o.lean),s=sin(o.lean),x=o.e.side*a*o.k,y=-b*o.k;
     this.paint.quad(name,o.x+c*x-s*y,o.y+s*x+c*y,r*o.k,r*o.k,turn,light,light,light,v);
   }
   flush(view){
     const gl=this.paint.gl;gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,this.sheet);this.paint.flush(view,4);
   }
   draw(g,o,view,zoom){
     this.light(o);this.paint.flush(view);
     this.behind(g,o);this.flush(view);this.foam(g,o,view,zoom);this.before(g,o);this.flush(view);
   }
   foam(g,o,view,zoom){
     if(o.pop>=.62)return;
     const gl=this.paint.gl,{p,u}=this.wave,e=o.e,light=LIGHT[g.film.films.indexOf(e.room)]||LIGHT[0],far=clamp((.62-o.k)*.24,0,.08);
     const end=min(e.wide,o.edge+e.fade[1]+30-o.tip);
     if(end<-55)return;
     const f=(g.t-e.room.from)*e.room.info.fps|0,h=e.hoops.find(h=>h[0]===f)||[0,0,0,0,0];
     gl.useProgram(p);gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,this.sheet);
     gl.uniform1i(u.S,4);gl.uniform4fv(u.uView,view);gl.uniform4f(u.uAt,o.x,o.y,o.k,o.lean);
     gl.uniform4f(u.uBox,-64,e.rim?-84:-84-.5*max(0,end-(o.edge-o.tip)),end,e.wide/3);gl.uniform3f(u.uSide,e.side,o.tip,zoom);
     gl.uniform1f(u.uTime,g.real+e.start*3);gl.uniform1f(u.uWide,e.wide);
     gl.uniform4f(u.uFace,o.eyes,o.glow*(1-o.blink),o.grin,o.blink);
     gl.uniform4f(u.uMove,o.rise,o.pop,max(o.rush,.16),1+.022*sin(g.real*2.6)+.10*o.rush+.10*sin(min(o.pop*5,1)*Math.PI));
     gl.uniform3f(u.uEdge,o.edge-o.tip,e.rim,o.cam);gl.uniform2fv(u.uFade,e.fade);gl.uniform3fv(u.uAir,light.air);gl.uniform4f(u.uTint,...light.tint,far);
     gl.uniform4f(u.uHoop,h[1],h[2],h[3],h[4]);
     gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
     gl.bindVertexArray(this.paint.empty);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
   }
   // The foam lights up from inside, pink and violet, before he looks out of it.
   light(o){
     const s=o.s,v=smooth(0,.22,s)*(1-smooth(1.0,1.6,s))*(.72+.28*sin(s*11-1));if(o.since>=0||v<.01)return;
     const a=o.e.rim?min(o.edge+10,max(o.tip+80,o.edge-110)):o.edge+120,c=cos(o.lean),q=sin(o.lean),x=o.e.side*a*o.k,y=-54*o.k,big=Math.pow(min(o.k,1),-.35);
     for(const [r,l] of [[270,.80],[130,.75]])this.paint.quad('glow',o.x+c*x-q*y,o.y+q*x+c*y,r*big*o.k,r*big*.8*o.k,o.lean,1,.34,.80,v*l,1);
   }
   // The foam at the edge boils, and bubbles rise: that is the warning.
   behind(g,o){
     const e=o.e,s=o.s;if(o.since>=0)return;
     const edge=e.rim?o.edge+18:o.edge+130,big=Math.pow(min(o.k,1),-.5),boil=smooth(0,.18,s)*(1-smooth(TUNE.bubbling+TUNE.look,TUNE.bubbling+TUNE.look+.45,s));
     if(boil>.01)for(let i=0;i<9;i++){
       const h=B.hash(i*17+3),h2=B.hash(i*5+11),b=.5+.5*sin(s*(9+5*h)+i*2.1),r=(15+16*h2)*mix(.55,1.1,b)*boil*big;
       this.put(o,'puff'+i%4,edge-60+120*h,e.rim*.8+r*.5+16*b,r,i+s*.6,boil*.95);
     }
     this.rising(g,o,edge,big,false);
   }
   before(g,o){
     if(o.since>=0){this.burst(g,o);return}
     this.rising(g,o,o.e.rim?o.edge+18:o.edge+130,Math.pow(min(o.k,1),-.5),true);
     if(o.rush>.02)for(let i=0;i<12;i++){              // water and foam he pushes along with his nose
       const h=B.hash(i*23+7),h2=B.hash(i*41+2),c=(g.real*2.1+h*3)%1,r=mix(5,13,h2)*(1-.4*c);
       this.put(o,i%3?'bub'+i%4:'puff'+i%4,o.tip-8-c*mix(20,64,h),6+sin(c*Math.PI)*mix(14,58,h2),r,i,o.rush*smooth(0,.12,c)*(1-smooth(.6,1,c)));
     }
   }
   rising(g,o,edge,big,front){
     const n=18,quiet=mix(1,.42,smooth(1.1,1.7,o.s));
     for(let i=front?1:0;i<n;i+=2){
       const h=B.hash(i*31+9),h2=B.hash(i*13+4),h3=B.hash(i*7+21),life=.95+.6*h,c=(o.s-i*.05)/life;
       if(c<0)continue;
       const k=c%1,round=floor(c),born=i*.05+round*life,a=B.hash(i*3+round*19),early=born<1,face=nose(o.e,o.edge,max(born,.9))+34;
       const from=early?edge+(a-.5)*150:mix(face+20,face+240,a),r=mix(8,26,h2*h2)*mix(.6,1,smooth(0,.25,k))*big*(early?1.15:1);
       const x=max(from,front?face+165:-999)+9*sin(k*9+i)*k,b=(early?o.e.rim+6:30)+k*mix(80,190,h3)*big,v=smooth(0,.10,k)*(1-smooth(.90,.93,k))*(round&&i%3?quiet:1);
       this.put(o,'bub'+i%4,x,b,r,.4*sin(k*5+i),v*.95);
       if(k>.90)this.put(o,'pop',x,b,r*mix(1,1.9,(k-.9)*10),i,1-(k-.9)*10);
     }
   }
   // He bursts: soap bubbles fly up all around and pop one after the other, bits of foam fall back into the water.
   // They float beside the toy for a moment longer than the wave itself.
   burst(g,o){
     const s=o.since,wide=min(o.edge+60-o.tip,430),k=1+(max(o.k,.9)-1)*.35,n=k/o.k;
     o={...o,x:240+(o.x-240)*n,y:320+(o.y-320)*n,k};
     for(let i=0;i<64;i++){
       const h=B.hash(i*11+5),h2=B.hash(i*37+1),h3=B.hash(i*53+8),h4=B.hash(i*71+13),born=.20*h2+.08*h,t=s-born;
       if(t<0)continue;
       const puff=i%4===0,end=puff?.34+.2*h3:.20+.62*h3;
       const a=o.tip+10+wide*h2+(h4-.55)*230*(1-exp(-t*3)),b=24+130*h3+(130+240*h4)*(1-exp(-t*2.6))*(puff?.5:1)-(puff?300:50)*t*t;
       const r=(puff?mix(16,40,h):mix(8,38,h*h))*mix(.5,1,smooth(0,.10,t));
       if(t<end)this.put(o,(puff?'puff':'bub')+(i>>2)%4,a,b,r*(puff?1-.5*t/end:1),i+t*(h-.5)*3,puff?1-smooth(.3,1,t/end):1);
       else if(!puff&&t<end+.12)this.put(o,'pop',a,b,r*mix(1.05,1.9,(t-end)/.12),i,1-(t-end)/.12);
     }
   }
   // Bumped into him: some foam stays on the toy for a moment and slides off.
   splat(g,x,y){
     const s=g.real-g.struck;if(s>.95||s<0)return;
     for(let i=0;i<11;i++){
       const h=B.hash(i*19+2),h2=B.hash(i*43+6),h3=B.hash(i*61+3),side=g.bump*(i%4?1:-.6),v=1-smooth(.35+.5*h,.55+.4*h,s);
       const px=x+side*(20+66*h)*mix(.7,1,smooth(0,.1,s)),py=y-24-150*h2+70*s*s*(.5+h3),r=mix(7,24,h3)*mix(.4,1,smooth(0,.07,s));
       this.paint.quad((i%3?'puff':'bub')+i%4,px,py,r,r,i,1,1,1,v*.97);
     }
   }
   // Uses his way of painting once before the game starts (see FilmPaint.warm).
   warm(g,view){
     const e=g.foes?.[0];if(!e)return;
     this.draw(g,{e,x:240,y:400,k:.3,lean:0,s:1,tip:e.tip,edge:460,rise:1,rush:.5,eyes:1,grin:1,glow:1,blink:0,pop:.4,since:-1,cam:0},view,1);
   }
 }
 Object.assign(B,{SudsPaint,sudsPieces:PIECES,suds:{TUNE,foes,pace,meet,shake,active,now,there,foam}});
})(typeof BW==='undefined'?require('./base.js'):BW);
