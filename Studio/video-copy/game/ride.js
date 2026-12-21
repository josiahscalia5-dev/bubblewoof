// The ride: your video is the world, and he, his trail and the buttons are drawn live on top of it.
// All positions are in video pixels (the video is 480 x 848).
'use strict';
const VW=480,VH=848,MX=48,MT=104,TW=576,TH=1120;      // the video, and the room around it for taller phones
const EYE=[240,320],FEET=303;                          // the far end of the tunnel; how far below it his feet are
const cv=document.getElementById('c');
const gl=cv.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});
const VS=`#version 300 es
in vec2 a;uniform vec4 box,view;uniform vec4 move;uniform vec3 pose;uniform vec2 pin;out vec2 uv;out vec2 at;
// box: where the picture sits; view: left, top, width, height of the screen; move: x, y, late, bend; pose: turn, size x, size y
void main(){uv=a;vec2 p=box.xy+a*box.zw;at=p;
 float d=max(p.y-${EYE[1]}.,1.)/${FEET}.;
 if(move.w>0.){float late=max(0.,1.-1./max(d,1e-3));p.x+=(move.x-move.z*late)*max(1.,d);p.y+=move.y;}
 else{vec2 q=(p-pin)*pose.yz;float c=cos(pose.x),s=sin(pose.x);p=pin+vec2(q.x*c-q.y*s,q.x*s+q.y*c)+move.xy;}
 vec2 n=(p-view.xy)/view.zw;gl_Position=vec4(n.x*2.-1.,1.-n.y*2.,0,1);}`;
const FS=`#version 300 es
precision highp float;in vec2 uv;in vec2 at;uniform sampler2D pic;uniform float cam,solid,fade;out vec4 o;
void main(){vec2 u=uv;
 if(solid>.5){vec2 p=at-vec2(${EYE[0]}.,${EYE[1]}.);float q=max(p.y,length(p)*.9)/${FEET}.;u.x+=cam*q/${TW}.;}
 vec4 c=texture(pic,u);o=solid>.5?vec4(c.rgb,1):c*fade;}`;
function shader(t,s){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(x));return x}
const pr=gl.createProgram();gl.attachShader(pr,shader(gl.VERTEX_SHADER,VS));gl.attachShader(pr,shader(gl.FRAGMENT_SHADER,FS));gl.bindAttribLocation(pr,0,'a');gl.linkProgram(pr);
if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(pr));gl.useProgram(pr);
const U={};for(const n of['box','view','move','pose','pin','cam','solid','fade'])U[n]=gl.getUniformLocation(pr,n);
const NX=24,NY=64,v=[],ix=[];for(let j=0;j<=NY;j++)for(let i=0;i<=NX;i++)v.push(i/NX,j/NY);
for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const k=j*(NX+1)+i;ix.push(k,k+1,k+NX+1,k+1,k+NX+2,k+NX+1)}
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);
gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(ix),gl.STATIC_DRAW);
gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
async function pic(name){const r=await fetch('art/'+name);const b=await createImageBitmap(await r.blob(),{premultiplyAlpha:'none',colorSpaceConversion:'none'});
 const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,b);
 for(const[k,w]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,w);return t}
let view=[0,0,VW,VH];
function size(w,h){cv.width=w;cv.height=h;const vh=VW*h/w;let top=EYE[1]-2.8-.374*vh;top=Math.round((top+MT)*2.25)/2.25-MT;view=[0,top,VW,vh]}
const ALL=[-MX,-MT,TW,TH],HIM=[60,330,360,360];
function put(t,box,o={}){gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform4f(U.box,...box);gl.uniform4f(U.view,...view);
 gl.uniform4f(U.move,o.x||0,o.y||0,o.late||0,o.bend||0);gl.uniform3f(U.pose,o.turn||0,o.sx||1,o.sy||1);gl.uniform2f(U.pin,...(o.pin||[240,612]));
 gl.uniform1f(U.cam,o.cam||0);gl.uniform1f(U.solid,o.solid||0);gl.uniform1f(U.fade,o.fade??1);
 if(o.solid)gl.disable(gl.BLEND);else gl.enable(gl.BLEND);gl.drawElements(gl.TRIANGLES,ix.length,gl.UNSIGNED_SHORT,0)}
// g: x = how far he steered (video pixels), vx = how fast, h = how high he jumped
function draw(m,g){gl.viewport(0,0,cv.width,cv.height);
 const cam=g.x*.34,x=g.x-cam,air=Math.min(1,(g.h||0)/40);
 put(m.world,ALL,{solid:1,cam});
 if(m.button&&!g.got)put(m.button,[208,300,64,64],{x:-cam*.05});
 put(m.trail,ALL,{bend:1,x,late:(g.vx||0)*.12,fade:1-air*(m.loose??1)});
 put(m.him,HIM,{x,y:-(g.h||0),turn:Math.max(-.3,Math.min(.3,(g.vx||0)*.0011)),sx:1+air*.0,sy:1})}
const MOMENTS={door:'022',tube:'059',ring:'149'};
async function load(name){const n=MOMENTS[name];const [world,trail,him,button]=await Promise.all([pic(`world${n}.png`),pic(`trail${n}.png`),pic(`him${n}.png`),n==='059'?pic(`button${n}.png`):null]);return{world,trail,him,button}}
window.ride={load,draw,size,gl,cv};
// playing: swipe left and right to steer, swipe up to jump
const g={x:0,vx:0,h:0,vh:0,want:0};let m=null,last=0,down=null;
function step(dt){const k=1-Math.exp(-dt*11);const old=g.x;g.x+=(g.want-g.x)*k;g.vx+=((g.x-old)/Math.max(dt,1e-3)-g.vx)*(1-Math.exp(-dt*16));
 if(g.vh||g.h>0){g.h+=g.vh*dt;g.vh-=1500*dt;if(g.h<=0){g.h=0;g.vh=0}}}
function loop(t){const dt=Math.min(.05,(t-last)/1000||0);last=t;step(dt);draw(m,g);requestAnimationFrame(loop)}
addEventListener('pointerdown',e=>down={x:e.clientX,y:e.clientY,w:g.want,j:0});
addEventListener('pointermove',e=>{if(!down)return;const s=VW/innerWidth;g.want=Math.max(-80,Math.min(80,down.w+(e.clientX-down.x)*s*.9));if(!down.j&&down.y-e.clientY>innerHeight*.06&&!g.h){down.j=1;g.vh=560}});
addEventListener('pointerup',()=>down=null);
window.ride.g=g;window.ride.step=step;
const want=new URLSearchParams(location.search).get('m');
if(want)load(want).then(r=>{m=r;const f=()=>size(Math.round(innerWidth*devicePixelRatio),Math.round(innerHeight*devicePixelRatio));f();addEventListener('resize',f);requestAnimationFrame(loop)});
