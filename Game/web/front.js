'use strict';
((B)=>{
 const {clamp,smooth,mix,TAU}=B;
 const {min,max,round,sin,exp,abs}=Math;
 // The start screen is the owner's own picture, art/moonlit.png, shown whole and
 // unchanged. Real buttons lie, invisible, on the three that are painted in it.
 // All places are on the picture's own grid of 640 by 1280, first the corner,
 // then the size.
 const GRID=[640,1280],HEAR=[542,18,83,82],PLAY=[128,1036,384,125],QUICK=[226,1180,190,39];
 const TOP=HEAR[1],LOW=1252;                    // what must stay clear of cut-outs and of the gesture area
 const PX=887,PY=1774,ROUND=[260,300];          // the picture in its own pixels, and how much scenery goes on round it
 const PAW=[782,934];
 // The picture on this phone, in the 400 units the game counts in: as large as
 // it can be without cutting anything off.
 function place(w,h,a){
   const s=min(w/GRID[0],h/GRID[1],(w-a.left-a.right)/(GRID[0]-14),(h-a.top-3)/(GRID[1]-TOP),(h-a.bottom-2)/LOW,(h-a.top-a.bottom-5)/(LOW-TOP));
   const from=max(0,a.top+3-TOP*s),to=min(h-GRID[1]*s,h-a.bottom-2-LOW*s);
   const y=clamp((a.top+h-a.bottom)/2-(TOP+1219)/2*s,from,max(from,to)),free=w-GRID[0]*s,x=clamp((a.left+w-a.right-GRID[0]*s)/2,min(0,free),max(0,free));
   return {s,x,y,w:GRID[0]*s,h:GRID[1]*s};
 }
 // Only the water, the light on it and the three loose bubbles move, and they
 // move by bending the picture there a little. Elsewhere this layer is empty.
 const WAVES=`#version 300 es
 precision highp float;
 uniform sampler2D tArt;uniform float uK,uT,uOn;uniform vec2 uHigh,uA,uB,uC;
 out vec4 o;
 float pill(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
 float held(vec2 p,vec2 c,float r){return 1.-smoothstep(r,r+21.,distance(p,c));}
 void main(){
   vec2 p=vec2(gl_FragCoord.x,uHigh.x-gl_FragCoord.y)*uK;
   float a=held(p,vec2(759.,599.)+uA,44.),b=held(p,vec2(817.,678.)+uB,24.),c=held(p,vec2(68.,1248.)+uC,32.);
   float v=(p.y-940.)/834.,far=max(v,0.)+.12,k=log(far);
   float m=smoothstep(0.,.05,v)*(1.-c);
   m*=smoothstep(1.015,1.10,length((p-vec2(430.,945.))/vec2(402.,387.)));
   m*=smoothstep(5.,36.,pill(p-vec2(443.,1523.),vec2(267.,87.),86.));
   m*=smoothstep(3.,24.,pill(p-vec2(445.5,1663.),vec2(133.,28.),14.));
   m*=smoothstep(0.,26.,min(p.x,${PX}.-p.x))*smoothstep(0.,44.,${PY}.-p.y);
   vec2 w=vec2(.62*sin(60.*k+1.25*uT+.006*p.x)+.38*sin(97.*k-.85*uT+.011*p.x+1.7),
               .30*sin(47.*k+.95*uT-.009*p.x)+.16*sin(81.*k-1.3*uT+.017*p.x));
   vec2 q=p-uA*a-uB*b-uC*c-w*mix(.7,5.2,clamp(v,0.,1.))*m*uOn;
   vec3 rgb=texture(tArt,q/vec2(${PX}.,${PY}.)).rgb;
   float warm=clamp((rgb.r-.29)*1.7,0.,1.),glow=sin(41.*k+.012*p.x+.62*uT)*sin(.021*p.x-.44*uT+13.*k);
   rgb*=1.+.30*warm*glow*m*uOn;
   float on=max(m,smoothstep(0.,.10,a+b+c));
   o=vec4(min(rgb,1.)*on,on);
 }`;
 class Lagoon{
   constructor(image){
     this.canvas=document.createElement('canvas');this.image=image;this.ok=false;
     this.canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();this.ok=false});
     this.canvas.addEventListener('webglcontextrestored',()=>this.build());
     this.build();
   }
   build(){
     try{
       const gl=this.gl=this.canvas.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false,depth:false,stencil:false,powerPreference:'low-power'});
       if(!gl||gl.isContextLost())return;
       const p=gl.createProgram();
       for(const [type,src] of [[gl.VERTEX_SHADER,'#version 300 es\nvoid main(){gl_Position=vec4(vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.,0.,1.);}'],[gl.FRAGMENT_SHADER,WAVES]]){
         const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
         if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));
         gl.attachShader(p,s);
       }
       gl.linkProgram(p);
       if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
       gl.useProgram(p);this.u={};
       for(const n of ['uK','uT','uOn','uHigh','uA','uB','uC'])this.u[n]=gl.getUniformLocation(p,n);
       gl.bindVertexArray(gl.createVertexArray());
       gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
       for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
       gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
       gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,this.image);
       this.ok=gl.getError()===0;
     }catch(e){console.warn('The start screen stays still: '+e.message);this.ok=false}
   }
   paint(t,wide){
     const {gl,u,canvas:e}=this,w=clamp(round(wide),320,PX),h=round(w*PY/PX);
     if(!this.ok||gl.isContextLost())return null;
     if(e.width!==w){e.width=w;e.height=h}
     const on=smooth(.2,2.8,t),g=(x,y,q,r,s)=>[on*x*sin(q*t+s),on*y*sin(r*t)];
     gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
     gl.uniform1f(u.uK,PX/w);gl.uniform1f(u.uT,t);gl.uniform1f(u.uOn,on);gl.uniform2f(u.uHigh,h,0);
     gl.uniform2fv(u.uA,g(4,-9,.47,.74,.6));gl.uniform2fv(u.uB,g(3.4,-8,.47,.74,.6).map((v,i)=>v+on*(i?2.2:1.2)*sin(1.1*t+i)));gl.uniform2fv(u.uC,g(5,-7,.39,.62,2.1));
     gl.enable(gl.SCISSOR_TEST);
     for(const [y0,y1,x0] of [[535,725,.74],[938,PY,0]]){
       gl.scissor(round(x0*w),h-round(y1/PY*h),w,round((y1-y0)/PY*h));gl.drawArrays(gl.TRIANGLES,0,3);
     }
     gl.disable(gl.SCISSOR_TEST);
     return e;
   }
 }
 // A soft star of light, drawn once.
 function star(){
   const e=document.createElement('canvas'),n=256,c=e.getContext('2d');e.width=e.height=n;c.translate(n/2,n/2);c.globalCompositeOperation='lighter';
   const dot=(r,stops)=>{const g=c.createRadialGradient(0,0,0,0,0,r);stops.forEach(([k,v])=>g.addColorStop(k,v));c.fillStyle=g;c.fillRect(-n/2,-n/2,n,n)};
   dot(n*.46,[[0,'#ffe9c452'],[.28,'#ffdce426'],[1,'#ffd9e400']]);dot(n*.10,[[0,'#fff9ea88'],[.5,'#fff3d638'],[1,'#fff3d600']]);
   for(const [turn,long,thin,power] of [[0,.47,.010,.9],[TAU/4,.42,.010,.9],[TAU/8,.24,.008,.5],[-TAU/8,.24,.008,.5]]){
     c.save();c.rotate(turn);c.scale(long*n,thin*n);c.globalAlpha=power;
     const g=c.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,'#fffdf2');g.addColorStop(.35,'#fff0cda0');g.addColorStop(1,'#fff0cd00');c.fillStyle=g;c.fillRect(-1,-1,2,2);c.restore();
   }
   return e;
 }
 class Front{
   constructor(app){
     this.app=app;this.box=document.getElementById('front');this.press={play:0,quick:0,hear:0};this.down='';this.key='';this.time=0;this.seen=0;
     this.calm=matchMedia('(prefers-reduced-motion: reduce)');
     const start=f=>()=>{if(app.mode==='title')f()};                  // a second tap finds nothing to start
     this.button('play',start(()=>B.launchStory(app)));
     this.button('quick',start(()=>app.start()));
     this.button('hear',start(()=>app.toggleSound()));
   }
   button(name,act){
     const e=this[name]=document.getElementById(name);let id=null,done=-1e9;
     const inside=ev=>{const r=e.getBoundingClientRect();return ev.clientX>r.left-9&&ev.clientX<r.right+9&&ev.clientY>r.top-9&&ev.clientY<r.bottom+9};
     const let_go=()=>{id=null;if(this.down===name)this.down=''};
     e.addEventListener('pointerdown',ev=>{
       if(!ev.isPrimary||ev.button>0)return;
       if(this.app.soundOn)this.app.sound.unlock();
       id=ev.pointerId;this.down=name;
     });
     e.addEventListener('pointermove',ev=>{if(ev.pointerId===id)this.down=inside(ev)?name:''});
     e.addEventListener('pointerup',ev=>{if(ev.pointerId!==id)return;const ok=inside(ev);let_go();if(ok){done=performance.now();act()}});
     e.addEventListener('pointercancel',let_go);e.addEventListener('lostpointercapture',let_go);
     e.addEventListener('contextmenu',ev=>ev.preventDefault());
     // Keyboards and screen readers send a click without a finger.
     e.addEventListener('click',()=>{if(performance.now()-done>450){if(this.app.soundOn)this.app.sound.unlock();act()}});
   }
   // Also says what the screen is called and whether the sound is on.
   show(on){
     const {root,soundOn}=this.app;
     if(this.box.hidden===on){
       this.box.hidden=!on;this.down='';this.time=0;this.seen=this.app.now;for(const k in this.press)this.press[k]=0;
       root.setAttribute('role',on?'main':'application');
       root.setAttribute('aria-label','Bubble Wash Kingdom'+(on?'':'. Swipe sideways to steer and up to jump.'));
       document.body.style.background=on&&this.beyond||'';root.style.boxShadow=on?'none':'';
     }
     if(this.told!==soundOn)this.hear.setAttribute('aria-checked',String(this.told=soundOn));
   }
   layout(){
     const {W:w,H:h,k,safe:a,art}=this.app,key=[w,h,k,a.top,a.bottom,a.left,a.right].join();
     if(key===this.key)return;
     this.key=key;const at=this.at=place(w,h,a),e=this.still=document.createElement('canvas'),c=e.getContext('2d',{alpha:false});
     e.width=round(w*k);e.height=round(h*k);c.scale(k,k);c.imageSmoothingQuality='high';
     // the scenery round it, and beyond that its last row or column
     const o=art.around,q=at.w/PX,x=at.x-ROUND[0]*q,y=at.y-ROUND[1]*q,ow=o.naturalWidth*q,oh=o.naturalHeight*q;
     if(y>0)c.drawImage(o,0,0,o.naturalWidth,1,x,0,ow,y+1);
     if(y+oh<h)c.drawImage(o,0,o.naturalHeight-1,o.naturalWidth,1,x,y+oh-1,ow,h-y-oh+1);
     c.drawImage(o,x,y,ow,oh);
     if(x>0){c.drawImage(o,0,0,1,o.naturalHeight,0,y,x+1,oh);c.drawImage(o,o.naturalWidth-1,0,1,o.naturalHeight,x+ow-1,y,w-x-ow+1,oh)}
     c.drawImage(art.moonlit,at.x,at.y,at.w,at.h);
     this.sides(o,at,h);
     // the real buttons, never smaller than a finger needs
     const css=this.app.root.getBoundingClientRect().width/w,need=48/(css*at.s);
     const put=(b,[bx,by,bw,bh],l,t,r,d)=>{
       const x0=max(0,at.x+(bx-l)*at.s),y0=max(0,at.y+(by-t)*at.s),x1=min(w,at.x+(bx+bw+r)*at.s),y1=min(h,at.y+(by+bh+d)*at.s);
       Object.assign(b.style,{left:x0*css+'px',top:y0*css+'px',width:(x1-x0)*css+'px',height:(y1-y0)*css+'px'});
     };
     const more=max(9,(need-HEAR[3])/2);
     put(this.hear,HEAR,more,more,more,more);put(this.play,PLAY,8,6,8,5);
     put(this.quick,QUICK,58,11,58,max(20,need-QUICK[3]-11));
   }
   // On a tablet the page is wider than the game: the same colours run on there.
   sides(o,at,h){
     const e=document.createElement('canvas'),n=110,c=e.getContext('2d',{willReadFrequently:true});e.width=2;e.height=n;
     c.drawImage(o,0,0,1,o.naturalHeight,0,0,1,n);c.drawImage(o,o.naturalWidth-1,0,1,o.naturalHeight,1,0,1,n);
     const d=c.getImageData(0,0,2,n).data,q=at.w/PX,y=at.y-ROUND[1]*q,high=o.naturalHeight*q;
     const run=i=>'linear-gradient('+Array.from({length:n},(_,j)=>{const p=(j*2+i)*4;return `rgb(${d[p]},${d[p+1]},${d[p+2]}) ${((y+(j+.5)/n*high)/h*100).toFixed(2)}%`}).join()+')';
     this.beyond=run(0)+' left/50% 100% no-repeat,'+run(1)+' right/50% 100% no-repeat';
     if(!this.box.hidden)document.body.style.background=this.beyond;
   }
   draw(c){
     this.layout();this.show(true);
     const {at}=this,{k,soundOn,now}=this.app,still=this.calm.matches,dt=clamp(now-this.seen,0,.1);
     this.seen=now;this.time+=dt;
     for(const n in this.press){const to=this.down===n?1:0;this.press[n]=still?to:mix(to,this.press[n],exp(-dt*(to?38:11)))}
     c.setTransform(1,0,0,1,0,0);c.drawImage(this.still,0,0);c.setTransform(k,0,0,k,0,0);
     if(!still){
       this.lagoon=this.lagoon||new Lagoon(this.app.art.moonlit);
       const e=this.lagoon.paint(this.time,at.w*k);
       if(e)c.drawImage(e,at.x,at.y,at.w,at.h);
     }
     c.save();c.translate(at.x,at.y);c.scale(at.s,at.s);
     if(!still)this.glint(c);
     this.shade(c);
     if(!soundOn)this.mute(c);
     c.restore();
   }
   // Now and then a soft light where his paw touches the bubble.
   glint(c){
     const t=this.time-2.4;if(t<0)return;
     const n=Math.floor(t/5.4),q=t-n*5.4,p=smooth(0,.62,q)*(1-smooth(.62,2.1,q));
     if(p<=.003)return;
     this.star=this.star||star();
     const g=GRID[0]/PX,r=(76+30*p)*g;
     c.save();c.globalCompositeOperation='lighter';c.globalAlpha=.80*p;c.translate(PAW[0]*g,PAW[1]*g);c.rotate(.05*sin(q*1.6+n));
     c.drawImage(this.star,-r,-r,r*2,r*2);c.restore();
   }
   // A pressed button gets darker, "Quick play" gets a light behind it.
   shade(c){
     const {play,quick,hear}=this.press,mid=b=>[b[0]+b[2]/2,b[1]+b[3]/2];
     if(play>.004){
       const [x,y]=mid(PLAY);c.save();c.globalAlpha=play;
       B.rect(c,x,y,PLAY[2]-4,PLAY[3]-4,PLAY[3]/2,B.gradient(c,0,PLAY[1],0,PLAY[1]+PLAY[3],['#6a1f0070','#7a2c003c','#7a2c0026']));c.restore();
     }
     if(hear>.004){const [x,y]=mid(HEAR);c.save();c.globalAlpha=hear;B.circle(c,x,y,40,'#12062b70');c.restore()}
     if(quick>.004){
       const [x,y]=mid(QUICK),g=c.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,'#fff3d85c');g.addColorStop(.55,'#ffe9c42e');g.addColorStop(1,'#ffe9c400');
       c.save();c.globalAlpha=quick;c.translate(x,y);c.scale(142,34);c.fillStyle=g;c.beginPath();c.arc(0,0,1,0,TAU);c.fill();c.restore();
     }
   }
   mute(c){
     const x=HEAR[0]+HEAR[2]/2,y=HEAR[1]+HEAR[3]/2,r=20.5;
     c.save();c.lineCap='round';
     const line=(d,wide,ink)=>{c.beginPath();c.moveTo(x-r,y-r+d);c.lineTo(x+r,y+r+d);c.lineWidth=wide;c.strokeStyle=ink;c.stroke()};
     line(1.2,12.5,'#1c0b3acc');line(0,10.6,'#33184f');line(0,5.4,'#fdf0dc');c.restore();
   }
   // The picture as it is right now, to fade into the film.
   last(){
     const e=document.createElement('canvas'),from=this.app.canvas;e.width=from.width;e.height=from.height;
     e.getContext('2d',{alpha:false}).drawImage(from,0,0);return e;
   }
 }
 Object.assign(B,{Front,frontPlace:place});
})(BW);
