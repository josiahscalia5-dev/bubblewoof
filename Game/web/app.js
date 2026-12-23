'use strict';
((B)=>{
 const {clamp,ink,cream,white,coin,shadow,clearShadow,gradient,rect,felt,text,clockText}=B;
 const {min,max,round}=Math;
 const media=name=>('art/'+name);
 const el=s=>document.getElementById(s);
 const art={};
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
   const names=['moonlit.png','around.webp','sits.webp','wall.webp','return.webp','nest.webp','yarn.webp','bits.webp'];
   await Promise.all(names.map(name=>{
     const image=art[name.split('.')[0]]=new Image();image.src=media(name);return image.decode();
   }));
   B.bits=art.bits;
   try{await document.fonts.load('900 17px Pillow')}catch(e){}
 }
 function local(k,value){
   try{if(value===undefined)return localStorage.getItem('bubble_wash.'+k);
       localStorage.setItem('bubble_wash.'+k,value)}catch(e){}
 }
 B.keep=local;
 // The ride is the owner's own videos, one file for each room.
 let film=null;
 function loadRooms(){
   film=new B.Journey([...document.querySelectorAll('.room')].map(v=>new B.Film(v,media(v.dataset.file+'.mp4'))));
   return film.load();
 }
 class Application {
   constructor(){
     this.root=el('game');this.canvas=el('menu');
     this.movies=[...document.querySelectorAll('.movie')];this.video=this.movies[0];this.reel=0;this.rolling=this.ahead=false;this.fade=1;
     this.movies.forEach(v=>B.watch(v));
     try{Object.assign(B.waits,JSON.parse(local('waits')||'{}'))}catch(e){}
     this.art=art;this.url=media;this.sound=new B.Sound();this.soundOn=local('sound')!=='off';
     this.ctx=this.canvas.getContext('2d',{alpha:true});
     const tell=(name,value)=>this.signal(name,value);
     this.film=film;this.blend=0;this.hudKey='';
     this.paint=this.brush();
     B.drawLanding(this);                  // get the ending ready now, so it does not stutter later
     this.g=new B.FilmRide(tell,film);
     this.drag=new B.Drag(this.g);
     this.front=new B.Front(this);
     this.mode='title';this.buttons=[];this.keys=new Set();
     this.best=Number(local('best'))||0;
     this.elapsed=0;this.now=0;this.last=0;this.motion=0;
     B.loadStory(this,0);B.loadStory(this,B.SITS);this.resize();this.paint.warm(this.g,this.W/this.H);this.warmHud();this.bind();el('await').style.display='none';
     this.paint.draw(this.g,0,this.W/this.H);this.draw();
     this.loop=this.loop.bind(this);
     requestAnimationFrame(this.loop);
   }
   brush(){return new B.FilmPaint(el('water'),film,art)}
   // The clock, the buttons and both hints once on a sheet nobody sees. Without it the
   // phone prepares their shadows and letters when Room 1 begins, and the ride stands still.
   warmHud(){
     const page=document.createElement('canvas');page.width=this.canvas.width;page.height=this.canvas.height;
     const ctx=page.getContext('2d',{alpha:true}),g=this.g,high=g.buttons.find(b=>b.high);
     for(const t of [.25,.8,high?high.t-.4:3])
       B.filmHud({...this,ctx,blend:0,hudKey:'',g:Object.assign(Object.create(g),{t,lastButton:t-.1})});
     ctx.getImageData(0,0,1,1);            // so that it is really drawn now
     page.width=page.height=0;
   }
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
       if(this.mode==='play'&&film.stopped&&this.g.t<this.g.end-.05)film.play(this.soundOn);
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
       if((key==='Enter'||key==='Space')&&ev.target?.closest?.('#front'))return;     // the button itself answers
       if(['Space','ArrowLeft','ArrowRight','ArrowUp','Escape','Enter'].includes(key))ev.preventDefault();
       if(ev.repeat)return;
       this.keys.add(key);
       if(this.mode==='play'){
         if(key==='Space'||key==='ArrowUp'||key==='KeyW')this.g.leap();
         else if(key==='Escape'||key==='KeyP')this.pause();
       }else if(key==='Enter'||key==='Space'||key==='Escape'){
         if(this.mode==='pause')this.resume();
         else if(this.mode==='title')B.launchStory(this);
         else if(this.mode==='clip'&&this.reel===B.SITS){if(key==='Escape')this.pause()}
         else if(this.mode!=='home'||this.elapsed>=B.resultsAt)this.start();
       }
     });
     window.addEventListener('keyup',ev=>this.keys.delete(ev.code));
     el('water').addEventListener('webglcontextlost',e=>{e.preventDefault();this.pause();});
     el('water').addEventListener('webglcontextrestored',()=>{this.paint=this.brush();this.resize();this.paint.warm(this.g,this.W/this.H)});
   }
   toggleSound(){
     this.soundOn=!this.soundOn;
     local('sound',this.soundOn?'on':'off');
     for(const v of this.movies)v.muted=!this.soundOn;
     film.mute(!this.soundOn);
     if(!this.soundOn){this.sound.sleep();this.sound.reset()}
     else if(this.mode!=='pause'){this.sound.unlock();this.sound.event('button',0)}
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
     if(['title','home','late'].includes(mode))B.rewindStory(this,mode==='title');
     if(mode==='late')film.pause();           // the place where the time ran out stays behind the panel
     else if(['title','home','clip'].includes(mode)&&!this.rolling)film.rewind();
     this.drag.cancel();this.pressed=null;this.elapsed=0;this.mode=mode;this.buttons=[];this.hudKey='';this.paint.painted='';this.front.show(mode==='title')}
   // Every ride begins with him sitting there, and the camera going round behind him.
   start(){B.launchStory(this,B.SITS)}
   ride(blend=0){
     if(!blend)this.video.pause();         // else it runs on while the ride appears
     this.leaving=null;
     this.sound.reset();this.g.reset();this.motion=0;this.blend=blend;
     if(!this.rolling){film.rewind();film.play(this.soundOn)}
     if(!blend){film.now.v.volume=1;this.fade=1}
     this.rolling=false;this.set('play');this.last=0;this.signal('ride')}
   pause(){
     if(['play','clip'].includes(this.mode)){
       this.previous={mode:this.mode,time:this.elapsed};
       for(const v of this.movies)v.pause();film.pause();this.sound.sleep();this.set('pause');this.keys.clear();this.draw();
     }
   }
   resume(){
     if(this.mode!=='pause')return;
     if(this.soundOn)this.sound.unlock();
     this.set(this.previous.mode);this.elapsed=this.previous.time;this.last=0;
     if(this.mode==='clip')B.playMovie(this);
     else if(this.mode==='play'&&this.g.t<this.g.end-.05)film.play(this.soundOn);
   }
   advance(dt){
     this.elapsed+=dt;this.now+=dt;
     if(this.mode==='clip'){B.advanceStory(this,dt);return}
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
       film.step(dt);g.step(dt);this.motion+=dt;
       this.paint.pace(dt*1000);
       if(this.fade<1)B.fadeStory(this,dt);
       if(this.blend>0&&film.time>.02){      // the camera's way goes, the ride comes. If the two films are not at the same moment, much faster: else one sees him double
         this.blend=max(0,this.blend-dt/(B.apart(this)>.045?.05:.16));
         if(!this.blend)this.video.pause();
       }
       if(g.t>1)B.closeStory(this);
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
     if(this.mode==='play'){
       this.paint.draw(g,this.motion,w/h);B.filmHud(this);
       this.buttons.push({x:w-38-a.right,y:a.top+30,w:58,h:61,fn:()=>this.pause()});
       return;
     }
     c.setTransform(this.k,0,0,this.k,0,0);c.clearRect(0,0,w,h);
     if(this.mode==='title'){
       this.front.draw(c);
       return;
     }
     if(this.mode==='clip'){B.drawStory(this);return}
     if(this.mode==='home'){B.home(this);return}
     // Behind the panel: the film he was in, or the room he was riding through.
     if(this.mode==='pause'&&this.previous.mode==='clip'){
       B.drawStory({...this,elapsed:this.previous.time,buttons:[]});
     }else this.paint.draw(g,this.motion,w/h);
     const pause=this.mode==='pause';
     c.fillStyle='#1d0d39a1';c.fillRect(0,0,w,h);
     const cy=h*.5;
     felt(c,w/2,cy,304,308,46);
     text(c,w/2,cy-101,pause?'Wash paused':'Time’s up!',31,cream);
     coin(c,w/2-41,cy-39,14);
     text(c,w/2+13,cy-38,String(g.score),25,white);
     text(c,w/2,cy+2,pause?clockText(g.time)+' left':'Best  '+this.best,17,cream);
     this.button(w/2,cy+57,177,48,pause?'Resume':'Play again',()=>pause?this.resume():this.start(),true);
     this.button(w/2,cy+114,127,35,'Main menu',()=>this.set('title'));
     this.soundButton(w/2+108,cy+110);
   }
 }
 Promise.all([loadArt(),loadRooms()]).then(()=>{B.app=new Application()}).catch(e=>{
   console.error(e);
   const box=el('await');box.textContent=(e.message||'The washer could not start.')+'\nTap to try again.';
   box.style.pointerEvents='auto';box.onclick=()=>location.reload();
 });
 B.begun=true;                             // all programs are here: this web view is new enough
})(BW);
