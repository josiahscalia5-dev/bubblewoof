'use strict';
// A room made from one of the owner's videos.
//
// One room = one video file (art/tunnel.mp4, art/tube.mp4). The file holds the video itself
// and, beside it in the same picture, him cut out and the water without him,
// so the layers can never drift apart. Its numbers (where he sits, how he
// leans, when things happen) travel inside the file too. Nothing in this
// program knows which video it is playing: put in another file and it plays.
// The rooms follow each other without a gap: see Journey.
((B)=>{
 const {clamp,mix,smooth,TAU,PI}=B;
 const {min,max,abs,sin,cos,exp,round,ceil,hypot,sqrt}=Math;
 const W=480,H=848;                  // the owner's video, in its own pixels
 const PW=1920,PH=1088;              // the room file's picture
 const REACH=80;                     // how far he can steer to each side
 const LEAP=.60,HIGH=112;            // a jump: seconds, and pixels at its top
 const FOLLOW=.34;                   // how much the camera goes along with him
 const OUTRO=.42;                    // golden light after the last picture
 const SMALL=1,GIANT=10;             // what a gold button is worth
 const lift=t=>t<=0||t>=LEAP?0:HIGH*4*(t/LEAP)*(1-t/LEAP);

 // ---- setting a film off in time ----------------------------------------
 // A phone's loudspeaker is late, often 0.2 s and more, and a film with sound
 // waits for it: its first picture stands until its sound is heard. So the next
 // film is set off that much earlier, and takes over when its picture moves.
 // It must never begin silent and get its sound later: then it waits on the way.
 const HUSH=.001;                    // as good as silent, but the loudspeaker is on
 const waits={on:[.22],off:[.04]};   // how long the last three films took on this phone, with and without sound
 const early=sound=>{const a=waits[sound?'on':'off'];return a.slice().sort((x,y)=>x-y)[a.length-1>>1]||.2};
 function setOff(v,sound){
   v.muted=!sound;v.seen=-1;v.start={at:performance.now(),from:v.currentTime,new:true};
   return v.play();
 }
 // It moves when its third picture is there: the second one may come long before the sound.
 function moves(v){
   const s=v.start,on=v.seen>s?.from+.07;
   if(!s||!on&&v.currentTime<s.from+(v.requestVideoFrameCallback?.16:.07))return false;
   if(s.new&&s.from<.05){            // remember how long it took, for the next time
     const a=waits[v.muted?'off':'on'],t=on?(v.due-s.at)/1000-(v.seen-s.from):(performance.now()-s.at)/1000-(v.currentTime-s.from);
     a.push(clamp(t,0,.6));if(a.length>3)a.shift();
     B.keep?.('waits',JSON.stringify(waits));
   }
   s.new=false;
   return true;
 }
 // Which picture stands there now, and since when. Not every phone tells.
 function watch(v,tell=()=>{}){
   if(!v.requestVideoFrameCallback)return;
   const next=(now,m)=>{v.seen=m.mediaTime;v.due=m.expectedDisplayTime||now;tell();v.requestVideoFrameCallback(next)};
   v.requestVideoFrameCallback(next);
 }

 // ---- the file ----------------------------------------------------------
 async function numbers(url){
   const r=await fetch(url,{headers:{Range:'bytes=0-524287'}});
   if(!r.ok&&r.status!==0)throw new Error('The room video is missing.');
   // They stand near the front of the file, so the rest need not be read.
   const read=new TextDecoder('latin1'),from=r.body?.getReader();
   let text='',b=-1;
   if(from){
     while(b<0&&text.length<3e6){
       const {done,value}=await from.read();
       if(done)break;
       text+=read.decode(value,{stream:true});b=text.indexOf('}BWROOM');
     }
     from.cancel().catch(()=>{});
   }else{text=read.decode(await r.arrayBuffer());b=text.indexOf('}BWROOM')}
   const a=text.indexOf('BWROOM{');
   if(a<0||b<a)throw new Error('This video has not been prepared as a room yet.');
   return JSON.parse(text.slice(a+6,b+1));
 }
 class Film{
   constructor(video,url){
     this.v=video;this.url=url;this.info=null;this.fresh=false;this.shown=-1;
     this.heard=0;this.winding=0;
     this.held=null;                   // closed at this second, its last picture still stands
     this.still=false;                 // the picture it shows now stays, though the file runs on
     this.from=0;                      // when this room begins, in seconds of the whole ride
     video.playsInline=true;video.loop=false;video.preload='auto';
     video.addEventListener('seeked',()=>{this.winding=0;this.fresh=true});
     watch(video,()=>{this.fresh=true;this.heard=performance.now()});
   }
   async read(){this.info=await numbers(this.url)}
   async open(){
     const v=this.v;
     if(!v.src)v.src=this.url;
     if(v.readyState<2||v.error)await new Promise((ok,no)=>{
       // A slow phone may need a while for the first picture.
       const late=setTimeout(()=>no(new Error('The room video did not open.')),90000);
       const done=()=>{if(v.readyState>=2){clearTimeout(late);ok()}};
       v.addEventListener('loadeddata',done);v.addEventListener('canplay',done);
       v.addEventListener('error',()=>{clearTimeout(late);no(new Error('This phone could not open the room video.'))});
       v.load();
     });
     this.fresh=true;return this;
   }
   close(at=null){                   // a phone can only hold a few videos open
     const v=this.v;v.pause();v.playbackRate=1;this.winding=0;this.held=at;this.still=false;
     if(v.src){v.removeAttribute('src');v.load()}
   }
   // While it winds back, the picture still belongs to the last ride.
   get ready(){
     if(this.winding&&performance.now()-this.winding>1500)this.winding=0;
     return !this.winding&&this.v.readyState>=2;
   }
   get time(){return this.held??(this.winding?0:this.v.currentTime)}
   get stopped(){return this.v.paused&&!this.v.ended}
   get frames(){return this.info.next||this.info.frames}      // pictures until the next room takes over
   rewind(){
     const v=this.v;v.pause();v.volume=v.playbackRate=1;this.held=null;this.still=false;
     if(!v.src||v.error)this.open().catch(()=>{});         // it had made room for the next one, or the phone had taken it away
     else if(v.currentTime>0||v.ended){this.winding=performance.now();v.currentTime=0}
     this.fresh=true;
   }
   get moves(){return moves(this.v)}
   play(sound){
     const v=this.v;
     // Only a phone that forbids sound gets it without sound. One that was stopped meanwhile stays stopped.
     return setOff(v,sound).catch(e=>{if(e.name!=='NotAllowedError')return;v.muted=true;return v.play().catch(()=>{})});
   }
   pause(){this.v.pause()}
   mute(off){this.v.muted=off}
   changed(){
     if(!this.ready||this.still)return false;
     // Some phones do not announce every new picture, so look at the time too.
     if(performance.now()-this.heard>90&&abs(this.v.currentTime-this.shown)>.02)this.fresh=true;
     return this.fresh;
   }
   upload(gl){
     gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,this.v);
     this.fresh=false;this.shown=this.v.currentTime;
   }
 }

 // ---- one room after the other ------------------------------------------
 // The end of a room's video and the start of the next one show the same
 // place. The next video is set off before that place is reached, as early as
 // this phone needs; as soon as it moves, it is laid over within a few pictures.
 const OVER=5/24;                    // seconds until only the new room is seen
 const PAST=.11;                     // so far a film runs on past the door if the next one does not move yet
 class Journey{
   constructor(films){this.films=films;this.reset()}
   async load(){
     await Promise.all([...this.films.map(f=>f.read()),this.films[0].open()]);
     let t=0;for(const f of this.films){f.from=t;t+=f.frames/f.info.fps}
     this.length=t;this.limit=this.films.reduce((n,f)=>n+f.info.limit,0);
     return this;
   }
   reset(){this.at=0;this.over=this.fade=1;this.late=0;this.called=this.woken=this.failed=false}
   get now(){return this.films[this.at]}
   get past(){return this.over<1?this.films[this.at-1]:null}
   get time(){                       // the clock waits at the door until the next room moves
     const f=this.now,next=this.films[this.at+1],t=f.from+f.time;
     return next?min(t,next.from+PAST):t;
   }
   get ready(){return this.now.ready}
   get stopped(){return this.now.stopped}
   room(t){let i=this.films.length-1;while(i>0&&t<this.films[i].from)i--;return this.films[i]}
   // All that happens in the rooms, on the clock of the whole ride.
   list(name,make){
     return this.films.flatMap(f=>(f.info[name]||[]).map(q=>make(q,f)).filter(q=>q.t<f.from+f.frames/f.info.fps+.001));
   }
   rewind(){this.reset();this.films.forEach((f,i)=>i?f.close():f.rewind())}
   play(sound){
     this.sound=sound;
     if(this.past)this.past.play(sound);else if(this.called)this.films[this.at+1].play(sound);
     return this.now.play(sound);
   }
   pause(){for(const f of this.films)f.pause()}
   mute(off){this.sound=!off;for(const f of this.films)f.mute(off)}
   rate(n){const v=this.now.v;if(v.playbackRate!==n)v.playbackRate=n}      // a bump holds the ride up for a moment (suds.js)
   wake(next){
     this.woken=true;this.failed=false;next.v.volume=HUSH;
     next.open().catch(()=>{next.close();this.failed=true});
   }
   // One room goes and the next one comes: in step with the new film, however busy the phone
   // is. The last pictures of the old file are not finished, so it stops four after the door.
   cross(dt){
     const f=this.now,old=this.films[this.at-1];
     this.over=clamp(max(this.over+dt/OVER,(f.time-.06)/OVER));
     old.still=old.still||old.time>(old.frames+4)/old.info.fps;
     if(this.fade<1)this.swap(dt,old,f);
     if(this.over>=1)old.pause();
   }
   // The sound changes over as soon as the next film is set off: it is heard as late as the picture comes.
   swap(dt,old,f){
     this.fade=min(1,this.fade+dt/OVER);
     const k=smooth(0,1,this.fade);f.v.volume=max(HUSH,k);old.v.volume=max(HUSH,1-k);
   }
   step(dt){
     if(this.over<1)this.cross(dt);
     const f=this.now,next=this.films[this.at+1];
     if(!next)return;
     const left=next.from-(f.from+f.time);
     if(!this.woken&&f.time>1.5)this.wake(next);       // while this room plays, let the phone open the next one
     // A weak phone cannot hold two big films open. Then this one makes room at its
     // end: its last picture stays until the next room moves.
     this.late=left>.05||this.called||next.ready?0:this.late+dt;
     if(this.late>(this.failed?0:1)&&(f.held===null||this.failed)){
       if(f.held===null)f.close(f.time);
       next.close();this.wake(next);
     }
     if(this.called&&this.fade<1)this.swap(dt,f,next);
     if(!this.called&&left<early(this.sound)&&next.ready){this.called=true;this.fade=0;next.v.volume=HUSH;next.play(this.sound)}
     if(this.called&&next.moves){this.at++;this.over=0;this.called=this.woken=false;this.cross(0);return}
     if(this.called&&next.stopped&&left<-.25)next.play(this.sound);
     f.still=left<-PAST;               // it does not move yet: the picture at the door stays
   }
 }

 // ---- the ride ----------------------------------------------------------
 // The video sets the pace. The game's clock follows it, and waits if it
 // ever has to wait. Steering and jumping run on the display's own time.
 class FilmRide{
   constructor(emit,film){this.film=film;this.emit=emit||(()=>{});this.met=0;this.reset()}
   reset(){
     const f=this.film;
     this.t=0;this.limit=f.limit;this.time=f.limit;this.status='riding';this.real=0;
     this.x=this.target=this.vx=this.lean=this.tilt=this.jump=0;this.air=-1;this.jumpBuffer=0;
     this.lastLaunch=this.lastLand=this.lastButton=-10;this.squash=0;
     this.score=this.combo=0;this.perfect=0;this.orbit=0;this.steered=this.leapt=0;
     this.past=[{t:0,x:0,on:1}];this.fx=[];this.spray=0;
     // giants: the video's own big buttons, [picture, worth, x, y, half width]. With a place they are a line on the water.
     // Half width 0: the video shows its burst by itself, also when he steers.
     this.giants=f.list('giants',(g,r)=>{const [n,worth,x,y,half]=[g].flat();return {t:r.from+n/r.info.fps,worth:worth||GIANT,at:y?[x,y,half===undefined?84:half]:null,taken:false}});
     this.rings=f.list('rings',(q,r)=>{const [n,power]=[q].flat();return {t:r.from+n/r.info.fps,power:power||0,taken:false}});
     this.buttons=f.list('buttons',([t,x,high,way],r)=>({t:r.from+t,x,high:high||0,room:r,way:way||null,far:r.info.far||1.65,taken:false,gone:false}));
     this.end=f.length;
     if(this.foes?.some(e=>e.burst>=0))this.met++;         // so many rides Suds has been met on
     this.struck=-10;this.bump=this.lost=0;this.foes=B.suds.foes(this,f);
   }
   steer(d){
     if(this.status!=='riding')return;
     this.target=clamp(this.target+d*REACH/1.72,-REACH,REACH);this.steered+=abs(d);
   }
   leap(){
     if(this.status!=='riding'||this.t>this.end-.1)return;
     if(this.air>=0){if(this.air>LEAP-.17)this.jumpBuffer=.18;return}
     this.air=0;this.lastLaunch=this.real;this.leapt++;
     this.fx.push({type:'launch',at:this.real,x:this.x,seed:this.leapt});
     this.emit('jump');
   }
   step(dt){
     if(this.status!=='riding'||!Number.isFinite(dt)||dt<=0)return;
     const old=this.t,film=min(this.film.time,this.end),rate=B.suds.pace(this);
     let t=old+dt*rate;
     this.film.rate(rate);this.lost+=dt*(1-rate);
     if(film<this.end-.06){
       const off=film-t;
       if(off>.12)t=film;                    // the phone was busy: go on where the video is
       else if(off<-.12||film<=0)t=old;      // the video is not ready yet: wait for it
       else t+=off*min(1,dt*7);
     }
     this.t=t=max(old,t);
     this.time=max(0,this.limit-t-this.lost);
     const n=max(1,ceil(dt*120-1e-7));
     for(let i=0;i<n;i++)this.move(dt/n);
     this.meet(old,t);
     if(t>=this.end+OUTRO){this.status='home';this.emit('home')}
     else if(this.time<=0){this.status='late';this.emit('late')}
   }
   move(dt){
     this.real+=dt;
     const x0=this.x,ease=1-exp(-dt*15);
     if(this.t>this.end-.25)this.target*=exp(-dt*6);
     this.x+=clamp((this.target-this.x)*ease,-dt*470,dt*470);
     this.vx=mix(this.vx,(this.x-x0)/dt,1-exp(-dt*14));
     this.lean=mix(this.lean,clamp(this.vx*.00052,-.15,.15),1-exp(-dt*12));this.tilt=this.lean+B.suds.shake(this);
     if(this.air>=0){
       this.air+=dt;this.jump=lift(this.air);
       if(this.air>=LEAP){
         this.air=-1;this.jump=0;this.lastLand=this.real;
         this.fx.push({type:'land',at:this.real,x:this.x,seed:this.leapt});
         this.emit('splash');
         if(this.jumpBuffer>0)this.leap();
       }
     }
     this.jumpBuffer=max(0,this.jumpBuffer-dt);
     const since=this.real-this.lastLand;
     this.squash=since<.34?exp(-since*13)*cos(since*22)*.075:0;
     const a=this.past;a.push({t:this.real,x:this.x,on:this.air>=0?0:1});
     while(a.length>2&&a[1].t<this.real-.75)a.shift();
     // Water thrown up by a quick swerve.
     if(this.air<0&&abs(this.vx)>150){
       this.spray+=dt*abs(this.vx)*.20;
       while(this.spray>1){this.spray--;this.fx.push({type:'drop',at:this.real,x:this.x,side:this.vx>0?-1:1,seed:this.real*997%1})}
     }
     while(this.fx.length&&this.real-this.fx[0].at>1.3)this.fx.shift();
   }
   ago(s){                          // where he was, and whether he touched the water
     const a=this.past,t=this.real-s;let i=a.length-1;
     while(i>0&&a[i-1].t>t)i--;
     if(i===0)return a[0];
     const p=a[i-1],q=a[i],k=clamp((t-p.t)/max(1e-5,q.t-p.t));
     return {x:mix(p.x,q.x,k),on:mix(p.on,q.on,k)};
   }
   meet(old,t){
     B.suds.meet(this,old,t);
     for(const g of this.giants)if(!g.taken&&t>=g.t){
       g.taken=true;this.score+=g.worth;this.lastButton=this.t;this.perfect++;
       if(g.at){                         // the video lets it burst where he sits; beside it or above it the game does
         if(g.at[2])this.fx.push({type:'gold',at:this.real,x:0,high:0,at_:g.at,big:true,show:this.air>=0?1:0,seed:this.score});
         this.emit('button',this.combo++);
       }else this.emit('clear');
     }
     // The rings splash in the video itself. Where he steers, water flies too.
     for(const r of this.rings)if(!r.taken&&t>=r.t){
       r.taken=true;this.emit('splash');
       this.fx.push({type:'ring',at:this.real,x:this.x,seed:round(r.t*24),power:this.air>=0?0:max(r.power,smooth(14,70,abs(this.x)))});
     }
     for(const b of this.buttons){
       if(b.taken||b.gone||t<b.t-.035)continue;
       if(abs(this.x-b.x)<TOUCH&&(b.high?this.jump>40:this.jump<78)){
         b.taken=true;this.score+=SMALL;this.lastButton=this.t;
         const p=b.way?along(b,(b.t-b.room.from)*b.room.info.fps):null;
         this.fx.push({type:'gold',at:this.real,x:b.x,high:b.high,at_:p&&[p.x,p.y],seed:this.score});
         this.emit('button',this.combo++);
       }else if(t>b.t+.05){b.gone=true;this.combo=0}
     }
   }
 }

 // ---- drawing -----------------------------------------------------------
 const COMMON=`#version 300 es
precision highp float;precision highp int;
uniform sampler2D V;uniform highp sampler2D D;uniform vec4 uView;uniform vec4 uBox;uniform float uFrame;uniform vec3 uCam;
const vec2 FAR=vec2(240.,320.);const float LINE=303.;
vec3 px(vec2 q){return textureLod(V,q/vec2(1920.,1088.),0.).rgb;}`;
 const DECODE=`
int code(){                                    // the picture says which one it is
  int n=0,odd=0;
  for(int i=0;i<10;i++){
    float b=texelFetch(V,ivec2(1712+16*i,1048),0).g;
    if(b>.5){odd^=1;if(i<9)n+=1<<i;}
  }
  int last=textureSize(D,0).x-1;
  return odd==0&&n<=last?n:clamp(int(uFrame),0,last);
}`;
 const LOOK=`
vec3 crisp(vec2 q){                            // smooth enlarging that keeps edges sharp
  vec2 s=q-.5,f=fract(s),i=s-f+.5;
  vec2 a=f*(-.5+f*(1.-.5*f)),b=1.+f*f*(-2.5+1.5*f),c=f*(.5+f*(2.-1.5*f)),d=f*f*(-.5+.5*f);
  vec2 m=b+c,o=i+c/m;
  vec4 r=vec4(px(vec2(o.x,i.y-1.)),1.)*m.x*a.y+vec4(px(vec2(i.x-1.,o.y)),1.)*a.x*m.y+
         vec4(px(o),1.)*m.x*m.y+vec4(px(vec2(i.x+2.,o.y)),1.)*d.x*m.y+vec4(px(vec2(o.x,i.y+2.)),1.)*m.x*d.y;
  return clamp(r.rgb/r.a,0.,1.);
}
vec3 film(vec2 p){                             // the owner's video, with what lies just above and below it
  p.x=clamp(p.x,-47.4,527.4);
  float up=1.-smoothstep(1.,7.,p.y),lo=smoothstep(840.5,846.5,p.y);
  vec3 c=vec3(0.);
  if(up<1.&&lo<1.)c=crisp(vec2(clamp(p.y,1.,847.)*1.5,(p.x+48.)*1.5));
  if(up>0.)c=mix(c,px(vec2(648.+p.x,984.+clamp(p.y,-103.4,7.5))),up);
  if(lo>0.)c=mix(c,px(vec2(56.+p.x,40.+clamp(p.y,840.5,1015.4))),lo);
  return c;
}
vec3 clean(vec2 p){                            // the same place without him and his trail
  vec2 q=clamp((p-vec2(-48.,300.))*vec2(520./576.,646./716.),vec2(.6),vec2(519.4,645.4));
  return px(vec2(1288.,8.)+q);
}
float tile(vec2 p,vec2 at){
  vec2 q=(p-vec2(-48.,300.))*.25;
  if(q.y<.5)return 0.;
  return clamp((px(at+clamp(q,vec2(.6),vec2(143.4,178.4))).g-.03)*1.06,0.,1.);
}
float changed(vec2 p){return tile(p,vec2(1704.,662.))*smoothstep(300.,306.,p.y);}
float his(vec2 p){                             // how much of what is different there is his wave: less where the mask lacks red (round the big button he hops over)
  vec2 q=(p-vec2(-48.,300.))*.25;
  if(q.y<.5)return 0.;
  vec3 k=px(vec2(1704.,662.)+clamp(q,vec2(.6),vec2(143.4,178.4)));
  return clamp((k.g-.03)*1.06,0.,1.)*(1.-smoothstep(.12,.5,k.g-k.r))*smoothstep(300.,306.,p.y);
}
float slide(vec2 p){return p.y<304.?0.:tile(p,vec2(1704.,849.));}
float him(vec2 p){
  vec2 q=(p-uBox.xy)/uBox.zw;
  if(q.x<.002||q.y<.002||q.x>.998||q.y>.998)return 0.;
  return clamp((px(vec2(1288.,662.)+q*vec2(405.,418.)).g-.035)*1.075,0.,1.);
}
float gold(vec3 c){return c.r-c.b;}
// The water under his wave and at his edge. A gold button that hides behind him there
// is not part of it: then the water further down is taken.
vec3 under(vec2 s,vec3 o,float seen){
  vec3 k=clean(s);
  vec2 e=vec2(6.,0.);
  float g=max(gold(k),max(max(gold(clean(s+e)),gold(clean(s-e))),max(gold(clean(s+e.yx)),gold(clean(s-e.yx)))));
  if(g<.02)return k;
  vec3 v=abs(o-k);
  float h=smoothstep(.02,.16,g)*(1.-smoothstep(.10,.30,max(gold(o),seen)))*smoothstep(.03,.12,max(v.r,max(v.g,v.b)));
  return h>0.?mix(k,clean(s+vec2(0.,120.)),h):k;
}
vec3 world(vec2 p){
  float m=changed(p);
  if(m<.004)return film(p);
  if(m>.996)return clean(p);
  return mix(film(p),clean(p),m);
}`;
 const WORLD_V=COMMON+DECODE+`
out vec2 p;flat out vec4 a,b,e;flat out float near;uniform vec3 uFlow;
void main(){
  vec2 q=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
  gl_Position=vec4(q*2.-1.,0.,1.);
  p=uView.xy+vec2(q.x,1.-q.y)*uView.zw;
  int f=code();a=texelFetch(D,ivec2(f,0),0);b=texelFetch(D,ivec2(f,1),0);e=texelFetch(D,ivec2(f,2),0);
  near=pow(uFlow.x,clamp(uFlow.y-float(f),-2.,2.)*uFlow.z);    // how much closer everything has come since this picture
}`;
 const WORLD_F=COMMON+LOOK+`
in vec2 p;flat in vec4 a,b,e;flat in float near;out vec4 color;
uniform vec2 uPast[14],uWake;uniform float uRest,uStep,uTilt,uMirror,uFade;
vec2 past(float n){float k=clamp(n/uStep,0.,12.999);int i=int(k);return mix(uPast[i],uPast[i+1],fract(k));}
float on_(float n,float soft){                  // was he on the water then? with soft, round ends
  return .25*(past(n-soft).y+past(n-soft*.35).y+past(n+soft*.35).y+past(n+soft).y);
}
vec4 foam(vec2 s,float m,float gild){            // his wave there: its light, and how much of the water under it it takes away
  vec3 o=film(s),k=mix(o,under(s,o,0.),m),q=(o+.02)/(k+.02),dif=abs(o-k);
  float t=clamp(1.-min(q.r,min(q.g,q.b)),0.,1.);
  // On a gold button and on light his foam lies on top. Added to the gold it would turn orange.
  t=mix(t,clamp((o.r-k.r)/max(.94-k.r,.1),0.,1.),gild);
  return vec4(max(o-k*(1.-t),0.),t)*mix(1.,smoothstep(.04,.16,max(dif.r,max(dif.g,dif.b))),gild);
}
void main(){
  vec2 u=FAR+(p-FAR)/uCam.z,w=FAR+(u-FAR)/near;
  w.x+=uCam.x*min(max(u.y-320.,.9*length(u-FAR))/LINE,1.75);
  if(uRest>.999){color=vec4(film(w),1.);return;}  // nobody steers: the owner's video, untouched
  vec3 c=world(w);
  u.x+=uCam.x*clamp((u.y-320.)/LINE,1.,1.75);      // he and his trail move as one piece
  vec2 seat=a.xy,side=vec2(cos(a.z),sin(a.z)),ax=b.xy,ap=b.zw;
  float d=dot(u-seat,ax);
  if(d>uWake.x-34.){                               // a.w: how fast the water runs away behind him
    float n=(1./LINE-1./(LINE+max(d,0.)))/a.w;
    vec2 h=past(n);
    float off=dot(u-seat,side)-h.x;                // never pow(x,2.): many phones cannot do that with a negative x
    h.y=on_(n+.42*off*off/9000.,max(.34,26./((LINE+max(d,0.))*(LINE+max(d,0.))*a.w)));
    vec2 s=u-side*h.x*(1.+max(d-36.,0.)/LINE);
    float lean=uTilt*(1.-smoothstep(6.,70.,d));                 // it leans with him where it starts
    vec2 v=s-seat;s=seat+vec2(cos(lean)*v.x+sin(lean)*v.y,cos(lean)*v.y-sin(lean)*v.x);
    float far=max(s.x-524.,-44.-s.x);
    if(uMirror>0.){                                // a wide wave goes on down beyond the edge of the picture
      s.y-=uMirror*(max(s.x-524.,0.)+max(-44.-s.x,0.));
      if(s.x>524.)s.x=1048.-s.x;else if(s.x<-44.)s.x=-88.-s.x;
      if(s.y>1010.)s.y=2020.-s.y;
    }else{                                         // a narrow trail runs along its own lines
      float l=1.;
      if(s.x>524.)l=(524.-ap.x)/max(s.x-ap.x,1.);else if(s.x<-44.)l=(-44.-ap.x)/min(s.x-ap.x,-1.);
      if(s.y>1010.)l=min(l,(1010.-ap.y)/max(s.y-ap.y,1.));
      s=ap+(s-ap)*l;
    }
    float m=his(s),on=smoothstep(uWake.x,uWake.y,dot(s-seat,ax))*h.y*(1.-smoothstep(.004,.03,him(s)));
    on*=1.-uFade*smoothstep(-44.,0.,far);          // where the wave has no line yet that could go on, it runs out softly
    // A button bursts beside him and its light lies over his wave there: his other side, mirrored, has the same foam without it.
    float lit=e.w>0.?e.w*(1.-smoothstep(.72,1.,length(s-e.xy)/e.z)):0.;
    vec2 z=vec2(480.-s.x,s.y);
    float there=lit>.004?his(z):0.;
    if(max(m,there)*on>.004){
      float gild=max(smoothstep(.12,.34,gold(c)),smoothstep(.45,.75,c.r));
      vec4 lay=foam(s,m,gild);
      if(lit>.004){
        float arm=smoothstep(.004,.03,him(z));
        vec4 other=foam(z,there,gild);
        if(arm>0.){z+=vec2(44.,40.);other=mix(other,foam(z,his(z),gild)*(1.-smoothstep(.004,.03,him(z))),arm);}     // behind his arm: the foam a little further on
        lay=mix(lay,other,lit);
      }
      if(e.w<0.)lay=mix(lay,vec4(film(s),1.)*m,-e.w);  // a rainbow ring stands behind his wave: the wave covers it
      vec2 r=u-seat-side*h.x;
      float close=1.-smoothstep(.9,1.25,length(vec2(dot(r,side)/140.,(dot(r,vec2(-side.y,side.x))+18.)/66.)));
      on*=max(slide(w),close);
      c=c*(1.-lay.a*on)+lay.rgb*on;
    }
  }
  if(e.w<0.&&d>uWake.x){                           // where the ring meets his wave it ends in white light, as in the video
    vec2 q=vec2(abs(u.x-240.),u.y);
    float l=(q.y-max(425.+.9*q.x,505.))/1.345;     // how far below the line of his wave
    vec3 k=world(w);float top=max(k.r,max(k.g,k.b)),ring=smoothstep(.62,.9,top)*smoothstep(.18,.5,top-min(k.r,min(k.g,k.b)));
    c=mix(c,vec3(1.),-e.w*ring*exp(-l*l/(l<0.?700.:900.)));
  }
  if(uRest>0.)c=mix(c,film(w),uRest);
  color=vec4(c,1.);
}`;
 const HIM_V=COMMON+DECODE+`
uniform vec4 uHim;uniform vec2 uForm;
out vec2 p;flat out vec4 a,b;
void main(){
  vec2 q=vec2(float(gl_VertexID&1),float(gl_VertexID>>1));
  p=uBox.xy+q*uBox.zw;
  int f=code();a=texelFetch(D,ivec2(f,0),0);b=texelFetch(D,ivec2(f,1),0);
  vec2 side=vec2(cos(a.z),sin(a.z)),up=vec2(side.y,-side.x),r=p-a.xy;
  r=side*dot(r,side)*uForm.x+up*dot(r,up)*uForm.y;              // squash and stretch
  float c=cos(uHim.z),s=sin(uHim.z);
  r=vec2(c*r.x-s*r.y,s*r.x+c*r.y);                              // a little lean into the swerve
  r+=a.xy+side*uHim.x+up*uHim.y;r.x-=uCam.x;
  r=FAR+(r-FAR)*uCam.z;
  vec2 v=(r-uView.xy)/uView.zw;
  gl_Position=vec4(v.x*2.-1.,1.-v.y*2.,0.,1.);
}`;
 const HIM_F=COMMON+LOOK+`
in vec2 p;flat in vec4 a,b;out vec4 color;uniform float uRest;uniform vec4 uHim;uniform vec2 uWake;
void main(){
  float m=him(p);
  if(m<.004)discard;
  vec3 o=film(p),w=o;
  if(m<.996){
    float n=changed(p);
    if(n>.004){                                  // is the button beside him to be seen in the video, or does it hide?
      vec2 e=vec2(9.,0.);
      float seen=max(max(gold(film(p+e)),gold(film(p-e))),max(gold(film(p+e.yx)),gold(film(p-e.yx))));
      w=mix(o,under(p,o,seen),n);
    }
  }
  vec3 q=(o+.02)/(w+.02);
  // Right under him his soft edge and the start of his rainbow are one piece.
  float joined=smoothstep(uWake.x,uWake.y,dot(p-a.xy,b.xy))*uHim.w;
  float t=max(m,clamp(1.-min(q.r,min(q.g,q.b)),0.,1.)*joined);
  vec4 cut=vec4(min(max(o-w*(1.-t),0.),vec3(max(t,joined))),t)*smoothstep(.004,.03,m);
  color=mix(cut,vec4(o,1.)*smoothstep(.004,.35,m),uRest);
}`;
 const BITS_V=`#version 300 es
precision highp float;
layout(location=0) in vec2 at;layout(location=1) in vec2 uv;layout(location=2) in vec4 tint;
uniform vec4 uView;out vec2 t;out vec4 k;
void main(){t=uv;k=tint;vec2 v=(at-uView.xy)/uView.zw;gl_Position=vec4(v.x*2.-1.,1.-v.y*2.,0.,1.);}`;
 const BITS_F=`#version 300 es
precision mediump float;in vec2 t;in vec4 k;out vec4 color;uniform sampler2D A;
void main(){vec4 c=texture(A,t);color=vec4(c.rgb*abs(k.rgb),c.a)*k.a;color.a*=step(0.,k.r);}`;

 const COPY_V=`#version 300 es
precision highp float;out vec2 t;
void main(){t=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(t*2.-1.,0.,1.);}`;
 const COPY_F=`#version 300 es
precision mediump float;in vec2 t;out vec4 color;uniform sampler2D P;uniform float uSolid;
void main(){color=vec4(texture(P,t).rgb,uSolid);}`;

 // Small pictures cut from the same video: gold button, foam, sparks.
 const BIT={ // x,y,w,h in art/bits.webp
   coin:[0,0,256,256],rim:[256,0,256,256],glow:[512,0,128,128],shade:[768,0,256,128],drop:[640,64,64,64],lit:[1024,0,256,192],star:[1280,0,128,128]};
 for(let i=0;i<6;i++)BIT['crown'+i]=[2+444*(i%3),258+376*(i/3|0),440,370];   // water he throws up, six pictures
 const BW_=1536,BH_=1024;

 class FilmPaint{
   constructor(canvas,film,art){
     const bits=art.bits;this.art=art;Object.assign(BIT,B.sudsPieces);
     const gl=this.gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false,
       desynchronized:false,powerPreference:'high-performance'});
     if(!gl)throw new Error('This phone needs WebGL 2 for the ride.');
     this.canvas=canvas;this.film=film;
     this.world=this.program(WORLD_V,WORLD_F);this.him=this.program(HIM_V,HIM_F);this.bits=this.program(BITS_V,BITS_F);this.copy=this.program(COPY_V,COPY_F);
     gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
     // Every room has its own picture and its own list of where he sits.
     this.rooms=film.films.map(f=>{
       const video=this.texture(gl.LINEAR);
       gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
       const data=this.texture(gl.NEAREST),n=f.info.frames,a=new Float32Array(n*12),p=f.info.pose,flash=f.info.flash,solid=f.info.solid||[];
       for(let i=0;i<n;i++){
         a.set([p.x[i]/10,p.y[i]/10,p.lean[i]/1000,p.w?p.w[i]*1e-6:RUN],i*4);
         if(solid.length)a[(2*n+i)*4+3]=-solid.reduce((m,q)=>max(m,smooth(q[0],q[1],i)*(1-smooth(q[2],q[3],i))),0);
         a.set([p.ax[i]/1000,p.ay[i]/1000,p.ex[i],p.ey[i]],(n+i)*4);
       }
       if(flash)flash.at.forEach((v,i)=>{const k=flash.from+i;if(k>=0&&k<n)a.set(v,(2*n+k)*4)});     // light over his wave: [x, y, radius, how strong]. Less than 0: how solid his wave is while a ring goes by behind it
       gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,n,3,0,gl.RGBA,gl.FLOAT,a);
       return {film:f,video,data,got:false};
     });
     this.atlas=this.texture(gl.LINEAR);
     gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
     gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bits);
     gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
     gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
     this.suds=new B.SudsPaint(this,art.suds);
     this.empty=gl.createVertexArray();
     this.vao=gl.createVertexArray();this.vbo=gl.createBuffer();
     gl.bindVertexArray(this.vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.vbo);
     this.quads=new Float32Array(8*6*900);this.count=0;
     gl.bufferData(gl.ARRAY_BUFFER,this.quads.byteLength,gl.DYNAMIC_DRAW);
     [[0,2,0],[1,2,8],[2,4,16]].forEach(([i,k,o])=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,k,gl.FLOAT,false,32,o)});
     gl.bindVertexArray(null);
     this.width=this.height=2;this.scale=1;this.slow=0;this.quick=0;this.painted='';
   }
   program(vs,fs){
     const gl=this.gl,p=gl.createProgram();
     for(const [type,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
       const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
       if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)&&!gl.isContextLost())throw new Error(gl.getShaderInfoLog(s));
       gl.attachShader(p,s);
     }
     gl.linkProgram(p);
     if(!gl.getProgramParameter(p,gl.LINK_STATUS)&&!gl.isContextLost())throw new Error(gl.getProgramInfoLog(p));
     const u={};
     for(let i=0,n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i<n;i++){
       const name=gl.getActiveUniform(p,i).name.replace('[0]','');u[name]=gl.getUniformLocation(p,name);
     }
     return {p,u};
   }
   texture(filter){
     const gl=this.gl,t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,filter);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,filter);
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
     return t;
   }
   // The ending needs depth and soft edges, which the ride does not, so it is
   // painted in a frame of its own.
   stage(){
     const gl=this.gl,w=this.width,h=this.height;let s=this.show;
     if(!s){
       const a=this.art,pic=(unit,image,wrap)=>[unit,B.setTexture(gl,unit,image,0,wrap)];
       s=this.show={gl,pics:[pic(0,a.yarn,true),pic(1,a.return),pic(2,a.nest)],
         soft:gl.createFramebuffer(),flat:gl.createFramebuffer(),ink:gl.createRenderbuffer(),deep:gl.createRenderbuffer(),
         page:this.texture(gl.LINEAR)};
     }
     if(s.w!==w||s.h!==h){
       s.w=w;s.h=h;const n=min(4,gl.getParameter(gl.MAX_SAMPLES));
       gl.bindRenderbuffer(gl.RENDERBUFFER,s.ink);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,n,gl.RGBA8,w,h);
       gl.bindRenderbuffer(gl.RENDERBUFFER,s.deep);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,n,gl.DEPTH_COMPONENT24,w,h);
       gl.bindRenderbuffer(gl.RENDERBUFFER,null);
       gl.bindFramebuffer(gl.FRAMEBUFFER,s.soft);
       gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,s.ink);
       gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,s.deep);
       gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,s.page);
       gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
       gl.bindFramebuffer(gl.FRAMEBUFFER,s.flat);
       gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,s.page,0);
     }
     for(const [unit,t] of s.pics){gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t)}
     gl.bindFramebuffer(gl.FRAMEBUFFER,s.soft);gl.viewport(0,0,w,h);gl.depthFunc(gl.LEQUAL);gl.clearColor(.953,.652,.854,1);
     return s;
   }
   present(){
     const gl=this.gl,s=this.show,w=s.w,h=s.h;
     gl.bindFramebuffer(gl.READ_FRAMEBUFFER,s.soft);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,s.flat);
     gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT,gl.NEAREST);
     gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER,[gl.COLOR_ATTACHMENT0,gl.DEPTH_ATTACHMENT]);
     gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);
     gl.useProgram(this.copy.p);gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,s.page);gl.uniform1i(this.copy.u.P,3);gl.uniform1f(this.copy.u.uSolid,1);
     gl.bindVertexArray(this.empty);gl.drawArrays(gl.TRIANGLES,0,3);gl.bindVertexArray(null);
   }
   size(w,h){this.fullW=w;this.fullH=h;this.fit()}
   fit(){
     this.width=max(2,round(this.fullW*this.scale));this.height=max(2,round(this.fullH*this.scale));
     if(this.canvas.width!==this.width)this.canvas.width=this.width;
     if(this.canvas.height!==this.height)this.canvas.height=this.height;
     this.painted='';
   }
   // If a phone cannot keep up, draw slightly fewer pixels, never fewer pictures.
   pace(ms){
     if(ms>120)return;
     this.slow=mix(this.slow||ms,ms,.06);this.quick++;
     if(this.quick>45&&this.slow>21&&this.scale>.56){this.scale=max(.55,this.scale*.86);this.quick=0;this.slow=0;this.fit()}
   }
   view(aspect){
     let w=W,h=W/aspect,y;
     if(h<H){w=min(W+2*40,H*aspect);h=w/aspect}
     if(h>H+264){h=H+264;w=h*aspect}
     y=h>=H?-.3725*(h-H):(H-h)*.55;
     return [(W-w)/2,y,w,h];
   }
   pose(g,film){                     // where he sits in the video right now, between two pictures
     const p=film.info.pose,n=film.info.frames,q=clamp((g.t-film.from)*film.info.fps-.5,0,n-1.001),i=q|0,k=q-i;
     const at=a=>mix(a[i],a[i+1],k);
     return {x:at(p.x)/10,y:at(p.y)/10,lean:at(p.lean)/1000,ax:at(p.ax)/1000,ay:at(p.ay)/1000,run:p.w?at(p.w)*1e-6:RUN};
   }
   quad(name,x,y,rx,ry,turn=0,r=1,g=1,b=1,a=1,glow=0){
     if(a<=.003||this.count>=900)return;
     const [u,v,w,h]=BIT[name],q=this.quads,c=cos(turn),s=sin(turn);let o=this.count*48;
     for(const [i,j] of [[-1,-1],[1,-1],[-1,1],[-1,1],[1,-1],[1,1]]){
       q[o++]=x+c*i*rx-s*j*ry;q[o++]=y+s*i*rx+c*j*ry;
       q[o++]=(u+1+(i+1)/2*(w-2))/BW_;q[o++]=(v+1+(j+1)/2*(h-2))/BH_;
       q[o++]=glow?-r:r;q[o++]=g;q[o++]=b;q[o++]=a;
     }
     this.count++;
   }
   flush(view,unit=2){
     if(!this.count)return;
     const gl=this.gl,{p,u}=this.bits;
     // A negative red marks light that only adds.
     gl.useProgram(p);gl.uniform4fv(u.uView,view);gl.uniform1i(u.A,unit);
     gl.bindVertexArray(this.vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.vbo);
     gl.bufferSubData(gl.ARRAY_BUFFER,0,this.quads.subarray(0,this.count*48));
     gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
     gl.drawArrays(gl.TRIANGLES,0,this.count*6);this.count=0;
   }
   coin(x,y,r,turn,light,a,lean=0){  // one gold button, spinning about its upright axis
     const c=cos(turn),s=sin(turn),w=max(abs(c),.10),e=.15*s*r,lx=cos(lean),ly=sin(lean);
     const k=light*(.72+.28*abs(c));
     for(let i=3;i>0;i--)this.quad('rim',x-e*i/3*lx,y-e*i/3*ly,r*w,r,lean,k*.80,k*.80,k*.80,a);
     this.quad('coin',x+e*.05*lx,y+e*.05*ly,r*w,r,lean,k,k,k,a);
   }
   // A film nobody sees yet only goes on to its next picture when it is asked for it.
   ask(film){
     const gl=this.gl,r=this.rooms.find(r=>r.film===film);
     if(!film.ready)return;
     gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,r.video);film.upload(gl);r.got=true;
   }
   draw(g,motion,aspect){
     const gl=this.gl,trip=this.film,now=this.rooms[trip.at],old=trip.past?this.rooms[trip.at-1]:null;
     let fresh=false;
     if(trip.called)this.ask(trip.films[trip.at+1]);
     for(const r of old?[old,now]:[now])if(r.film.changed()){
       gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,r.video);
       r.film.upload(gl);r.got=fresh=true;
     }
     if(!now.got||!now.film.ready)return;      // keep the last picture until the first one is there
     const view=this.view(aspect),after=max(0,g.t-g.end),zoom=1+after*.42;
     const moved=max(abs(g.x)*.5,g.jump*.5,abs(g.tilt)*90,abs(g.squash)*60);
     let rest=1-smooth(.25,3.2,moved);
     // His last places, as far back as the water behind him can still be seen.
     for(const r of old?[old,now]:[now]){
       r.step=STEP*RUN/this.pose(g,r.film).run;r.past=new Float32Array(28);
       if(g.ago)for(let i=0;i<14;i++){const q=g.ago(i*r.step/24);r.past.set([q.x,q.on],i*2);if(q.on<.999||abs(q.x)>.4)rest=min(rest,1-smooth(.2,3,max((1-q.on)*4,abs(q.x)*.5)))}
     }
     // Shortly before and after a room goes over into the next he is drawn by himself.
     const next=trip.films[trip.at+1],since=g.t-now.film.from-OVER;
     rest=old?0:min(rest,next?smooth(.03,.18,next.from-g.t):1,trip.at?smooth(0,.15,since):1);
     // Nothing new to show: leave the finished picture on the glass.
     const same=[fresh,this.live(g),trip.at,trip.over,g.x.toFixed(2),g.jump.toFixed(1),g.tilt.toFixed(3),g.squash.toFixed(3),rest.toFixed(2),zoom,this.width].join();
     if(!fresh&&!this.live(g)&&!old&&same===this.painted)return;
     this.painted=same;
     const all={view,zoom,rest};
     if(old&&old.got){                         // two rooms at once, for a few pictures
       // He is one and the same in both: he goes from his place and size in the first to those in the second.
       const k=smooth(0,1,trip.over),a=this.pose(g,old.film),b=this.pose(g,now.film),big=old.film.info.grow||1,size=mix(1,big,k);
       const at={x:mix(a.x,b.x,k),y:mix(a.y,b.y,k)},flow=old.film.info.flow||[1,0],q=r=>(g.t-r.film.from)*r.film.info.fps;
       this.scene(g,old,{...all,at,size,flow:[flow[0],q(old)+flow[1],smooth(0,.35,trip.over)]},null);
       this.scene(g,now,{...all,at,size:size/big,flow:[flow[0],q(now),1-smooth(.65,1,trip.over)]},this.second());
       this.lay(k);
     }else this.scene(g,now,all,null);
   }
   lay(solid){                       // the second sheet over the first
     const gl=this.gl;
     gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
     gl.useProgram(this.copy.p);gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,this.over.page);
     gl.uniform1i(this.copy.u.P,3);gl.uniform1f(this.copy.u.uSolid,solid);
     gl.bindVertexArray(this.empty);gl.drawArrays(gl.TRIANGLES,0,3);gl.bindVertexArray(null);
   }
   // A graphics chip gets each way of painting ready when it is used for the first
   // time, and that takes a moment. So all of them are used once before the game starts:
   // otherwise the ride would stand still where one room goes over into the next.
   warm(g,aspect){
     const gl=this.gl,all={view:this.view(aspect),zoom:1,rest:0};
     for(const room of this.rooms){
       room.step=STEP;room.past=new Float32Array(28);
       for(const sheet of [this.second(),null]){
         this.scene(g,room,all,sheet);
         gl.bindFramebuffer(gl.FRAMEBUFFER,sheet);this.quad('glow',0,0,9,9,0,1,1,1,1,1);this.quad('coin',0,0,9,9);this.flush(all.view);this.suds.warm(g,all.view);
       }
     }
     this.lay(.5);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT);this.painted='';
   }
   second(){                         // a sheet as large as the screen for the room that is coming
     const gl=this.gl,o=this.over||(this.over={page:this.texture(gl.LINEAR),frame:gl.createFramebuffer(),w:0,h:0});
     if(o.w!==this.width||o.h!==this.height){
       o.w=this.width;o.h=this.height;gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,o.page);
       gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,o.w,o.h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
       gl.bindFramebuffer(gl.FRAMEBUFFER,o.frame);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,o.page,0);
     }
     return o.frame;
   }
   scene(g,room,{view,zoom,rest,at,size=1,flow=[1,0,0]},target){
     const gl=this.gl,film=room.film,o=this.pose(g,film),sx=cos(o.lean),sy=sin(o.lean),cam=FOLLOW*g.x*sx,wake=film.info.wake||[-46,-22];
     gl.bindFramebuffer(gl.FRAMEBUFFER,target);gl.viewport(0,0,this.width,this.height);gl.disable(gl.BLEND);gl.disable(gl.DEPTH_TEST);
     [room.video,room.data,this.atlas].forEach((t,i)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t)});
     const shared=({p,u})=>{
       gl.useProgram(p);gl.uniform1i(u.V,0);gl.uniform1i(u.D,1);gl.uniform4fv(u.uView,view);
       gl.uniform4fv(u.uBox,film.info.box);gl.uniform1f(u.uFrame,min(film.info.frames-1,(g.t-film.from)*film.info.fps));
       gl.uniform3f(u.uCam,cam,0,zoom);gl.uniform1f(u.uRest,rest);gl.uniform2fv(u.uWake,wake);
     };
     shared(this.world);
     gl.uniform2fv(this.world.u.uPast,room.past);gl.uniform1f(this.world.u.uStep,room.step);gl.uniform1f(this.world.u.uTilt,g.tilt);gl.uniform1f(this.world.u.uMirror,film.info.mirror||0);gl.uniform3fv(this.world.u.uFlow,flow);
     const fade=film.info.fade;gl.uniform1f(this.world.u.uFade,fade?1-smooth(fade[0],fade[1],(g.t-film.from)*film.info.fps):0);
     gl.bindVertexArray(this.empty);gl.drawArrays(gl.TRIANGLES,0,3);
     const foe=this.suds.find(g,film,cam);
     this.behind(g,o,cam,sx,sy,foe&&foe.k<=1.02?foe:null,view,zoom);this.flush(view);
     shared(this.him);
     gl.uniform4f(this.him.u.uHim,g.x+(at?at.x-o.x:0),g.jump-(at?at.y-o.y:0),g.tilt,1-smooth(0,7,g.jump));
     const up=g.air>=0?smooth(0,.10,g.air)*(1-smooth(LEAP-.16,LEAP,g.air))*.028:0;
     gl.uniform2f(this.him.u.uForm,(1+g.squash-up)*size,(1-g.squash+up*1.4)*size);
     gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
     gl.bindVertexArray(this.empty);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
     this.front(g,o,cam,sx,sy,foe&&foe.k>1.02?foe:null,view,zoom);this.flush(view);
     this.suds.splat(g,o.x+g.x*sx-cam,o.y+g.x*sy-g.jump);this.suds.flush(view);
     gl.bindVertexArray(null);
   }
   live(g){
     return g.fx.length>0||B.suds.active(g)||g.buttons.some(b=>!b.taken&&!b.gone&&b.t-g.t<b.far+.05&&b.t-g.t>-AWAY);
   }
   place(b,t,cam){                   // a gold button on its way: from the far point, straight at him
     if(b.way){                      // or along the bends of the slide, as the file says
       const p=along(b,(t-b.room.from)*b.room.info.fps);
       if(p){p.x-=cam*min(p.k,1.75);if(b.high)p.y-=ABOVE*max(0,p.k-1)}
       return p;
     }
     const n=(b.t-t)*24,d=1/max(1/LINE_+n*5.6e-4,1/2400),k=d/LINE_;
     const y=b.high?FAR_Y+(LINE_-b.high)*k-ABOVE*max(0,k-1):FAR_Y+(LINE_-34)*k;
     return {x:FAR_X-2*k+b.x*k-cam*min(k,1.75),y,r:31*k,k,n};
   }
   each(g,cam,front,fn){
     for(let i=g.buttons.length-1;i>=0;i--){
       const b=g.buttons[i];
       if(b.taken||b.t-g.t>b.far||b.t-g.t<-AWAY)continue;
       const q=this.place(b,g.t,cam);
       if(!q||(q.k>1.02)!==front||q.y-q.r>1020||q.y+q.r<-110||q.x+q.r<-52||q.x-q.r>532)continue;
       fn(q,b,i);
     }
   }
   // Suds stands between the buttons that are farther away than he is and those that are nearer.
   around(g,cam,front,foe,view,zoom,fn){
     if(foe){this.each(g,cam,front,(q,b,i)=>q.k<foe.k&&fn(q,b,i));this.flush(view);this.suds.draw(g,foe,view,zoom)}
     this.each(g,cam,front,(q,b,i)=>foe&&q.k<foe.k||fn(q,b,i));
   }
   behind(g,o,cam,sx,sy,foe,view,zoom){
     this.around(g,cam,false,foe,view,zoom,(q,b,i)=>{
       const a=b.way?q.a:smooth(1.62,1.35,b.t-g.t),turn=.62*sin((g.t-b.t)*5.2+i*1.1);
       this.coin(q.x,q.y,q.r,turn,mix(.86,1.06,smooth(.1,1,q.k)),a,q.lean);
       const glint=max(0,sin(g.t*4.6+i*1.7))**12;
       this.quad('glow',q.x-q.r*.32,q.y-q.r*.36,q.r*.75,q.r*.75,0,1,.95,.7,.55*glint*a,1);
     });
     // In the air: a soft shade on the water under him, wider and fainter the higher he is.
     if(g.jump>1){const k=smooth(0,HIGH,g.jump);this.quad('shade',o.x+g.x*sx-cam,o.y+g.x*sy+5,mix(84,104,k),mix(17,24,k),o.lean,.0,.13,.27,smooth(1,30,g.jump)*mix(.58,.40,k))}
     // Water from the video, thrown up all round him: he sits in the middle of it.
     for(const e of g.fx){
       const t=g.real-e.at,kind=SPLASH[e.type];
       if(e.type==='gold')this.burst(g,e,t,cam,false);
       if(!kind)continue;
       const power=kind.power*(e.type==='ring'?e.power:1),p=t/kind.life;
       if(power<=.01||p>=1)continue;
       const q=clamp(p*6-.35,0,5),i=min(4,q|0),k=q-i,big=kind.size*(.80+.20*smooth(0,.07,t)+.16*p);
       const a=power*smooth(0,.035,t)*(1-smooth(.55,1,p)),x=o.x+e.x*sx-cam,y=o.y+e.x*sy+kind.low;
       const put=(n,v)=>this.quad('crown'+n,x-sy*-55*big,y-55*big,220*big,185*big,o.lean,1,1,1,v);
       put(i,a*(1-k*k));if(k>0)put(i+1,a*(1-(1-k)*(1-k)));
       this.drops(e,t,x,o.y+e.x*sy,kind,power,false);
     }
   }
   // One drop: thrown up beside him, then left behind by the ride, so it rushes past the camera.
   drop(x,y,vx,vy,t,size,a){
     if(a<=.01)return;
     const at=t=>{const k=1/max(.16,1-LINE_*6e-4*24*t*.36);return [FAR_X+(x+vx*t-FAR_X)*k,FAR_Y+(y+vy*t+430*t*t-FAR_Y)*k,k]};
     const p=at(t),q=at(t+.014),dx=q[0]-p[0],dy=q[1]-p[1],l=hypot(dx,dy);
     this.quad('drop',p[0],p[1],size*p[2]+l*.55,size*p[2],Math.atan2(dy,dx),.92,.97,1,a);
   }
   drops(e,t,x,y,kind,power,front){
     if(t>.62)return;
     for(let i=front?1:0;i<kind.drops;i+=2){
       const h=B.hash(i*31+e.seed*17),h2=B.hash(i*7+e.seed*5+3),h3=B.hash(i*3+e.seed*29+7),dir=h3>.5?1:-1,out=front?66:24;
       this.drop(x+dir*(out+34*h2),y-6-34*h3,dir*(40+230*h)*kind.force,-(70+250*h2)*kind.force,t,1.2+3*h*h3,(1-smooth(.20,.40+.2*h,t))*smooth(0,.03,t)*.85*power);
     }
   }
   front(g,o,cam,sx,sy,foe,view,zoom){
     this.around(g,cam,true,foe,view,zoom,(q,b,i)=>{
       this.coin(q.x,q.y,q.r,.62*sin((g.t-b.t)*5.2+i*1.1),1.05,1,q.lean);      // solid until it has left the picture
     });
     const now=g.real;
     for(const e of g.fx){
       const t=now-e.at,x0=o.x+e.x*sx-cam,y0=o.y+e.x*sy;
       if(SPLASH[e.type])this.drops(e,t,x0,y0,SPLASH[e.type],e.type==='ring'?e.power:1,true);
       else if(e.type==='drop'){
         const h=e.seed,h2=B.hash(floor_(e.seed*9973)),h3=B.hash(floor_(e.seed*7919)+3);
         this.drop(x0+e.side*(62+30*h3),y0-4-22*h2,e.side*(90+210*h),-(60+190*h2),t,1.3+2.6*h3*h3,(1-smooth(.16,.40+.2*h,t))*.75);
       }else if(e.type==='gold')this.burst(g,e,t,cam,true);
     }
   }
   // A taken button lights up and bursts into golden sparkles. Both are cut from the video, the light in the button and the sparkle,
   // and as in the video it happens behind him; only a few sparkles fly in front of him.
   burst(g,e,t,cam,front){
     if(t>=BURST)return;
     if(e.big)e.show=max(e.show,smooth(4,16,abs(g.x)));               // where he sits the video itself shows it
     const v=e.big?e.show:1;
     if(v<.01)return;
     const [bx,by]=e.at_?[e.at_[0]-cam,e.at_[1]]:[FAR_X-2+e.x-cam,FAR_Y+LINE_-(e.high||34)],r=e.big?e.at_[2]:31,flat=e.big?.74:1,n=e.big?72:26,k=1+1.6*t;
     if(!front){
       const haze=smooth(0,.04,t)*(1-smooth(.09,.34,t)),lit=1-smooth(.045,.13,t),white=smooth(.015,.05,t)*(1-smooth(.075,.18,t));
       this.quad('glow',bx,by,r*2.3*k,r*2.3*flat*k,0,1,.80,.36,.85*haze*v);
       if(e.big)this.quad('lit',bx,by,r*1.4*k,r*1.05*k,0,1,1,1,lit*v);
       else{this.quad('coin',bx,by,r*k,r*k,0,1.25,1.25,1.25,lit);this.quad('glow',bx,by,r*1.7*k,r*1.7*k,0,1,.96,.66,lit)}
       if(white*v>.01)for(let i=0;i<9;i++){                            // a cloud of light for a moment
         const an=TAU*i/8,d=i<8?r*(.55+.22*B.hash(i+e.seed*19)):0,l=r*(i<8?.80:1.25)*k;
         this.quad('glow',bx+cos(an)*d*k,by+sin(an)*d*flat*k,l,l,0,1,.95,.60,white*v);
       }
     }
     for(let i=0;i<n;i++){
       if((i%(e.big?6:4)===0)!==front)continue;
       const h=B.hash(i*13+e.seed*37),h2=B.hash(i*57+e.seed*11+5),h3=B.hash(i*29+e.seed*7+1),h4=B.hash(i*83+e.seed*3+2),an=TAU*h;
       const a=smooth(.01,.06,t)*(1-smooth(.15+.20*h3,.28+.44*h3,t))*v;
       if(a<=.01)continue;
       const d=r*Math.sqrt(h2)*(1+(e.big?1.0:1.7)*(1-exp(-t*7))*(.5+h4)),go=1/max(.3,1-1.1*t*(.45+.8*h4));     // outwards, then past the camera with the stream
       const px=FAR_X+(bx+cos(an)*d-FAR_X)*go,py=FAR_Y+(by+sin(an)*d*flat-FAR_Y)*go;
       const l=mix(r*(e.big?.30:.5),(e.big?7.5:6.5)+(e.big?10:7)*h3*h3,smooth(.03,.16,t))*go*(.88+.20*sin(t*38+i*2.1));
       this.quad('star',px,py,l,l,(h4-.5)*.7,1,1,1,a);
     }
   }
 }
 // jump, landing, rainbow ring: how big and how long the water flies
 const SPLASH={launch:{power:.55,size:.50,life:.22,low:26,drops:14,force:.7},land:{power:1,size:.80,life:.40,low:22,drops:40,force:1},ring:{power:1,size:1.04,life:.46,low:8,drops:64,force:1.35}};
 // STEP: pictures between two of his last places. RUN: how fast the water runs, if the file does not say it.
 // ABOVE: how a button in the air rises over the camera when he has passed under it. TOUCH: so near he takes it (then a button never slides through him untaken). AWAY: seconds until a missed button has surely left the picture. BURST: how long the sparkles of a taken one can be seen.
 const ABOVE=430,AWAY=.9,TOUCH=84,BURST=.76,STEP=.32,RUN=6.0e-4,LINE_=303,FAR_X=240,FAR_Y=320,floor_=Math.floor;
 // Where the slide bends, a button's way stands in the file: its first
 // picture, then x*4, y*4, nearness*1000, lean*1000, radius*10 per picture.
 function along(b,f){
   const [first,w]=b.way,n=w.length/5,q=f-.5-first;
   if(q<0)return null;
   if(q>n-1.001){                  // past the last picture in the file: straight on, past the camera
     const e=n*5-5,k1=w[e-3]/1000,k2=w[e+2]/1000,k=1/max(.12,1/k2-(1/k1-1/k2)*(q-n+1)),on=(j,m)=>(w[e+j]+(w[e+j]-w[e+j-5])*(k-k2)/(k2-k1))/m;
     return {x:on(0,4),y:on(1,4),k,lean:w[e+3]/1000,r:on(4,10),a:1};
   }
   const i=(q|0)*5,k=q%1,at=(j,m)=>mix(w[i+j],w[i+j+5],k)/m;
   return {x:at(0,4),y:at(1,4),k:at(2,1000),lean:at(3,1000),r:at(4,10),a:smooth(0,4,q)};
 }

 // ---- score, clock, pause and the two hints ------------------------------
 // The glass over the ride is only repainted when something on it changes.
 function filmHud(app){
   const {ctx:c,g,W:w,H:h,safe:a}=app,bump=g.t-g.lastButton;
   const after=max(0,g.t-g.end),gone=smooth(g.end-.35,g.end+.02,g.t);
   const first=g.buttons.find(b=>b.high),eta=first?first.t-g.t:9;
   const swim=smooth(.10,.40,g.t)*(1-smooth(2.0,2.35,g.t))*(g.steered>1.1?1-smooth(.9,1.2,g.t):1);
   const jump=g.leapt?0:smooth(1.05,.80,eta)*smooth(-.05,.10,eta);
   const moving=bump<.75||swim>.01||jump>.01||gone>0||app.blend>0;
   const key=[g.score,ceil(g.time*4),w,h,a.top,a.bottom].join();
   if(!moving&&key===app.hudKey)return;
   app.hudKey=moving?'':key;
   c.setTransform(app.k,0,0,app.k,0,0);c.clearRect(0,0,w,h);
   if(after>0)B.sunburst(c,w,h,g.t-g.end-OUTRO,smooth(0,OUTRO*.92,after));
   if(gone<1){
     const {felt,coin,text,rect,dial,hint,cream}=B;
     c.save();c.globalAlpha=1-gone;
     const cx=w/2,y=a.top+26,x1=a.left+14,x2=w-38-a.right,wide=g.score>99?90:80;
     felt(c,x1+wide/2,y+4,wide,37);
     coin(c,x1+22,y+4,11.61+3.29*exp(-9.41*bump),-.035+.41*exp(-8*bump));
     text(c,x1+40+(wide-44)*.5,y+5.1,String(g.score),18.93,cream,1.3);
     dial(c,cx,a.top+47,40.6,g);
     felt(c,x2,y+4,39,39);
     for(const k of [-1,1])rect(c,x2+k*4.35,y+4,4.72,16.44,2.28,cream);
     hint(c,cx,h-a.bottom-41,'Swipe to steer!',swim,false,g.t);
     if(swim<.02)hint(c,cx,h-a.bottom-41,'Swipe up to jump!',jump,true,g.t);
     c.restore();
   }
   if(app.blend>0){                  // out of the camera's way round him, into the ride
     c.save();c.globalAlpha=smooth(0,1,app.blend);B.storyFrame(app,w,h);c.restore();
   }
 }
 Object.assign(B,{HUSH,REACH,waits,early,setOff,moves,watch,Film,Journey,FilmRide,FilmPaint,filmHud,LEAP,filmLift:lift});
})(typeof BW==='undefined'?require('./track.js'):BW);
