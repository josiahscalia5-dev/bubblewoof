'use strict';
((B)=>{
 const {smooth,clamp,mix,TAU,PI,hash,circle,shadow,clearShadow,gradient,rect,text,felt,coin,clockText,white,cream}=B;
 const {max,min,exp,sin,cos,pow,abs}=Math;
 // The opening and whirlpool share a single decoder. Frame 228 is
 // the first whirlpool frame. The return is rendered in arrival.js.
 const resultsAt=3.22;
 function plate(c,image,w,h,panel=0,cols=1,fy=.50){
   const sw=(image.videoWidth||image.naturalWidth)/cols,sh=image.videoHeight||image.naturalHeight;
   if(!sw||!sh)return;
   const scale=max(w/(sw-2),h/(sh-2)),aw=w/scale,ah=h/scale;
   c.drawImage(image,sw*panel+(sw-aw)/2,1+fy*(sh-ah-2),aw,ah,0,0,w,h);
 }
 function flash(c,x,y,r,alpha,tint='#fffbe9'){
   if(alpha<=0)return;
   c.save();c.globalAlpha*=clamp(alpha);c.globalCompositeOperation='lighter';
   let g=c.createRadialGradient(x,y,0,x,y,r);
   g.addColorStop(0,tint);g.addColorStop(.35,tint+'70');g.addColorStop(1,tint+'00');
   c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2);c.restore();
 }
 function glints(c,w,h,t,whirl=0,amount=28,tone='#fff5b9'){
   c.save();c.globalCompositeOperation='lighter';
   for(let j=0;j<amount;j++){
     const q=hash(5006+j*381),b=hash(j*5+9),p=(q+t*(.102+b*.192))%1;
     let x=hash(831+j*13)*w+sin(t*2+j)*13,y=(1-p)*h,r=(.051+b*.70)*w;
     let a=t*(whirl*1.096+.7)+q*TAU;
     x=mix(x,w*.5+cos(a)*r,whirl);y=mix(y,h*.38+sin(a)*r,whirl);
     let f=sin(PI*p)*(.46+.47*sin(t*5.26+17*j));
     c.globalAlpha=.78*f;
     c.save();c.translate(x,y);c.rotate(.35*sin(a*.8));
     let l=(1.12+hash(j*15+5)**4*6.7)*(.8+f*.68);
     c.beginPath();c.moveTo(0,l);c.quadraticCurveTo(.13,.08,l*.72,0);c.quadraticCurveTo(.13,-.08,0,-l);
     c.quadraticCurveTo(-.13,-.08,-l*.72,0);c.quadraticCurveTo(-.13,.08,0,l);c.fillStyle=tone;c.fill();
     c.restore();
   }
   c.restore();
 }
 function launchStory(app){
   app.sound.reset();app.g.reset();app.motion=0;app.last=0;
   const v=app.video;
   if(!v.src)v.src=app.url('landing.mp4');
   v.currentTime=0;v.loop=false;v.muted=!app.soundOn;
   app.set('clip');
   playMovie(app);
 }
 function playMovie(app){
   const v=app.video;
   app.stall=0;app.position=-1;
   v.play().catch(()=>{
     if(app.mode!=='clip')return;
     v.muted=true;
     v.play().catch(()=>{if(app.mode==='clip')orbit(app,false)});
   });
 }
 function orbit(app,withClip){
   app.video.pause();app.g.reset();app.g.orbit=1;
   app.blendSmile=withClip;app.last=0;app.motion=0;
   app.set('orbit');
 }
 function advanceStory(app,dt){
   const t=app.elapsed,v=app.video;
   if(app.mode==='clip'){
     // Buffering and background pauses do not consume riding time.
     app.stall=v.currentTime===app.position?app.stall+dt:0;
     app.position=v.currentTime;
     if(v.ended)orbit(app,true);
     else if(v.error||app.stall>12)orbit(app,false);
   }else if(app.mode==='orbit'){
     const delay=app.blendSmile?.32:0;
     app.motion+=dt;
     app.g.orbit=1-clamp((t-delay)/1.54);
     if(app.g.orbit<=0){app.g.orbit=0;app.set('play');app.last=0;app.signal('ride')}
   }
 }
 function drawStory(app){
   const {art,ctx:c,W:w,H:h,video:v,mode,elapsed:t,safe:a}=app;
   if(mode==='clip'){
     if(v.readyState>=2&&!v.seeking)plate(c,v,w,h);
     else {c.fillStyle='#270e38';c.fillRect(0,0,w,h)}
   }else if(mode==='orbit'){
     app.paint.draw(app.g,app.motion,w/h);
     if(app.blendSmile&&t<.40){
       c.save();c.globalAlpha=1-smooth(.03,.39,t);
       if(v.readyState>=2&&v.currentTime>15.9)plate(c,v,w,h);else plate(c,art.smile,w,h);
       c.restore();
       flash(c,w*.5,h*.58,h*.82,.19*sin(t/.40*PI),'#ffe0ae');
     }
     if(t<.77)glints(c,w,h,t,0,21);
   }
   if(mode!=='orbit'){
     const x=w-a.right-45,y=a.top+26;
     c.save();c.globalAlpha=.86;felt(c,x,y,61,29);text(c,x,y+1,'Skip',13.55);c.restore();
     app.buttons.push({x,y,w:83,h:54,fn:()=>{v.pause();app.start()}});
   }
 }
 function home(app){
   const {ctx:c,g,H:h,W:w,safe:a,elapsed:t}=app;
   B.drawLanding(app,t);
   if(t<B.TOUCH){
     glints(c,w,h,t+.86,0,55);
     // Carry the advancing rays across the final physics substep.
     B.sunburst(c,w,h,t+1/80,1-smooth(.01,.29,t));
   }
   if(t<resultsAt)return;
   c.save();c.globalAlpha=smooth(resultsAt,resultsAt+.26,t);
   const x=w/2,y=max(a.top+34,h*.081),base=h-a.bottom-62;
   felt(c,x,y,189,48);text(c,x,y+1,'Home safe!',26,cream,2);
   let yy=base-77;
   felt(c,x,yy,249,60,26);
   coin(c,x-88,yy-1,14);text(c,x-47,yy+1,String(g.score),22.4,white);
   rect(c,x-5,yy,1,26,1,'#e8a283');
   text(c,x+50,yy-8,clockText(g.time)+' left',15,cream);
   text(c,x+50,yy+10,'Best  '+app.best,13,white);
   app.button(x,base,182,47,'Play again',()=>app.start(),true);
   const y2=base+43;
   text(c,x,y2,'Main menu',14,white,3);
   app.buttons.push({x,y:y2,w:151,h:28,fn:()=>app.set('title')});
   c.restore();
 }
 Object.assign(B,{resultsAt,playMovie,plate,flash,glints,launchStory,orbit,advanceStory,drawStory,home});
})(BW);
