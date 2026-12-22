'use strict';
((B)=>{
 const {smooth,clamp,mix,TAU,PI,hash,circle,shadow,clearShadow,gradient,rect,text,felt,coin,clockText,white,cream}=B;
 const {max,min,exp,sin,cos,pow,abs}=Math;
 // The opening is a row of video files, played one straight after the other:
 // the girl and the washer; the whirlpool, which stops while he still sits;
 // and the camera's way round him, until it is behind him where the ride begins.
 const REEL=['landing','whirlpool','turn'],SITS=2;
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
 // A few soap bubbles rise past him on the first screen.
 const SOAP=[[.13,.78,17,.021],[.89,.46,12,.026],[.80,.93,21,.017],[.06,.44,8,.031],[.95,.70,7,.035],[.24,1.02,9,.029]];
 function floating(c,w,h,t,image){
   if(!image?.naturalWidth)return;
   c.save();
   SOAP.forEach(([x,y,r,v],i)=>{
     const p=(y+.12-t*v+9)%1.12-.06,px=x*w+sin(t*.55+i*2.1)*7,py=p*h,q=1+.035*sin(t*1.7+i);
     c.globalAlpha=.80*smooth(.30,.42,p)*(1-smooth(.98,1.05,p));
     c.drawImage(image,px-r*q,py-r/q,2*r*q,2*r/q);
   });
   c.restore();
 }
 // Each file has a player of its own, so that the next one is ready in time.
 function load(app,i){
   const v=app.movies[i];
   if(v&&!v.src)v.src=app.url(REEL[i]+'.mp4');
   return v;
 }
 function rewindStory(app){
   for(const v of app.movies){v.pause();if(v.src&&(v.currentTime>0||v.ended))v.currentTime=0}
 }
 function launchStory(app,first=0){
   const front=app.film&&app.mode==='title'?app.front:null;
   app.sound.reset();app.g.reset();app.motion=0;app.last=0;app.blend=0;
   rewindStory(app);show(app,first);
   // The name and the button fade, and if the camera moves off at once, the
   // picture glides from where the first screen had him.
   app.leaving=front;
   if(front?.top&&first===SITS){const [x,y,a]=app.paint.view(app.W/app.H);if(a<=FW)app.glide=front.top-(262-y)*app.W/a}
 }
 function show(app,i){
   const last=app.video;last?.pause();app.leaving=null;app.glide=0;
   app.before=i&&last?.ended?last:null;              // its last picture stays until the next file has one
   app.reel=i;app.video=load(app,i);app.rolling=false;
   if(i<SITS)load(app,i+1);
   app.video.muted=!app.soundOn;
   app.set('clip');
   playMovie(app);
 }
 function playMovie(app){
   const v=app.video;
   app.stall=0;app.position=-1;
   if(app.rolling)app.film.play(app.soundOn);
   v.play().catch(()=>{
     if(app.mode!=='clip'||app.video!==v)return;
     v.muted=true;
     v.play().catch(()=>{if(app.mode==='clip'&&app.video===v)follow(app,false)});
   });
 }
 // What comes after the file that has just ended.
 function follow(app,played){
   if(app.reel<(app.film?SITS:SITS-1))show(app,app.reel+1);
   else if(app.film)app.ride(played?1:0);
   else orbit(app,played);
 }
 function orbit(app,withClip){        // only for the four earlier rooms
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
     if(app.reel===SITS&&app.film){
       // The room needs a moment to start. Set it off just before the camera
       // arrives, and change over as soon as it moves.
       if(!app.rolling&&v.duration-v.currentTime<.13){app.rolling=true;app.film.play(app.soundOn)}
       if(app.rolling&&app.film.time>.02){app.ride(1);return}
     }
     if(v.ended)follow(app,true);
     else if(v.error||app.stall>(app.reel?4:12))follow(app,false);
   }else if(app.mode==='orbit'){
     const delay=app.blendSmile?.32:0;
     app.motion+=dt;
     app.g.orbit=1-clamp((t-delay)/1.54);
     if(app.g.orbit<=0){app.g.orbit=0;app.set('play');app.last=0;app.signal('ride')}
   }
 }
 // The films are 480 by 848, and a phone is taller than that. Nothing of them
 // is cut off: a film keeps its whole width and stands where the ride's picture
 // will stand. Its own edge runs on above and below it and quickly gets soft.
 const FW=480,FH=848;
 let mist=null;
 function runOn(c,v,[sx,sy,sw,sh],T,seam,w,z,up,alpha=1){
   if(T<=.5||alpha<=.003)return;
   if(!mist){const k=document.createElement('canvas');k.width=512;k.height=256;mist=k.getContext('2d')}
   const e=mist,oy=up?0:128,q=sw/FW,rows=min(T,sh/q*.4),n=max(4,Math.ceil(rows/4)),m=max(2,Math.ceil(rows/12)),near=min(16,rows);
   e.clearRect(0,oy,512,128);e.imageSmoothingQuality='medium';
   e.drawImage(v,sx,up?sy:sy+sh-rows*q,sw,rows*q,0,oy+20,120,n);         // small, then smaller: soft
   e.drawImage(e.canvas,0,oy+20,120,n,128,oy+20,40,m);
   e.drawImage(v,sx,up?sy:sy+sh-near*q,sw,near*q,0,oy,FW,near);          // and sharp where it touches the film
   const g=e.createLinearGradient(0,oy+(up?0:near),0,oy+(up?near:0));g.addColorStop(0,'#000');g.addColorStop(.25,'#000d');g.addColorStop(1,'#0000');
   e.save();e.beginPath();e.rect(0,oy,FW,near);e.clip();e.globalCompositeOperation='destination-in';e.fillStyle=g;e.fillRect(0,oy,FW,near);e.restore();
   c.save();c.globalAlpha=alpha;c.imageSmoothingQuality='high';c.translate(0,seam);c.scale(1,-1);
   c.drawImage(e.canvas,128,oy+20,40,m,0,up?-.5:-T*z,w,T*z+.5);
   c.drawImage(e.canvas,0,oy,FW,near,0,up?-.5:-near*z,w,near*z+.5);
   c.scale(1,-1);
   c.fillStyle=gradient(c,0,0,0,up?-T*z:T*z,['#1a0b2600','#1a0b2652']);c.fillRect(0,up?-T*z:0,w,T*z);
   c.restore();
 }
 // The camera's way round him is a larger picture, 48 and 104 more on each side.
 // It starts in the frame the films have and ends in the frame the ride has.
 const WIDE=576/1120,OX=48,OY=104;
 function frame(app,w,h,v=app.video){
   const c=app.ctx,vw=v.videoWidth||v.naturalWidth,vh=v.videoHeight||v.naturalHeight;
   if(!vw||!vh)return;
   if(!app.film){plate(c,v,w,h);return}
   const to=app.paint.view(w/h),s=min(1,FW/to[2]),from=[max(0,to[0]),to[1]+to[3]*(1-s)*.55,to[2]*s,to[3]*s];
   if(abs(vw/vh-WIDE)<.004){
     const k=vw/576,t=v.currentTime||0,p=smooth(.06,.94,t/(v.duration||1)),[x,y0,a,b]=from.map((q,i)=>mix(q,to[i],p)),z=w/a,film=[OX*k,OY*k,FW*k,FH*k];
     const y=app.glide?y0-app.glide/z*(1-smooth(0,.62,app.elapsed)):y0;
     c.drawImage(v,(x+OX)*k,(y+OY)*k,a*k,b*k,0,0,w,h);
     runOn(c,v,film,-y,-y*z,w,z,true,1-smooth(.22,.70,t));
     runOn(c,v,film,y+b-FH,(FH-y)*z,w,z,false,1-smooth(.03,.24,t));
     return;
   }
   const [x,y,a,b]=from,z=w/a,H=FW*vh/vw,top=(FH-H)/2-y;
   c.drawImage(v,0,0,vw,vh,-x*z,top*z,FW*z,H*z);
   runOn(c,v,[0,0,vw,vh],top,top*z,w,z,true);
   runOn(c,v,[0,0,vw,vh],b-top-H,(top+H)*z,w,z,false);
 }
 function drawStory(app){
   const {art,ctx:c,W:w,H:h,video:v,mode,elapsed:t,safe:a}=app;
   if(mode==='clip'){
     if(v.readyState>=2&&!v.seeking)frame(app,w,h);
     else if(app.before?.readyState>=2)frame(app,w,h,app.before);
     else if(app.reel)frame(app,w,h,art.sits);         // he sits there while the file opens
     else {c.fillStyle='#270e38';c.fillRect(0,0,w,h)}
     if(app.leaving&&t<.40){
       c.save();c.globalAlpha=1-smooth(.02,.40,t);c.drawImage(app.leaving,0,app.glide?-app.glide*smooth(0,.62,t):0,w,app.leaving.height/app.k);c.restore();
     }
   }else if(mode==='orbit'){
     app.paint.draw(app.g,app.motion,w/h);
     if(app.blendSmile&&t<.40){
       c.save();c.globalAlpha=1-smooth(.03,.39,t);
       if(v.readyState>=2&&v.currentTime>1)plate(c,v,w,h);else plate(c,art.sits,w,h);
       c.restore();
       flash(c,w*.5,h*.58,h*.82,.19*sin(t/.40*PI),'#ffe0ae');
     }
     if(t<.77)glints(c,w,h,t,0,21);
   }
   if(mode==='clip'&&app.reel<SITS){
     const x=w-a.right-45,y=a.top+26;
     c.save();c.globalAlpha=.86;felt(c,x,y,61,29);text(c,x,y+1,'Skip',13.55);c.restore();
     app.buttons.push({x,y,w:83,h:54,fn:()=>app.start()});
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
 Object.assign(B,{resultsAt,playMovie,rewindStory,loadStory:load,storyFrame:frame,SITS,plate,flash,glints,floating,launchStory,orbit,advanceStory,drawStory,home});
})(BW);
