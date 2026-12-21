// Installed immediately before app.js. The engine, scene, story, score,
// gestures and buttons are the same scripts that run in the browser.
'use strict';
const window=globalThis;
const console={log:nativeLog,warn:nativeLog,error:e=>nativeLog(String(e),e?.stack||'')};
const nativeModes=['title','story','clip','orbit','play','pause','home','late'];
const store={};
const localStorage={getItem(k){return store[k]},setItem(k,v){store[k]=String(v)}};
const inputListeners={};
const video={
 src:'',muted:false,readyState:0,currentTime:0,playing:false,
 play(){this.playing=true;return Promise.resolve()},
 pause(){this.playing=false}
};
let box={width:400,height:800,top:0,left:0};
let screenScale=1,devicePixelRatio=1,loop;
function getComputedStyle(){return {}}
function requestAnimationFrame(fn){loop=fn}
function addEventListener(type,fn){inputListeners[type]=fn}
class Image {
 set src(path){
   this.index=plates.findIndex(x=>x[0]===path);
   if(this.index<0)throw Error('Image unavailable '+path);
   [,this.naturalWidth,this.naturalHeight]=plates[this.index];
 }
 decode(){return Promise.resolve()}
}
const sounds=[];
class Instruments extends BW.Mix {
 // Use the game's exact notes, timing and effect envelopes. Android renders
 // the stereo oscillators and band-pass noise with a streaming AudioTrack.
 tone(time,from,to,dur,amp,wave='sine',attack=.004,echo=false,pan=0){
   sounds.push(wave==='triangle'?2:1,time,from,to,dur,amp,attack,+echo,0,pan);
 }
 hiss(time,from,to,dur,amp,attack=.007,q=.94,pan=0){
   sounds.push(3,time,from,to,dur,amp,attack,0,q,pan);
 }
}
BW.Sound=class extends BW.Sound {
 constructor(){
   super();
   this.ctx={currentTime:0};
   this.mix=Object.create(Instruments.prototype);
 }
 unlock(){}
 sleep(){}
 reset(){this.count=-1;sounds.length=0;sounds.push(0,0,0,0,0,0,0,0,0,0)}
};
// The canvas overlay is transferred in a compact command buffer. Numeric
// opcodes match Overlay.java. All paths stay in the game's 400-unit space.
const colorCache=new Map();
function color(s){
 if(typeof s!=='string')return s.values;
 if(colorCache.has(s))return colorCache.get(s);
 let result;
 if(s==='transparent')return [0,0,0];
 if(s.startsWith('rgba(')){
   const [r,g,b,a]=s.slice(5,-1).split(',').map(Number);
   return [0,Math.round(a*255)*256+r,g*256+b];
 }
 const c=parseInt(s.slice(1,7),16);
 const a=s.length>7?parseInt(s.slice(7,9),16):255;
 result=[0,a*256+(c>>16),c&65535];colorCache.set(s,result);return result;
}
function gradient(type,...args){
 const values=[type,...args,0],p=values.length-1;
 return {values,addColorStop(f,c){
   const [,hi,lo]=color(c);
   values[p]++;values.push(f,hi,lo);
 }};
}
const commands=new Float32Array(32768);
const packet=new Float32Array(49152);
let lengthUI=0;
function emit(...args){
 commands.set(args,lengthUI);lengthUI+=args.length;
}
class Drawing {
 constructor(){
   this.stack=[];
   this.state={fillStyle:'#000000',strokeStyle:'#000000',lineWidth:1,lineCap:'butt',dash:[],
     font:'16px Pillow',shadowBlur:0,shadowOffsetY:0,shadowColor:'transparent',globalAlpha:1,
     globalCompositeOperation:'source-over',xScale:1};
 }
 getTransform(){return {a:this.state.xScale}}
 setTransform(a){this.state.xScale=a}
 clearRect(){lengthUI=0}
 save(){this.stack.push({...this.state});emit(1)}
 restore(){this.state=this.stack.pop();emit(2)}
 translate(x,y){emit(3,x,y)}
 rotate(a){emit(4,a)}
 scale(x,y){this.state.xScale*=x;emit(5,x,y)}
 beginPath(){emit(6)}
 closePath(){emit(7)}
 moveTo(x,y){emit(8,x,y);this.x=x;this.y=y}
 lineTo(x,y){emit(9,x,y);this.x=x;this.y=y}
 quadraticCurveTo(x,y,u,v){emit(10,x,y,u,v);this.x=u;this.y=v}
 bezierCurveTo(x,y,u,v,s,t){emit(11,x,y,u,v,s,t);this.x=s;this.y=t}
 arc(x,y,r,a,b){emit(12,x,y,r,a,b)}
 arcTo(x,y,u,v,r){
   // The game uses this only for the right-angle corners of a pill.
   let a=Math.sign(this.x-x),b=Math.sign(this.y-y);
   const h=Math.sign(u-x),k=Math.sign(v-y),m=.44771525017*r;
   if(!a&&!b){a=k;b=-h}
   this.lineTo(x+r*a,y+r*b);
   this.bezierCurveTo(x+m*a,y+m*b,x+m*h,y+m*k,x+r*h,y+r*k);
 }
 createLinearGradient(x,y,u,v){return gradient(1,x,y,u,v)}
 createRadialGradient(x,y,inner,u,v,r){return gradient(2,u,v,r)}
 setLineDash(a){this.state.dash=a}
 brush(stroke){
   const s=this.state;
   emit(s.globalAlpha,+(s.globalCompositeOperation==='lighter'),stroke?s.lineWidth:0,
        +(s.lineCap==='round'),s.dash[0]||0,s.dash[1]||0,s.shadowBlur,
        s.shadowOffsetY,...color(s.shadowColor).slice(1),...color(stroke?s.strokeStyle:s.fillStyle));
 }
 fill(){emit(13);this.brush(false)}
 stroke(){emit(13);this.brush(true)}
 fillRect(x,y,w,h){emit(14,x,y,w,h);this.brush(false)}
 drawImage(image,...positions){
   if(image===video)return; // video has its own surface, behind all menu artwork
   emit(15,image.index,this.globalAlpha,...positions);
 }
 text(str,x,y,stroke){
   const size=parseFloat(this.font.match(/([\d.]+)px/)[1]);
   emit(16,x,y,size,str.length);
   for(let i=0;i<str.length;i++)emit(str.charCodeAt(i));
   this.brush(stroke);
 }
 fillText(s,x,y){this.text(s,x,y,false)}
 strokeText(s,x,y){this.text(s,x,y,true)}
}
const overlay=new Drawing();
for(const name of Object.keys(overlay.state))Object.defineProperty(Drawing.prototype,name,{
 get(){return this.state[name]},set(v){this.state[name]=v}
});
const elements={
 game:{getBoundingClientRect(){return box}},
 movie:video,menu:{getBoundingClientRect(){return box},getContext(){return overlay},
   addEventListener,setPointerCapture(){}},
 water:{width:0,height:0,addEventListener(){},getContext(){return nativeGL}},
 safe:{},await:{style:{}}
};
const document={getElementById:k=>elements[k],addEventListener(){},fonts:{load:()=>Promise.resolve()}};
function nativeResize(w,h,renderW,renderH,best,muted,top,right,bottom,left){
 box.width=w;box.height=h;screenScale=w/400;
 nativeGL.drawingBufferWidth=renderW;nativeGL.drawingBufferHeight=renderH;
 if(!BW.app){
   store['bubble_wash.best']=String(best);
   store['bubble_wash.sound']=muted?'off':'on';
 }
 window.safeFrame(top,right,bottom,left);
}
// On Android the surface size is controlled by the GL view. A tall phone
// can render its 3D viewport at a lower resolution than the overlay.
BW.Paint.prototype.size=function(){
 this.gl.viewport(0,0,this.gl.drawingBufferWidth,this.gl.drawingBufferHeight);
};
function nativeInput(type,x,y,t){
 if(!BW.app)return;
 if(type===4){window.gameBackground();return}
 if(type===5){window.gameBack();return}
 if(type===6){inputListeners.keydown({code:['ArrowLeft','ArrowRight','Space','Enter','KeyM'][x],repeat:false,preventDefault(){}});return}
 if(type===7){inputListeners.keyup({code:['ArrowLeft','ArrowRight','Space','Enter','KeyM'][x]});return}
 const event=['pointerdown','pointermove','pointerup','pointercancel'][type];
 inputListeners[event]?.({clientX:x,clientY:y,timeStamp:t,pointerId:1,isPrimary:true,preventDefault(){}});
}
let prior='';
function nativeTick(t,media){
 if(!BW.app||!loop)throw Error(elements.await.innerText||'Initialization incomplete');
 const a=BW.app,g=a.g;
 video.readyState=media>=0?2:0;
 video.currentTime=Math.max(0,media);
 video.ended=media===-2;video.error=media===-3;
 loop(t);
 if(a.mode!==prior){nativeLog('Screen '+a.mode+'  score '+g.score+'  left '+g.time);prior=a.mode}
 const head=[nativeModes.indexOf(a.mode),a.best,+a.soundOn,g.score,g.time,g.x,g.jump,g.s,
             +(a.mode==='clip'||(a.mode==='pause'&&a.previous?.mode==='clip')),+video.playing,sounds.length];
 packet.set(head);packet.set(sounds,head.length);
 const start=head.length+sounds.length;
 sounds.length=0;
 packet.set(commands.subarray(0,lengthUI),start);
 return packet.subarray(0,start+lengthUI);
}
