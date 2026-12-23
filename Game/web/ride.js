'use strict';
// The ride: everything that is counted and decided. It knows nothing about pictures or sounds and always moves in the same small steps,
// so it plays the same on a fast and on a slow phone. What happens is told through tell(name, value) and collected in this.news for the painter.
((B)=>{
 const {PI,TAU,clamp,mix,smooth}=B,{sin,cos,min,max,abs,exp,hypot}=Math,C=B.course;
 const TICK=1/120;
 const LIMIT=[44,44,44],EXTRA=2,LOSS=2;     // seconds: what a world begins with, what a star hoop gives, what a roll takes
 const SHARE=.62;                           // so many of a world's coins give its star
 class Ride {
   constructor(tell){
     this.tell=tell||(()=>{});this.free=C.reach;this.total=[0,1,2].map(w=>C.coins.filter(c=>c.world===w).length);
     this.keep=[0,0,0];this.stars=[false,false,false];this.reset(0);
   }
   // Begin at a world. only: practise just this one. Coins and stars of the worlds before it stay.
   reset(world=0,only=false){
     this.first=world;this.only=only;this.alone=only;
     for(let w=0;w<3;w++)if(w>=world||only){this.keep[w]=0;this.stars[w]=false}
     this.t=0;this.clock=0;this.left=0;this.x=this.aim=this.vx=0;this.h=this.vh=0;this.air=null;this.want=0;this.v=C.SPEED*.55;
     this.boost=0;this.dizzy=0;this.pull=0;this.push=0;this.lean=0;this.squash=0;this.vs=0;this.steered=0;this.leapt=0;this.news=[];this.bumped=null;this.idle=0;this.combo=0;
     this.got=new Uint8Array(C.coins.length);this.fly=[];this.passed=new Uint8Array(C.hoops.length);this.met=new Uint8Array(C.rolls.length);this.tumble=C.rolls.map(()=>0);this.wet=new Uint8Array(C.jets.length);
     this.trail=[];this.enter(world,world?C.starts[world]-14:0);
     return this;
   }
   enter(world,s){
     this.world=world;this.time=this.limit=LIMIT[world];this.status='riding';
     if(s!==undefined){this.s=s;this.trail=[];for(let i=60;i>=0;i--)this.trail.push(s-i*.5,0,1)}
     // coins behind him are gone
     for(const c of C.coins)if(c.s<this.s-1)this.got[c.id]=this.got[c.id]||2;
   }
   get score(){return this.keep[0]+this.keep[1]+this.keep[2]}
   get end(){return this.only?C.gates[this.first]+(this.first<2?16:0):C.END}
   get part(){return clamp((this.s-C.starts[this.world])/(C.starts[this.world+1]-C.starts[this.world]))}      // how far through this world
   say(name,value,more){this.tell(name,value);this.news.push({name,value,...more,s:this.s,x:this.x,h:this.h,clock:this.clock})}
   steer(d){if(this.status==='riding'){this.aim=clamp(this.aim+d,-this.free,this.free);this.steered+=abs(d)}}
   goto(x){if(this.status==='riding'){this.aim=clamp(x,-this.free,this.free);this.steered+=1}}
   leap(){if(this.status==='riding'){this.want=.24;this.leapt++}}
   get jump(){return this.h}
   jumping(time,high,great=false){this.air={t:0,time,high,great};this.want=0;this.say(great?'great':'jump',0)}
   step(dt){
     if(this.status!=='riding')return;
     this.left+=min(dt,.25);
     while(this.left>=TICK-1e-9&&this.status==='riding'){this.left-=TICK;this.tick(TICK)}
   }
   tick(h){
     const w=this.world,here=C.at(this.s);
     this.t+=h;this.clock+=h;this.time-=h;
     // speed: the river's own, faster downhill and after a star hoop, slow after a bump
     this.boost=max(0,this.boost-h);this.dizzy=max(0,this.dizzy-h);this.pull=max(0,this.pull-h);
     const down=clamp(-sin(here.fall)/.56,0,1),goal=(C.SPEED+5.5*down+(this.boost>0?5.2*smooth(0,.7,this.boost):0))*(this.dizzy>0?.52:1);
     this.v+=(goal-this.v)*(1-exp(-h*(this.dizzy>0?7:goal>this.v?1.9:1.3)));
     const s0=this.s;this.s+=this.v*h;const s1=this.s;
     // steering: he follows the finger like on a soft spring; a current pushes him aside unless he leans against it
     let push=0;for(const c of C.currents)if(s1>c.s&&s1<c.s+c.len)push=c.push*smooth(0,5,s1-c.s)*smooth(0,5,c.s+c.len-s1);
     this.push+=(push-this.push)*(1-exp(-h*8));
     if(this.push)this.aim=clamp(this.aim+this.push*1.55*h,-this.free,this.free);
     const om=this.air?9.5:12,ax=om*om*(this.aim-this.x)-2*.92*om*this.vx+this.push*9;
     this.vx+=ax*h;this.x+=this.vx*h;
     if(abs(this.x)>this.free+.12){this.x=clamp(this.x,-this.free-.12,this.free+.12);this.vx*=.4}
     this.lean+=(clamp(this.vx*.062+here.bend*2.1+this.push*.07,-.50,.50)-this.lean)*(1-exp(-h*11));
     // jumping: a swipe a moment too early still counts
     this.want=max(0,this.want-h);
     if(this.air){
       const a=this.air;a.t+=h;const k=a.t/a.time;this.h=4*a.high*k*(1-k);
       if(k>=1){const great=a.great;this.h=0;this.air=null;this.vs=-(great?7.5:4.6);this.say('land',great?1:0)}
     }else if(this.want>0)this.jumping(C.LEAP.time,C.LEAP.high);
     // the fur gives way when he lands and springs back
     this.vs+=(-190*this.squash-13*this.vs)*h;this.squash+=this.vs*h;
     this.meet(s0,s1);
     // the way he came, for the rainbow behind him
     const tr=this.trail,n=tr.length;if(!n||s1-tr[n-3]>.5){tr.push(s1,this.x,this.h>.12?0:1);if(tr.length>240)tr.splice(0,30)}
     if(w<2&&s1>=C.gates[w]&&!this.only){
       this.star(w);const over=this.time;this.world=w+1;this.time=this.limit=LIMIT[w+1];this.over=over;this.say('gate',w+1);
     }else if(w<2&&s1>=C.gates[w]&&s0<C.gates[w])this.say('gate',w+1);
     if(s1>=this.end){if(!this.only||this.first===2)this.star(this.world);else this.star(this.first);this.status=this.only&&this.first<2?'done':'home';this.say(this.status,this.score)}
     else if(this.time<=0){this.time=0;this.status='late';this.say('late',0)}
   }
   star(w){if(!this.stars[w]&&this.keep[w]>=this.need(w)){this.stars[w]=true;this.say('star',w)}}
   need(w){return Math.ceil(this.total[w]*SHARE)}
   take(c){
     if(this.got[c.id])return;this.got[c.id]=1;this.keep[c.world]++;this.combo=this.clock-(this.last??-9)<.6?this.combo+1:0;this.last=this.clock;
     this.say('coin',this.combo,{coin:c.id});this.star(c.world);
   }
   meet(s0,s1){
     const near=(list,from,to,f)=>{for(const o of list){if(o.s<from)continue;if(o.s>to)break;f(o)}};
     // coins. After a star hoop they fly to him by themselves.
     const magnet=this.pull>0;
     near(C.coins,s0-.6,s1+(magnet?9:.9),c=>{
       if(this.got[c.id])return;
       if(magnet&&c.h<4){if(!this.fly.some(f=>f.c===c))this.fly.push({c,t:0});return}
       if(abs(c.x-this.x)<1.02&&abs(c.h-this.h)<1.2&&c.s<s1+.7)this.take(c);
     });
     for(const f of this.fly){f.t+=TICK;if(f.t>.26||f.c.s<s1+.3){this.take(f.c);f.done=true}}
     if(this.fly.length&&this.fly[0].done)this.fly=this.fly.filter(f=>!f.done);
     near(C.rolls,s0-.2,s1+.55,r=>{
       if(this.met[r.id]||this.world!==r.world&&!this.only)return;
       const x=C.spot(r,this.clock),side=abs(this.x-x)<r.wide+.42;
       if(side&&this.h<.62&&r.s<s1+.5){
         this.met[r.id]=2;this.tumble[r.id]=this.clock;this.bumped=this.clock;this.time-=LOSS;this.dizzy=.75;this.boost=0;this.v*=.55;this.vs=-3.2;this.say('bump',-LOSS,{roll:r.id});
       }else if(r.s<=s1){this.met[r.id]=1;if(side)this.say('clear',0,{roll:r.id})}
     });
     near(C.hoops,s0,s1,o=>{
       if(this.passed[o.id])return;
       if(abs(this.x-o.x)<1.42&&this.h<2.7){this.passed[o.id]=1;this.boost=2.7;this.pull=2.7;this.time=min(this.time+EXTRA,99);this.say('hoop',EXTRA,{hoop:o.id})}
       else this.passed[o.id]=2;
     });
     near(C.jets,s0,s1,j=>{if(!this.wet[j.id]&&abs(this.x-j.x)<.75&&this.h<1.6){this.wet[j.id]=1;this.say('shower',j.side)}});
     near(C.ramps,s0,s1,r=>{if(abs(this.x)<r.wide)this.jumping(r.time,r.high,true)});
   }
 }
 B.Ride=Ride;B.RIDE={TICK,LIMIT,EXTRA,LOSS,SHARE};
 if(typeof module!=='undefined')module.exports=B;
})(typeof BW==='undefined'?require('./course.js'):BW);
