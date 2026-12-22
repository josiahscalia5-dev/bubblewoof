'use strict';
((B)=>{
 const {clamp,mix,smooth,TAU,PI,ink,cream,white,coin,shadow,clearShadow,gradient,rect,circle,felt,text,hud,clockText}=B;
 const {min,max,round,sin,cos,exp}=Math;
 const media=name=>('art/'+name);
 const MORE=120;                     // the first screen goes on below the glass: it glides up when he sets off
 const el=s=>document.getElementById(s);
 const art={};
 // The ride is the owner's video, one file for each room. The four earlier
 // rooms stay reachable with index.html?old until both new rooms are done.
 const old=/[?&]old\b/.test(location.search);
 let cutout={top:0,left:0,right:0,bottom:0};
 window.safeFrame=(top,right,bottom,left)=>{
   cutout={top,right,bottom,left};
   if(B.app)B.app.resize();
 };
 window.gameBackground=()=>{if(B.app){B.app.pause();B.app.sound?.sleep();B.app.last=0}};
 window.gameBack=()=>{
   const app=B.app;
   if(!app||app.mode==='title')return false;
   if(['pause','home','late'].includes(app.mode))app.set('title');
   else app.pause();
   return true;
 };
 async function loadArt(){
   const names=['title','name','bubble','sits','return','nest','plush','yarn'];
   if(old)names.push('basket','smile','door','ripples');
   await Promise.all(names.map(async key=>{
     let image=art[key]=new Image();image.src=media(key+'.webp');await image.decode()
   }));
   try{await document.fonts.load('900 17px Pillow')}catch(e){}
 }
 function local(k,value){
   try{if(value===undefined)return localStorage.getItem('bubble_wash.'+k);
       localStorage.setItem('bubble_wash.'+k,value)}catch(e){}
 }
 let film=null;
 async function loadRoom(){
   if(old)return;
   const image=art.bits=new Image();image.src=media('bits.webp');
   film=new B.Film(el('room'),media('tube.mp4'));
   await Promise.all([film.load(),image.decode()]);
 }
 class Application {
   constructor(){
     this.root=el('game');this.canvas=el('menu');
     this.movies=[...document.querySelectorAll('.movie')];this.video=this.movies[0];this.reel=0;this.rolling=false;
     this.art=art;this.url=media;this.sound=new B.Sound();this.soundOn=local('sound')!=='off';
     this.ctx=this.canvas.getContext('2d',{alpha:true});
     const tell=(name,value)=>this.signal(name,value);
     this.film=film;this.blend=0;this.hudKey='';
     this.paint=this.brush();
     if(film)B.drawLanding(this);          // get the ending ready now, so it does not stutter later
     this.g=film?new B.FilmRide(tell,film):new B.Ride(tell);
     this.drag=new B.Drag(this.g);
     this.mode='title';this.buttons=[];this.keys=new Set();
     this.best=Number(local('best'))||0;
     this.elapsed=0;this.now=0;this.last=0;this.motion=0;
     B.loadStory(this,0);if(film)B.loadStory(this,B.SITS);this.resize();this.bind();el('await').style.display='none';
     this.paint.draw(this.g,0,this.W/this.H);this.draw();
     this.loop=this.loop.bind(this);
     requestAnimationFrame(this.loop);
   }
   brush(){return film?new B.FilmPaint(el('water'),film,art):new B.Paint(el('water'),art)}
   resize(){
     let box=this.root.getBoundingClientRect(),aspect=box.width/box.height;
     if(!box.width||!box.height)return;
     this.W=400;this.H=400/aspect;
     const screen=Number(devicePixelRatio||1),ui=Math.min(1152,round(box.width*screen));
     const maxPixels=1130000;
     let full=min(round(Math.sqrt(maxPixels*aspect)),round(box.width*screen),850);
     this.paint.size(full,round(full/aspect));this.canvas.width=ui;this.canvas.height=round(ui/aspect);
     this.k=ui/this.W;
     const style=getComputedStyle(el('safe'));
     this.safe={};
     for(let id of ['top','left','bottom','right']){
       this.safe[id]=max(id==='top'?6:0,(parseFloat(style[id])||0)*this.W/box.width,cutout[id]*this.W/(screen*box.width));
     }
     this.hudKey='';this.draw();
   }
   bind(){
     const drag=this.drag,field=this.canvas;
     window.addEventListener('resize',()=>this.resize());
     document.addEventListener('visibilitychange',()=>{if(document.hidden)this.pause();this.last=0});
     window.addEventListener('blur',()=>{this.keys.clear();this.pause()});
     field.addEventListener('pointerdown',ev=>{
       if(this.soundOn&&this.mode!=='pause')this.sound.unlock();
       ev.preventDefault();field.setPointerCapture(ev.pointerId);
       let box=field.getBoundingClientRect(),k=this.W/box.width,x=(ev.clientX-box.left)*k,y=(ev.clientY-box.top)*k;
       if(!ev.isPrimary)return;
       for(const b of this.buttons)if(Math.abs(x-b.x)<b.w/2&&Math.abs(y-b.y)<b.h/2){
         this.pressed={id:ev.pointerId,b};return;
       }
       if(film&&this.mode==='play'&&film.stopped&&this.g.t<this.g.end-.05)film.play(this.soundOn);
       if(this.mode==='play')drag.down(ev.pointerId,ev.clientX,ev.clientY,box.width,box.height,ev.timeStamp);
     });
     field.addEventListener('pointermove',ev=>{if(this.mode==='play')drag.move(ev.pointerId,ev.clientX,ev.clientY,ev.timeStamp)});
     field.addEventListener('pointerup',ev=>{
       if(this.pressed?.id===ev.pointerId){
         const b=this.pressed.b,box=field.getBoundingClientRect(),k=this.W/box.width;
         this.pressed=null;
         if(Math.abs((ev.clientX-box.left)*k-b.x)<b.w/2+8&&Math.abs((ev.clientY-box.top)*k-b.y)<b.h/2+8)b.fn();
       }else if(this.mode==='play')drag.up(ev.pointerId,ev.clientX,ev.clientY,ev.timeStamp);
     });
     field.addEventListener('pointercancel',ev=>{if(this.pressed?.id===ev.pointerId)this.pressed=null;if(ev.pointerId===drag.id)drag.cancel()});
     window.addEventListener('keydown',ev=>{
       const key=ev.code;
       if(this.soundOn&&this.mode!=='pause')this.sound.unlock();
       if(key==='KeyM'&&!ev.repeat){this.toggleSound();return}
       if(['Space','ArrowLeft','ArrowRight','ArrowUp','Escape','Enter'].includes(key))ev.preventDefault();
       if(ev.repeat)return;
       this.keys.add(key);
       if(this.mode==='play'){
         if(key==='Space'||key==='ArrowUp'||key==='KeyW')this.g.leap();
         else if(key==='Escape'||key==='KeyP')this.pause();
       }else if(key==='Enter'||key==='Space'||key==='Escape'){
         if(this.mode==='pause')this.resume();
         else if(this.mode==='title')B.launchStory(this);
         else if(film&&this.mode==='clip'&&this.reel===B.SITS){if(key==='Escape')this.pause()}
         else if(this.mode!=='home'||this.elapsed>=B.resultsAt)this.start();
       }
     });
     window.addEventListener('keyup',ev=>this.keys.delete(ev.code));
     el('water').addEventListener('webglcontextlost',e=>{e.preventDefault();this.pause();});
     el('water').addEventListener('webglcontextrestored',()=>{this.paint=this.brush();this.resize()});
   }
   toggleSound(){
     this.soundOn=!this.soundOn;
     local('sound',this.soundOn?'on':'off');
     for(const v of this.movies)v.muted=!this.soundOn;
     film?.mute(!this.soundOn);
     if(!this.soundOn){this.sound.sleep();this.sound.reset()}
     else if(this.mode!=='pause'){this.sound.unlock();this.sound.event('button',0)}
   }
   // The first screen is put together once for this phone: his own picture
   // from the whirlpool film, the name above him and the button below.
   poster(){
     const {W:w,H:h,k,safe:a}=this,{title,name}=art,e=document.createElement('canvas'),c=e.getContext('2d');
     e.width=this.canvas.width;e.height=round((h+MORE)*k);e.key=[w,h,k,a.top,a.bottom].join();
     c.setTransform(k,0,0,k,0,0);c.imageSmoothingQuality='high';
     c.fillStyle='#1b1147';c.fillRect(0,0,w,h+MORE);
     const HIS=325,MID=572.5,tall=w*title.naturalHeight/title.naturalWidth,r=name.naturalHeight/name.naturalWidth;
     const head=a.top+18,room=h-a.bottom-106-head;                     // from the top edge to the button
     const s=clamp((room-36-190*r)/HIS,.4,1),lw=s<1?190:clamp((room-40-HIS)/r,190,322),free=room-lw*r-HIS*s;
     const y=clamp(head+lw*r+free*.5+HIS*s/2-MID*s,min(0,h-tall*s),0),x=(w-w*s)/2;
     if(s<1){                                                            // short and wide: the same picture, blurred, at the sides
       const m=document.createElement('canvas'),tw=title.naturalWidth,th=title.naturalHeight;m.width=2;m.height=40;
       m.getContext('2d').drawImage(title,0,0,tw*.05,th,0,0,1,40);m.getContext('2d').drawImage(title,tw*.95,0,tw*.05,th,1,0,1,40);
       c.drawImage(m,0,0,1,40,0,y,w/2,tall*s);c.drawImage(m,1,0,1,40,w/2,y,w/2,tall*s);
       const f=document.createElement('canvas'),g=f.getContext('2d');f.width=round(w*s*k);f.height=round(tall*s*k);g.imageSmoothingQuality='high';g.drawImage(title,0,0,f.width,f.height);
       const q=g.createLinearGradient(0,0,f.width,0);q.addColorStop(0,'#0000');q.addColorStop(.10,'#000');q.addColorStop(.90,'#000');q.addColorStop(1,'#0000');g.globalCompositeOperation='destination-in';g.fillStyle=q;g.fillRect(0,0,f.width,f.height);
       c.drawImage(f,x,y,w*s,tall*s);
     }else c.drawImage(title,0,y,w,tall);
     c.fillStyle=gradient(c,0,h-a.bottom-150,0,h,['#1c0e4400','#1c0e44b8']);c.fillRect(0,h-a.bottom-150,w,150+a.bottom+MORE);
     c.save();c.shadowColor='#16042acc';c.shadowBlur=22*k;c.shadowOffsetY=7*k;c.drawImage(name,(w-lw)/2,head,lw,lw*r);c.restore();
     e.top=s<1?0:y+410*w/400;                                          // where his pompom begins
     return e;
   }
   soundButton(x,y){
     const c=this.ctx;
     this.buttons.push({x,y,w:53,h:53,fn:()=>this.toggleSound()});
     felt(c,x,y,40,40);
     c.save();c.translate(x,y);c.fillStyle=cream;c.strokeStyle=cream;c.lineWidth=2.3;c.lineCap='round';
     c.beginPath();c.moveTo(-10,-3.8);c.lineTo(-6,-3.8);c.lineTo(0,-9);c.lineTo(0,9);c.lineTo(-6,3.8);c.lineTo(-10,3.8);c.closePath();c.fill();
     if(this.soundOn){
       for(const r of [5.4,10]){c.beginPath();c.arc(0,0,r,-.74,.74);c.stroke()}
     }else{
       c.beginPath();c.moveTo(4,-3.5);c.lineTo(10,3.5);c.moveTo(4,3.5);c.lineTo(10,-3.5);c.stroke();
     }
     c.restore();
   }
   signal(name,value){if(this.soundOn)this.sound.event(name,value)}
   set(mode){if(mode==='title'){this.sound.reset();this.keys.clear()}
     // Wind everything back early, so the next ride starts at once.
     if(['title','home','late'].includes(mode))B.rewindStory(this);
     if(film&&['title','home','late','clip'].includes(mode)&&!this.rolling)film.rewind();
     this.drag.cancel();this.pressed=null;this.elapsed=0;this.mode=mode;this.buttons=[];this.hudKey='';this.paint.painted=''}
   // Every ride begins with him sitting there, and the camera going round behind him.
   start(){if(film)B.launchStory(this,B.SITS);else this.ride()}
   ride(blend=0){
     if(!blend)this.video.pause();         // else it runs on while the ride appears
     this.leaving=null;this.glide=0;
     this.sound.reset();this.g.reset();this.motion=0;this.blend=blend;
     if(film&&!this.rolling){film.rewind();film.play(this.soundOn)}
     this.rolling=false;this.set('play');this.last=0;this.signal('ride')}
   pause(){
     if(['play','clip','orbit'].includes(this.mode)){
       this.previous={mode:this.mode,time:this.elapsed};
       this.video.pause();film?.pause();this.sound.sleep();this.set('pause');this.keys.clear();this.draw();
     }
   }
   resume(){
     if(this.mode!=='pause')return;
     if(this.soundOn)this.sound.unlock();
     this.set(this.previous.mode);this.elapsed=this.previous.time;this.last=0;
     if(this.mode==='clip')B.playMovie(this);
     else if(film&&this.mode==='play'&&this.g.t<this.g.end-.05)film.play(this.soundOn);
   }
   advance(dt){
     this.elapsed+=dt;this.now+=dt;
     if(['clip','orbit'].includes(this.mode)){B.advanceStory(this,dt);return;}
     if(this.mode==='home'){
       for(const [at,cue] of [[B.TOUCH,'freeze'],[B.LIFT,'carry']]){
         if(this.elapsed-dt<at&&this.elapsed>=at)this.signal(cue);
       }
       return;
     }
     if(this.mode==='play'){
       const k=this.keys,g=this.g;
       let turn=Number(k.has('ArrowRight')||k.has('KeyD'))-Number(k.has('ArrowLeft')||k.has('KeyA'));
       if(turn)g.steer(turn*5.41*dt);
       g.step(dt);this.motion+=dt;
       if(film){
         this.paint.pace(dt*1000);
         if(this.blend>0&&film.time>.02&&!(this.blend=max(0,this.blend-dt/.16)))this.video.pause();
       }else if(this.soundOn&&g.status==='riding')this.sound.run(g);
       if(g.status!=='riding'){
         this.best=Math.max(this.best,g.score);local('best',this.best);
         this.set(g.status);
       }
     }
   }
   loop(t){
     const dt=this.last?clamp((t-this.last)/1000,0,.10):0;this.last=t;
     if(!document.hidden){this.advance(dt);this.draw()}
     requestAnimationFrame(this.loop);
   }
   button(x,y,w,h,title,fn,prime=false){
     const c=this.ctx;
     this.buttons.push({x,y,w:w+6,h:h+6,fn});
     const active=this.pressed?.b;
     const d=active&&active.x===x&&active.y===y;
     c.save();c.translate(x,y+(d?1.6:0));if(d)c.scale(.975,.975);
     if(prime){
       shadow(c,9,4,'#4c1456aa');rect(c,0,2,w+9,h+9,h,'#98204b');clearShadow(c);
       rect(c,0,0,w+8,h+8,h,B.shine(c,0,0,w,h),'#ffedb8',1.38);
       rect(c,0,0,w,h,h,gradient(c,0,-h/2,0,h/2,['#ff7094','#ec2b68','#b40d49']),'#981451',1.4);
       c.setLineDash([3.71,3.29]);rect(c,0,0,w-8,h-8,h/2,null,'#ffcdc1',1.08);c.setLineDash([]);
     }else felt(c,0,0,w,h);
     text(c,0,.9,title,prime?23.6:17.1,white,prime?3.44:1.31,prime?'#b51149':ink);
     c.restore();
   }
   draw(){
     let c=this.ctx,w=this.W,h=this.H,g=this.g,a=this.safe;
     this.buttons=[];
     if(film&&this.mode==='play'){
       this.paint.draw(g,this.motion,w/h);B.filmHud(this);
       this.buttons.push({x:w-38-a.right,y:a.top+30,w:58,h:61,fn:()=>this.pause()});
       return;
     }
     c.setTransform(this.k,0,0,this.k,0,0);c.clearRect(0,0,w,h);
     if(this.mode==='title'){
       if(!this.front||this.front.key!==[w,h,this.k,a.top,a.bottom].join())this.front=this.poster();
       c.setTransform(1,0,0,1,0,0);c.drawImage(this.front,0,0);c.setTransform(this.k,0,0,this.k,0,0);
       B.floating(c,w,h,this.now,art.bubble);
       B.glints(c,w,h,this.now,0,12);
       this.button(w/2,h-a.bottom-76,178,54,'Play',()=>B.launchStory(this),true);
       text(c,w/2,h-a.bottom-22,'Quick play',15.4,white,3.6);
       this.buttons.push({x:w/2,y:h-a.bottom-23,w:148,h:37,fn:()=>this.start()});
       this.soundButton(w-36-a.right,a.top+33);
       return;
     }
     if(['clip','orbit'].includes(this.mode)){B.drawStory(this);return}
     if(this.mode==='home'){B.home(this);return}
     if(this.mode==='pause'&&['clip','orbit'].includes(this.previous.mode)){
       B.drawStory({...this,mode:this.previous.mode,elapsed:this.previous.time,buttons:[]});
     }else this.paint.draw(g,this.motion,w/h);
     if(this.mode==='play'){
       hud(c,g,w,h,a);
       this.buttons.push({x:w-38-a.right,y:a.top+30,w:58,h:61,fn:()=>this.pause()});
       return;
     }
     const pause=this.mode==='pause',home=this.mode==='home';
     c.fillStyle='#1d0d39a1';c.fillRect(0,0,w,h);
     const cy=h*.5;
     felt(c,w/2,cy,304,308,46);
     text(c,w/2,cy-101,pause?'Wash paused':home?'Home safe!':'Time’s up!',31,cream);
     coin(c,w/2-41,cy-39,14);
     text(c,w/2+13,cy-38,String(g.score),25,white);
     text(c,w/2,cy+2,pause?clockText(g.time)+' left':'Best  '+this.best,17,cream);
     this.button(w/2,cy+57,177,48,pause?'Resume':'Play again',()=>pause?this.resume():this.start(),true);
     this.button(w/2,cy+114,127,35,'Main menu',()=>this.set('title'));
     this.soundButton(w/2+108,cy+110);
   }
 }
 Promise.all([loadArt(),loadRoom()]).then(()=>{B.app=new Application()}).catch(e=>{
   console.error(e);el('await').innerText=e.message||'The washer could not start. Please reopen the game.';
 });
})(BW);
