'use strict';
((B)=>{
 const {starts,roomAt,MAX_X,FINISH,LIMIT,clamp,smooth,mix,ease}=B;
 const {abs,sin,cos,max,min,PI}=Math;
 const SPEED=18.35, DURATION=1.42, HEIGHT=2.30, SURGE=.34;
 const pace=[SPEED,19.59,25.87,19.1];
 const jumpAt=t=>4*HEIGHT*clamp(t/DURATION)*(1-clamp(t/DURATION));
 const sockX=(sock,t)=>sock.x+.32*sin(t*2.6+sock.s);
 const heart=[];
 {
   const pts=[];let length=0;
   for(let j=0;j<=256;j++){
     const a=2*PI*j/256,x=1.88*sin(a)**3,y=2.13+.108*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a));
     if(j)length+=Math.hypot(x-pts[j-1].x,y-pts[j-1].y);
     pts.push({x,y,length});
   }
   for(let i=0;i<16;i++)heart.push(pts.find(p=>p.length>=length*i/16));
 }
 // The course line guides the player through the obstacles. A second,
 // independent list handles simultaneous pickups at different heights.
 function makeButtons(route,waves,socks){
   const buttons=[],shapes=route.filter(b=>b.shape);
   function add(s,x,y,kind,index=0){
     buttons.push({s,x,y,kind,index,taken:false});
   }
   for(const b of route){
     if(!b.shape){add(b.s,b.x,b.y,b.y?'arc':'path');continue}
     // A shape is a sweep of individual buttons. Entering the centre
     // plays a rising scale as each one bursts at its own world position.
     for(let i=0;i<16;i++)add(b.s,b.x,0,b.shape,i);
   }
   // An easy centre line crosses every room. Keep the middle clear of
   // duplicates wherever the main zigzag already passes through it.
   const near=(s,x,y)=>buttons.some(b=>Math.abs(b.s-s)<2.28&&Math.abs(b.x-x)<1.02&&Math.abs(b.y-y)<.66);
   for(let s=4;s<FINISH-1;s+=4.45){
     if(waves.some(w=>abs(w.s-s)<5.3)||near(s,0,0)||shapes.some(b=>abs(s-b.s)<3.3))continue;
     const sock=socks.find(b=>abs(b.s-s)<2.9&&abs(b.x)<1);
     const x=sock?(sock.x<0?1.46:-1.46):0;
     if(!near(s,x,0))add(s,x,0,'middle');
   }
   // Distinct chains run just inside the reachable margins. Leave gaps
   // at obstacles so a bonus never hides a sock or cuts into the heart.
   for(let room=0;room<4;room++){
     const start=starts[room],end=starts[room+1];
     for(let j=0;start+16+57*j<end-19;j++){
       const side=(j+room)%2?-1:1;
       for(let i=0;i<8;i++){
         const s=start+16+57*j+3.3*i,x=side*(2.17+.36*sin(i*PI/7));
         if(s>end-4||near(s,x,0)||waves.some(w=>abs(w.s-s)<9)||
           shapes.some(b=>abs(b.s-s)<10)||socks.some(o=>abs(o.s-s)<6))continue;
         add(s,x,0,'edge');
       }
     }
   }
   // Optional aerial lines over the quieter stretches, separate from
   // the arcs over mandatory foam crests.
   for(const [s,x,speed] of [[65,0,24],[350,.18,19.6],[585,0,20],[861,1.18,26],[1001,-1.65,34.6],[1135,-1.44,19.2],[1166,1.54,13.5]]){
     for(let i=-3;i<=3;i++){
       const t=i*.146;
       add(s+t*speed,x,jumpAt(DURATION/2+t)+.12,'high');
     }
   }
   return buttons.sort((a,b)=>a.s-b.s);
 }
 function shapePoint(b,t){
   if(b.kind==='heart'){
     const q=heart[b.index],z=(q.y-1.89)*1.83;
     return {x:q.x*1.17,y:.29+.094*(z+2.7),z};
   }
   const q=b.index/16,a=q*2*PI*1.54+t*.81,r=.21+1.61*q;
   return {x:r*cos(a),y:2.08+r*sin(a)};
 }
 function makeCourse() {
   const route=[], rings=[], waves=[], socks=[];
   let o=0;
   function button(s,x,y=0,shape=''){route.push({s:o+s,x,y,shape,taken:false})}
   function row(start,stop,count,xFn){
     for(let i=0;i<count;i++){
       const a=i/(count-1);
       button(mix(start,stop,a),xFn(a));
     }
   }
   function line(start,stop,count,a,b){row(start,stop,count,t=>mix(a,b,smooth(0,1,t)))}
   function zig(start,stop,count,amp){row(start,stop,count,t=>amp*2/PI*Math.asin(sin(t*4*PI)))}
   function gate(s,x){rings.push({s:o+s,x,hit:false})}
   function sock(s,x){socks.push({s:o+s,x,hit:false})}
   function crest(s,x,speed){
     waves.push({s:o+s,x,hit:false});
     for(let i=-3;i<=3;i++){
       const t=i*.15;
       button(s+t*speed,x,jumpAt(DURATION*.5+t)+.16);
     }
   }
   // Wash teaches steering, a ring and a jump before the first stray sock.
   row(6.8,41,13,t=>-1.66*sin(1.60*PI*t)*(.78+.34*sin(PI*t)));
   gate(46,1.27);
   line(53,81,8,1.27,-.30);
   crest(103,-.30,24);
   row(123,176,16,t=>-(.26+1.64*sin(2.23*PI*t)));
   sock(157,.06);gate(184,-1.48);
   line(191,216,7,-1.48,.33);
   crest(239,.33,24);
   row(260,305,19,t=>.33*(1-t)+1.51*sin(t*2*PI));
   // Bubble Cavern. Follow the zigzag into the falls and catch the heart.
   o=starts[1];
   line(5,24,7,-.68,0);
   zig(32,88,19,1.42);
   line(91,134,14,0,.08);
   line(137,153,6,.08,0);
   gate(157,0);
   line(164,192,9,0,-.73);
   line(195,203,4,-.73,0);
   button(211,0,0,'heart');
   row(222,259,13,t=>1.56*sin(2*PI*t));sock(251,.74);
   line(264,306,12,0,0);
   // Spin starts with a jump between rings, then a slalom and six gates.
   o=starts[2];
   line(11,41,6,0,-1.32);
   for(const s of [48,99])gate(s,-1.32);
   line(51,56,2,-1.32,-1.32);crest(75,-1.32,34);
   line(94,114,5,-1.32,-1.32);
   line(119,139,4,-1.32,.4);
   crest(162,.4,33);
   row(188,258,15,t=>.4*(1-t)+1.81*sin(2*PI*t));
   sock(205,-.32);sock(241,.31);
   button(279,0,0,'spiral');
   line(292,315,5,0,.28);
   for(const s of [320,345,370,395,420,445])gate(s,.28);
   line(322,446,30,.28,.28);line(450,461,3,.28,0);
   // Done. The slowing current carries the final row through the door.
   o=starts[3];
   row(5,64,21,t=>-1.69*sin(t*PI*2.16)*(.6+.4*sin(t*PI)));
   line(67,79,5,-.55,0);
   row(81.3,110.94,20,()=>0);
   return {route,rings,waves,socks,buttons:makeButtons(route,waves,socks)};
 }
 class Ride {
   constructor(emit=()=>{}){
     this.emit=emit;this.reset();
   }
   reset(){
     this.s=0;this.x=this.target=this.follow=this.vx=this.roll=0;
     this.arrival=0;this.t=0;this.time=LIMIT;this.stage=0;this.status='riding';
     this.orbit=0;this.speed=SPEED;this.boost=this.charged=this.slow=0;
     this.score=this.combo=this.jump=this.flash=0;this.air=-1;this.jumpBuffer=0;
     this.lastButton=-10;this.lastLaunch=-10;this.lastLand=-10;this.lastBump=-10;
     this.lastRing=-10;this.perfect=0;this.boosters=0;this.bumps=0;
     this.fx=[];this.events=[];this.trail=[];this.nextButton=0;
     Object.assign(this,makeCourse());
   }
   steer(distance){
     this.target=clamp(this.target+distance,-MAX_X,MAX_X);
   }
   leap(){
     if(this.status!=='riding')return;
     if(this.air>=0){
       if(this.air>DURATION-.17)this.jumpBuffer=.18;
       return;
     }
     this.lastLaunch=this.t;this.air=0;
     this.effect('launch',this.s,this.x,0,1.1);
     this.emit('jump');
   }
   bump(s,base){
     // The first bump stays forgiving. Further hits prolong the drag.
     // The next boost ring always cancels it, even on a difficult run.
     this.slow=base+min(3.6,1.2*this.bumps);
     this.charged=0;this.lastBump=this.t;
     this.effect('miss',s,this.x,0,.9);this.emit('bump');this.combo=0;this.bumps++;
   }
   effect(type,s,x,y,duration=.62){
     this.fx.push({type,s,x,y,t:this.t,duration,seed:this.score*31+Math.floor(13*s)});
   }
   atTail(metres){
     const a=this.trail;
     if(!a.length)return this.x;
     let i=a.length-1;const s=this.s-metres;
     if(s>=a[i].s)return this.x;
     // Binary search limits the work for the water shader's wake profile.
     let l=0,r=i;
     while(l+1<r){const k=(l+r)>>1;if(a[k].s<=s)l=k;else r=k;}
     if(s<=a[l].s)return a[l].x;
     return mix(a[l].x,a[r].x,(s-a[l].s)/Math.max(.001,a[r].s-a[l].s));
   }
   step(dt){
     // The first animation frame after start, resume and tab changes has
     // no elapsed time. Leave velocity and camera roll intact in that case.
     if(this.status!=='riding'||!Number.isFinite(dt)||dt<=0)return;
     // Bound the substep even if the display misses a refresh.
     const n=max(1,Math.ceil(dt*120-1e-7));
     for(let i=0;i<n&&this.status==='riding';i++)this.integrate(dt/n);
   }
   integrate(dt){
     this.t+=dt;this.time=max(0,LIMIT-this.t);
     this.charged=max(0,this.charged-dt);this.slow=max(0,this.slow-dt);
     this.boost=mix(this.boost,smooth(0,.94,this.charged),ease(dt,this.charged?7.6:3.6));
     this.speed=pace[this.stage]*(1+SURGE*this.boost)*(1-.50*smooth(0,.7,this.slow));
     const old=this.s;
     if(this.stage===3){
       this.arrival=min(B.ARRIVAL,this.arrival+dt);
       this.s=starts[3]+B.homeDistance(this.arrival);
       this.speed=(this.s-old)/dt;
       // Guide even an edge rider through the centre of the open door.
       this.target*=Math.exp(-dt*7*smooth(B.DOOR-8,B.DOOR-4,this.s));
       if(old<B.DOOR-18.9&&this.s>=B.DOOR-18.9)this.emit('unlock');
       if(old<B.DOOR&&this.s>=B.DOOR)this.emit('threshold');
     }else this.s+=dt*this.speed;
     const stage=roomAt(this.s);
     if(stage>this.stage){
       this.stage=stage;
       // Let the final boost fade as the slide enters the gold hall.
       if(stage===3){this.charged=0;this.arrival=(this.s-starts[3])/25}
       this.emit('room',stage);if(stage!==1)this.emit('splash');
     }
     if(old<B.CAVERN&&this.s>=B.CAVERN)this.emit('splash');
     const last=this.x;
     this.x+=clamp((this.target-this.x)*ease(dt,13),-dt*6.7,dt*6.7);
     this.vx=mix(this.vx,(this.x-last)/dt,ease(dt,12.5));
     this.follow=mix(this.follow,this.x,ease(dt,7.8));
     this.roll=mix(this.roll,-.021*this.vx,ease(dt,6.6));
     if(this.air>=0){
       this.air+=dt;
       this.jump=jumpAt(this.air);
       if(this.air>=DURATION){
         this.air=-1;this.jump=0;this.lastLand=this.t;
         this.effect('land',this.s,this.x,0,1.18);this.emit('splash');
         if(this.jumpBuffer>0)this.leap();
       }
     }
     this.jumpBuffer=max(0,this.jumpBuffer-dt);
     const a=this.trail;
     if(!a.length||this.s-a[a.length-1].s>.106)a.push({s:this.s,x:this.x,h:this.jump});
     while(a.length&&a[0].s<this.s-11)a.shift();
     for(let e of this.rings) if(old<e.s&&this.s>=e.s){
       if(abs(this.x-e.x)<1.17&&this.jump<2.52){
         e.hit=true;this.boosters++;this.charged=3.65;this.slow=0;
         this.effect('boost',e.s,e.x,1.55,.8);this.lastRing=this.t;this.emit('boost');
       }else this.emit('missRing');
     }
     for(const lip of B.falls)if(old<lip+15&&this.s>=lip+15){
       this.effect('plunge',this.s,this.x,0,.85);
       this.effect('land',this.s,this.x,0,1.18);this.lastLand=this.t;this.emit('splash');
     }
     for(const sock of this.socks)if(old<sock.s&&this.s>=sock.s&&abs(this.x-sockX(sock,this.t))<.89&&this.jump<1.32){
       sock.hit=true;this.bump(sock.s,2.06);
     }
     for(let w of this.waves) if(old<w.s&&this.s>=w.s){
       if(this.jump<.9){
         this.bump(w.s,2.12);
       }else{
         this.perfect++;w.hit=true;this.emit('clear');
       }
     }
     for(let i=this.nextButton;i<this.buttons.length;i++){
       const b=this.buttons[i],d=b.s-this.s;
       if(d>5.2)break;
       if(d<-.66||b.taken){
         if(i===this.nextButton)this.nextButton++;
         continue;
       }
       const shape=b.kind==='heart'||b.kind==='spiral';
       if(shape){
         // Staggered pickup planes keep the entire outline legible on
         // approach. No button is ever moved to Pip's position.
         let offset=4.9-.265*b.index;
         if(b.kind==='heart'){
           // Start at the near tip. The two lobes pop away from the rider.
           const n=(b.index+8)%16,k=n<9?n*2:2*(16-n)-1;
           offset=5.14-.24*k;
         }
         if(d>offset||abs(this.x-b.x)>1.32)continue;
       }else if(d>1.12||abs(this.x-b.x)>.79||abs(this.jump-b.y)>(b.y?1.14:.74))continue;
       const p=shape?shapePoint(b,this.t):{x:0,y:.19+b.y};
       b.taken=true;this.score++;this.lastButton=this.t;
       this.effect('gold',b.s+(p.z||0),b.x+p.x,p.y,.36);
       if(shape&&b.index===(b.kind==='heart'?0:15))this.emit('clear');
       this.emit('button',this.combo++);
     }
     while(this.fx.length&&this.t-this.fx[0].t>1.20)this.fx.shift();
     if(this.s>=FINISH){this.status='home';this.s=FINISH;this.emit('home')}
     else if(this.time<=0){this.status='late';this.emit('late')}
   }
 }
 // Pointer deltas are relative to the playfield, never quantized into lanes.
 class Drag {
   constructor(game){this.game=game;this.cancel()}
   cancel(){this.id=null;this.axes=0}
   down(id,x,y,width,height,time){
     if(this.id!==null)return;
     this.id=id;this.startX=this.x=x;this.startY=this.y=y;
     this.lastY=y;this.lastT=time;this.scale=1/Math.min(width,height*.64);
     this.axes=0;
   }
   move(id,x,y,time){
     if(id!==this.id)return;
     const dx=(x-this.x)*this.scale,up=(this.startY-y)*this.scale,
       side=abs(x-this.startX)*this.scale,quick=(this.lastY-y)*this.scale;
     // An upward flick can follow a steering drag without lifting the finger.
     if(this.axes!==2 && ((up>.075 && up>side*.91)||
          (quick>.078 && quick>abs(dx)*1.2))){
       this.game.leap();this.axes=2;this.x=x;
     }else if(this.axes===1||side>.012||this.axes===2){
       if(this.axes!==2)this.axes=1;
       if(this.axes!==2||abs(dx)>.002)this.game.steer(dx*8.7);
       this.x=x;
     }
     if(time-this.lastT>106||y>this.lastY){this.lastT=time;this.lastY=y}
     this.y=y;
   }
   up(id,x,y,time){if(id===this.id){this.move(id,x,y,time);this.cancel()}}
 }
 Object.assign(B,{Ride,Drag,SPEED,DURATION,HEIGHT,SURGE,jumpAt,makeCourse,sockX,pace,shapePoint});
})(typeof BW==='undefined'?require('./track.js'):BW);
