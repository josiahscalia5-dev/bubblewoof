'use strict';
// One picture of the ride, from the back wall to the drops on the glass. (The second half of the painter.)
((B)=>{
 const {PI,TAU,clamp,mix,smooth,hash}=B,{sin,cos,min,max,abs,floor,sqrt,hypot,exp,atan2}=Math,C=B.course;
 const {COUNT,LENS,SEAT,AWAY,OVER,TALL,dot,add,times,cross,unit,blend}=B.painterParts;
 const LIGHT=[ // what each world's light does to him, to laundry, to drops: from below, on his edges, in his shade; laundry
   {glow:[1.0,.62,.95],rim:[.62,.42,1.0],shade:[.80,.66,.98],cloth:[.98,.92,1.06],drop:[.86,.95,1.1],foam:[.60,.74,1.06]},
   {glow:[.12,.75,1.1],rim:[.22,.80,1.15],shade:[.50,.70,1.0],cloth:[.72,.92,1.04],drop:[.62,.92,1.12],foam:[.58,.86,1.06]},
   {glow:[1.1,.55,.42],rim:[1.1,.42,.85],shade:[.98,.60,.80],cloth:[1.04,.86,.98],drop:[1.1,.84,.95],foam:[1.0,.72,.94]}];
 const P=B.Painter.prototype;

 // ---- everything that flies: drops, mist, sparkles. Places are river places: s along, x across, h above the water ----
 P.throw_=function(pic,s,x,h,vs,vx,vh,life,size,o={}){if(pic==='drop'){o={...o,glow:true};size*=.8}if(this.bits.length<520)this.bits.push({pic,s,x,h,vs,vx,vh,life,t:0,size,grow:0,fall:9,r:1,g:1,b:1,a:1,turn:0,spin:0,glow:false,drag:.6,...o})};
 P.live=function(dt){
   for(const b of this.bits){b.t+=dt;b.vh-=b.fall*dt;const k=exp(-b.drag*dt);b.vs*=k;b.vx*=k;b.s+=b.vs*dt;b.x+=b.vx*dt;b.h+=b.vh*dt;b.turn+=b.spin*dt;b.size+=b.grow*dt;if(b.h<-.05&&b.fall>2)b.t=b.life}
   if(this.bits.length)this.bits=this.bits.filter(b=>b.t<b.life);
 };
 P.news=function(g){
   const rnd=this.rnd,L=this.light;
   for(const n of g.news.splice(0)){
     if(g.clock-n.clock>.3)continue;                    // long over: the picture stood still meanwhile
     if(n.name==='coin'){
       const c=C.coins[n.coin];if(!c)continue;this.flash=max(this.flash,.25);const y=g.h+.65;
       for(let k=0;k<9;k++){const a=k/9*TAU+rnd(),v=1.6+2.4*rnd();this.throw_(k%3?'star':'spark',g.s+.2,g.x+cos(a)*.25,y+sin(a)*.25,g.v*.86,cos(a)*v,sin(a)*v+1,.42+.3*rnd(),k%3?.13+.12*rnd():.5,{fall:3,r:1.5,g:1.12,b:.45,glow:true,spin:6*(rnd()-.5)})}
       this.throw_('glow',g.s+.9,g.x,y,g.v*1.02,0,.4,.24,1.2,{fall:0,r:1.5,g:.95,b:.30,a:.42,glow:true,grow:2.4});
     }else if(n.name==='land'){
       const big=n.value?1.5:1;this.crown={t:0,big};this.shake=.16*big;
       for(let k=0;k<46*big;k++){const side=k%2?1:-1,v=(1.6+3.6*rnd())*big;this.throw_('drop',g.s-.1+.5*rnd(),g.x+side*(.25+.3*rnd()),.08,g.v*(.55+.4*rnd()),side*v,(2.2+4*rnd())*sqrt(big),.5+.5*rnd(),.05+.10*rnd()*rnd(),{...this.wetTone(),a:.95})}
       for(let k=0;k<10;k++){const side=k%2?1:-1;this.throw_('mist',g.s-.1,g.x+side*.4,.2,g.v*.8,side*(1+2*rnd()),1.2*rnd()+.4,.7,.7,{fall:1.4,grow:1.6,...this.wetTone(),a:.5})}
     }else if(n.name==='jump'||n.name==='great'){
       for(let k=0;k<22;k++){const side=k%2?1:-1;this.throw_('drop',g.s-.3*rnd(),g.x+side*(.1+.35*rnd()),.05,g.v*(.5+.3*rnd()),side*(.4+1.7*rnd()),1.8+2.6*rnd(),.45+.4*rnd(),.05+.08*rnd(),{...this.wetTone()})}
     }else if(n.name==='bump'){
       this.shake=.30;this.flash=max(this.flash,.2);
       for(let k=0;k<40;k++){const a=rnd()*TAU,v=1.5+4*rnd();this.throw_('drop',g.s+.5,g.x+cos(a)*.3,.3,g.v*.7+3*rnd(),cos(a)*v,1.5+4.4*rnd(),.5+.5*rnd(),.06+.10*rnd(),{...this.wetTone()})}
       for(let k=0;k<7;k++){const a=k/7*TAU;this.throw_('star',g.s,g.x+cos(a)*.4,1.45,g.v*.9,cos(a)*1.3,.7+sin(a)*.5,.8,.22,{fall:.6,r:1.4,g:1.2,b:.5,spin:5})}
     }else if(n.name==='hoop'){
       this.flash=1;
       for(let k=0;k<34;k++){const a=k/34*TAU,v=2+3*rnd();this.throw_(k%2?'star':'spark',g.s+1,C.hoops[n.hoop].x+cos(a)*1.45,1.2+sin(a)*1.45,g.v*(.7+.3*rnd()),cos(a)*v,sin(a)*v,.6+.5*rnd(),k%2?.2+.2*rnd():.8,{fall:2,r:1.5,g:1.1,b:.45,glow:true,spin:5*(rnd()-.5)})}
     }else if(n.name==='shower'){
       for(let k=0;k<26;k++){const a=rnd()*TAU,v=1+2.6*rnd();this.throw_('drop',g.s+.1,g.x+cos(a)*.25,1.25,g.v*.9,cos(a)*v,1+2.4*rnd(),.5+.4*rnd(),.05+.08*rnd(),{...this.wetTone()})}
     }else if(n.name==='gate'){this.flash=max(this.flash,.7)}
   }
 };
 P.wetTone=function(){const c=this.light.drop;return {r:c[0],g:c[1],b:c[2]}};
 // foam and drops he throws up all the time while he sits on the water
 P.spray=function(g,dt){
   const rnd=this.rnd,on=g.h<.1,fast=clamp(g.v/15,0,1.5);
   if(on)for(let k=0,n=dt*(46+70*abs(g.vx)*.12)*fast+rnd();k<floor(n);k++){
     const side=rnd()<.5-clamp(g.vx*.06,-.3,.3)?1:-1;this.throw_('drop',g.s+.12-.35*rnd(),g.x+side*(.34+.10*rnd()),.05,g.v*(.62+.25*rnd()),side*(.5+1.5*rnd()),1.1+2.2*rnd()*fast,.35+.35*rnd(),.035+.07*rnd()*rnd(),{...this.wetTone(),a:.9})}
   if(g.boost>0&&rnd()<dt*40)this.throw_('star',g.s-.2,g.x+(rnd()-.5)*.7,.2+rnd(),g.v*.72,(rnd()-.5)*1.5,.8*rnd(),.6,.16+.14*rnd(),{fall:.5,r:1.4,g:1.05,b:.5,glow:true,spin:4*(rnd()-.5)});
 };
 P.rnd=Math.random;

 // ---- one picture ----
 P.draw=function(g,motion,aspect){
   const gl=this.gl,dt=clamp(motion-this.clock,0,.1),fresh=motion<this.clock-.001;this.clock=motion;if(gl.isContextLost())return;
   this.intro=max(0,this.intro-dt/1.4);                 // out of the opening film's frame into the ride's
   if(fresh){this.bits=[];this.crown=null;this.shake=0;this.flash=0;this.pom=[0,0];this.arms=[0,0,0,0]}
   this.flash=max(0,(this.flash||0)-dt*2.6);this.shake=max(0,(this.shake||0)-dt*.6);
   const f=this.frame=this.frame||{};f.time=motion;f.g=g;f.rush=(f.rush||0)+(clamp(g.boost,0,1)-(f.rush||0))*(1-exp(-dt*5));if(fresh)f.rush=0;
   const w=C.world(g.s),next=C.gates[w],near=smooth(26,0,next-g.s),l0=LIGHT[w],l1=LIGHT[min(2,w+1)];
   this.light={};for(const k in l0)this.light[k]=l0[k].map((v,i)=>mix(v,l1[k][i],near*.8));
   this.news(g);this.spray(g,dt);this.live(dt);if(this.crown){this.crown.t+=dt;if(this.crown.t>.62)this.crown=null}
   this.look(g,aspect);
   // the third world turns round him; the drum before it only rocks a little
   const seen=this.calm?.35:1;this.spinRate=[.004,.010,.075*seen*(1-.85*smooth(C.END-120,C.END-10,g.s))];for(let k=0;k<3;k++)this.spin[k]=(this.spin[k]+this.spinRate[k]*dt)%1;
   const o=this.prepare(),W=this.width,H=this.height;
   this.units.forEach((t,i)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t)});
   gl.bindFramebuffer(gl.FRAMEBUFFER,this.soft);gl.viewport(0,0,W,H);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(true);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);
   gl.clearColor(...[[.036,.41,.83],[.04,.52,.81],[.83,.34,.48]][C.world(min(C.END-1,this.frame.way+COUNT*C.STEP-20))],1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
   this.solid(g);this.clear_(g);
   gl.bindVertexArray(null);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.depthMask(true);
   // from the soft sheet to a flat one, then the glow, then the glass
   gl.bindFramebuffer(gl.READ_FRAMEBUFFER,this.soft);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,o.flat.f);gl.blitFramebuffer(0,0,W,H,0,0,W,H,gl.COLOR_BUFFER_BIT,gl.NEAREST);gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER,[gl.COLOR_ATTACHMENT0,gl.DEPTH_ATTACHMENT]);
   const pass=(name,to,from,more)=>{const {p,u}=this.tools[name];gl.useProgram(p);gl.bindFramebuffer(gl.FRAMEBUFFER,to?to.f:null);gl.viewport(0,0,to?to.w:W,to?to.h:H);gl.activeTexture(gl.TEXTURE8);gl.bindTexture(gl.TEXTURE_2D,from.t);gl.uniform1i(u.tPic,8);if(u.uPx)gl.uniform2f(u.uPx,1/from.w,1/from.h);if(more)more(u);gl.bindVertexArray(this.empty);gl.drawArrays(gl.TRIANGLES,0,3)};
   pass('bright',o.glow[0],o.flat);for(let k=1;k<o.glow.length;k++)pass('down',o.glow[k],o.glow[k-1]);
   gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);for(let k=o.glow.length-1;k>0;k--)pass('up',o.glow[k-1],o.glow[k],u=>gl.uniform1f(u.uMix,.80));gl.disable(gl.BLEND);
   pass('last',null,o.flat,u=>{gl.activeTexture(gl.TEXTURE9);gl.bindTexture(gl.TEXTURE_2D,o.glow[0].t);gl.uniform1i(u.tGlow,9);gl.uniform4f(u.uTone,.30,1+.05*this.flash,.26,this.white||0);gl.uniform3f(u.uWash,1,.93,.78)});
   gl.bindVertexArray(null);gl.activeTexture(gl.TEXTURE0);
 };

 // ---- what one cannot see through ----
 P.solid=function(g){
   const gl=this.gl,f=this.frame,rows=[f.cs-2,min(168,C.END+190-f.cs)],flow=f.time*3.2;let u;
   // coins
   this.coin.n=0;
   for(const c of C.coins){
     if(c.s<f.cs+.3)continue;if(c.s>f.cs+130)break;if(g.got[c.id]===1)continue;
     let s=c.s,x=c.x,h=.62+c.h,big=.86;const y=g.fly.find(q=>q.c===c);if(y){const k=smooth(0,.26,y.t);s=mix(s,g.s+.2,k);x=mix(x,g.x,k);h=mix(h,g.h+.7,k);big*=1-.35*k}
     const o=this.at(s),a=f.time*2.3-c.s*.24,X=add(times(o.r,cos(a)),o.f,sin(a)),Z=add(times(o.f,cos(a)),o.r,-sin(a)),bob=c.h>.2?0:C.swell(x,s,f.time)+.05*sin(f.time*2.6+c.s);
     this.coin.put(this.on(o,x,h+bob),times(X,big),times(o.u,big),times(Z,big),s);
   }
   u=this.use('coin');this.coin.draw();
   // rolled towels
   this.roll.n=0;let nearest=1e9;
   for(const r of C.rolls){
     if(r.s<f.cs+.4||!this.sees(r.s))continue;
     const o=this.at(r.s),t=g.met[r.id]===2?g.clock-g.tumble[r.id]:-1,x=C.spot(r,g.clock),a=t>=0?t*7:r.move?-r.move.amp*TAU/r.move.time*cos(TAU*g.clock/r.move.time+r.move.phase)*0+.25*sin(f.time*1.7+r.id):.16*sin(f.time*1.6+r.id*2);
     const up=t>=0?max(-1,2.6*t-5.2*t*t):0,h=.24+C.swell(x,r.s,f.time)*1.1+up,Y=add(times(o.u,cos(a)),o.f,sin(a)),Z=add(times(o.f,cos(a)),o.u,-sin(a)),tip=.05*sin(f.time*1.3+r.id),X=add(times(o.r,cos(tip)),o.u,sin(tip));
     const q=this.on(o,x,h);if(t>=0)for(let k=0;k<3;k++)q[k]+=o.f[k]*min(t*4,2);
     this.roll.put(q,times(X,r.wide),Y,Z,r.s,t>=0&&t<.16?.5*(1-t/.16):0,r.wide);nearest=min(nearest,r.s-f.cs);
   }
   u=this.use('roll');const shells=nearest<34?this.fur??7:nearest<70?3:0;gl.uniform1f(u.uPuff,0);gl.uniform1f(u.uShell,0);this.roll.draw();
   for(let k=1;k<=shells;k++){const q=k/shells;gl.uniform1f(u.uPuff,.062*q);gl.uniform1f(u.uShell,q);this.roll.draw()}
   // star hoops
   this.hoop.n=0;for(const h of C.hoops){if(h.s<f.cs+.6||!this.sees(h.s))continue;const o=this.at(h.s),done=g.passed[h.id]===1,a=.06*sin(f.time*1.4+h.id),X=add(times(o.r,cos(a)),o.f,sin(a)),Z=add(times(o.f,cos(a)),o.r,-sin(a)),k=done?1.15:1+.02*sin(f.time*5);this.hoop.put(this.on(o,h.x,1.22),times(X,k),times(o.u,k),times(Z,k),h.s,done?.35:.10+.10*sin(f.time*5),h.s-f.cs)}
   u=this.use('hoop');this.hoop.draw();
   // ladles and paddles on the wall
   this.ladle.n=0;for(const d of this.deco.ladles){if(!this.sees(d.s,-1))continue;const {p,X,Y,Z}=this.ladlePlace(d);this.ladle.put(p,X,Y,Z,d.s)}
   u=this.use('fin');gl.uniform1f(u.uHoles,0);this.ladle.draw();
   this.paddle.n=0;for(const d of this.deco.paddles){if(!this.sees(d.s,-1))continue;const o=this.at(d.s),a=(d.f+this.spin[C.world(d.s)]*0)*TAU,out=add(times(o.r,cos(a)),o.u,sin(a)),t=add(times(o.u,cos(a)),o.r,-sin(a)),mid=add(add(o.p,o.u,o.drum*C.LEVEL),o.r,o.mid);this.paddle.put(add(mid,out,o.drum*1.0),times(out,-o.drum*.46),times(t,1),times(o.f,2.1),d.s)}
   if(this.paddle.n){gl.uniform1f(u.uHoles,1);this.paddle.draw()}
   // the rings with the bulbs, and the great rings between the worlds
   u=this.use('ring');
   for(const r of C.rings){if(r.s<f.cs-.5||!this.sees(r.s))continue;const o=this.at(r.s),big=o.drum>7;gl.uniform4f(u.uPlace,r.s,o.drum+.10,0,0);gl.uniform2f(u.uSize,big?.95:.78,.85);
     const n=big?40:r.world===1?26:28,space=TAU*(o.drum-.3)/n;gl.uniform4f(u.uRing,n,space*2/(big?.95:.78),r.world===1?.75:1,r.s*.13);gl.uniform3f(u.uTint,...[[.185,.135,.235],[.015,.10,.21],[.34,.10,.30]][r.world]);gl.uniform3f(u.uTube,...[[.10,.85,1.3],[.15,.75,1.2],[1.3,.45,.75]][r.world]);this.ring.draw()}
   C.gates.forEach((s,k)=>{if(s<f.cs-1||!this.sees(s)||k>1)return;const o=this.at(s);gl.uniform4f(u.uPlace,s,o.drum+.12,0,0);gl.uniform2f(u.uSize,1.25,2.2);const n=34;gl.uniform4f(u.uRing,n,TAU*(o.drum-.5)/n*2/1.25,3.2,0);gl.uniform3f(u.uTint,...[[.03,.16,.42],[.55,.26,.10]][k]);gl.uniform3f(u.uTube,...[[.10,.95,1.9],[2.0,1.05,.35]][k]);this.ring.draw()});
   // the light at the far end; it is painted before the river runs over it
   const sP=min(f.cs+104,C.N*C.STEP-C.BEFORE-8,f.way+COUNT*C.STEP-6),wp=C.world(min(sP,C.END-1)),warmth=wp===1?smooth(C.gates[1]-170,C.gates[1]-60,sP):wp===2?smooth(C.END-130,C.END-20,sP):0,pick=(a,b)=>a.map((v,i)=>mix(v,b[i],warmth));
   if(!this.disc){this.disc=gl.createVertexArray();gl.bindVertexArray(this.disc);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0)}
   const portal=()=>{const u=this.use('portal');gl.uniform4f(u.uPlace,sP,1,0,0);gl.uniform3fv(u.uDeep,wp===2?pick([.30,.03,.40],[.85,.30,.10]):pick([.008,.16,.58],[.75,.22,.06]));gl.uniform3fv(u.uRing,wp===2?pick([1.1,.32,.72],[1.5,.80,.30]):pick([.04,.62,1.15],[1.5,.75,.22]));gl.bindVertexArray(this.disc);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);gl.depthMask(true);gl.disable(gl.BLEND)};
   const turned=()=>{gl.uniform3f(u.uSpin,...this.spin);gl.uniform3f(u.uEvery,...C.EVERY)};
   u=this.use('rail');gl.uniform2f(u.uRows,...rows);turned();this.rail.draw();
   u=this.use('water');gl.uniform2f(u.uRows,...rows);turned();gl.uniform1f(u.uFlow,flow);gl.uniform4f(u.uSeat,g.x,g.s+.02+.10*g.h,g.h,1-.55*smooth(0,3,g.h));this.water.draw();
   u=this.use('wall');gl.uniform2f(u.uRows,...rows);turned();this.wall.draw();
   portal();
 };
 P.ladlePlace=function(d){
   const o=this.at(d.s),lift=(d.jet&&d.jet.high>2?3.5:2.3)+.12*sin(d.s),y=lift-o.drum*C.LEVEL,wall=sqrt(max(1,o.drum*o.drum-y*y)),big=d.jet&&d.jet.high>2?1.75:1.45;
   const a=-.26,X=add(times(o.r,-d.side*cos(a)),o.u,sin(a)),Y=add(times(o.u,cos(a)),o.r,d.side*sin(a)),x=d.side*(wall-.62*big)+o.mid;
   return {o,x,lift,big,p:this.on(o,x,lift),X:times(X,big),Y:times(Y,big),Z:times(o.f,big)};
 };

 // ---- what one can see through: water jets, foam, laundry in the air, his rainbow, himself, drops, light ----
 P.clear_=function(g){
   const gl=this.gl,f=this.frame,c=f.cam,time=f.time,rnd=(a,b)=>hash(Math.imul(a|0,7919)+(b|0));let u;
   this.ribbon.clear();this.cards.clear();this.list=[];
   const L=LIGHT.map(l=>l),tone=(s,k)=>L[C.world(s)][k];
   // foam clouds along both edges
   for(const d of this.deco.clouds){
     if(!this.sees(d.s,-.2)||d.s>f.cs+62)continue;const o=this.at(d.s),z=d.s-f.cs,pic='cloud'+d.k,[,,w,h]=B.PIC[pic],W=.72*d.big,x=d.side*(o.half-.06+d.out),q=this.on(o,x,.06+.16*d.big+C.swell(x,d.s,time)),t=tone(d.s,'foam'),a=smooth(.6,2.2,z)*(1-smooth(44,62,z));
     this.card(pic,q,(d.flip?-1:1)*W,W*h/w,0,t[0],t[1],t[2],a);
   }
   // the film's plush towel stacks on the shelf
   for(const d of this.deco.stacks){
     if(!this.sees(d.s,-.8)||d.s>f.cs+80)continue;const o=this.at(d.s),z=d.s-f.cs,[,,pw,ph]=B.PIC[d.look],free=.9075*o.drum+d.side*o.mid-o.half-.75,H=min(2.15*d.big,free*ph/pw),W=H*pw/ph,y=.42+H*.40,up=y-o.drum*C.LEVEL,wall=sqrt(max(1,o.drum*o.drum-up*up)),t=tone(d.s,'cloth');
     this.card(d.look,this.on(o,d.side*(wall+.22-W/2)+o.mid,y),W*d.side*(d.look==='stackA'?-1:1),H,0,t[0],t[1],t[2],smooth(.8,2.6,z)*(1-smooth(62,80,z)));
   }
   // laundry, stars that hang in the air
   for(const d of this.deco.float){
     if(!this.sees(d.s,-1.2)||d.s>f.cs+90)continue;const o=this.at(d.s),z=d.s-f.cs,w3=d.w===2,a=(d.f+(w3?this.spin[2]*1.0:.012*sin(time*.5+d.t)))*TAU,ang=w3?a:mix(-.12,PI+.12,d.f)+.05*sin(time*.6+d.t),r=o.drum*d.deep,y=sin(ang)*r+o.drum*C.LEVEL,x=cos(ang)*r+o.mid;
     if(y<1.0&&abs(x)<o.half+.3)continue;if(y<.7)continue;const [,,pw,ph]=B.PIC[d.kind],q=this.on(o,x,y+.12*sin(time*1.1+d.t)),t=tone(d.s,'cloth'),k=d.big/max(pw,ph),turn=d.turn+.16*sin(time*.9+d.t*3)+(w3?a*.0:0),fade=smooth(.9,3.2,z)*(1-smooth(70,90,z));
     const star=d.kind.startsWith('star');if(star)this.card('glow',q,d.big*2.2,d.big*2.2,0,...(d.kind==='stary'?[1,.75,.25]:[1,.45,.8]),-.55*fade);
     this.card(d.kind,q,pw*k,ph*k,turn,t[0]*(star?1.25:1),t[1]*(star?1.25:1),t[2]*(star?1.25:1),fade);
   }
   // soap bubbles in the air
   for(let k=0,s0=floor((f.cs+1)/1.7);k<34;k++){const n=s0+k,s=n*1.7+rnd(n,3)*1.6;if(!this.sees(s,-.6))continue;const w=C.world(s),o=this.at(s),x=(rnd(n,5)*2-1)*(o.half+1.1),rise=(rnd(n,7)*5+time*(.25+.4*rnd(n,9)))%4.6,z=s-f.cs,b=.07+.24*rnd(n,11)**2;this.card('bubble',this.on(o,x+.15*sin(time+n),.3+rise),b*2,b*2,.4*sin(time*.7+n),1,1,1,(.95-.25*(w===2))*smooth(.8,2.4,z)*smooth(0,.6,rise)*(1-smooth(4,4.6,rise)))}
   // water out of the ladles
   const jets=[];
   for(const d of this.deco.ladles){
     if(!this.sees(d.s,-1))continue;const z=d.s-f.cs,e=this.ladlePlace(d),{o}=e,x0=e.x-d.side*1.05*e.big,h0=e.lift+.02,x1=d.jet?d.jet.x:d.side*(o.half-.75),high=d.jet?d.jet.high:0,m=16,pts=[],wide=(d.jet?.17:.15)*e.big,over=high>2?1.9:high*.30+.12;
     for(let i=0;i<=m;i++){const k=i/m,x=mix(x0,x1,k),h=high>0?h0*(1-k)+4*over*k*(1-k)*.62:h0*(1-k*k)+.08*k*(1-k)*4,wob=.035*sin(time*9+k*8+d.s)*k;pts.push([this.on(o,x+wob,max(.02,h)),wide*(1+.55*k+.15*sin(k*7-time*11+d.s)),k*(high>0?6:3)+d.s*.7,smooth(0,.05,k)*(1-.25*k)])}
     jets.push({z,pts,s:d.s});
     // where it falls in: rings, mist, drops
     const q=this.on(o,x1,.16);this.card('mist',this.on(o,x1,.22),1.15*e.big,.8*e.big,sin(d.s+time*.6),1,1,1,.75*smooth(1,3,z),.6);
     for(let i=0;i<8;i++){const k=(time*1.7+i/8+rnd(d.s*8,i))%1,a=i/8*TAU+d.s,r=k*.65;this.card('drop',this.on(o,x1+cos(a)*r,.05+1.5*k*(1-k)*(.5+rnd(d.s*8,i+20))),.10,.10,0,1.1,1.1,1.15,.9*(1-k)*smooth(1,3,z))}
   }
   jets.sort((a,b)=>b.z-a.z);for(const j of jets){this.strip(j.pts,0,[1,1,1]);}
   const jetEnd=this.ribbon.k;
   // his way through the water: the rainbow, white foam on both sides
   const seat=this.at(g.s),tr=g.trail,pts=[],across=[],flow=time*3.2;
   if(g.h<.1)for(const [d,e] of [[-.25,0],[.02,.85]]){const o=this.at(g.s-d);pts.push([this.on(o,g.x,.030+C.swell(g.x,g.s-d,time)),.74+.14*d,g.s-d-flow,e]);across.push(o.r)}
   for(let i=tr.length-3;i>=0;i-=3){
     const s=tr[i],x=tr[i+1],on=tr[i+2],d=g.s-s;if(d<.05)continue;if(d>AWAY+1.2||s<f.way+.6)break;const o=this.at(s);
     pts.push([this.on(o,x,.03+C.swell(x,s,time)),.74+.34*d,s-flow,on*(1-.25*smooth(2,6,d))]);across.push(o.r);
   }
   this.strip(pts,1,[1,1,1],across,8);const wakeEnd=this.ribbon.k;
   // light falls through the holes of the blue world
   if(this.shafts)this.shafts(g);const lightEnd=this.ribbon.k;
   // drops and sparkles
   for(const b of this.bits){if(b.s<f.cs+.3||!this.sees(b.s))continue;const o=this.at(b.s),k=b.t/b.life,a=b.a*smooth(0,.08,k)*(1-smooth(.55,1,k));this.card(b.pic,this.on(o,b.x,b.h),b.size,b.size,b.turn,b.r,b.g,b.b,b.glow?-a:a,b.near??.2)}
   const mine=this.on(seat,g.x,0),mz=dot(mine,c.f);
   // two low fans of water beside him while he glides, always changing
   if(g.h<.35&&g.v>4){
     const k=(time*8.5)%4,i=floor(k),q=k-i,d=this.light.drop,fast=clamp(g.v/16,.4,1.35),w=1.75*(.86+.14*sin(time*7))*fast,h=w*.52,at=this.on(seat,g.x,h*.24+C.swell(g.x,g.s,time)),a=.74*(1-smooth(0,.35,g.h)),turn=-g.lean*.6,j=[0,1,2,1][i],j1=[0,1,2,1][(i+1)%4];
     this.behind=mz+.01;this.card('crown'+j,at,w,h,turn,d[0],d[1],d[2],a*(1-q*q),.45);this.card('crown'+j1,at,w,h,turn,d[0],d[1],d[2],a*(1-(1-q)*(1-q)),.45);this.behind=0;
   }
   // water that flies up on both sides when he comes down
      if(this.crown){const {t,big}=this.crown,p=t/.62,q=clamp(p*4.4-.2,0,2.999),i=floor(q),k=q-i,w=2.5*big*(.72+.36*sqrt(p)),h=w*278/330,d=this.light.drop,a=(1-smooth(.55,1,p))*smooth(0,.06,p),at=this.on(seat,g.x,h*.36);
     this.card('crown'+i,at,w,h,0,d[0],d[1],d[2],a*(1-k),.5);this.card('crown'+(i+1),at,w,h,0,d[0],d[1],d[2],a*k,.5)}
   const back=this.list.filter(q=>q.z>mz).sort((a,b)=>b.z-a.z),front=this.list.filter(q=>q.z<=mz).sort((a,b)=>b.z-a.z);
   this.fill(back);const backEnd=this.cards.k;this.fill(front);
   this.ribbon.send();this.cards.send();
   gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);
   const ribbon=(a,b)=>{if(b>a){this.use('ribbon');this.ribbon.draw(a,b)}},cards=(a,b)=>{if(b>a){this.use('card');this.cards.draw(a,b)}};
   ribbon(0,jetEnd);cards(0,backEnd);ribbon(jetEnd,wakeEnd);
   this.him(g,seat);
   cards(backEnd,this.cards.k);ribbon(wakeEnd,lightEnd);
 };

 // ---- him ----
 P.him=function(g,seat){
   const gl=this.gl,f=this.frame,c=f.cam,dt=clamp(f.time-(this.was??f.time),0,.05);this.was=f.time;
   const wave=g.h>0?0:C.swell(g.x,g.s,f.time);
   // springs: the pompom swings after him, the arms keep the balance
   const side=clamp((g.vx-(this.vx||0))/max(dt,.008)*.010,-1.6,1.6);this.vx=g.vx;
   const steps=max(1,floor(dt/.008));for(let k=0;k<steps;k++){const h=dt/steps,p=this.pom;p[1]+=(-120*(p[0]-g.lean*.25)-9*p[1]+side*46+(g.air?sin(f.time*17)*2:0))*h;p[0]+=p[1]*h;const a=this.arms,up=g.air?.62+.12*sin(f.time*13):.10+.05*sin(f.time*4.1),bal=g.lean*1.25+g.vx*.030;
     a[2]+=(150*(-up+bal-a[0])-15*a[2])*h;a[0]+=a[2]*h;a[3]+=(150*(up+bal-a[1])-15*a[3])*h;a[1]+=a[3]*h}
   const tilt=-g.lean*.95,at=this.on(seat,g.x,g.h+wave+.015),cs=cos(tilt),sn=sin(tilt),R=add(times(c.r,cs),c.u,sn),U=add(times(c.u,cs),c.r,-sn),grow=TALL,l=this.light;
   const u=this.use('toy');gl.uniform3fv(u.uAt,at);gl.uniform3fv(u.uRight,times(R,grow));gl.uniform3fv(u.uTall,times(U,grow));
   gl.uniform4f(u.uPose,-this.pom[0]*.9,this.arms[0],this.arms[1],-this.pom[0]*.10);gl.uniform4f(u.uMove,-clamp(g.squash,-.3,.3)*.12,clamp(g.squash*1.15+(g.air?.05*sin(PI*min(1,g.air.t/g.air.time)):0),-.34,.26),0,0);
   gl.uniform3fv(u.uGlow,l.glow);gl.uniform3fv(u.uRim,l.rim);gl.uniform3fv(u.uShade,l.shade);const on=1-smooth(0,.12,g.h);gl.uniform4f(u.uWet,.012,.030,f.time*7,on);
   this.toy.draw();
 };
 // the shaders are made ready before the ride begins, so that nothing stands still later
 P.warm=function(g,aspect){const news=g.news;g.news=[];this.draw(g,this.clock,aspect);g.news=news;this.painted=''};
})(BW);
